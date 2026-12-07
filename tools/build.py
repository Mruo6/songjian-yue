#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the static site for 松间月.

Usage:
    python tools/build.py
    python tools/build.py --base-url https://username.github.io/repo
"""

from __future__ import annotations

import argparse
import html
import json
import re
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "content" / "posts.json").read_text(encoding="utf-8"))
SITE = DATA["site"]
POSTS = sorted(DATA["posts"], key=lambda p: p["date"], reverse=True)
BY_SLUG = {p["slug"]: p for p in POSTS}
BASE_URL = ""
BUILD_DATE = date.today().isoformat()

CATEGORIES = ["全部", "散文", "随笔", "食事", "读书", "诗稿", "札记"]


def q(value: str) -> str:
    return html.escape(str(value), quote=True)


def attr(value: str) -> str:
    return html.escape(str(value), quote=True)


def site_title(page: str | None = None) -> str:
    if not page:
        return f"{SITE['title']} · {SITE['subtitle']}"
    return f"{page} · {SITE['title']}"


def url(path: str) -> str:
    if BASE_URL:
        return f"{BASE_URL.rstrip('/')}/{path.lstrip('/')}"
    return path.lstrip("/")


def cover(path: str, prefix: str = "") -> str:
    return f"{prefix}assets/img/covers/{path}"


def post_href(post: dict, prefix: str = "") -> str:
    return f"{prefix}posts/{post['slug']}.html"


# --------------------------------------------------------------------------
# Shared chrome
# --------------------------------------------------------------------------
def head(
    title: str,
    description: str,
    prefix: str,
    *,
    og_type: str = "website",
    og_image: str = "assets/img/og-cover.png",
    canonical: str | None = None,
    json_ld: str | None = None,
) -> str:
    canonical_tag = ""
    if BASE_URL and canonical:
        canonical_tag = f'  <link rel="canonical" href="{attr(url(canonical))}">\n'
        canonical_tag += f'  <meta property="og:url" content="{attr(url(canonical))}">\n'
    image = url(og_image) if BASE_URL else f"{prefix}{og_image}"
    rss_tag = f'  <link rel="alternate" type="application/rss+xml" href="{prefix}feed.xml" title="{attr(SITE["title"])} · RSS">\n' if BASE_URL else ""
    ld = ""
    if json_ld:
        ld = f'  <script type="application/ld+json">{json_ld}</script>\n'
    return f"""<!doctype html>
<html lang="zh-CN" data-theme="day">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f4eee1">
  <meta name="color-scheme" content="light dark">
  <title>{q(title)}</title>
  <meta name="description" content="{attr(description)}">
  <meta name="author" content="{attr(SITE['author'])}">
  <meta property="og:locale" content="zh_CN">
  <meta property="og:type" content="{attr(og_type)}">
  <meta property="og:site_name" content="{attr(SITE['title'])}">
  <meta property="og:title" content="{attr(title)}">
  <meta property="og:description" content="{attr(description)}">
  <meta property="og:image" content="{attr(image)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{attr(title)}">
  <meta name="twitter:description" content="{attr(description)}">
  <meta name="twitter:image" content="{attr(image)}">
{canonical_tag}{rss_tag}  <link rel="icon" href="{prefix}assets/img/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{prefix}assets/css/style.css">
  <script>
    (function () {{
      var d = document.documentElement;
      d.classList.add('js');
      try {{
        var saved = localStorage.getItem('songjian-theme');
        if (saved === 'night' || (!saved && window.matchMedia('(prefers-color-scheme: dark)').matches)) {{
          d.setAttribute('data-theme', 'night');
        }}
      }} catch (e) {{}}
      window.addEventListener('load', function () {{
        window.setTimeout(function () {{
          if (!document.body.classList.contains('is-loaded')) {{
            document.body.classList.add('is-loaded');
            document.querySelectorAll('.reveal').forEach(function (el) {{ el.classList.add('is-visible'); }});
          }}
        }}, 2600);
      }});
    }})();
  </script>
{ld}</head>
<body class="page">
  <a class="skip-link" href="#main">跳到正文</a>
  <div class="loader" aria-hidden="true">
    <div class="loader-inner">
      <div class="loader-mark">松</div>
      <div class="loader-text">PINE &amp; MOON</div>
    </div>
  </div>
"""


def header(prefix: str, active: str = "") -> str:
    def cur(key: str) -> str:
        return ' aria-current="page"' if active == key else ""

    return f"""
  <header class="site-header" id="siteHeader">
    <div class="wrap header-inner">
      <a class="brand" href="{prefix}index.html" aria-label="{attr(SITE['title'])} · 返回卷首">
        <span class="brand-seal" aria-hidden="true">松</span>
        <span class="brand-text">
          <span class="brand-name">{q(SITE['title'])}</span>
          <span class="brand-en">PINE &amp; MOON</span>
        </span>
      </a>
      <nav class="main-nav" aria-label="主导航">
        <a href="{prefix}index.html"{cur("home")}>卷首</a>
        <a href="{prefix}index.html#wenji">文集</a>
        <a href="{prefix}index.html#shigao">诗稿</a>
        <a href="{prefix}archive.html"{cur("archive")}>归档</a>
        <a href="{prefix}about.html"{cur("about")}>斋主</a>
      </nav>
      <div class="header-tools">
        <button class="icon-btn theme-toggle" type="button" aria-label="切换夜读模式" title="切换夜读模式">
          <svg class="sun-icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M18.7 5.3l-1.6 1.6M6.9 17.1l-1.6 1.6"/></svg>
          <svg class="moon-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.2 14.2A8.4 8.4 0 0 1 9.8 3.8a8.5 8.5 0 1 0 10.4 10.4Z"/></svg>
        </button>
        <button class="icon-btn menu-btn" type="button" aria-label="打开菜单" aria-expanded="false" aria-controls="mobileMenu">
          <span></span><span></span>
        </button>
      </div>
    </div>
  </header>

  <div class="mobile-menu" id="mobileMenu" aria-hidden="true">
    <nav aria-label="移动端导航">
      <a href="{prefix}index.html"><small>01</small>卷首</a>
      <a href="{prefix}index.html#wenji"><small>02</small>文集</a>
      <a href="{prefix}index.html#shigao"><small>03</small>诗稿</a>
      <a href="{prefix}archive.html"><small>04</small>归档</a>
      <a href="{prefix}about.html"><small>05</small>斋主</a>
    </nav>
    <div class="mobile-menu-foot">
      <span>{q(SITE['tagline'])}</span>
      <span>{q(str(SITE['year']))}</span>
    </div>
  </div>
