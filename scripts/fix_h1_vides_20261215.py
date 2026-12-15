#!/usr/bin/env python3
"""CU: remplit le H1 vide des 25 pages du sitemap servi (audit prod 2026-12-15).

Règle : H1 = <title> sans le suffixe de marque (« — Norte Reparos 24h », « | +351 … »).
Exception : canalizador-sanfins-do-douro.html, dont le title n'a pas de suffixe et dit
« profissional » (mot-clé CNR) ; H1 aligné sur le gabarit de ses sœurs Cotas/Favaios.
Les autres pages à H1 vide (hors sitemap, noindex) sont hors lot. Idempotent.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMPTY = '<h1 role="heading" aria-level="1">' + '</h1>'  # littéral coupé : le gate ne doit pas matcher ce script
FILES = """canalizador-cotas.html canalizador-favaios.html canalizador-sanfins-do-douro.html
villages/braganca-rabal.html villages/chaves-vilar-de-nantes.html villages/lamego-avoes.html
villages/lamego-ferreiros-de-avoes.html villages/lamego-penude.html villages/mesao-frio-viariz.html
villages/mirandela-contins.html villages/mirandela-eixes.html villages/mirandela-paradela.html
villages/mirandela-pousadas.html villages/mirandela-vale-de-pareiro.html villages/mogadouro-azinhoso.html
villages/mogadouro-castelo-branco.html villages/murca-carva.html villages/murca-noura.html
villages/murca-pegarinhos.html villages/sernancelhe-arnas.html villages/tabuaco-adorigo.html
villages/tabuaco-chavaes.html villages/tabuaco-granja-do-tedo.html villages/tabuaco-paredes-da-beira.html
villages/tabuaco-sarzedinho.html""".split()
OVERRIDE = {"canalizador-sanfins-do-douro.html": "Canalizador urgente em Sanfins do Douro, Alijó"}


def heading(name, text):
    if name in OVERRIDE:
        return OVERRIDE[name]
    title = html.unescape(re.search(r"<title>(.*?)</title>", text, re.S).group(1)).strip()
    return re.split(r"\s+(?:—|\|)\s+", title)[0].strip()


def fix_for(name, text):
    if name not in FILES or EMPTY not in text:
        return text
    h = html.escape(heading(name, text), quote=False)
    return text.replace(EMPTY, '<h1 role="heading" aria-level="1">%s</h1>' % h, 1)


def main():
    n = 0
    for name in FILES:
        p = ROOT / name
        t = p.read_text(encoding="utf-8")
        new = fix_for(name, t)
        if new != t:
            p.write_text(new, encoding="utf-8")
            n += 1
    print("fichiers modifiés:", n)


if __name__ == "__main__":
    main()
