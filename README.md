# 松间月 · 古风个人博客

> 于松风与月色之间，记一点人间清欢。

一套可直接托管在 GitHub Pages 上的古风个人博客。纯静态 HTML / CSS / JavaScript，无构建依赖、无外部字体与图库请求，打开即用。

![松间月分享封面](assets/img/og-cover.png)

## 在线访问

**GitHub Pages：<https://mruo6.github.io/songjian-yue/>**

仓库：<https://github.com/Mruo6/songjian-yue>

另有一个无需登录的临时备份地址（30 天）：

**<https://w9lfblyr85.brewpage.app/>**（到期 2027-01-06）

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

站点已发布在 `Mruo6/songjian-yue`，Pages 来源为 `main` 分支根目录。

> 更新时必须使用可写 token：**Personal Access Token（classic，勾选 `repo`）**，或 fine-grained token
> （Contents: Read and write、Pages: Read and write、Metadata: Read）。GitHub Copilot 设备授权得到的
> `ghu_` token 只有只读权限，不能写入仓库。

### 更新当前站点

```powershell
$env:GITHUB_TOKEN = "ghp_你的token"
python tools/deploy_github.py --repo songjian-yue
```

脚本会自动用最终 Pages 地址重新生成站点（canonical、OG、RSS、sitemap），通过 Git Data API 上传，
并等待 Pages 构建完成。

### 可选：发布到已有 Pages 仓库的子目录

如果不想新建仓库，也可以把新博客放到 `Mruo6/Mruo6.github.io` 的 `/gufeng/`，原站点保持不变：

```powershell
$env:GITHUB_TOKEN = "ghp_你的token"
python tools/deploy_subpath.py --repo Mruo6/Mruo6.github.io --prefix gufeng
```

发布后地址：`https://mruo6.github.io/gufeng/`。脚本只写入 `gufeng/` 目录，不碰根目录的旧文件。

### 手动发布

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
