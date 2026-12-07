#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish the generated static site to GitHub Pages.

Requires a GitHub token with `repo` (or fine-grained: Contents + Pages + Metadata)
permissions in GITHUB_TOKEN.

    GITHUB_TOKEN=... python tools/deploy_github.py --repo songjian-yue

The script creates the repository if needed, builds with the final Pages URL,
uploads every site file through the Git Data API, enables GitHub Pages and
waits for the first build.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com"
EXCLUDED_DIRS = {".git", ".preview", "__pycache__", "node_modules", ".github"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".log"}


class GitHubError(RuntimeError):
    def __init__(self, status: int, body: str):
        self.status = status
        self.body = body
        super().__init__(f"GitHub API {status}: {body[:600]}")


def token_from_env() -> str:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        sys.exit(
            "缺少 GITHUB_TOKEN。\n"
            "请创建一个有 repo 权限的 Personal Access Token，然后：\n"
            "  $env:GITHUB_TOKEN='ghp_...'; python tools/deploy_github.py\n"
        )
    return token.strip()


TOKEN = ""


def api(method: str, path: str, data: dict | None = None, *, allow: tuple[int, ...] = ()) -> tuple[int, dict | list | None]:
    url = API + path
    body = None
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {TOKEN}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "songjian-yue-deployer",
    }
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read().decode("utf-8")
            return response.status, json.loads(raw) if raw.strip() else None
    except urllib.error.HTTPError as error:
        raw = error.read().decode("utf-8", "replace")
        if error.code in allow:
            return error.code, None
        raise GitHubError(error.code, raw) from error
    except urllib.error.URLError as error:
        sys.exit(f"无法连接 GitHub API：{error.reason}")


def collect_files() -> list[Path]:
    files: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in EXCLUDED_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.suffix in EXCLUDED_SUFFIXES:
            continue
        if path.name.startswith("~$"):
            continue
        files.append(path)
    return sorted(files, key=lambda p: str(p.relative_to(ROOT)).lower())


def build_site(site_url: str, repo_url: str) -> None:
    print(f"→ 生成静态站点：{site_url}")
    command = [
        sys.executable,
        str(ROOT / "tools" / "build.py"),
        "--base-url",
        site_url,
        "--github",
        repo_url,
    ]
    subprocess.run(command, check=True, cwd=ROOT)


def upload(owner: str, repo: str, files: list[Path], message: str) -> str:
    print(f"→ 读取 {len(files)} 个文件")
    entries = []
    for index, path in enumerate(files, 1):
        relative = path.relative_to(ROOT).as_posix()
        content = base64.b64encode(path.read_bytes()).decode("ascii")
        _, blob = api("POST", f"/repos/{owner}/{repo}/git/blobs", {"content": content, "encoding": "base64"})
        entries.append({"path": relative, "mode": "100644", "type": "blob", "sha": blob["sha"]})
        if index % 10 == 0:
            print(f"  … {index}/{len(files)}")

    tree_status, tree = api("POST", f"/repos/{owner}/{repo}/git/trees", {"tree": entries})
    if tree_status not in (200, 201) or not tree:
        raise GitHubError(tree_status, "创建 tree 失败")

    status, ref = api("GET", f"/repos/{owner}/{repo}/git/ref/heads/main", allow=(404, 409))
    parents: list[str] = []
    if status == 200 and ref and isinstance(ref, dict):
        parents = [ref["object"]["sha"]]

    commit_payload = {"message": message, "tree": tree["sha"], "parents": parents}
    _, commit = api("POST", f"/repos/{owner}/{repo}/git/commits", commit_payload)

    if parents:
        api("PATCH", f"/repos/{owner}/{repo}/git/refs/heads/main", {"sha": commit["sha"], "force": True})
    else:
        api("POST", f"/repos/{owner}/{repo}/git/refs", {"ref": "refs/heads/main", "sha": commit["sha"]})
    print(f"→ 已提交：{commit['sha'][:10]}")
    return commit["sha"]


def ensure_initialized(owner: str, repo: str) -> None:
    """The Git Data API cannot create blobs in a completely empty repository."""
    status, contents = api("GET", f"/repos/{owner}/{repo}/contents/", allow=(404,))
    if status == 404 or not contents:
        print("→ 初始化空仓库（首次提交）")
        api(
            "PUT",
            f"/repos/{owner}/{repo}/contents/README.md",
            {
                "message": "chore: initialize repository",
                "content": base64.b64encode("# 松间月\n\n古风个人博客。\n".encode("utf-8")).decode("ascii"),
                "branch": "main",
            },
        )


