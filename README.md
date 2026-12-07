# 松间月 · 古风个人博客

> 于松风与月色之间，记一点人间清欢。

一套可直接托管在 GitHub Pages 上的古风个人博客。纯静态 HTML / CSS / JavaScript，无构建依赖、无外部字体与图库请求，打开即用。

![松间月分享封面](assets/img/og-cover.png)

## 在线预览

当前已发布到一个无需登录的公开地址（30 天临时预览）：

**<https://w9lfblyr85.brewpage.app/>**

> 到期时间：2027-01-06。长期地址请发布到你自己的 GitHub Pages（见下文）。

## 预览

| 卷首 | 文章页 |
| --- | --- |
| ![卷首](screenshots/home.jpg) | ![文章页](screenshots/article.jpg) |

移动端与夜读模式见 `screenshots/`。

## 页面

| 页面 | 说明 |
| --- | --- |
| `index.html` | 卷首：月洞门、山居序、文集、诗稿、山居纪事、斋主 |
| `archive.html` | 文集归档：体裁筛选 + 实时搜索 |
| `about.html` | 斋主自述与问答 |
| `posts/*.html` | 六篇完整文章，含阅读进度、目录、字号调节 |
| `404.html` | 迷路页面 |

## 本地预览

```powershell
# 在项目根目录
python -m http.server 8765
# 打开 http://127.0.0.1:8765/
```

也可以直接双击 `index.html` 浏览，但本地文件模式下部分浏览器会限制 `localStorage`。

## 改成你自己的博客

站点的文字与元信息都在 `content/posts.json` 中，修改后重新生成：

```powershell
python tools/build.py
```

- `site`：站名、副标题、作者、简介、年份。
- `posts`：文章数组。每篇包含 `slug`、`title`、`category`、`date`、`excerpt`、`dek`、`body`。
- `body` 支持 `p`（段落）、`h2`（小标题）、`quote`（引文）、`poem`（诗）、`hr`（留白）。

新增文章后，把封面图放进 `assets/img/covers/`，更新文章里的 `cover` 字段即可。

### 换配色 / 字体

所有设计变量集中在 `assets/css/style.css` 顶部的 `:root` 与 `html[data-theme="night"]`：

```css
--paper: #f4eee1;      /* 宣纸 */
--ink: #22201c;        /* 墨色 */
--cinnabar: #9c3b2e;   /* 朱砂 */
--jade: #5d7063;       /* 青黛 */
```

字体使用系统中文字体回退（楷体 / 宋体 / 思源宋体），不依赖 Google Fonts，国内访问更稳定。

## 发布到 GitHub Pages

> **重要**：GitHub 设备授权得到的 `ghu_` token 可能只有只读权限，无法写入仓库。请创建一个
> **Personal Access Token（classic，勾选 `repo`）**，或 fine-grained token（Contents: Read and write、
> Pages: Read and write、Metadata: Read）。

### 方式一：发布到已有 Pages 仓库的子目录（推荐，不覆盖旧站）

你的账号已有一个 `Mruo6/Mruo6.github.io` 仓库，原站点在根目录。下面的命令会把新博客发布到
`/gufeng/`，**原有站点保持不变**：

```powershell
$env:GITHUB_TOKEN = "ghp_你的token"
python tools/deploy_subpath.py --repo Mruo6/Mruo6.github.io --prefix gufeng
```

发布后地址：

```text
https://mruo6.github.io/gufeng/
```

脚本会自动用最终地址重新生成 canonical / OG / RSS / sitemap，然后只把 `gufeng/` 目录写入 `main`
分支，不碰根目录的旧文件。

### 方式二：新建独立仓库

先在 GitHub 创建 Personal Access Token：

1. 打开 <https://github.com/settings/tokens>；
2. 选择 **Generate new token (classic)**；
3. 勾选 `repo`（如果只发布静态站，`repo` 即可）；
4. 复制 token。

然后在本项目根目录执行：

```powershell
$env:GITHUB_TOKEN = "ghp_你的token"
python tools/deploy_github.py --repo songjian-yue
```

脚本会自动：

- 读取你的 GitHub 账号；
- 创建公开仓库 `songjian-yue`（若已存在则复用）；
- 用最终 Pages 地址重新生成站点（canonical、OG、RSS、sitemap）；
- 通过 Git Data API 上传全部文件；
- 启用 GitHub Pages（`main` 分支根目录）；
- 等待首次构建完成并输出网址。

发布后的地址形如：

```text
https://你的用户名.github.io/songjian-yue/
```

> 首次构建通常需要 1–3 分钟。若页面 404，请到仓库 **Settings → Pages** 查看构建状态。

### 方式三：手动

1. 新建一个公开仓库，例如 `songjian-yue`；
2. 把本目录全部文件推到 `main` 分支；
3. 进入 **Settings → Pages**，Source 选择 **Deploy from a branch**，分支 `main`，目录 `/ (root)`；
4. 等待构建完成。

`.nojekyll` 已包含，避免 GitHub 的 Jekyll 处理影响静态资源。

## 目录

```text
.
├─ index.html / archive.html / about.html / 404.html
├─ posts/                    # 生成的文章页
├─ assets/
│  ├─ css/style.css          # 视觉系统
│  ├─ js/main.js             # 主题、菜单、筛选、动效
│  ├─ js/article.js          # 阅读进度、目录
│  └─ img/                   # 水墨封面、小像、分享图
├─ content/posts.json        # 站点内容源
├─ screenshots/              # 桌面 / 移动 / 夜读预览图
└─ tools/
   ├─ build.py               # 静态站点生成
   ├─ make_og.py             # 分享封面生成
   ├─ deploy_github.py       # 发布到新仓库
   ├─ deploy_subpath.py      # 发布到已有 Pages 仓库的子目录
   └─ preview.js             # 本地截图调试（可选）
```

## 交互

- 日间宣纸 / 夜间墨色双主题，记忆偏好；
- 首页卷轴式滚动、落叶、月洞门视差；
- 归档页体裁筛选与实时搜索；
- 文章阅读进度、章节目录、字号调节；
- 全站响应式，支持键盘导航与 `prefers-reduced-motion`。

## 版权

- 站点文字与水墨插画：© 2026 沈砚，保留所有权利。
- 代码：可自由修改用于自己的个人博客。

如果沿用「沈砚」的人设与文章，请改成你自己的名字与故事。文字比模板更重要。
