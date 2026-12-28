#!/usr/bin/env python3
"""Rewrite page links from "about.html" to "about" (the clean address used in the sitemap and canonical tags).

Google indexed some pages twice, once with ".html" and once without, because the links inside the
site pointed at the ".html" address. Run this from the repository root after any generator script
(gen-*.py), before committing:  python3 tools/clean-links.py
Only links to pages that exist in this repository are changed; files, photos and outside links stay as they are.
"""
import posixpath, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://shadowumbrellas.in"
SKIP = {"tools", "assets", ".git", "feeds"}
HREF = re.compile(r'href="([^"#?]*\.html)([?#][^"]*)?"')


def pages():
    for p in ROOT.rglob("*.html"):
        rel = p.relative_to(ROOT)
        if rel.parts[0] not in SKIP:
            yield p, rel.as_posix()


def clean(page, target, tail):
    absolute = target.startswith(SITE + "/")
    path = target[len(SITE):] if absolute else target
    if path.startswith(("http:", "https:", "//", "mailto:")):
        return None
    resolved = path.lstrip("/") if path.startswith("/") else posixpath.normpath(posixpath.join(posixpath.dirname(page), path))
    if not (ROOT / resolved).is_file():
        return None
    if resolved == "index.html":
        new = "/"
    elif path.endswith("index.html"):
        return None
    else:
        new = path[:-5]
    return (SITE + new if absolute else new) + (tail or "")


def main():
    files = links = 0
    for p, rel in pages():
        text = p.read_text(encoding="utf-8")
        count = 0

        def fix(m):
            nonlocal count
            new = clean(rel, m.group(1), m.group(2))
            if new is None:
                return m.group(0)
            count += 1
            return f'href="{new}"'

        out = HREF.sub(fix, text)
        if count:
            p.write_text(out, encoding="utf-8")
            files += 1
            links += count
    print(f"cleaned {links} links in {files} pages")


if __name__ == "__main__":
    main()
