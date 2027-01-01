#!/usr/bin/env python3
"""CU — lot 1 (GO Filipe 2027-01-01) : remplit les 178 H1 vides.

GATES : GATES-lot-h1-20270101.md (écrit avant ce script).
Cause : commit 436f1a4cc (2026-09-24) a écrit
`<h1 role="heading" aria-level="1"></h1>` dans 174 villages/*.html et
4 canalizador-*.html racine.

Règle (canonique, scripts/fix_h1_vides_20261215.py) : H1 = <title> sans le
suffixe de marque (« — Norte Reparos 24h », « | Norte Reparos »,
« | +351 … »). Aucun texte nouveau : seulement ce qui est déjà publié dans le
title de la même page.

Usage : fix_h1_cu_20270101.py --check   (ne modifie rien, exit 1 si un check échoue)
        fix_h1_cu_20270101.py --apply   (écrit, idempotent)
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMPTY = '<h1 role="heading" aria-level="1"></h1>'  # forme produite par 436f1a4cc
H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)
EMPTY_RE = re.compile(r'<h1[^>]*aria-level="1"\s*>\s*</h1>')
SUFFIX = re.compile(r"\s+(?:—|\|)\s+")
SCOPES = ("villages", "")  # villages/*.html + canalizador-*.html racine

# 178 pages à H1 vide au 2027-01-01 (baseline scripts/ci/static-baseline.json, main 59a2566aaa).
TARGETS = [e.split("|")[0] for e in json.loads((ROOT / "scripts/ci/static-baseline-main-20270101.json").read_text())["entries"]]


def served_pages():
    out = []
    for scope in SCOPES:
        d = ROOT / scope if scope else ROOT
        for p in sorted(d.glob("*.html")):
            if scope == "" and not p.name.startswith("canalizador-"):
                continue
            out.append(p.relative_to(ROOT).as_posix())
    return out


def heading(text):
    m = re.search(r"<title>(.*?)</title>", text, re.S)
    if not m:
        return None
    title = html.unescape(m.group(1)).strip()
    head = SUFFIX.split(title)[0].strip()
    return head if head and head != title.strip() else None


def check():
    pages = served_pages()
    empty = [f for f in pages if EMPTY_RE.search((ROOT / f).read_text(encoding="utf-8"))]
    fails = []
    for f in empty:
        t = (ROOT / f).read_text(encoding="utf-8")
        h = heading(t)
        if h is None:
            fails.append(f"{f}: title sans texte réutilisable")
    # H1-3 (idempotence) sur les pages ciblées par le lot : H1 == title sans suffixe.
    # Les autres pages gardent leur H1 historique (style emoji + « Urgente ») : on
    # vérifie seulement qu'il reste un seul H1 non vide.
    target = set(empty) | {f for f in TARGETS if f not in empty}
    for f in sorted(target):
        t = (ROOT / f).read_text(encoding="utf-8")
        hs = H1_RE.findall(t)
        h = heading(t)
        if h is None or len(hs) != 1 or html.unescape(hs[0]).strip() != h:
            fails.append(f"{f}: {len(hs)} H1, texte != title sans suffixe")
    for f in pages:
        if f in target:
            continue
        hs = H1_RE.findall((ROOT / f).read_text(encoding="utf-8"))
        if len(hs) != 1 or not hs[0].strip():
            fails.append(f"{f}: {len(hs)} H1 ou vide")
    print(f"H1-1 pages H1 vide : {len(empty)} (attendu 0)")
    print(f"pages vérifiées : {len(pages)}, incohérentes : {len(fails)} (attendu 0)")
    for f in fails[:20]:
        print("  FAIL", f)
    return 0 if not empty and not fails else 1


def apply():
    n = 0
    for f in served_pages():
        p = ROOT / f
        t = p.read_text(encoding="utf-8")
        if not EMPTY_RE.search(t):
            continue
        h = heading(t)
        if h is None:
            sys.exit(f"ABORT {f}: title sans texte réutilisable")
        new = EMPTY_RE.sub('<h1 role="heading" aria-level="1">%s</h1>' % html.escape(h, quote=False), t, count=1)
        assert len(H1_RE.findall(new)) == 1, f
        p.write_text(new, encoding="utf-8")
        n += 1
    print(f"fichiers modifiés : {n}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("--check", "--apply"):
        sys.exit(__doc__)
    sys.exit(check() if sys.argv[1] == "--check" else apply())
