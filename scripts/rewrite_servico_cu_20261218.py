#!/usr/bin/env python3
"""Lot service x localidade CU (2026-12-18, option A): rewrite the indexable canalizador-<servico>-<local> pages.

GO Filipe 2026-12-18 « go option A ». Same model as the CU village lot (#641): the ENR freguesias.ts
decides the concelho (homonym, unknown name, 125-135 km band and indexable twins are left out).
Data: scripts/servico_cu_data_20261218.json. Prices come from _governance/20-BUSINESS-FACTS.json
(pricing). No delay, no free offer, no base, no distance. Idempotent: body between cidade markers,
JSON-LD between cidade-ld markers.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

DATA = Path(__file__).with_name("servico_cu_data_20261218.json")
START, END = "<!-- cidade:start -->", "<!-- cidade:end -->"
LD_START, LD_END = "<!-- cidade-ld:start -->", "<!-- cidade-ld:end -->"
SITE = "https://canalizador-urgente.pt"
TEL = "+351928484451"
OR = "#0a4d68"
RGPD_UI = "<!-- RGPD — Bandeau UI"

PRECO = ("70 €/hora + 30 € de deslocação em dias úteis (9h–18h); "
         "100 €/hora + 50 € de deslocação à noite, aos fins de semana e feriados (valores com IVA)")
ORC = "orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura"
JANELA = "A janela de chegada é confirmada por telefone e depende da situação operacional."

PROB = [
    ("/desentupir-sanita", "Sanita entupida",
     "A água sobe e não escoa: desobstruímos a sanita e verificamos a ligação ao esgoto."),
    ("/desentupir-canos", "Canos e lava-loiça entupidos",
     "Lava-loiça, banheira ou ralo que não escoa: localizamos o ponto entupido e desobstruímos."),
    ("/desentupimento-esgoto", "Esgoto entupido",
     "Mau cheiro ou água a voltar pelos ralos: desobstrução do esgoto conforme o diagnóstico."),
    ("/esquentador-avaria", "Esquentador avariado",
     "Sem água quente ou esquentador que não acende: intervenções em esquentadores elétricos e a gás."),
    ("/como-detetar-fuga-agua", "Fuga de água",
     "Mancha de humidade, contador que gira ou cano a pingar: feche a torneira de segurança e ligue-nos."),
]

# Per service: H1/title label, lead sentence, the problem card shown first, FAQ (question, answer).
SV = {
    "urgente": dict(t="Canalizador Urgente", h="Canalizador urgente em {n}", lead=None, first=None, faq=None),
    "desentupimento": dict(t="Desentupimento", h="Desentupimento em {n}",
        lead="Sanita, lava-loiça, ralo ou esgoto entupido em {w}: desobstrução conforme o diagnóstico.",
        first=0, faq=("O que fazer quando a sanita ou o esgoto entope?",
        "Não volte a usar a sanita ou o lava-loiça e não misture produtos químicos. Ligue-nos ou envie fotos por WhatsApp: "
        "o método de desobstrução depende do diagnóstico no local.")),
    "fuga-agua": dict(t="Fuga de Água", h="Fuga de água em {n}",
        lead="Mancha de humidade, contador que não para ou cano a pingar em {w}: localizamos a fuga antes de abrir paredes.",
        first=4, faq=("Como sei se tenho uma fuga de água?",
        "Feche todas as torneiras e observe o contador: se continuar a rodar, há uma fuga. Feche a torneira de segurança "
        "e ligue-nos. Manchas de humidade e aumento da fatura da água também são sinais.")),
    "esquentador": dict(t="Esquentador Avariado", h="Esquentador avariado em {n}",
        lead="Sem água quente ou esquentador que não acende em {w}: intervenções em esquentadores elétricos e a gás.",
        first=3, faq=("O esquentador não acende: o que posso verificar?",
        "Confirme que a torneira de gás ou a alimentação elétrica estão ligadas e que as pilhas (se existirem) não estão gastas. "
        "Se sentir cheiro a gás, não acione interruptores, abra as janelas e saia de casa.")),
    "autoclismo": dict(t="Autoclismo Avariado", h="Autoclismo avariado em {n}",
        lead="Autoclismo que não para de correr, não enche ou pinga em {w}: reparação ou substituição do mecanismo.",
        first=0, faq=("O autoclismo não para de correr: é urgente?",
        "Gasta água continuamente e aumenta a fatura. Pode fechar a torneira de corte do autoclismo enquanto espera. "
        "Reparamos ou substituímos o mecanismo; o material é orçamentado à parte.")),
    "torneira": dict(t="Torneira a Pingar", h="Torneira a pingar em {n}",
        lead="Torneira a pingar, misturadora com fuga ou torneira partida em {w}: reparação ou substituição.",
        first=4, faq=("Vale a pena reparar ou substituir a torneira?",
        "Depende do estado da torneira e da disponibilidade das peças. Damos a indicação no local e o orçamento por escrito "
        "antes de qualquer intervenção.")),
    "pressao-agua": dict(t="Falta de Pressão de Água", h="Falta de pressão de água em {n}",
        lead="Pouca pressão numa torneira ou em toda a casa em {w}: procuramos a causa (fuga, calcário, válvula ou redutor).",
        first=4, faq=("Porque tenho pouca pressão de água?",
        "Se o problema é só numa torneira, o filtro pode estar com calcário. Se é em toda a casa, verifique se a torneira "
        "de segurança está totalmente aberta e se não há fuga no contador. Se persistir, ligue-nos.")),
    "canalizacao-nova": dict(t="Canalização Nova", h="Canalização nova em {n}",
        lead="Substituição de tubagens antigas ou nova canalização em {w}: trabalho sob orçamento por escrito.",
        first=4, faq=("Quanto custa uma canalização nova?",
        "Depende da casa e do material: é sempre sob orçamento por escrito, depois de vermos o local. "
        "A mão de obra segue a grelha horária publicada.")),
}
SVN = {"urgente": "Canalizador urgente", "desentupimento": "Desentupimento", "fuga-agua": "Fuga de água",
       "esquentador": "Esquentador avariado", "autoclismo": "Autoclismo avariado", "torneira": "Torneira a pingar",
       "pressao-agua": "Falta de pressão de água", "canalizacao-nova": "Canalização nova"}

CARD = "background:#fff;padding:18px;border-radius:8px;border:1px solid #eee"
LINK = f"color:{OR};font-weight:bold;text-decoration:none"
SEC = "max-width:920px;margin:30px auto;padding:0 20px"
BTN = ("display:inline-block;padding:14px 26px;border-radius:50px;font-size:17px;"
       "font-weight:bold;text-decoration:none;margin:8px;color:#fff;white-space:nowrap")


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def where(c):
    return f"{c['name']} (concelho de {c['cname']})" if c["cname"] else c["name"]


def faq(c):
    n = c["name"]
    fr = [x[1] for x in c["freg"]][:6]
    cn = c["cname"] or (c["conc_name"] if c["conc_name"] != n else None)
    if fr and cn:
        lst = f"{', '.join(fr[:-1])} ou {fr[-1]}" if len(fr) > 1 else fr[0]
        a3 = f"Sim. Além de {n}, intervimos noutras localidades do concelho de {cn}, como {lst}, com a mesma tarifa de deslocação."
    elif cn:
        a3 = f"Sim. Além de {n}, intervimos nas outras localidades do concelho de {cn}, com a mesma tarifa de deslocação."
    else:
        a3 = (f"Sim. Intervimos em {n} e nas localidades vizinhas. A disponibilidade é confirmada conforme "
              "a localização e a situação operacional.")
    s = SV[c["svc"]]
    first = [s["faq"]] if s["faq"] else []
    return first + [
        (f"Quanto custa uma urgência de canalização em {n}?",
         f"Aplicamos a mesma grelha em toda a região: {PRECO}. Cada hora iniciada é devida e o material "
         "é orçamentado à parte. Fazemos sempre " + ORC + "."),
        (f"Atendem à noite e ao fim de semana em {n}?",
         "Sim. O atendimento telefónico funciona 24h/24, 7 dias por semana, incluindo feriados. "
         "À noite, aos fins de semana e feriados aplica-se 100 €/hora + 50 € de deslocação. " + JANELA),
        ("Também vêm às localidades à volta?", a3),
        ("O que devo fazer enquanto espero pelo canalizador?",
         "Feche a torneira de segurança da casa (normalmente junto ao contador). Se a água chega a tomadas "
         "ou aparelhos, desligue a eletricidade no quadro. Não use a sanita ou o lava-loiça entupidos. "
         "Tire fotos da fuga ou do entupimento: ajudam no diagnóstico."),
        ("Que garantia e documentos recebo?",
         "Os equipamentos e peças têm a garantia do fabricante. A fatura é emitida com NIF."),
    ]


def body(c):
    n = c["name"]
    wa = "https://wa.me/351928484451?text=" + quote(f"Olá, preciso de um canalizador em {n}: {SVN[c['svc']].lower()}.", safe="")
    btns = (f'<a href="tel:{TEL}" style="{BTN};background:{OR}">📞 Ligar 928 484 451</a>\n'
            f'<a href="{wa}" style="{BTN};background:#15803d">💬 WhatsApp com fotos</a>')
    s = SV[c["svc"]]
    order = PROB if s["first"] is None else [PROB[s["first"]]] + [x for i, x in enumerate(PROB) if i != s["first"]]
    cards = "\n".join(
        f'<div style="{CARD}"><h3 style="margin:0 0 8px"><a href="{h}" style="{LINK}">{t}</a></h3>'
        f'<p style="margin:0;line-height:1.55">{d}</p></div>' for h, t, d in order)
    sec = []
    if c["sib"]:
        sec.append(f"""<section style="{SEC}">