"""


def footer(prefix: str) -> str:
    github = SITE.get("github") or ""
    github_link = f'<a href="{attr(github)}" target="_blank" rel="noopener">GitHub</a>' if github else ""
    rss_link = f'<a href="{prefix}feed.xml">RSS</a>' if BASE_URL else ""
    return f"""
  <footer class="site-footer" id="footer">
    <div class="wrap footer-inner">
      <div class="footer-top">
        <div class="footer-brand">
          <span class="brand-seal" aria-hidden="true">松</span>
          <div>
            <h2>{q(SITE['title'])}</h2>
            <p>{q(SITE['tagline'])}<br>本站文字除特别注明外，均为原创。转载请先来信。</p>
          </div>
        </div>
        <nav class="footer-nav" aria-label="页脚导航">
          <a href="{prefix}index.html">卷首</a>
          <a href="{prefix}archive.html">文集归档</a>
          <a href="{prefix}index.html#shigao">诗稿</a>
          <a href="{prefix}about.html">关于斋主</a>
          {github_link}
          {rss_link}
        </nav>
      </div>
      <div class="footer-bottom">
        <span>© {SITE['year']} {q(SITE['author'])} · {q(SITE['title'])}</span>
        <span>于松风与月色之间，记一点人间清欢。</span>
        <a class="back-top" href="#top">回到卷首
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M6 11l6-6 6 6"/></svg>
        </a>
      </div>
    </div>
  </footer>
"""


def scripts(prefix: str, article: bool = False) -> str:
    extra = f'\n  <script src="{prefix}assets/js/article.js" defer></script>' if article else ""
    return f"""  <script src="{prefix}assets/js/main.js" defer></script>{extra}
</body>
</html>
"""


def seal(text: str = "松", size: str = "seal--square") -> str:
    return f'<span class="seal {size}" aria-hidden="true">{q(text)}</span>'


# --------------------------------------------------------------------------
# Artwork
# --------------------------------------------------------------------------
def moon_scene() -> str:
    return """
<svg viewBox="0 0 800 800" preserveAspectRatio="xMidYMid slice" role="img" aria-label="月洞门内的水墨山水">
  <defs>
    <linearGradient id="mgSky" x1="0" y1="0" x2="0.2" y2="1">
      <stop offset="0" stop-color="#f7f0df"/>
      <stop offset="0.55" stop-color="#efe2c8"/>
      <stop offset="1" stop-color="#dfcbaa"/>
    </linearGradient>
    <radialGradient id="mgMoonGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#d7ab6b" stop-opacity="0.52"/>
      <stop offset="0.58" stop-color="#dfbc80" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#dfbc80" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="mgFar" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#7d8779" stop-opacity="0.44"/>
      <stop offset="1" stop-color="#7d8779" stop-opacity="0.04"/>
    </linearGradient>
    <linearGradient id="mgMid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#556357" stop-opacity="0.68"/>
      <stop offset="1" stop-color="#556357" stop-opacity="0.16"/>
    </linearGradient>
    <linearGradient id="mgNear" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#2f3a31" stop-opacity="0.9"/>
      <stop offset="1" stop-color="#2f3a31" stop-opacity="0.72"/>
    </linearGradient>
    <filter id="mgBlur" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="12"/>
    </filter>
    <filter id="mgGrain">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="4" stitchTiles="stitch"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
  </defs>

  <rect width="800" height="800" fill="url(#mgSky)"/>
  <circle cx="500" cy="300" r="240" fill="url(#mgMoonGlow)"/>
  <circle cx="500" cy="300" r="122" fill="#e8d1a8" opacity="0.7"/>
  <circle cx="500" cy="300" r="122" fill="none" stroke="#c6a878" stroke-width="1" opacity="0.35"/>

  <path d="M0 510 C90 470 154 484 224 454 C296 423 344 390 408 408 C476 427 506 466 576 462 C648 458 700 424 800 438 L800 800 L0 800 Z" fill="url(#mgFar)"/>
  <path d="M0 582 C80 548 160 562 238 530 C312 500 366 466 430 482 C500 499 532 536 602 532 C672 528 728 502 800 510 L800 800 L0 800 Z" fill="url(#mgMid)"/>

  <g>
    <path d="M0 646 C90 616 168 630 250 602 C328 575 378 542 446 556 C518 570 554 604 626 602 C698 600 748 578 800 584 L800 800 L0 800 Z" fill="url(#mgNear)"/>
    <path d="M172 618 C220 582 262 546 314 540 C342 537 358 554 366 574 C326 560 292 584 258 614 C226 642 198 638 172 618 Z" fill="#1f2821" opacity="0.45"/>
  </g>

  <ellipse cx="400" cy="548" rx="300" ry="34" fill="#f4ead6" opacity="0.62" filter="url(#mgBlur)"/>
  <ellipse cx="640" cy="616" rx="240" ry="26" fill="#f4ead6" opacity="0.5" filter="url(#mgBlur)"/>
  <ellipse cx="140" cy="626" rx="210" ry="24" fill="#f4ead6" opacity="0.4" filter="url(#mgBlur)"/>

  <g opacity="0.8">
    <path d="M510 596 l22 -22 l22 22" fill="none" stroke="#202820" stroke-width="2.4"/>
    <path d="M516 596 l0 26 l32 0 l0 -26" fill="none" stroke="#202820" stroke-width="2.4"/>
    <path d="M528 622 l0 -15 l10 0 l0 15" fill="none" stroke="#202820" stroke-width="1.3"/>
    <path d="M503 603 l58 0" stroke="#202820" stroke-width="1.6"/>
    <path d="M508 623 l48 0" stroke="#202820" stroke-width="1.2" opacity="0.6"/>
  </g>

  <g fill="none" stroke="#2d372e" stroke-linecap="round" opacity="0.9">
    <path d="M0 118 C62 100 116 110 166 88 C214 66 254 66 298 74" stroke-width="3.2"/>
    <path d="M108 104 C124 78 144 66 166 58" stroke-width="3.8"/>
    <path d="M194 82 C210 60 230 48 252 42" stroke-width="3.2"/>
    <path d="M148 66 C140 42 138 24 144 4" stroke-width="2.8"/>
    <g stroke-width="1.6">
      <path d="M128 46 l-22 -10 M128 46 l-19 8 M128 46 l-2 -23 M128 46 l13 -19 M128 46 l21 -8"/>
      <path d="M178 30 l-20 -10 M178 30 l-18 8 M178 30 l-1 -22 M178 30 l12 -18 M178 30 l21 -7"/>
      <path d="M230 20 l-19 -9 M230 20 l-17 8 M230 20 l0 -21 M230 20 l11 -17 M230 20 l20 -7"/>
      <path d="M144 4 l-14 -11 M144 4 l-12 6 M144 4 l2 -18 M144 4 l13 -12 M144 4 l16 2"/>
    </g>
  </g>

  <g stroke="#4a5547" fill="none" stroke-width="1.7" opacity="0.65" stroke-linecap="round">
    <path d="M594 206 q9 -11 20 0 q11 -11 22 0"/>
    <path d="M648 180 q7 -9 16 0 q9 -9 18 0"/>
    <path d="M552 244 q6 -8 14 0 q8 -8 16 0" opacity="0.65"/>
  </g>

  <g transform="translate(660 686) rotate(-2.5)">
    <rect x="0" y="0" width="48" height="48" fill="none" stroke="#9c3b2e" stroke-width="2"/>
    <rect x="5" y="5" width="38" height="38" fill="none" stroke="#9c3b2e" stroke-width="1"/>
    <text x="24" y="33" font-family="KaiTi, STKaiti, serif" font-size="25" fill="#9c3b2e" text-anchor="middle">月</text>
  </g>

  <rect width="800" height="800" filter="url(#mgGrain)" opacity="0.14" style="mix-blend-mode:multiply"/>
