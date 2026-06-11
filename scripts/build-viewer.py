#!/usr/bin/env python3
"""将 reports/*.md 转为本地预览页、可分享单文件页与 GitHub Pages 站点。"""

from __future__ import annotations

import html
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT / "reports"
VIEWER_DIR = ROOT / "viewer"
PAGES_DIR = VIEWER_DIR / "pages"
SHARE_DIR = ROOT / "share"
DOCS_DIR = ROOT / "docs"

STYLES_PATH = VIEWER_DIR / "styles.css"


def md_inline(text: str) -> str:
    """转换行内 Markdown：链接与粗体。"""
    text = html.escape(text)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        r'<a href="\2" target="_blank" rel="noopener">\1</a>',
        text,
    )
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    return text


def md_to_html(md: str) -> str:
    """将日报 Markdown 转为 HTML 片段（覆盖本项目模板用到的语法）。"""
    lines = md.splitlines()
    out: list[str] = []
    i = 0

    while i < len(lines):
        line = lines[i]

        if line.startswith("# "):
            out.append(f"<h1>{md_inline(line[2:].strip())}</h1>")
            i += 1
            continue

        if line.startswith("## "):
            out.append(f"<h2>{md_inline(line[3:].strip())}</h2>")
            i += 1
            continue

        if line.startswith("> "):
            out.append(f"<blockquote>{md_inline(line[2:].strip())}</blockquote>")
            i += 1
            continue

        if line.strip() == "---":
            out.append("<hr>")
            i += 1
            continue

        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[-| :]+\|$", lines[i + 1]):
            rows: list[str] = []
            while i < len(lines) and lines[i].startswith("|"):
                if re.match(r"^\|[-| :]+\|$", lines[i]):
                    i += 1
                    continue
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                tag = "th" if not rows else "td"
                row_html = "".join(f"<{tag}>{md_inline(c)}</{tag}>" for c in cells)
                rows.append(f"<tr>{row_html}</tr>")
                i += 1
            out.append('<div class="table-wrap"><table>' + "".join(rows) + "</table></div>")
            continue

        if line.startswith("- "):
            items: list[str] = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{md_inline(lines[i][2:].strip())}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        if line.strip():
            out.append(f"<p>{md_inline(line.strip())}</p>")

        i += 1

    return "\n".join(out)


def load_styles() -> str:
    return STYLES_PATH.read_text(encoding="utf-8")


def wrap_page_linked(title: str, body: str, back_href: str = "../index.html") -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" href="../styles.css">
</head>
<body>
  <header class="site-header">
    <a class="back-link" href="{back_href}">← 返回日报列表</a>
  </header>
  <main class="report-content">
{body}
  </main>
</body>
</html>
"""


def wrap_page_standalone(title: str, body: str, back_href: str | None = None) -> str:
    """生成自包含 HTML，单文件即可分享、上传或托管。"""
    styles = load_styles()
    back_link = ""
    if back_href:
        back_link = f'  <header class="site-header">\n    <a class="back-link" href="{back_href}">← 返回日报列表</a>\n  </header>\n'
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <style>
{styles}
  </style>
</head>
<body>
{back_link}  <main class="report-content">
{body}
  </main>
</body>
</html>
"""


def build_index_linked(entries: list[tuple[str, str, str]], pages_prefix: str = "pages") -> str:
    cards = []
    for date, title, filename in entries:
        cards.append(
            f"""
      <a class="report-card" href="{pages_prefix}/{html.escape(filename)}">
        <span class="report-date">{html.escape(date)}</span>
        <span class="report-title">{html.escape(title)}</span>
        <span class="report-cta">在浏览器中阅读 →</span>
      </a>"""
        )

    cards_html = "\n".join(cards) if cards else '<p class="empty">暂无日报</p>'

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>App 行业日报</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <header class="site-hero">
    <h1>App 行业日报</h1>
    <p>每日热门 App/小程序与行业大事汇总</p>
  </header>
  <main class="report-list">
    <h2>历史日报</h2>
    <div class="cards">
{cards_html}
    </div>
  </main>
  <footer class="site-footer">
    <p>App 行业日报 · 可公开分享</p>
  </footer>
