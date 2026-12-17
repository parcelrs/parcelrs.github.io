#!/usr/bin/env python3
"""Checks and finishes a translated copy of index.html.

  python3 tools/i18n.py check  <dir>   # <dir>/index.html has the same markup as index.html, only its words differ
  python3 tools/i18n.py finish <dir>   # sets the language, addresses and asset paths for a page served at /<dir>/

A translation changes text, the alt / aria-label / title / placeholder attributes, the meta description and
og: texts, and the strings inside <script>. Every tag, class, id, href, style and the CSS stay as they are.
"""
import re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = {"tr": "tr", "de": "de", "es": "es", "fr": "fr", "pt-br": "pt-BR", "ja": "ja", "zh-cn": "zh-CN"}
FREE_ATTRS = {"alt", "aria-label", "title", "placeholder", "data-cap"}
FREE_META = {"description", "og:title", "og:description", "og:image:alt"}


class Shape(HTMLParser):
    """The page's markup with its words left out."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.in_raw = [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        meta_free = tag == "meta" and (a.get("name") in FREE_META or a.get("property") in FREE_META)
        kept = sorted((k, v) for k, v in attrs if k not in FREE_ATTRS and not (meta_free and k == "content"))
        self.out.append(("<", tag, tuple(kept)))
        if tag in ("script", "style"): self.in_raw = tag

    def handle_startendtag(self, tag, attrs): self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        self.out.append((">", tag))
        if tag == self.in_raw: self.in_raw = None

    def handle_data(self, data):
        if self.in_raw == "style": self.out.append(("css", data))
        elif self.in_raw == "script":
            # Code must match once the string literals are set aside.
            code = re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`", "S", data)
            code = re.sub(r"//[^\n]*", "", code)
            self.out.append(("js", re.sub(r"\s+", " ", code).strip()))


def shape(text):
    p = Shape(); p.feed(text); p.close(); return p.out


def check(d):
    en, tr = shape((ROOT / "index.html").read_text()), shape((ROOT / d / "index.html").read_text())
    for i, (a, b) in enumerate(zip(en, tr)):
        if a != b:
            print(f"differs at item {i}:\n  en: {str(a)[:300]}\n  {d}: {str(b)[:300]}"); return 1
    if len(en) != len(tr):
        print(f"length differs: en {len(en)}, {d} {len(tr)}"); return 1
    print(f"{d}: markup matches index.html ({len(en)} items)"); return 0


def finish(d):
    code = LANGS[d]
    f = ROOT / d / "index.html"; s = f.read_text()
    s = re.sub(r'<html lang="[^"]*">', f'<html lang="{code}">', s, count=1)
    s = s.replace('<link rel="canonical" href="https://parcelrs.github.io/">', f'<link rel="canonical" href="https://parcelrs.github.io/{d}/">')
    s = s.replace('<meta property="og:url" content="https://parcelrs.github.io/">', f'<meta property="og:url" content="https://parcelrs.github.io/{d}/">')
    s = re.sub(r'((?:src|href)=")(assets/|img/)', r'\1../\2', s)
    s = re.sub(r'(srcset=")([^"]*)"', lambda m: m.group(1) + re.sub(r'(^|,\s*)(assets/|img/)', r'\1../\2', m.group(2)) + '"', s)
    s = re.sub(r"url\((['\"]?)(assets/|img/)", r"url(\1../\2", s)
    s = s.replace(' aria-current="true">English<', '>English<')
    s = re.sub(rf'(<a href="/{d}/" hreflang="{re.escape(code)}" lang="{re.escape(code)}")>', r'\1 aria-current="true">', s)
    s = re.sub(r'(</svg><span>)EN(</span></summary>)', rf'\g<1>{d.split("-")[0].upper()}\2', s, count=1)
    f.write_text(s); print(f"{d}: finished for /{d}/")


if __name__ == "__main__":
    cmd, d = sys.argv[1], sys.argv[2].strip("/")
    sys.exit(check(d) if cmd == "check" else finish(d))