</svg>
"""


def hero_landscape() -> str:
    return """
<svg viewBox="0 0 1600 700" preserveAspectRatio="none" aria-hidden="true">
  <defs>
    <linearGradient id="hlFar" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="currentColor" stop-opacity="0.16"/>
      <stop offset="1" stop-color="currentColor" stop-opacity="0.01"/>
    </linearGradient>
    <linearGradient id="hlMid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="currentColor" stop-opacity="0.24"/>
      <stop offset="1" stop-color="currentColor" stop-opacity="0.05"/>
    </linearGradient>
    <linearGradient id="hlNear" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="currentColor" stop-opacity="0.42"/>
      <stop offset="1" stop-color="currentColor" stop-opacity="0.14"/>
    </linearGradient>
    <filter id="hlBlur" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="9"/>
    </filter>
  </defs>
  <path d="M0 420 C140 360 230 382 340 330 C450 278 510 238 610 262 C710 286 748 350 846 344 C952 338 1000 270 1108 284 C1208 297 1260 360 1370 366 C1450 370 1530 344 1600 352 L1600 700 L0 700 Z" fill="url(#hlFar)"/>
  <path d="M0 502 C120 456 220 474 330 430 C432 390 492 344 590 364 C690 384 726 438 828 434 C936 430 988 372 1092 386 C1200 400 1246 462 1356 466 C1450 470 1520 438 1600 448 L1600 700 L0 700 Z" fill="url(#hlMid)"/>
  <path d="M0 586 C130 548 250 566 366 526 C470 490 548 454 650 468 C756 482 800 528 910 524 C1026 520 1082 470 1192 480 C1300 490 1360 538 1460 540 C1520 541 1564 526 1600 532 L1600 700 L0 700 Z" fill="url(#hlNear)"/>
  <ellipse cx="760" cy="474" rx="420" ry="34" fill="var(--paper)" opacity="0.55" filter="url(#hlBlur)"/>
  <ellipse cx="1200" cy="530" rx="340" ry="26" fill="var(--paper)" opacity="0.42" filter="url(#hlBlur)"/>