<h2 style="color:{OR}">Outros serviços em {n}</h2>
<p style="line-height:1.9">""" + " · ".join(
            f'<a href="{h}" style="color:{OR};text-decoration:none">{SVN[k]} em {n}</a>' for h, k in c["sib"]) + """</p>
</section>""")
    cn = c["cname"] or (c["conc_name"] if c["conc_name"] != n else None)
    if c["freg"] or c["concelho"]:
        inner = []
        if c["freg"]:
            inner.append('<p style="line-height:1.9">' + " · ".join(
                f'<a href="{h}" style="color:{OR};text-decoration:none">Canalizador em {x}</a>'
                for h, x in c["freg"]) + "</p>")
        if c["concelho"]:
            inner.append(f'<p><a href="{c["concelho"]}" style="{LINK}">Canalizador no concelho de {c["conc_name"]}</a></p>')
        sec.append(f"""<section style="{SEC}">
<h2 style="color:{OR}">{"Outras localidades do concelho de " + cn if cn else "Localidades do concelho de " + n}</h2>
{chr(10).join(inner)}
</section>""")
    faqs = "\n".join(
        f'<details style="margin:10px 0;padding:15px;border:1px solid #ddd;border-radius:8px;background:#fafafa">'
        f'<summary style="font-weight:bold;cursor:pointer;color:{OR}">{q}</summary>'
        f'<p style="margin-top:10px;line-height:1.6">{a}</p></details>' for q, a in faq(c))
    extra = "\n".join(sec)
    return f"""{START}