</body>
</html>
"""


def build_index_standalone(entries: list[tuple[str, str, str]]) -> str:
    styles = load_styles()
    cards = []
    for date, title, filename in entries:
        cards.append(
            f"""
      <a class="report-card" href="{html.escape(filename)}">
        <span class="report-date">{html.escape(date)}</span>
        <span class="report-title">{html.escape(title)}</span>
        <span class="report-cta">在浏览器中阅读 →</span>
      </a>"""
        )

    cards_html = "\n".join(cards) if cards else '<p class="empty">暂无日报</p>'

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>App 行业日报</title>
  <style>
{styles}
  </style>
</head>
<body>
  <header class="site-hero">
    <h1>App 行业日报</h1>
    <p>每日热门 App/小程序与行业大事汇总</p>
  </header>
  <main class="report-list">
    <h2>历史日报</h2>
    <div class="cards">
{cards_html}
    </div>
  </main>
  <footer class="site-footer">
    <p>单文件站点，可上传至任意静态托管服务</p>
  </footer>
</body>
</html>
"""


def write_dir(path: Path, index_html: str, pages: dict[str, str]) -> None:
    pages_dir = path / "pages"
    if path.exists():
        shutil.rmtree(path)
    pages_dir.mkdir(parents=True)
    path.mkdir(exist_ok=True)
    (path / "index.html").write_text(index_html, encoding="utf-8")
    shutil.copy(STYLES_PATH, path / "styles.css")
    for name, content in pages.items():
        (pages_dir / name).write_text(content, encoding="utf-8")


def main() -> None:
    PAGES_DIR.mkdir(parents=True, exist_ok=True)
    SHARE_DIR.mkdir(parents=True, exist_ok=True)
    entries: list[tuple[str, str, str]] = []
    linked_pages: dict[str, str] = {}

    for md_path in sorted(REPORTS_DIR.glob("app_industry_daily_*.md"), reverse=True):
        md_text = md_path.read_text(encoding="utf-8")
        date_match = re.search(r"app_industry_daily_(\d{4}-\d{2}-\d{2})", md_path.name)
        date = date_match.group(1) if date_match else md_path.stem

        title_match = re.search(r"^# (.+)$", md_text, re.MULTILINE)
        title = title_match.group(1) if title_match else f"App 行业日报 · {date}"

        html_name = md_path.stem + ".html"
        body = md_to_html(md_text)

        linked_pages[html_name] = wrap_page_linked(title, body)
        (PAGES_DIR / html_name).write_text(linked_pages[html_name], encoding="utf-8")

        # 可分享单文件：每期独立 HTML，发给他人直接打开
        standalone_report = wrap_page_standalone(title, body, back_href="index.html")
        (SHARE_DIR / html_name).write_text(standalone_report, encoding="utf-8")

        entries.append((date, title, html_name))

    index_linked = build_index_linked(entries)
    (VIEWER_DIR / "index.html").write_text(index_linked, encoding="utf-8")

    # 可分享单文件首页（所有文件在同一目录，可整包上传）
    share_index = build_index_standalone(entries)
    (SHARE_DIR / "index.html").write_text(share_index, encoding="utf-8")

    # GitHub Pages 站点（push 后可通过公网 URL 访问）
    write_dir(DOCS_DIR, index_linked, linked_pages)
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")

    print(f"本地预览：{VIEWER_DIR / 'index.html'}")
    print(f"可分享包：{SHARE_DIR / 'index.html'}（整目录上传即可）")
    print(f"在线站点：{DOCS_DIR / 'index.html'}（推送到 GitHub 并开启 Pages 后公网可访问）")
    print(f"共 {len(entries)} 份日报")


if __name__ == "__main__":
    main()
