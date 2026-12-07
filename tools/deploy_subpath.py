#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish the site into a sub-directory of an existing GitHub Pages repo.

This is useful when the authenticated GitHub App token cannot create a new
repository, but already has admin access to a `*.github.io` repository.

    $env:GITHUB_TOKEN = "..."
    python tools/deploy_subpath.py --repo Mruo6/Mruo6.github.io --prefix gufeng

The existing site is preserved. The new blog is served from:
    https://mruo6.github.io/gufeng/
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


def fail(message: str) -> None:
    print(f"错误：{message}", file=sys.stderr)
    sys.exit(1)


class Client:
    def __init__(self, token: str):
        self.token = token

    def request(self, method: str, path: str, data: dict | None = None, allow: tuple[int, ...] = ()) -> tuple[int, dict | list | None]:
        body = json.dumps(data).encode("utf-8") if data is not None else None
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self.token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "songjian-yue-subpath",
        }
        if body is not None:
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(API + path, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                raw = response.read().decode("utf-8")
                return response.status, json.loads(raw) if raw.strip() else None
        except urllib.error.HTTPError as error:
            raw = error.read().decode("utf-8", "replace")
            if error.code in allow:
                return error.code, None
            fail(f"GitHub API {error.code} {method} {path}\n{raw[:800]}")
        except urllib.error.URLError as error:
            fail(f"无法连接 GitHub API：{error.reason}")
        return 0, None


def site_files() -> list[Path]:
    names = ["index.html", "archive.html", "about.html", "404.html", "feed.xml", "sitemap.xml", ".nojekyll"]
    files = [ROOT / name for name in names if (ROOT / name).is_file()]
    files += sorted((ROOT / "posts").glob("*.html"))
    files += sorted((ROOT / "assets").rglob("*"))
    return [p for p in files if p.is_file() and "__pycache__" not in p.parts]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, help="owner/repository, e.g. Mruo6/Mruo6.github.io")
    parser.add_argument("--prefix", required=True, help="sub-directory, e.g. gufeng")
    parser.add_argument("--branch", default="main")
    parser.add_argument("--site-url", default="", help="override the public URL")
    parser.add_argument("--message", default="site: publish 松间月 · 古风博客")
    parser.add_argument("--no-wait", action="store_true")
    args = parser.parse_args()

    if "/" not in args.repo:
        fail("--repo 需要 owner/repository 格式")
    owner, repo = args.repo.split("/", 1)
    prefix = args.prefix.strip("/")
    if not prefix or ".." in prefix.split("/"):
        fail("--prefix 不合法")

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        fail("缺少 GITHUB_TOKEN")

    client = Client(token.strip())

    status, repo_data = client.request("GET", f"/repos/{owner}/{repo}", allow=(404,))
    if status != 200 or not isinstance(repo_data, dict):
        fail(f"无法访问仓库 {owner}/{repo}")

    if args.site_url:
        site_url = args.site_url.rstrip("/")
    elif repo.lower() == f"{owner.lower()}.github.io":
        site_url = f"https://{owner}.github.io/{prefix}"
    else:
        site_url = f"https://{owner}.github.io/{repo}/{prefix}"
    repo_url = f"https://github.com/{owner}/{repo}"

    print(f"→ 仓库：{owner}/{repo}（{repo_data.get('default_branch', 'main')}）")
    print(f"→ 子目录：{prefix}/")
    print(f"→ 生成站点：{site_url}")

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools" / "build.py"),
            "--base-url",
            site_url,
            "--github",
            repo_url,
        ],
        check=True,
        cwd=ROOT,
    )

    status, ref = client.request("GET", f"/repos/{owner}/{repo}/git/ref/heads/{args.branch}")
    if status != 200 or not isinstance(ref, dict):
        fail(f"读取 {args.branch} 分支失败")
    parent = ref["object"]["sha"]
    status, parent_commit = client.request("GET", f"/repos/{owner}/{repo}/git/commits/{parent}")
    if status != 200 or not isinstance(parent_commit, dict):
        fail("读取父提交失败")
    base_tree = parent_commit["tree"]["sha"]

    files = site_files()
    print(f"→ 上传 {len(files)} 个文件到 {prefix}/ …")
    entries = []
    for index, path in enumerate(files, 1):
        relative = path.relative_to(ROOT).as_posix()
        content = base64.b64encode(path.read_bytes()).decode("ascii")
        status, blob = client.request(
            "POST",
            f"/repos/{owner}/{repo}/git/blobs",
            {"content": content, "encoding": "base64"},
        )
        if status not in (200, 201) or not isinstance(blob, dict):
            fail(f"创建 blob 失败：{relative}")
        entries.append(
            {
                "path": f"{prefix}/{relative}",
                "mode": "100644",
                "type": "blob",
                "sha": blob["sha"],
            }
        )
        if index % 10 == 0:
            print(f"  … {index}/{len(files)}")

    status, tree = client.request(
        "POST",
        f"/repos/{owner}/{repo}/git/trees",
        {"base_tree": base_tree, "tree": entries},
    )
    if status not in (200, 201) or not isinstance(tree, dict):
        fail("创建 tree 失败")

    status, commit = client.request(
        "POST",
        f"/repos/{owner}/{repo}/git/commits",
        {"message": args.message, "tree": tree["sha"], "parents": [parent]},
    )
    if status not in (200, 201) or not isinstance(commit, dict):
        fail("创建提交失败")

    status, _ = client.request(
        "PATCH",
        f"/repos/{owner}/{repo}/git/refs/heads/{args.branch}",
        {"sha": commit["sha"], "force": False},
    )
    if status not in (200, 201):
        fail("更新分支失败")
    print(f"→ 已提交：{commit['sha'][:10]}")

    print("\n" + "=" * 58)
    print("  松间月 · 已发布到 GitHub Pages")
    print("=" * 58)
    print(f"  页面   {site_url}/")
    print(f"  仓库   {repo_url}")
    print(f"  目录   {prefix}/（原有站点保持不变）")
    print("=" * 58)
    print("GitHub Pages 通常会在 30–90 秒内完成构建。")

    if args.no_wait:
        return

    deadline = time.time() + 300
    last = ""
    while time.time() < deadline:
        status, build = client.request("GET", f"/repos/{owner}/{repo}/pages/builds/latest", allow=(404,))
        if status == 200 and isinstance(build, dict):
            current = build.get("status", "")
            if current != last:
                print(f"  Pages 构建：{current}")
                last = current
            if current == "built":
                break
            if current == "errored":
                print("  Pages 构建失败，请到仓库 Settings → Pages 查看。")
                break
        time.sleep(8)


if __name__ == "__main__":
    main()