<div style="background:{OR};color:#fff;padding:12px 20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
<a href="/" style="color:#fff;font-weight:bold;text-decoration:none">💧 Norte Reparos — Canalizador Urgente</a>
<a href="tel:{TEL}" style="color:#fff;font-weight:bold;text-decoration:none">📞 928 484 451</a>
</div>
<nav aria-label="Breadcrumb" style="max-width:920px;margin:12px auto 0;padding:0 20px;font-size:.85rem;color:#666"><a href="/" style="color:#666">Início</a> › {s["h"].format(n=n)}</nav>
<header style="max-width:920px;margin:0 auto;padding:10px 20px 0">
<div class="cu-bandeau{" cu-bandeau--" + c["svc"] if c["svc"] in ("desentupimento", "canalizacao-nova", "fuga-agua", "esquentador", "pressao-agua", "autoclismo") else ""}" aria-hidden="true"></div>
<h1 style="margin:10px 0 6px">{s["h"].format(n=n)}</h1>
<p style="margin:0;font-size:1.05rem">{(s["lead"] or "Sanita ou cano entupido, fuga de água ou esquentador avariado em {w}.").format(w=where(c))} Atendimento telefónico 24h/24, 7 dias por semana.</p>
</header>
<main>
<section style="background:{OR}10;border:2px solid {OR};border-radius:12px;padding:25px;margin:30px auto;max-width:920px">
<p style="font-size:17px;line-height:1.6;margin:0">A nossa equipa de canalizadores trata urgências de canalização em {n} e nas localidades vizinhas. Preços: {PRECO}. Cada hora iniciada é devida. Fazemos sempre {ORC}. {JANELA}</p>
<p style="margin:15px 0 0;text-align:center">
{btns}
</p>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">{"Urgências que tratamos em " + n if s["first"] is None else "Também tratamos em " + n}</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px">
{cards}
</div>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">Antes de chegarmos: segurança primeiro</h2>
<ul style="line-height:1.8">
<li>Fuga de água: feche a torneira de segurança da casa.</li>
<li>Se a água chega a tomadas ou aparelhos, desligue a eletricidade no quadro.</li>
<li>Entupimento: não volte a usar a sanita ou o lava-loiça até à desobstrução.</li>
<li>Cheiro a gás: não acione interruptores, abra as janelas e saia de casa.</li>
</ul>
</section>
{extra}
<section style="{SEC}">
<h2 style="color:{OR}">Como funciona</h2>
<ol style="line-height:1.8">
<li>Ligue para o 928 484 451 ou envie fotos por WhatsApp.</li>
<li>Descreva o problema: confirmamos por telefone a janela de chegada e a tarifa aplicável.</li>
<li>No local, recebe o orçamento por escrito antes de qualquer intervenção.</li>
<li>No fim, recebe a fatura com NIF.</li>
</ol>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">Perguntas frequentes — {s["h"].format(n=n)[0].lower() + s["h"].format(n=n)[1:]}</h2>
{faqs}
</section>
<section style="background:{OR}15;border:2px solid {OR};padding:30px;border-radius:12px;margin:30px auto;max-width:920px;text-align:center">
<h2 style="color:{OR};margin-top:0">{s["h"].format(n=n)}?</h2>
<p>Atendimento telefónico 24h/24, 7 dias por semana. {ORC[0].upper() + ORC[1:]}.</p>
{btns}
</section>
</main>
{END}"""


def ld(c):
    n = c["name"]
    url = f"{SITE}{c['page']}"
    area = {"@type": "Place", "name": f"{n}, concelho de {c['cname']}" if c["cname"] else n}
    biz = {"@context": "https://schema.org", "@type": "Plumber", "name": "Norte Reparos — Canalizador Urgente",
           "url": url, "telephone": TEL, "areaServed": area, "priceRange": "€€",
           "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                          "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
                                                        "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}]}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": SV[c["svc"]]["h"].format(n=n), "item": url}]}
    fq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq(c)]}
    return LD_START + "\n" + "\n".join(
        '<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "</script>"
        for x in (biz, bc, fq)) + "\n" + LD_END


LD_RE = re.compile(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>\s*', re.S)


def fix(h, c):
    n = c["name"]
    s = SV[c["svc"]]
    title = f"{s['t']} em {n} · 24h/7 dias | Norte Reparos"
    desc = (f"{s['h'].format(n=n)}: " + ("entupimentos, fugas de água, esquentadores. " if s["lead"] is None else "canalizador 24h/7 dias. ") +
            "70 €/h + 30 € deslocação (dias úteis). Orçamento por escrito. 928 484 451.")
    if START in h:
        h = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: body(c), h, count=1, flags=re.S)
    else:
        b = re.search(r"<body[^>]*>", h)
        if h.count("</main>") == 1:
            e = h.find("</main>")
            tail = h[e + len("</main>"):]
        else:
            # No <main>: stop before the footer / sticky-mobile.js / RGPD banner, whichever comes first,
            # so the footer and the scripts after the body are kept.
            cands = [i for i in (h.find("<footer"), h.find('<script src="/sticky-mobile.js"'), h.find(RGPD_UI)) if i > 0]
            e = min(cands) if cands else -1
            tail = "\n" + h[e:]
        if not b or e < b.end() or h.count("</main>") > 1:
            raise SystemExit("anchor <body>..</main>|RGPD not found: " + c["page"])
        h = h[:b.end()] + "\n" + body(c) + tail
    # JSON-LD: rebuild the page blocks (CU pages carry no @graph block).
    if LD_START in h:
        h = re.sub(re.escape(LD_START) + r".*?" + re.escape(LD_END), lambda m: ld(c), h, count=1, flags=re.S)
    else:
        head_end = h.index("</head>")
        head, rest = h[:head_end], h[head_end:]
        head = LD_RE.sub(lambda m: m.group(0) if '"@graph"' in m.group(1) else "", head)
        h = head + ld(c) + "\n" + rest
    h = re.sub(r"<title>[^<]*</title>", lambda m: f"<title>{title}</title>", h, count=1)
    for attr, key, val in (("name", "description", desc), ("property", "og:title", title),
                           ("property", "og:description", desc), ("name", "twitter:title", title),
                           ("name", "twitter:description", desc)):
        h = re.sub(rf'(<meta {attr}="{key}" content=")[^"]*', lambda m: m.group(1) + val, h, count=1)
    return h


def fix_for(name, text, _data=None):
    """Interface for lot_manifest.py: name = repo-relative path."""
    data = _data or load()
    for c in data.values():
        if name == c["page"].lstrip("/") + ".html":
            return fix(text, c)
    return text


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    data = load()
    changed = 0
    for c in data.values():
        rel = c["page"].lstrip("/") + ".html"
        p = root / rel
        old = p.read_text(encoding="utf-8")
        new = fix_for(rel, old, data)
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"changed {changed}/{len(data)}")


if __name__ == "__main__":
    main()
