#!/usr/bin/env python3
"""Injecte la carte de maillage (data/hub-maillage.json) dans les hubs concelho statiques.

usage: python3 scripts/inject_hub_maillage.py [--check]

- concelhos/{slug}.html (indexable, avec <main>) : bloc « Serviços e localidades » = toutes les URLs du sitemap rattachées au concelho.
- concelhos/index.html  : concelhos sans page hub + groupes thématiques (urgências, guias, blog, outras).
Le bloc est placé entre <!-- maillage:start --> et <!-- maillage:end -->, avant </main>. Idempotent.
data/hub-maillage.json est produit par ~/agents/maillage/gen_hub.py à partir des sitemaps servis.
--check : sortie 1 si un fichier changerait.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HUB = json.loads((ROOT / "data" / "hub-maillage.json").read_text(encoding="utf-8"))
START, END = "<!-- maillage:start -->", "<!-- maillage:end -->"
BLOCK_RX = re.compile(re.escape(START) + r".*?" + re.escape(END) + r"\n?", re.S)


def links(items, skip=()):
    return " · ".join(f'<a href="{html.escape(l["href"])}">{html.escape(l["text"])}</a>' for l in items if l["href"] not in skip)


def inject(path, body):
    s = path.read_text(encoding="utf-8")
    new = BLOCK_RX.sub("", s)
    assert new.count("</main>") == 1, f"{path}: </main> attendu une fois"
    new = new.replace("</main>", f"{START}\n{body}\n{END}\n</main>", 1)
    return s, new


changes = {}
index_parts = []
for d in HUB["districts"]:
    rows = []
    for c in d["concelhos"]:
        page = ROOT / "concelhos" / f"{c['slug']}.html"
        own = f"/concelhos/{c['slug']}"
        src = page.read_text(encoding="utf-8") if page.is_file() else ""
        if "</main>" in src and "noindex" not in src.split("</head>")[0]:
            body = f"<h2>Serviços e localidades no concelho de {html.escape(c['name'])}</h2>\n<p>{links(c['links'], skip=(own,))}</p>"
            if any(l["href"] != own for l in c["links"]):
                changes[page] = inject(page, body)
            rows.append(f'<a href="{own}">{html.escape(c["name"])}</a>')
        else:
            rows.append(f"{html.escape(c['name'])} : {links(c['links'])}")
    index_parts.append(f"<h3>Distrito de {html.escape(d['name'])}</h3>\n<p>{' · '.join(rows)}</p>")
for g in HUB["groups"]:
    index_parts.append(f"<h3>{html.escape(g['title'])}</h3>\n<p>{links(g['links'])}</p>")
idx = ROOT / "concelhos" / "index.html"
changes[idx] = inject(idx, "<h2>Todas as páginas por distrito e concelho</h2>\n" + "\n".join(index_parts))

dirty = [p for p, (old, new) in changes.items() if old != new]
if "--check" in sys.argv:
    print(f"CHECK fichiers_a_changer={len(dirty)}")
    sys.exit(1 if dirty else 0)
for p in dirty:
    p.write_text(changes[p][1], encoding="utf-8")
print(f"WROTE {len(dirty)} fichiers ; liens={HUB['count']}")