</svg>
"""


# --------------------------------------------------------------------------
# Page content
# --------------------------------------------------------------------------
def meta_line(post: dict) -> str:
    return f"""<div class="post-meta">
            <span class="cat">{q(post['category'])}</span>
            <span class="meta-dot"></span>
            <time datetime="{post['date']}">{q(post['date_label'])}</time>
            <span class="meta-dot"></span>
            <span>{q(post['reading'])}</span>
          </div>"""


def card(post: dict, prefix: str, number: str = "") -> str:
    num = f'<span class="post-number">{number}</span>' if number else ""
    return f"""
        <article class="post-card reveal" data-delay="1">
          <a class="post-card-cover" href="{post_href(post, prefix)}" aria-label="阅读《{attr(post['title'])}》">
            <img src="{cover(post['cover'], prefix)}" alt="{attr(post['cover_alt'])}" loading="lazy" width="900" height="600">
            {num}
          </a>
          <div class="post-card-body">
            {meta_line(post)}
            <h3><a href="{post_href(post, prefix)}">{q(post['title'])}</a></h3>
            <p class="post-card-excerpt">{q(post['excerpt'])}</p>
            <div class="post-card-foot">
              <span>READ · {q(post['reading'])}</span>
              <span class="arrow" aria-hidden="true"></span>
            </div>
          </div>
        </article>"""


def featured(post: dict, prefix: str) -> str:
    return f"""
      <article class="featured reveal" aria-labelledby="featuredTitle">
        <a class="featured-cover" href="{post_href(post, prefix)}" aria-label="阅读《{attr(post['title'])}》">
          <img src="{cover(post['cover'], prefix)}" alt="{attr(post['cover_alt'])}" width="900" height="600">
          <span class="featured-badge">本期展卷 · Featured</span>
        </a>
        <div class="featured-body">
          {meta_line(post)}
          <h2 id="featuredTitle"><a href="{post_href(post, prefix)}">{q(post['title'])}</a></h2>
          <p class="featured-excerpt">{q(post['excerpt'])}</p>
          <div class="featured-foot">
            <span class="author-mini">{seal('砚', 'seal--small')} 文 / {q(SITE['author'])}</span>
            <a class="read-link" href="{post_href(post, prefix)}">展卷
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M14 6l6 6-6 6"/></svg>
            </a>
          </div>
        </div>
      </article>"""


def index_page() -> str:
    featured_post = next(p for p in POSTS if p["featured"])
    rest = [p for p in POSTS if p is not featured_post][:3]
    cards = "".join(card(p, "", number=f"0{i + 2}") for i, p in enumerate(rest))

    intro = f"""
  <section class="intro" id="xu">
    <div class="wrap intro-grid">
      <aside class="intro-aside reveal" aria-hidden="true">
        <span class="vertical-label">A QUIET PLACE</span>
        <span class="line"></span>
        <span class="seal seal--small">序</span>
      </aside>
      <blockquote class="intro-quote reveal" data-delay="1">
        <p>此中有真意，<br>欲辨已忘言。</p>
        <footer>陶渊明 ·《饮酒》</footer>
      </blockquote>
      <div class="intro-copy reveal" data-delay="2">
        <p>松间月是我的一方纸上小院。没有宏大的题目，只记一些寻常事：山中住过的几日，檐下听过的一场雨，母亲煮的一碗粥，旧书摊上遇见的一册书。</p>
        <p>日子很快，文字很慢。若你恰好路过，不妨坐下，喝一杯茶，翻两页书。窗外有松，天上有月，我们不急着去什么地方。</p>
        <div class="intro-sign">
          <span class="sign-name">沈砚</span>
          {seal('砚', 'seal--small')}
          <span class="sign-date">写于江南 · 丙午年</span>
        </div>
      </div>
    </div>
  </section>

  <section class="section section--tight" id="wenji">
    <div class="wrap">
      <div class="section-head reveal">
        <div class="section-head-main">
          <span class="section-index">贰 / 文集</span>
          <h2 class="section-title">近来所写</h2>
        </div>
        <p class="section-sub">山居、读书、食事、四时。<br>皆是小题目，皆有一点点真心。</p>
      </div>
      {featured(featured_post, '')}
      <div class="post-grid">
        {cards}
      </div>
      <div class="section-foot reveal" style="margin-top: 54px; text-align: center;">
        <a class="section-link" href="archive.html">翻阅全部文集
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M14 6l6 6-6 6"/></svg>
        </a>
      </div>
    </div>
  </section>

  <section class="poetry" id="shigao">
    <div class="wrap">
      <div class="section-head reveal">
        <div class="section-head-main">
          <span class="section-index">叁 / 诗稿</span>
          <h2 class="section-title">四时短句</h2>
        </div>
        <p class="section-sub">诗不必远，窗前一枝，灯下半盏，<br>皆可入句。</p>
      </div>
      <div class="poem-row">
        <article class="poem reveal" data-delay="1">
          <span class="poem-seal" aria-hidden="true">秋</span>
          <p class="poem-text">昼夜平分后<br>庭前叶渐黄<br>一灯听夜雨<br>半榻纳新凉</p>
          <div class="poem-foot"><span>秋分</span><span>·</span><span>丙午年</span></div>
        </article>
        <article class="poem reveal" data-delay="2">
          <span class="poem-seal" aria-hidden="true">山</span>
          <p class="poem-text">檐下听松子<br>窗前看白云<br>客来无别事<br>煮水试新茗</p>
          <div class="poem-foot"><span>山居</span><span>·</span><span>丙午年</span></div>
        </article>
        <article class="poem reveal" data-delay="3">
          <span class="poem-seal" aria-hidden="true">夜</span>
          <p class="poem-text">人静灯花落<br>窗虚月影斜<br>偶然翻旧句<br>如对故人茶</p>
          <div class="poem-foot"><span>夜坐</span><span>·</span><span>丙午年</span></div>
        </article>
      </div>
    </div>
  </section>

  <section class="section" id="shanju">
    <div class="wrap timeline-wrap">
      <div class="timeline-intro reveal">
        <span class="eyebrow">山居纪事</span>
        <h3>把日子<br>过成一条慢河</h3>
        <p>不逐日，只记一些值得记住的小事。花开、雨落、得书、会友，都是时间留下的针脚。</p>
        {seal('记', 'seal--square')}
      </div>
      <div class="timeline">
        <div class="timeline-item reveal">
          <div class="timeline-date">霜降<small>丙午年 · 十月</small></div>
          <div class="timeline-content">
            <h4>抄书三页</h4>
            <p>西窗下抄《陶庵梦忆》，至“林下漏月光，疏疏如残雪”，停笔看了很久窗外的树影。</p>
          </div>
        </div>
        <div class="timeline-item reveal" data-delay="1">
          <div class="timeline-date">秋分<small>丙午年 · 九月</small></div>
          <div class="timeline-content">
            <h4>桂子初开</h4>
            <p>院中桂花开了。拾得一小罐，拌了蜂蜜，封在玻璃瓶里。等冬天煮酒时再打开。</p>
          </div>
        </div>
        <div class="timeline-item reveal" data-delay="2">
          <div class="timeline-date">白露<small>丙午年 · 九月</small></div>
          <div class="timeline-content">
            <h4>得旧书一册</h4>
            <p>城南旧书摊得一九八二年版《诗经》，扉页有前人手记。夹着一张一九八四年的火车票。</p>
          </div>
        </div>
        <div class="timeline-item reveal" data-delay="3">
          <div class="timeline-date">立秋<small>丙午年 · 八月</small></div>
          <div class="timeline-content">
            <h4>山中五日</h4>
            <p>去山中住了五日，无网，听风，挖笋，看雾。回来时带了一袋笋干和两个煮鸡蛋。</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="about-preview" id="zhai">
    <div class="wrap about-grid">
      <div class="portrait reveal">
        <div class="portrait-art">
          <img src="assets/img/portrait.svg" alt="斋主沈砚的写意小像：松树下，月洞前，一人独坐" loading="lazy" width="700" height="900">
        </div>
        <span class="portrait-caption">写意小像 · 不似</span>
      </div>
      <div class="about-copy reveal" data-delay="1">
        <span class="eyebrow">斋主 · 沈砚</span>
        <h2 class="section-title">写字，读书，<br>等一场雨。</h2>
        <p>沈砚，九〇后，江南人。教书为业，写字为癖。住在一条有梧桐的老街附近，窗前有一棵不大的桂花树。</p>
        <p>相信文字是慢的，日子也是。不必每一篇都有用，只愿它们像檐下的雨，落在该落的地方。</p>
        <dl class="about-facts">
          <div class="fact"><dt>居处</dt><dd>江南 · 苏州</dd></div>
          <div class="fact"><dt>职业</dt><dd>教书匠</dd></div>
          <div class="fact"><dt>所好</dt><dd>读书 · 习字 · 莳花</dd></div>
        </dl>
        <div class="about-actions">
          <a class="btn" href="about.html">认识斋主
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M14 6l6 6-6 6"/></svg>
          </a>
          <a class="btn btn--ghost" href="archive.html">翻阅文集</a>
        </div>
      </div>
    </div>
  </section>