def enable_pages(owner: str, repo: str) -> str:
    body = {"source": {"branch": "main", "path": "/"}}
    status, _ = api("POST", f"/repos/{owner}/{repo}/pages", body, allow=(409, 422))
    if status in (409, 422):
        api("PUT", f"/repos/{owner}/{repo}/pages", body, allow=(204,))
    print("→ GitHub Pages 已启用")

    status, pages = api("GET", f"/repos/{owner}/{repo}/pages", allow=(404,))
    if status == 200 and pages:
        return pages.get("html_url") or f"https://{owner}.github.io/{repo}/"
    return f"https://{owner}.github.io/{repo}/"


def wait_for_build(owner: str, repo: str, timeout: int = 300) -> str:
    deadline = time.time() + timeout
    last_status = ""
    while time.time() < deadline:
        status, build = api("GET", f"/repos/{owner}/{repo}/pages/builds/latest", allow=(404,))
        if status == 200 and build:
            current = build.get("status", "")
            if current != last_status:
                print(f"  Pages 构建：{current}")
                last_status = current
            if current == "built":
                return "built"
            if current == "errored":
                return "errored"
        time.sleep(8)
    return last_status or "timeout"


def main() -> None:
    global TOKEN
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default="songjian-yue", help="repository name")
    parser.add_argument("--description", default="松间月 · 一个古风个人博客。写山居、读书、食事与四时。")
    parser.add_argument("--private", action="store_true", help="create a private repository (Pages may require a paid plan)")
    parser.add_argument("--skip-build", action="store_true")
    parser.add_argument("--no-wait", action="store_true")
    args = parser.parse_args()

    TOKEN = token_from_env()
    status, user = api("GET", "/user")
    if status != 200 or not isinstance(user, dict):
        sys.exit("无法读取 GitHub 用户信息，请检查 token。")
    owner = user["login"]
    repo = args.repo.strip().strip("/")
    print(f"→ 已认证：{owner}")

    status, existing = api("GET", f"/repos/{owner}/{repo}", allow=(404,))
    if status == 404:
        print(f"→ 创建仓库 {owner}/{repo}")
        api(
            "POST",
            "/user/repos",
            {
                "name": repo,
                "description": args.description,
                "homepage": f"https://{owner}.github.io/{repo}/",
                "private": bool(args.private),
                "has_issues": True,
                "has_wiki": False,
                "has_projects": False,
                "auto_init": False,
            },
        )
    else:
        print(f"→ 仓库已存在：{owner}/{repo}")

    if repo.lower() == f"{owner.lower()}.github.io":
        site_url = f"https://{owner}.github.io/"
    else:
        site_url = f"https://{owner}.github.io/{repo}/"
    repo_url = f"https://github.com/{owner}/{repo}"

    if not args.skip_build:
        build_site(site_url.rstrip("/"), repo_url)

    ensure_initialized(owner, repo)
    files = collect_files()
    upload(owner, repo, files, "site: publish 松间月")
    pages_url = enable_pages(owner, repo)

    # Repository metadata is best effort.
    try:
        api("PATCH", f"/repos/{owner}/{repo}", {
            "description": args.description,
            "homepage": pages_url,
            "has_wiki": False,
            "has_projects": False,
        })
        api("PUT", f"/repos/{owner}/{repo}/topics", {
            "names": ["blog", "chinese", "gufeng", "github-pages", "static-site"]
        }, allow=(404, 422))
    except GitHubError as error:
        print(f"  （仓库信息更新失败，可忽略：{error.status}）")

    build_status = "skipped" if args.no_wait else wait_for_build(owner, repo)

    print("\n" + "=" * 56)
    print("  松间月 · 发布完成")
    print("=" * 56)
    print(f"  仓库   {repo_url}")
    print(f"  网站   {pages_url}")
    print(f"  构建   {build_status}")
    if build_status in ("queued", "building", "skipped", "timeout"):
        print("  提示   Pages 首次构建通常需要 1–3 分钟，请稍后刷新网址。")
    print("=" * 56)


if __name__ == "__main__":
    main()
