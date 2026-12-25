#!/usr/bin/env python3
"""CU 2026-12-25 — titles/meta/H1 des 13 pages legacy indexables « Preços Fixos ».

Population : canalizador-{slug}.html présentes dans sitemap.xml, sans noindex, title
legacy « ... sob orçamento por escrito ». Wording prix lu dans 20-BUSINESS-FACTS.json
(pricing). Idempotent : un 2e passage ne modifie rien.
Usage : python3 scripts/fix_titles_cu_20261225.py [--apply]
"""
import html as H
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FACTS = Path.home() / "work" / "Sites" / "_governance" / "20-BUSINESS-FACTS.json"
LEGACY = "sob orçamento por escrito"

# slug -> (nom affiché, nature)
PAGES = {
    "mondim-de-basto": ("Mondim de Basto", "ville"),
    "armamar": ("Armamar", "ville"),
    "carrazeda-de-ansiaes": ("Carrazeda de Ansiães", "ville"),
    "freixo-de-espada-a-cinta": ("Freixo de Espada à Cinta", "ville"),
    "alijo": ("Alijó", "ville"),
    "valpacos": ("Valpaços", "ville"),
    "boticas": ("Boticas", "ville"),
    "murca": ("Murça", "ville"),
    "montalegre": ("Montalegre", "ville"),
    "vila-pouca-de-aguiar": ("Vila Pouca de Aguiar", "ville"),
    "ribeira-de-pena": ("Ribeira de Pena", "ville"),
    "desentupimento-mondim-de-basto": ("Mondim de Basto", "desentupimento"),
    "distrito-de-vila-real": ("no distrito de Vila Real", "distrito"),
}


def fail(msg):
    print("STOP:", msg)
    sys.exit(1)


def pricing():
    if not FACTS.exists():
        fail(f"source prix absente : {FACTS}")
    p = json.loads(FACTS.read_text())["pricing"]
    w, nw = p["weekday_day"], p["night_weekend_holiday"]
    assert p["amounts_include_vat"] and p["started_hour_is_due"]
    return w["labor_eur_per_hour"], w["travel_eur"], nw["labor_eur_per_hour"], nw["travel_eur"]


def texts(kind, n, pr):
    dl, tl, dn, tn = pr
    lead = "Desentupimento em " if kind == "desentupimento" else ("Canalizador " if kind == "distrito" else "Canalizador em ")
    lead += n
    short = f"{lead} · Norte Reparos"
    title = f"{lead} · 24h/7 dias | Norte Reparos"
    if len(title) > 65:
        title = short
    desc = (f"{lead}: dia {dl} €/h + {tl} € de deslocação; noite, fim de semana e feriados {dn} €/h + {tn} €. "
            f"IVA incluído, orçamento por escrito. 928 484 451.")
    if len(desc) > 160:
        desc = (f"{lead}: orçamento por escrito, IVA incluído. Dia {dl} €/h + {tl} €, noite e "
                f"fim de semana {dn} €/h + {tn} €. 928 484 451.")
    ogd = f"{lead}. Orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura. 24h/7 dias."
    t = dict(title=title, desc=desc, ogt=title, ogd=ogd, twt=title, twd=ogd, h1=short)
    assert len(t["title"]) <= 65 and len(t["desc"]) <= 160, t
    return t


def set_meta(html, pattern, value, name, grp=1):
    """Remplace le groupe grp d'une balise unique ; renvoie (html, 1 si changé)."""
    found = re.findall(pattern, html)
    if len(found) != 1:
        fail(f"{name}: {len(found)} occurrence(s)")
    ev = H.escape(value, quote=True)
    cur = found[0] if isinstance(found[0], str) else found[0][grp - 1]
    if cur == ev:
        return html, 0
    return re.sub(pattern, lambda m: m.group(0).replace(m.group(grp), ev, 1), html), 1


def patch(html, t):
    n = 0
    if not re.search(r"<title>([^<]*)</title>", html):
        fail("title introuvable")
    cur = re.search(r"<title>([^<]*)</title>", html).group(1)
    if cur != t["title"] and LEGACY not in cur and "Norte Reparos" not in cur:
        fail(f"title inattendu : {cur}")
    html, k = set_meta(html, r"<title>([^<]*)</title>", t["title"], "title")
    n += k
    specs = [
        (r'<meta name="description" content="([^"]*)">', t["desc"], 1),
        (r'<meta property="og:title" content="([^"]*)">', t["ogt"], 1),
        (r'<meta property="og:description" content="([^"]*)">', t["ogd"], 1),
        (r'<meta name="twitter:title" content="([^"]*)">', t["twt"], 1),
        (r'<meta name="twitter:description" content="([^"]*)">', t["twd"], 1),
        (r'(<h1[^>]*>)([^<]*)(</h1>)', t["h1"], 2),
    ]
    for pat, val, grp in specs:
        html, k = set_meta(html, pat, val, pat[:40], grp)
        n += k
    if LEGACY in re.search(r"<title>([^<]*)</title>", html).group(1):
        fail("title legacy restant")
    return html, n


def main():
    apply = "--apply" in sys.argv
    pr = pricing()
    changed = []
    for slug, (n, kind) in PAGES.items():
        f = ROOT / f"canalizador-{slug}.html"
        if not f.exists():
            fail(f"page absente : {f.name}")
        html = f.read_text()
        if "noindex" in (re.search(r'<meta name="robots" content="([^"]+)"', html) or [0, ""])[1]:
            fail(f"{f.name} est noindex : hors population")
        new, k = patch(html, texts(kind, n, pr))
        if k:
            changed.append(f.name)
            if apply:
                f.write_text(new)
    print(f"pages modifiées : {len(changed)} (apply={apply})")
    for c in changed:
        print(" ", c)


if __name__ == "__main__":
    main()