"""

    body = f"""
  <main id="main">
    <section class="hero" id="top">
      <div class="hero-wash"></div>
      <div class="hero-big-mark" aria-hidden="true">月</div>
      <div class="hero-mountains" aria-hidden="true">{hero_landscape()}</div>
      <div class="hero-mist" aria-hidden="true"></div>
      <canvas class="hero-petals" id="petals" aria-hidden="true"></canvas>

      <div class="wrap hero-inner">
        <div class="hero-copy">
          <div class="hero-title">
            <h1 class="main"><span>松</span><span>间</span><span>明</span><span>月</span></h1>
            <p class="side">纸上清欢</p>
          </div>
          <div class="hero-note">
            <p>于松风与月色之间，<br>记一点人间清欢。</p>
            {seal('砚', 'seal--square')}
            <span class="en">A PERSONAL BLOG · EST. 2026</span>
          </div>
        </div>
        <div class="hero-visual" aria-hidden="true">
          <div class="moon-gate" data-depth="0.035">
            {moon_scene()}
            <span class="seal gate-seal">松</span>
          </div>
          <span class="hero-vertical-caption">MOON AMONG PINES</span>
        </div>
      </div>

      <a class="hero-scroll" href="#xu">向下 · SCROLL</a>
    </section>
{intro}
  </main>
"""

    description = SITE["description"]
    ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "Blog",
            "name": SITE["title"],
            "description": SITE["description"],
            "author": {"@type": "Person", "name": SITE["author"]},
            "inLanguage": "zh-CN",
        },
        ensure_ascii=False,
    )
    return (
        head(site_title(), description, "", canonical="index.html", json_ld=ld)
        + header("", "home")
        + body
        + footer("")
        + scripts("")
    )


def archive_page() -> str:
    filters = "".join(
        f'<button class="filter-btn{" is-active" if c == "全部" else ""}" type="button" data-filter="{attr(c)}">{q(c)}</button>'
        for c in CATEGORIES
    )
    items = "".join(
        f"""
        <article class="archive-item" data-category="{attr(p['category'])}" data-title="{attr(p['title'])}" data-excerpt="{attr(p['excerpt'])}">
          <span class="archive-num">{i + 1:02d}</span>
          <time class="archive-date" datetime="{p['date']}">{p['date'].replace('-', ' · ')}</time>
          <div class="archive-main">
            <h2><a href="posts/{p['slug']}.html">{q(p['title'])}</a></h2>
            <p>{q(p['excerpt'])}</p>
          </div>
          <span class="archive-cat">{q(p['category'])}</span>
        </article>"""
        for i, p in enumerate(POSTS)
    )
    body = f"""
  <main id="main">
    <section class="page-hero">
      <div class="wrap page-hero-inner">
        <span class="eyebrow">Archive · 文集归档</span>
        <h1>文集</h1>
        <p class="lede">从山中的雾，到檐下的雨；从一碗粥，到一册旧书。这里收着我在寻常日子里拾到的几枚石子。</p>
        <div class="page-hero-meta">
          <span>共 <strong>{len(POSTS)}</strong> 篇</span>
          <span>最近更新 <strong>{POSTS[0]['date_label']}</strong></span>
          <span>体裁 <strong>散文 / 随笔 / 诗</strong></span>
        </div>
        {seal('集', 'seal--square')}
      </div>
    </section>

    <section class="section section--tight">
      <div class="wrap">
        <div class="archive-controls">
          <div class="filters" role="group" aria-label="按体裁筛选">{filters}</div>
          <label class="search-box">
            <span class="sr-only">搜索文章</span>
            <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg>
            <input type="search" id="archiveSearch" placeholder="搜一搜题目、字句……" autocomplete="off">
          </label>
          <span class="archive-count" id="archiveCount">共 {len(POSTS)} 篇</span>
        </div>
        <div class="archive-list" id="archiveList">
          {items}
        </div>
        <div class="archive-empty is-hidden" id="archiveEmpty">
          <strong>未寻得</strong>
          <span>换一个词，或换一个体裁试试。</span>
        </div>
      </div>
    </section>
  </main>
