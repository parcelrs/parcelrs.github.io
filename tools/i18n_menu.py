#!/usr/bin/env python3
"""Writes the language menu, its style and the blog link into every language's page.

  python3 tools/i18n_menu.py

Languages are listed alphabetically by their own names, Latin scripts first. Run it after adding or translating a page.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# (folder, hreflang, name, badge, footer link to the blog post)
LANGS = [
    ("de", "de", "Deutsch", "DE", "Warum ich es gebaut habe"),
    ("", "en", "English", "EN", "Why I built it"),
    ("es", "es", "Español", "ES", "Por qué lo hice"),
    ("fr", "fr", "Français", "FR", "Pourquoi je l’ai fait"),
    ("pt-br", "pt-BR", "Português", "PT", "Por que eu fiz"),
    ("tr", "tr", "Türkçe", "TR", "Neden yaptım"),
    ("ja", "ja", "日本語", "日本語", "作った理由"),
    ("zh-cn", "zh-CN", "简体中文", "中文", "我为什么做它"),
]
BLOG = {"tr": "https://yasinkuyu.net/parcel-kod-sunucu-deploy-yapay-zeka-ajanlari/"}
BLOG_EN = "https://yasinkuyu.net/en/parcel-code-servers-deploys-ai-agents/"
GLOBE = ('<svg viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
         'stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 0 20M12 2a15.3 15.3 0 0 0 0 20"/></g></svg>')
CHECK = '<svg viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" d="M5 12.5 10 17.5 19 7"/></svg>'

CSS = """.top .lang { position: relative; }
.top .lang summary { list-style: none; cursor: pointer; display: inline-flex; align-items: center; gap: 5px; color: var(--ink-2); font: 600 13px/1 var(--mono); padding: 6px 8px; border-radius: 8px; user-select: none; }
.top .lang summary::-webkit-details-marker { display: none; }
.top .lang summary:hover, .top .lang[open] summary { color: var(--ink); background: rgba(17,17,17,.06); }
.top .lang summary svg { width: 17px; height: 17px; }
.top .lang-menu { position: absolute; right: 0; top: calc(100% + 8px); width: 196px; padding: 5px; background: rgba(255,255,255,.96); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); border-radius: 12px; box-shadow: 0 16px 40px -8px rgba(0,0,0,.18), 0 0 0 1px rgba(17,17,17,.07); display: grid; gap: 1px; z-index: 20; transform-origin: top right; }
.motion .top .lang[open] .lang-menu { animation: lang-in .16s cubic-bezier(.2,.9,.3,1.2); }
@keyframes lang-in { from { opacity: 0; transform: translateY(-4px) scale(.97); } }
.top .lang-menu a { display: flex; align-items: center; gap: 8px; padding: 7px 9px; border-radius: 7px; color: var(--ink); text-decoration: none; font-size: 14px; line-height: 1.2; }
.top .lang-menu a small { margin-left: auto; font: 600 10.5px/1 var(--mono); color: var(--ink-3); letter-spacing: .04em; }
.top .lang-menu a svg { width: 14px; height: 14px; color: var(--blue-ink); flex: none; }
.top .lang-menu a:not([aria-current]) svg { visibility: hidden; }
.top .lang-menu a:hover { background: rgba(17,17,17,.055); }
.top .lang-menu a[aria-current] { font-weight: 600; }"""


def menu(cur):
    rows = []
    for folder, code, name, badge, _ in LANGS:
        href = f"/{folder}/" if folder else "/"
        current = ' aria-current="true"' if code == cur else ""
        rows.append(f'<a href="{href}" hreflang="{code}" lang="{code}"{current}>{CHECK}<span>{name}</span><small>{badge if badge.isascii() else ""}</small></a>')
    badge = next(b for _, c, _, b, _ in LANGS if c == cur)
    return (f'<details class="lang"><summary aria-label="Language" title="Language">{GLOBE}<span>{badge}</span></summary>'
            f'<div class="lang-menu">{"".join(rows)}</div></details>')


def main():
    alternates = "".join(f'<link rel="alternate" hreflang="{c}" href="https://parcelrs.github.io/{f + "/" if f else ""}">\n' for f, c, *_ in LANGS)
    for folder, code, _, _, story in LANGS:
        f = ROOT / folder / "index.html"
        if not f.exists(): print(f"skip {folder or 'en'}: no page yet"); continue
        s = f.read_text()
        s = re.sub(r'<details class="lang">[\s\S]*?</details>', lambda _: menu(code), s, count=1)
        s = re.sub(r'(?:<link rel="alternate" hreflang="(?!x-default)[^"]*" href="[^"]*">\n)+', lambda _: alternates, s, count=1)
        s = re.sub(r'\.top \.lang \{[\s\S]*?\.top \.lang-menu a\[aria-current\] \{[^}]*\}', lambda _: CSS, s, count=1)
        blog = BLOG.get(code, BLOG_EN)
        s = re.sub(r'\n      <a href="https://yasinkuyu\.net/[^"]*" class="story">[^<]*</a>', "", s)
        s = s.replace('<nav>\n      <a href="https://github.com/parcelrs/parcel">GitHub</a>',
                      f'<nav>\n      <a href="{blog}" class="story">{story}</a>\n      <a href="https://github.com/parcelrs/parcel">GitHub</a>', 1)
        f.write_text(s); print(f"{folder or 'en'}: menu, style and blog link written")


if __name__ == "__main__":
    main()
