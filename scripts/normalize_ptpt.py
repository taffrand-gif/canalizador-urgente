#!/usr/bin/env python3
"""Normalise le PT-PT des pages pSEO générées par le pipeline historique.

Le pipeline Atlas (commit 702b58dde) n'est pas versionné dans ce dépôt. Ce script
devient le garde-fou déterministe à exécuter après toute régénération :

    python3 scripts/normalize_ptpt.py --apply
    python3 scripts/normalize_ptpt.py --check

Il corrige les synonymes fautifs (formal→por escrito, documento→fatura/NIF),
supprime le jargon interne injecté (Marca interna, Identificador operativo,
código interno, perfil Canalizador) et laisse les pages sans ces résidus.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {"_archive", "_audit", "public", "node_modules", "dist", ".git", ".vercel"}

# Ordre important : les formes longues avant la forme nue.
REPLACEMENTS = [
    (re.compile(r"Orçamento por formal", re.I), "Orçamento por escrito"),
    (re.compile(r"Orçamento formal", re.I), "Orçamento por escrito"),
    (re.compile(r"por formal", re.I), "por escrito"),
    (re.compile(r"\bformal\b", re.I), "por escrito"),
    (re.compile(r"por por escrito", re.I), "por escrito"),
    (re.compile(r"por escrito por escrito", re.I), "por escrito"),
    (re.compile(r"\bO (proposta|cotação|estimativa|verba) por escrito"), r"A \1 por escrito"),
    (re.compile(r"\bo (proposta|cotação|estimativa|verba) por escrito"), r"a \1 por escrito"),
    (re.compile(r"na documento", re.I), "no documento"),
    (re.compile(r"Fatura com número fiscal", re.I), "Fatura com NIF"),
    (re.compile(r"documento com número fiscal", re.I), "fatura com NIF"),
    (re.compile(r"a porte \(", re.I), "a deslocação ("),
    (re.compile(r"tubagem em PVC com mais de 20 anos", re.I), "tubagem em PVC antiga"),
    (re.compile(r"tubagem com mais de 20 anos", re.I), "tubagem antiga"),
]

# Paragraphes entiers de jargon interne.
PARAGRAPH_JARGON = re.compile(
    r"<p\b[^>]*>(?:(?!</p>).)*?(?:Marca interna|Identificador operativo)(?:(?!</p>).)*?</p>",
    re.I | re.S,
)
# Segments de la ligne source (coordonnées · code interne · profil).
SOURCE_SEGMENTS = [
    re.compile(r"\s*·\s*código interno[^<·]*", re.I),
    re.compile(r"\s*·\s*perfil Canalizador[^<·]*", re.I),
]
RESIDUAL_PATTERNS = [
    ("formal", re.compile(r"\bformal\b", re.I)),
    ("na documento", re.compile(r"na documento", re.I)),
    ("documento com número fiscal", re.compile(r"documento com número fiscal", re.I)),
    ("a porte (", re.compile(r"a porte \(", re.I)),
    ("Marca interna", re.compile(r"Marca interna", re.I)),
    ("Identificador operativo", re.compile(r"Identificador operativo", re.I)),
    ("código interno", re.compile(r"código interno", re.I)),
    ("perfil Canalizador", re.compile(r"perfil Canalizador", re.I)),
]


def iter_pages() -> list[Path]:
    pages: list[Path] = []
    for path in ROOT.rglob("*.html"):
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        pages.append(path)
    return pages


def normalize(html: str) -> str:
    html = PARAGRAPH_JARGON.sub("", html)
    for pattern in SOURCE_SEGMENTS:
        html = pattern.sub("", html)
    html = re.sub(r"(\d)\s*m·", r"\1 m ·", html)
    for pattern, replacement in REPLACEMENTS:
        html = pattern.sub(replacement, html)
    return html


def residuals(html: str) -> list[str]:
    return [name for name, pattern in RESIDUAL_PATTERNS if pattern.search(html)]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="écrit les corrections")
    parser.add_argument("--check", action="store_true", help="échoue si des résidus existent")
    args = parser.parse_args()

    pages = iter_pages()
    changed = 0
    bad: list[tuple[Path, list[str]]] = []
    for path in pages:
        original = path.read_text(encoding="utf-8", errors="ignore")
        updated = normalize(original)
        remaining = residuals(updated)
        if remaining:
            bad.append((path.relative_to(ROOT), remaining))
        if updated != original:
            changed += 1
            if args.apply:
                path.write_text(updated, encoding="utf-8")

    print(f"pages={len(pages)} changed={changed} residual_files={len(bad)}")
    for path, names in bad[:20]:
        print(f"  RESIDUAL {path}: {', '.join(names)}")

    if args.check:
        return 1 if bad else 0
    if not args.apply:
        print("mode lecture seule ; utiliser --apply ou --check")
    return 0


if __name__ == "__main__":
    sys.exit(main())