"""
    return (
        head(site_title("文集"), "松间月的全部文章：山居、读书、食事、四时与诗稿。", "", canonical="archive.html")
        + header("", "archive")
        + body
        + footer("")
        + scripts("")
    )


def about_page() -> str:
    github = SITE.get("github") or ""
    email = SITE.get("email") or ""
    contact_links = []
    if github:
        contact_links.append(
            f'<a class="btn" href="{attr(github)}" target="_blank" rel="noopener">在 GitHub 遇见我'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8"/></svg></a>'
        )
    if email:
        contact_links.append(
            f'<a class="btn btn--ghost" href="mailto:{attr(email)}">写一封书信</a>'
        )
    if not contact_links:
        contact_links.append('<a class="btn" href="archive.html">先从文集读起<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M14 6l6 6-6 6"/></svg></a>')
        contact_links.append(f'<a class="btn btn--ghost" href="{ "feed.xml" if BASE_URL else "index.html#shigao" }">{"RSS 订阅" if BASE_URL else "读几首诗"}</a>')

    body = f"""
  <main id="main">
    <section class="page-hero">
      <div class="wrap page-hero-inner">
        <span class="eyebrow">About · 斋主</span>
        <h1>沈砚</h1>
        <p class="lede">教书匠，写字的人，偶尔进山。相信一个人不必走得很远，也能在自己的窗前，看见四季。</p>
        <div class="page-hero-meta">
          <span>居处 <strong>江南 · 苏州</strong></span>
          <span>身份 <strong>教书 / 写作者</strong></span>
          <span>在写 <strong>《松间月》</strong></span>
        </div>
        {seal('砚', 'seal--square')}
      </div>
    </section>

    <section class="section">
      <div class="wrap about-grid">
        <div class="portrait reveal">
          <div class="portrait-art">
            <img src="assets/img/portrait.svg" alt="斋主沈砚的写意小像：松树下，月洞前，一人独坐" width="700" height="900">
          </div>
          <span class="portrait-caption">写意小像 · 不似</span>
        </div>
        <div class="about-copy reveal" data-delay="1">
          <span class="eyebrow">自述</span>
          <h2 class="section-title">一个把日子<br>过得慢一点的人。</h2>
          <p>沈砚，九〇后，江南人。大学读的是中文，毕业后做了老师。白天在讲台上讲诗，晚上在灯下写一些不一定有人看的字。</p>
          <p>住的地方离一条老街不远。街口有家旧书摊，摊主姓周，戴一副老花镜。我每隔一两个月去一次，不一定买，只是翻翻。窗前有一棵桂花树，秋天开花时，整间屋子都是香的。</p>
          <p>喜欢的东西都很旧：线装书、毛笔、粗陶、下了雨的屋檐。不太会用热闹的词，也不太会赶时髦。若你问我为什么写，大概只是因为，有些时刻不写下来，就真的过去了。</p>
          <dl class="about-facts">
            <div class="fact"><dt>居处</dt><dd>江南 · 苏州</dd></div>
            <div class="fact"><dt>职业</dt><dd>教书匠</dd></div>
            <div class="fact"><dt>所好</dt><dd>读书 · 习字 · 莳花 · 看云</dd></div>
            <div class="fact"><dt>在写</dt><dd>《松间月》</dd></div>
          </dl>
          <div class="about-actions">
            {''.join(contact_links)}
          </div>
        </div>
      </div>
    </section>

    <section class="section section--tight" style="border-top: 1px solid var(--line);">
      <div class="wrap">
        <div class="section-head reveal">
          <div class="section-head-main">
            <span class="section-index">问答 / Q &amp; A</span>
            <h2 class="section-title">几句闲话</h2>
          </div>
          <p class="section-sub">若有一日相逢，<br>可以就着这些问题，喝一壶茶。</p>
        </div>
        <div class="timeline-wrap">
          <div class="timeline-intro reveal">
            <h3>为什么叫<br>“松间月”？</h3>
            <p>王维写“明月松间照，清泉石上流”。我喜欢那个画面：月不必满，松不必高，光从枝叶间漏下来，刚好照见脚边的一泓清泉。</p>
            {seal('月', 'seal--square')}
          </div>
          <div class="timeline">
            <div class="timeline-item reveal">
              <div class="timeline-date">问一<small>关于写作</small></div>
              <div class="timeline-content">
                <h4>为什么还在写？</h4>
                <p>因为有些事，说出来就轻了，写下来才留得住。也因为写作的时候，我是一个比平常更安静、更诚实的人。</p>
              </div>
            </div>
            <div class="timeline-item reveal" data-delay="1">
              <div class="timeline-date">问二<small>关于古风</small></div>
              <div class="timeline-content">
                <h4>古人离我们很远吗？</h4>
                <p>不远。他们也为下雨发愁，也为一碗粥高兴，也在夜里睡不着。读他们的诗文，像隔着几百年的墙，听见隔壁有人轻轻翻了个身。</p>
              </div>
            </div>
            <div class="timeline-item reveal" data-delay="2">
              <div class="timeline-date">问三<small>关于日常</small></div>
              <div class="timeline-content">
                <h4>怎样把日子过慢？</h4>
                <p>我没有答案。只知道少看一会儿手机，多等一锅粥；少赶一趟路，多坐一会儿。慢不是一种本事，是一种选择。</p>
              </div>
            </div>
            <div class="timeline-item reveal" data-delay="3">
              <div class="timeline-date">问四<small>关于这里</small></div>
              <div class="timeline-content">
                <h4>这个博客会写多久？</h4>
                <p>不知道。大概写到没有什么想写的时候。若你愿意，可以偶尔来看看。窗一直开着，茶也还热。</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="about-preview">
      <div class="wrap" style="text-align:center;">
        <span class="eyebrow" style="justify-content:center;">一纸相逢</span>
        <h2 class="section-title" style="margin:18px 0 18px;">若你读到这里，<br>便算认识了。</h2>
        <p style="max-width:520px;margin:0 auto 32px;color:var(--ink-faint);font-size:14px;line-height:2;">不必留言，不必寒暄。去文集里挑一篇喜欢的，读完，关掉页面，去过自己的日子，就好。</p>
        <a class="btn" href="archive.html">翻阅文集<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M14 6l6 6-6 6"/></svg></a>
      </div>
    </section>
  </main>
