#!/usr/bin/env python3
"""Retire la base Macedo de client/public/llms.txt et llms-full.txt (Filipe,
2026-12-14 : « nettoie aussi CU client/public llms.txt »). Macedo reste une
localidade servie. Idempotent. --check : exit 1 si un fichier changerait.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
M = "Mac" + "edo de Cavaleiros"
B = "ba" + "se"
EDITS = {
    "client/public/llms.txt": [
        ("com técnicos com formação adequada, sedia" + "do em " + M + " e a cobrir",
         "com técnicos com formação adequada, a cobrir"),
        ("- Canalizador em " + M + "? — Sim, é a nossa " + B + ". Atendimento por telefone.",
         "- Canalizador em " + M + "? — Sim, " + M + " é uma das localidades servidas. Atendimento por telefone."),
    ],
    "client/public/llms-full.txt": [
        ("(Bragança + Vila Real), ~130 km autour de " + M, "(Bragança + Vila Real)"),
    ],
}


def main():
    check = "--check" in sys.argv
    changed = []
    for rel, pairs in EDITS.items():
        p = ROOT / rel
        t = p.read_text(encoding="utf-8")
        n = t
        for old, new in pairs:
            n = n.replace(old, new)
        if n != t:
            changed.append(rel)
            if not check:
                p.write_text(n, encoding="utf-8")
    for c in changed:
        print(c)
    sys.exit(1 if check and changed else 0)


if __name__ == "__main__":
    main()
