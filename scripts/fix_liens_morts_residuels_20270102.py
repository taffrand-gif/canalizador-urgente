#!/usr/bin/env python3
"""CU — liens internes morts résiduels (2027-01-02, après suppression d'indice-a-z).

Repoints d'abord les coquilles connues (REPOINT), puis retire les liens <a> vers une
cible non-200 (texte conservé), sur la population servie (scripts/ci/check_links.py).
Les cibles espagnoles n'ont pas de page : le lien part, le texte reste.

Usage :
  fix_liens_morts_residuels_20270102.py [--check]
  --check : n'écrit rien ; exit 0 si aucun lien mort résiduel.
"""
import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("check_links", REPO / "scripts/ci/check_links.py")
cl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cl)

# Coquilles repointées vers la page réelle (forme conservée : absolue ou relative).
REPOINT = {
    "https://canalizador-urgente.pt/distritos/bragana.html": "https://canalizador-urgente.pt/distritos/braganca.html",
    "/distritos/bragana.html": "/distritos/braganca.html",
    "https://canalizador-urgente.pt/distritos/bragana": "https://canalizador-urgente.pt/distritos/braganca",
    "/distritos/bragana": "/distritos/braganca",
}
A_RX = re.compile(r'<a\b[^>]*?\bhref="([^"]+)"[^>]*>(.*?)</a>', re.S | re.I)


def main(argv):
    check = "--check" in argv
    issues, counters = cl.broken_links(str(REPO))
    dead = {(p, t) for p, _, t, _ in issues}
    if not dead:
        print(f"fix_liens_morts: 0 lien mort résiduel ({counters['pages']} pages, {counters['liens']} liens)")
        return 0
    if check:
        for p, _, t, c in issues:
            print(f"  MORT {p} -> {t} ({c})")
        print(f"fix_liens_morts: {len(issues)} lien(s) mort(s) résiduel(s) — exit 1")
        return 1
    touched, repointed, removed = 0, 0, 0
    for rel in sorted({p for p, _ in dead}):
        path = REPO / rel
        text = path.read_text(encoding="utf-8")
        cur = cl.page_url(rel)

        def fix(m):
            nonlocal repointed, removed
            href, inner = m.group(1), m.group(2)
            t = cl.norm(href, cur)
            if t is None or (rel, t) not in dead:
                return m.group(0)
            if href in REPOINT:
                repointed += 1
                return m.group(0).replace(f'href="{href}"', f'href="{REPOINT[href]}"', 1)
            removed += 1
            return inner

        new = A_RX.sub(fix, text)
        if new != text:
            path.write_text(new, encoding="utf-8")
            touched += 1
    after, _ = cl.broken_links(str(REPO))
    print(f"fix_liens_morts: {touched} fichier(s), {repointed} repoint(s), {removed} lien(s) retiré(s) "
          f"-> résiduel {len(after)}")
    return 0 if not after else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