"""
    description = "关于松间月的斋主沈砚：一个教书、写字、读书、偶尔进山的江南人。"
    return (
        head(site_title("斋主"), description, "", canonical="about.html")
        + header("", "about")
        + body
        + footer("")
        + scripts("")
    )


def render_blocks(blocks: list[dict]) -> tuple[str, list[dict]]:
    out = []
    toc = []
    for b in blocks:
        t = b.get("t")
        if t == "p":
            out.append(f"        <p>{b['html']}</p>")
        elif t == "h2":
            toc.append({"id": b["id"], "title": b["title"], "num": b["num"]})
            out.append(
                f'        <h2 id="{attr(b["id"])}"><span class="num">{q(b["num"])}</span>{q(b["title"])}</h2>'
            )
        elif t == "quote":
            cite = f'<cite>{q(b["cite"])}</cite>' if b.get("cite") else ""
            out.append(f'        <blockquote>{b["html"]}{cite}</blockquote>')
        elif t == "poem":
            lines = "<br>".join(q(line) for line in b["lines"])
            note = f'{q(b.get("title", ""))}{" · " if b.get("note") else ""}{q(b.get("note", ""))}'
            out.append(
                f'        <div class="poem-block"><p>{lines}</p><p class="poem-note">{note}</p></div>'
            )
        elif t == "hr":
            out.append('        <div class="drop-line" aria-hidden="true">· · ·</div>')
    return "\n".join(out), toc


def article_page(post: dict) -> str:
    idx = POSTS.index(post)
    newer = POSTS[idx - 1] if idx > 0 else None
    older = POSTS[idx + 1] if idx + 1 < len(POSTS) else None
    body_html, toc = render_blocks(post["body"])
    toc_html = ""
    if len(toc) >= 2:
        links = "".join(f'<a href="#{attr(item["id"])}">{q(item["num"])} · {q(item["title"])}</a>' for item in toc)
        toc_html = f"""
        <aside class="article-toc" aria-label="文章目录">
          <div class="toc-label">目次 · Contents</div>
          <nav>{links}</nav>
          <div class="toc-progress" id="tocProgress">读至 0%</div>
        </aside>"""
        layout_class = ""
    else:
        layout_class = " article-layout--plain"

    def nav_link(p: dict | None, direction: str) -> str:
        if not p:
            return f'<a class="is-empty" href="#" aria-disabled="true"><span class="nav-dir">{direction}</span><span class="nav-title">已是卷末</span></a>'
        return f'<a href="../posts/{p["slug"]}.html"><span class="nav-dir">{direction}</span><span class="nav-title">《{q(p["title"])}》</span></a>'

    prev_label = "前一篇 · NEWER"
    next_label = "后一篇 · OLDER"
    ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "BlogPosting",
            "headline": post["title"],
            "description": post["excerpt"],
            "datePublished": post["date"],
            "dateModified": post["date"],
            "author": {"@type": "Person", "name": SITE["author"]},
            "publisher": {"@type": "Person", "name": SITE["author"]},
            "image": url(cover(post["cover"])),
            "inLanguage": "zh-CN",
            "mainEntityOfPage": url(f"posts/{post['slug']}.html"),
        },
        ensure_ascii=False,
    )

    body = f"""
  <div class="reading-progress" aria-hidden="true"><span id="readingBar"></span></div>
  <main id="main">
    <article>
      <header class="article-hero">
        <div class="wrap">
          <div class="article-head">
            <nav class="breadcrumb" aria-label="面包屑">
              <a href="../index.html">卷首</a>
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>
              <a href="../archive.html">文集</a>
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>
              <span>{q(post['category'])}</span>
            </nav>
            <div class="article-kicker">{q(post['category'])} · {q(post['season'])}</div>
            <h1 class="article-title">{q(post['title'])}</h1>
            <p class="article-deck">{q(post['dek'])}</p>
            <div class="article-meta">
              <span class="author">{seal('砚', 'seal--small')} 文 / {q(SITE['author'])}</span>
              <time datetime="{post['date']}">{q(post['date_label'])}</time>
              <span>约 {q(post['reading'])}</span>
              <span>收录于《{q(post['category'])}》</span>
            </div>
          </div>
          <figure class="article-cover">
            <img src="{cover(post['cover'], '../')}" alt="{attr(post['cover_alt'])}" width="900" height="600">
            <figcaption><span>图 · 松间月 / 水墨小品</span><span>{q(post['season'])} · {q(post['category'])}</span></figcaption>
          </figure>
        </div>
      </header>

      <div class="wrap">
        <div class="article-layout{layout_class}">
          <div class="article-body" id="articleBody" style="--reading-size: 1.1rem;">
{body_html}
            <div class="article-end">
              <p>— 完 —</p>
              {seal('砚', 'seal--square')}
              <p>写于江南 · {q(post['date_label'])}</p>
            </div>
            <div class="article-tools">
              <div class="tool-group">
                <button class="tool-btn" type="button" data-copy aria-label="复制本文链接">
                  <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="1"/><path d="M5 15V5a1 1 0 0 1 1-1h10"/></svg>
                  <span>复制链接</span>
                </button>
                <button class="tool-btn" type="button" data-fontsize aria-label="调整正文字号">
                  <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 19 10 5l6 14M6.5 14h7"/><path d="M17 19l3-7 3 7M18 16h4" opacity="0.6"/></svg>
                  <span>字号</span>
                </button>
              </div>
              <a class="tool-btn" href="../archive.html">回到文集
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M14 6l6 6-6 6"/></svg>
              </a>
            </div>
          </div>
          {toc_html}
        </div>
      </div>

      <nav class="article-nav" aria-label="文章翻页">
        {nav_link(newer, prev_label)}
        {nav_link(older, next_label)}
      </nav>
    </article>

    <section class="section section--tight">
      <div class="wrap" style="text-align:center;">
        <span class="eyebrow" style="justify-content:center;">读完了</span>
        <h2 class="section-title" style="margin:18px 0 16px;font-size:clamp(28px,3.4vw,42px);">去下一篇走走</h2>
        <p style="margin:0 0 28px;color:var(--ink-faint);font-size:13px;">或者回到卷首，看看别的文字。</p>
        <a class="btn" href="../index.html">回到卷首
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M14 6l6 6-6 6"/></svg>
        </a>
      </div>
    </section>
  </main>
