#!/usr/bin/env python3
"""Garde localStorage dans les bandeaux RGPD (lot 20270102).

Motif : si le navigateur bloque le stockage (Safari privé, cookies bloqués),
`localStorage.getItem(KEY)` lève une SecurityError au chargement -> bandeau
non affiché -> GA4 jamais chargé ; `localStorage.setItem(KEY,v)` dans
applyChoice lève -> `gtag('consent','update')` et le loader GA4 ne tournent pas.

Remplacements exacts (idempotents : la chaîne d'origine disparaît après patch) :
  R1 `var saved=localStorage.getItem(KEY);`
     -> `var saved=null;try{saved=localStorage.getItem(KEY)}catch(e){}`
  R2 sur chaque ligne contenant `function applyChoice` : `localStorage.setItem(KEY,v);`
     -> `try{localStorage.setItem(KEY,v)}catch(e){}`

Usage : apply_ls_guard_20270102.py --check|--apply|--verify
Exit 1 si --check/--verify trouve une occurrence non protégée.
"""
import re, sys, pathlib

R1_OLD = 'var saved=localStorage.getItem(KEY);'
R1_NEW = 'var saved=null;try{saved=localStorage.getItem(KEY)}catch(e){}'
R2_OLD = 'localStorage.setItem(KEY,v);'
R2_NEW = 'try{localStorage.setItem(KEY,v)}catch(e){}'
SKIP_DIRS = {'.git', 'node_modules', '_worktrees', 'dist', '.vercel'}

# occurrences non protégées restantes
def unprotected(t):
    n = t.count(R1_OLD)
    for l in t.split('\n'):
        if 'function applyChoice' in l and 'localStorage.setItem(KEY,v)' in l and 'try{localStorage.setItem(KEY,v)' not in l:
            n += 1
    return n


def html_files(root):
    for p in pathlib.Path(root).rglob('*.html'):
        if not (set(p.parts) & SKIP_DIRS):
            yield p


def scan(root):
    bad = []
    for p in html_files(root):
        t = p.read_text(encoding='utf-8', errors='ignore')
        n = unprotected(t)
        if n:
            bad.append((p, n))
    return bad


def patch_line(line):
    if 'function applyChoice' in line:
        line = line.replace(R2_OLD, R2_NEW)
    return line


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else '--check'
    root = sys.argv[2] if len(sys.argv) > 2 else '.'
    if mode == '--apply':
        nf = 0
        for p in html_files(root):
            t = p.read_text(encoding='utf-8', errors='ignore')
            if R1_OLD not in t and R2_OLD not in t:
                continue
            new = '\n'.join(patch_line(l) for l in t.split('\n')) if '\n' in t else patch_line(t)
            new = new.replace(R1_OLD, R1_NEW)
            if new != t:
                p.write_text(new, encoding='utf-8'); nf += 1
        print(f'applied: {nf} fichiers')
        bad = scan(root)
        print(f'restants: {len(bad)} fichiers')
        sys.exit(1 if bad else 0)
    bad = scan(root)
    tot = sum(n for _, n in bad)
    print(f'{mode}: {tot} occurrences non protégées dans {len(bad)} fichiers')
    for p, n in bad[:10]:
        print('  ', n, p)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
