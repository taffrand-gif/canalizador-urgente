#!/usr/bin/env python3
"""CU 2026-12-26 — résidus de l'ancien modèle sur pages ville/village CU.

Sources : 20-BUSINESS-FACTS.json (pricing 70/30-100/50 TTC ; warranty
manufacturer_warranty_only, aucune garantie commerciale Norte ; pas de moyen de
paiement documenté -> « MB Way e cartão aceites » retiré, zéro invention).
Remplacements déterministes, texte visible + JSON-LD :
  1. FAQ « Sim, 2 anos garantia e fatura com NIF. MB Way e cartão aceites. »
     -> « Sim, fatura com NIF. Nos equipamentos e peças, a garantia é a do fabricante. »
  2. « preço tabelado » / « preços tabelados » -> « preços publicados »
  3. <li>Trabalho executado com garantia</li> -> supprimé (pas de garantie mão de obra)
  4. canalizador-vale-de-lobo.html JSON-LD description (ancienne grille « Zona
     deslocacao 30 EUR … ») -> wording factuel de la grille canonique.
Usage : python3 scripts/fix_villages_grille_cu_20261226.py --check | --apply
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAQ_OLD = "Sim, 2 anos garantia e fatura com NIF. MB Way e cartão aceites."
FAQ_NEW = "Sim, fatura com NIF. Nos equipamentos e peças, a garantia é a do fabricante."
LOB_OLD = ('"description": "Canalizador em Vale de Lobo (freguesia de Cedaes, Mirandela). '
           'Zona deslocacao 30 EUR, mao de obra 70 EUR/h, orcamento por escrito. '
           'Aldeia a 301 m, 33 dias de geada/ano. Atendimento 24h/7d."')
LOB_NEW = ('"description": "Canalizador em Vale de Lobo (freguesia de Cedães, Mirandela) pela Norte Reparos. '
           'Dias úteis (09h–18h): 70 €/h + deslocação 30 €. À noite, fins de semana e feriados: '
           '100 €/h + deslocação 50 €. Orçamento escrito antes da intervenção. Atendimento 24h/24, 7 dias por semana."')
META_OLD = ('content="Canalizador em Vale de Lobo (freguesia de Cedaes, Mirandela). '
            'Zona deslocacao 30 EUR, mao de obra 70 EUR/h, orcamento por escrito. '
            'Aldeia a 301 m, 33 dias de geada/ano. Atendimento 24h/7d."')
META_NEW = 'content="Canalizador em Vale de Lobo (Cedães, Mirandela) pela Norte Reparos. Dias úteis 70 €/h + 30 € deslocação; noite, fim de semana e feriados 100 €/h + 50 €."'
RULES = [
    (re.compile(re.escape(FAQ_OLD)), FAQ_NEW, "faq_garantia"),
    (re.compile(r"preços tabelados", re.I), "preços publicados", "tabelado_plur"),
    (re.compile(r"preço tabelado", re.I), "preços publicados", "tabelado_sing"),
    (re.compile(r"\s*<li>Trabalho executado com garantia</li>"), "", "li_trabalho_garantia"),
    (re.compile(re.escape(LOB_OLD)), LOB_NEW, "lobo_jsonld"),
    (re.compile(re.escape(META_OLD)), META_NEW, "lobo_meta"),
]


def fix(raw):
    counts = {}
    for rx, rep, name in RULES:
        raw, n = rx.subn(rep, raw)
        if n:
            counts[name] = n
    return raw, counts


def residual(raw):
    return {
        "2 anos garantia": len(re.findall(r"2 anos garantia", raw, re.I)),
        "tabelado": len(re.findall(r"tabelado", raw, re.I)),
        "trabalho com garantia": len(re.findall(r"Trabalho executado com garantia", raw)),
        "zona deslocacao": len(re.findall(r"Zona deslocacao", raw)),
        "cartao aceites": len(re.findall(r"MB Way e cartão aceites", raw)),
    }


def population():
    out = []
    for p in sorted(list(ROOT.glob("*.html")) + list(ROOT.glob("concelhos/*.html"))):
        raw = p.read_text(encoding="utf-8")
        if residual(raw) and any(v for v in residual(raw).values()):
            out.append((p, raw))
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("--check", "--apply"):
        print("usage: --check | --apply")
        return 2
    apply = sys.argv[1] == "--apply"
    writes = []
    tot = {}
    for p, raw in population():
        new, c = fix(raw)
        r = residual(new)
        # Résidus tolérés : pages noindex avec ancien texte sans accents (liste manuelle).
        bad = {k: v for k, v in r.items() if v}
        if bad:
            print("  RESIDU", p.relative_to(ROOT), bad)
        for k, v in c.items():
            tot[k] = tot.get(k, 0) + v
        writes.append((p, new))
    print(f"changed_pages={len(writes)} replacements={tot} apply={apply}")
    if apply:
        for p, new in writes:
            p.write_text(new, encoding="utf-8", newline="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
