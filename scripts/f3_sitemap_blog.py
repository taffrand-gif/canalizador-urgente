#!/usr/bin/env python3
"""F3 (2026-12-10) — ajoute l'index /blog (200, indexable, dans le noyau de curate_core_noindex.py) au sitemap.

Insère une entrée <url> /blog juste avant le premier article /blog/<slug> du sitemap qui liste les articles.
Domaine lu dans ce sitemap. Idempotent. usage: python3 scripts/f3_sitemap_blog.py [--check]
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LASTMOD = "2026-12-10"


def main():
    check = "--check" in sys.argv
    maps = sorted(glob.glob(os.path.join(ROOT, "sitemap*.xml")))
    if any(re.search(r"<loc>https://[^/<]+/blog</loc>", open(f, encoding="utf-8").read()) for f in maps):
        print("deja present")
        return 0
    for f in maps:
        s = open(f, encoding="utf-8").read()
        m = re.search(r"<url><loc>(https://[^/<]+)/blog/[^<]+</loc>", s)
        if m:
            entry = "<url><loc>%s/blog</loc><lastmod>%s</lastmod><priority>0.6</priority></url>\n" % (m.group(1), LASTMOD)
            print("ajout", os.path.basename(f))
            if check:
                return 1
            open(f, "w", encoding="utf-8").write(s[: m.start()] + entry + s[m.start():])
            return 0
    print("aucun sitemap d'articles")
    return 2


if __name__ == "__main__":
    sys.exit(main())
