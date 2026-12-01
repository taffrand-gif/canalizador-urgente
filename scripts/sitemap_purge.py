#!/usr/bin/env python3
"""Purge les sitemaps des URLs qui ne doivent pas y figurer.

Regles (2026-12-01) :
- fichier servi absent de la racine -> 404 en production (le miroir public/ n'est pas servi)
- page portant <meta name="robots" ... noindex>
- slug listé dans scripts/spain_excluded_slugs.txt (pages Espagne, hors zone)

La résolution URL -> fichier suit cleanUrls : '/' -> index.html ;
'/x' -> x.html ou x/index.html. Seuls les fichiers racine sont consideres.

Usage :
  python3 scripts/sitemap_purge.py          # reecrit les sitemaps (idempotent)
  python3 scripts/sitemap_purge.py --check  # ne reecrit rien ; exit 1 si une URL doit partir
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITEMAPS = ['sitemap.xml', 'sitemap-villages.xml', 'sitemap-extra.xml', 'sitemap-blog.xml',
            'public/sitemap.xml', 'public/sitemap-villages.xml']
SPAIN_FILE = os.path.join(ROOT, 'scripts', 'spain_excluded_slugs.txt')
NOINDEX_RX = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', re.I)
BLOCK_RX = re.compile(r'<url>\s*<loc>(.*?)</loc>.*?</url>', re.S)


def load_spain():
    slugs = set()
    if os.path.isfile(SPAIN_FILE):
        for line in open(SPAIN_FILE, encoding='utf-8'):
            line = line.strip()
            if line and not line.startswith('#'):
                slugs.add(line.strip('/'))
    return slugs


def served_file(url):
    path = url.replace('https://canalizador-urgente.pt', '').split('#')[0].strip()
    if path in ('', '/'):
        return 'index.html' if os.path.isfile(os.path.join(ROOT, 'index.html')) else None
    p = path.strip('/')
    if p.endswith('.html'):
        return p if os.path.isfile(os.path.join(ROOT, p)) else None
    if os.path.isfile(os.path.join(ROOT, p + '.html')):
        return p + '.html'
    if os.path.isfile(os.path.join(ROOT, p, 'index.html')):
        return os.path.join(p, 'index.html')
    return None


def exclusion_reason(url, spain):
    path = url.replace('https://canalizador-urgente.pt', '').split('#')[0].strip()
    slug = path.strip('/')
    if slug in spain:
        return 'spain'
    f = served_file(url)
    if not f:
        return '404'
    body = open(os.path.join(ROOT, f), encoding='utf-8', errors='replace').read()
    if NOINDEX_RX.search(body):
        return 'noindex'
    return None


def purge_file(name, spain, check):
    p = os.path.join(ROOT, name)
    if not os.path.isfile(p):
        return 0, 0, []
    body = open(p, encoding='utf-8').read()
    out, last, kept, dropped = [], 0, 0, []
    for m in BLOCK_RX.finditer(body):
        url = m.group(1).strip()
        why = exclusion_reason(url, spain)
        if why:
            out.append(body[last:m.start()])
            last = m.end()
            dropped.append((why, url))
        else:
            kept += 1
    out.append(body[last:])
    new = ''.join(out)
    if dropped and not check:
        with open(p, 'w', encoding='utf-8') as fp:
            fp.write(new)
    return kept, len(dropped), dropped


def main():
    check = '--check' in sys.argv[1:]
    spain = load_spain()
    total_drop = 0
    for name in SITEMAPS:
        kept, dropped, rows = purge_file(name, spain, check)
        total_drop += dropped
        print('%-24s gardees %5d | retirees %5d' % (name, kept, dropped))
        for why, url in rows[:3]:
            print('    - %-8s %s' % (why, url))
        if len(rows) > 3:
            print('    ... %d autres' % (len(rows) - 3))
    if check:
        print('CHECK: %d URL(s) encore presentes qui devraient partir' % total_drop)
        return 1 if total_drop else 0
    print('PURGE: %d URL(s) retirees au total' % total_drop)
    return 0


if __name__ == '__main__':
    sys.exit(main())
