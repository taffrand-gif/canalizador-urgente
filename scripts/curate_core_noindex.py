#!/usr/bin/env python3
"""curate_core_noindex.py — canalizador-urgente : noindex des pages hors noyau + sitemaps alignes.

Noyau = URLs ayant au moins une impression Search Console sur 28 jours
(instantane 2026-11-05 -> 2026-11-30) + accueil + /blog.
Liste versionnee : scripts/core-urls-cu.txt

Pages hors noyau : <meta name="robots" content="noindex, follow"> (fusion et
dedoublonnage des balises existantes). Aucune suppression.
Idempotent. Options : --dry-run, --root=<chemin>.
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = 'https://canalizador-urgente.pt'
CORE_FILE = os.path.join(ROOT, 'scripts', 'core-urls-cu.txt')
SKIP_DIRS = {'.git', 'node_modules', '.vercel', 'dist', 'build', '_audit', 'scripts',
             'test-results', 'playwright-report', '.next'}
ROBOTS_RE = re.compile(r'<meta\s+name=["\']robots["\']\s+content=["\']([^"\']*)["\'][^>]*>', re.I)
LOC_RE = re.compile(r'<loc>\s*([^<]+?)\s*</loc>')


def norm_path(p):
    p = p.split('?')[0].split('#')[0]
    if p.endswith('.html'):
        p = p[:-5]
    if p.endswith('/index'):
        p = p[:-6] or '/'
    return p.rstrip('/') or '/'


def load_core():
    core = set()
    for line in open(CORE_FILE, encoding='utf-8'):
        line = line.strip()
        if line:
            core.add(norm_path(line.replace(DOMAIN, '') or '/'))
    core |= {'/', '/blog'}
    return core


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--root', default=ROOT)
    args = ap.parse_args()
    root = args.root
    core = load_core()

    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.endswith('.html'):
                files.append(os.path.join(dirpath, fn))

    injected = merged = already = 0
    violations = []
    no_head = []

    for path in files:
        rel = os.path.relpath(path, root).replace(os.sep, '/')
        url = norm_path('/' + rel)
        html = open(path, encoding='utf-8', errors='ignore').read()
        metas = list(ROBOTS_RE.finditer(html))

        if url in core:
            if any('noindex' in m.group(1).lower() for m in metas):
                violations.append(rel)
            continue

        if len(metas) == 1 and 'noindex' in metas[0].group(1).lower():
            already += 1
            continue

        if metas:
            directive = 'noindex, nofollow' if any('nofollow' in m.group(1).lower() for m in metas) else 'noindex, follow'
            state = {'first': True}

            def repl(m, directive=directive, state=state):
                if state['first']:
                    state['first'] = False
                    return '<meta name="robots" content="%s">' % directive
                return ''

            new = ROBOTS_RE.sub(repl, html)
            merged += 1
        else:
            m = re.search(r'<head[^>]*>', html, re.I)
            if not m:
                no_head.append(rel)
                continue
            new = html[:m.end()] + '\n  <meta name="robots" content="noindex, follow">' + html[m.end():]
            injected += 1

        if not args.dry_run:
            open(path, 'w', encoding='utf-8').write(new)

    sm_in = sm_out = 0
    if not args.dry_run:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                if not (fn.startswith('sitemap') and fn.endswith('.xml')):
                    continue
                p = os.path.join(dirpath, fn)
                xml = open(p, encoding='utf-8', errors='ignore').read()
                if '<sitemapindex' in xml:
                    continue
                blocks = re.findall(r'<url>[\s\S]*?</url>', xml)
                if not blocks:
                    continue
                kept = []
                for b in blocks:
                    mm = LOC_RE.search(b)
                    if mm and norm_path(mm.group(1).replace(DOMAIN, '')) in core:
                        kept.append(b)
                sm_in += len(blocks)
                sm_out += len(kept)
                head = xml[:xml.index('<url>')]
                foot = xml[xml.rindex('</url>') + len('</url>'):]
                open(p, 'w', encoding='utf-8').write(head + '\n'.join(kept) + foot)

    print('[curate-core-noindex]%s html=%d core=%d noindex_new=%d noindex_merged=%d '
          'noindex_already=%d missing_head=%d sitemaps=%d->%d'
          % (' (dry-run)' if args.dry_run else '', len(files), len(core), injected,
             merged, already, len(no_head), sm_in, sm_out))

    if violations:
        print('[curate-core-noindex] ECHEC — %d page(s) du noyau noindexee(s): %s'
              % (len(violations), ', '.join(violations[:10])), file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
