#!/usr/bin/env python3
"""Set each <lastmod> in sitemap.xml to the date its page file was last changed in git.

Run from the repository root after committing page changes:  python3 tools/update-sitemap-lastmod.py
A fresh lastmod tells Google which pages changed, so it re-reads them sooner.
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://shadowumbrellas.in/"


def page_file(url):
    path = url[len(SITE):]
    return ROOT / ("index.html" if path == "" else path + ".html")


def last_changed(f):
    out = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--", str(f.relative_to(ROOT))],
                         capture_output=True, text=True, check=True).stdout.strip()
    return out or None


def main():
    sm = ROOT / "sitemap.xml"
    text = sm.read_text(encoding="utf-8")
    changed = 0

    def fix(m):
        nonlocal changed
        url, old = m.group(1), m.group(2)
        f = page_file(url)
        if not f.exists():
            sys.exit(f"sitemap lists {url} but {f.name} does not exist")
        new = last_changed(f) or old
        if new != old:
            changed += 1
        return f"<url><loc>{url}</loc><lastmod>{new}</lastmod></url>"

    text = re.sub(r"<url><loc>([^<]+)</loc><lastmod>([^<]+)</lastmod></url>", fix, text)
    sm.write_text(text, encoding="utf-8")
    print(f"updated {changed} lastmod dates")


if __name__ == "__main__":
    main()