"""
    description = post["excerpt"]
    return (
        head(
            site_title(post["title"]),
            description,
            "../",
            og_type="article",
            og_image="assets/img/og-cover.png",
            canonical=f"posts/{post['slug']}.html",
            json_ld=ld,
        )
        + header("../", "archive")
        + body
        + footer("../")
        + scripts("../", article=True)
    )


def notfound_page() -> str:
    body = f"""
  <main class="notfound" id="main">
    <div class="notfound-inner">
      <div class="code">404 · LOST IN THE PINES</div>
      <h1>此路不通</h1>
      <p>大约是走错了山径。不如回到卷首，重新煮一壶茶。</p>
      <a class="btn" href="index.html">回到卷首
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M14 6l6 6-6 6"/></svg>
      </a>
    </div>
  </main>
"""
    return head(site_title("此路不通"), "页面未找到。", "", canonical="404.html") + header("") + body + footer("") + scripts("")


# --------------------------------------------------------------------------
# Feed & sitemap
# --------------------------------------------------------------------------
def feed_xml() -> str:
    items = []
    for p in POSTS:
        link = url(f"posts/{p['slug']}.html")
        items.append(
            f"""    <item>
      <title>{xml_escape(p['title'])}</title>
      <link>{xml_escape(link)}</link>
      <guid isPermaLink="true">{xml_escape(link)}</guid>
      <pubDate>{p['date']}T08:00:00+08:00</pubDate>
      <category>{xml_escape(p['category'])}</category>
      <description>{xml_escape(p['excerpt'])}</description>
    </item>"""
        )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{xml_escape(SITE['title'])}</title>
    <link>{xml_escape(url('index.html'))}</link>
    <description>{xml_escape(SITE['description'])}</description>
    <language>zh-CN</language>
    <lastBuildDate>{BUILD_DATE}T08:00:00+08:00</lastBuildDate>
    <atom:link href="{xml_escape(url('feed.xml'))}" rel="self" type="application/rss+xml"/>
{chr(10).join(items)}
  </channel>
</rss>
"""


def sitemap_xml() -> str:
    paths = ["index.html", "archive.html", "about.html"] + [f"posts/{p['slug']}.html" for p in POSTS]
    entries = "\n".join(
        f"  <url><loc>{xml_escape(url(path))}</loc><lastmod>{BUILD_DATE}</lastmod></url>" for path in paths
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------
def write(path: str, content: str) -> None:
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    print(f"  wrote {path}")


def main() -> None:
    global BASE_URL
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="", help="Public site URL, e.g. https://user.github.io/repo")
    parser.add_argument("--github", default="", help="GitHub repository URL shown on the about page")
    parser.add_argument("--email", default="", help="Contact email shown on the about page")
    args = parser.parse_args()
    BASE_URL = args.base_url.rstrip("/")
    if args.github:
        SITE["github"] = args.github
    if args.email:
        SITE["email"] = args.email

    print(f"Building {SITE['title']} ({len(POSTS)} posts)…")
    write("index.html", index_page())
    write("archive.html", archive_page())
    write("about.html", about_page())
    write("404.html", notfound_page())
    write(".nojekyll", "")
    for post in POSTS:
        write(f"posts/{post['slug']}.html", article_page(post))

    if BASE_URL:
        write("feed.xml", feed_xml())
        write("sitemap.xml", sitemap_xml())
        write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {url('sitemap.xml')}\n")
    else:
        for stale in ("feed.xml", "sitemap.xml", "robots.txt"):
            target = ROOT / stale
            if target.exists():
                target.unlink()
                print(f"  removed stale {stale}")

    print("Done.")


if __name__ == "__main__":
    main()
