#!/usr/bin/env python3
"""Lot P1 concurrents (GO Filipe 2026-12-25 16:25) : pages problema x ville CU.

Dérivées du gabarit service parent (canalizador-<svc>-<ville>.html, généré par
scripts/rewrite_servico_cu_20261218.py + scripts/servico_cu_data_20261218.json).
Prix lus dans _governance/20-BUSINESS-FACTS.json (jamais hardcodés).
Conformité 30-CONTENT : pas de délai chiffré, pas de garantie, pas de zone/distance,
pas d'avis, pas de freguesia inventée, JSON-LD sans adresse postale ni prix.

Usage :
  python3 scripts/gen_problema_cu_20261225.py            # dry-run (rapport)
  python3 scripts/gen_problema_cu_20261225.py --apply    # écrit pages + sitemap + lien parent
  --only sanita-entupida:macedo-de-cavaleiros
"""
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "scripts" / "servico_cu_data_20261218.json"
FACTS = Path.home() / "work" / "Sites" / "_governance" / "20-BUSINESS-FACTS.json"
SITE = "https://canalizador-urgente.pt"
TEL = "+351928484451"
OR = "#0a4d68"
SEC = "max-width:920px;margin:30px auto;padding:0 20px"
BTN = ("display:inline-block;padding:14px 26px;border-radius:50px;font-size:17px;font-weight:bold;"
       "text-decoration:none;margin:8px;color:#fff;white-space:nowrap")
CARD = "border:1px solid #eee;border-radius:10px;padding:16px;background:#fff"
BS, BE = "<!-- cidade:start -->", "<!-- cidade:end -->"
SERVICE_TYPE = {"sanita-entupida": "Desentupimento de sanita", "cano-rebentado": "Reparação de cano rebentado"}

# GO Filipe 2026-12-25 16:32 (prototype PR #677 validé) : batch 2 problèmes x 6 villes cœur.
JOBS = [(pb, v) for v in ['macedo-de-cavaleiros', 'braganca', 'mirandela', 'chaves', 'vila-real', 'mogadouro'] for pb in ("sanita-entupida", "cano-rebentado")]

PB = {
    "sanita-entupida": dict(
        svc="desentupimento", svc_t="Desentupimento", nat="/desentupir-sanita", h2c="Porque é que a sanita entope em {n}?",
        h1="Sanita entupida em {n}", title="Sanita Entupida em {n} · Desentupimento 24h/7 | Norte Reparos", title_short="Sanita Entupida em {n} | Norte Reparos",
        desc="Sanita entupida em {n}: a água sobe e não escoa. Desobstrução com orçamento por escrito antes da intervenção. 928 484 451, 24h/7 dias.",
        wa="preciso de desentupir uma sanita entupida",
        lead="A sanita não escoa, a água sobe e volta ao ralo em {w}? Desobstruímos a sanita e verificamos a ligação ao esgoto. "
             "Atendimento telefónico 24h/24, 7 dias por semana.",
        immed=[
            "Deixe de usar a sanita e não descarregue mais vezes: o transbordo pode danificar o chão e as paredes.",
            "Não misture produtos químicos (desentupidores, soda cáustica, lixívia): o resultado depende do diagnóstico e a mistura pode agravar a obstrução.",
            "Se a água continuar a subir, feche a torneira de segurança da casa.",
            "Se a água chegar a tomadas ou aparelhos elétricos, desligue a eletricidade no quadro.",
            "Tire fotos ou vídeos e envie por WhatsApp com a sua morada: ajudam a preparar a intervenção.",
        ],
        causes=["Acumulação de papel higiénico e de objetos como toalhetes, cabelo ou lixo doméstico.",
                "Produtos de limpeza acumulados na bacia ou no sifão.",
                "Obstrução no sifão da bacia ou no ramal de esgoto.",
                "Uma obstrução que se repete pode indicar entupimento mais profundo na ligação ao esgoto."],
        steps=["Confirmamos por telefone a janela de chegada e a tarifa aplicável.",
               "No local, verificamos a bacia, o sifão e a ligação ao esgoto.",
               "Fazemos o orçamento por escrito antes de qualquer intervenção.",
               "Desobstruímos com o método adequado ao diagnóstico e testamos o escoamento.",
               "No fim, recebe a fatura com NIF."],
        guide=("Guia: como desentupir uma sanita passo a passo", "/desentupir-sanita"),
        faq=[
            ("Quanto custa desentupir uma sanita em {n}?",
             "A mão de obra é cobrada à hora e a deslocação tem um valor fixo: {preco}. Cada hora iniciada é devida. "
             "Recebe sempre orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura."),
            ("Posso usar soda cáustica ou desentupidores químicos?",
             "Não recomendamos misturar produtos químicos, sobretudo com um desentupimento em curso: podem danificar as tubagens "
             "e tornar a intervenção mais difícil. A melhor opção é não usar a sanita e ligar-nos."),
            ("Porque é que a sanita volta a entupir?",
             "Se a obstrução se repete, a causa pode estar no ramal de esgoto e não apenas na bacia. "
             "Nesse caso, verificamos a ligação ao esgoto antes de intervir."),
            ("Desentopem sanitas fora da cidade de {n}?",
             "Sim, também nas localidades do concelho. A disponibilidade é confirmada conforme a localização e a situação operacional."),
            ("Como peço a intervenção?",
             "Ligue para o 928 484 451, 24h/24 e 7 dias por semana, ou envie fotos por WhatsApp com a morada. "
             "Descreva o que aconteceu e se a água já transbordou."),
            ("A chegada tem hora marcada?",
             "A janela de chegada é confirmada por telefone e depende da situação operacional."),
        ]),
    "cano-rebentado": dict(
        svc="fuga-agua", svc_t="Fuga de Água", nat="/como-detetar-fuga-agua", h2c="Porque é que os canos rebentam?",
        h1="Cano rebentado em {n}", title="Cano Rebentado em {n} · Canalizador 24h/7 | Norte Reparos", title_short="Cano Rebentado em {n} | Norte Reparos",
        desc="Cano rebentado em {n}: corte a água e ligue. Reparação com orçamento por escrito antes da intervenção. 928 484 451, 24h/7 dias.",
        wa="tenho um cano rebentado",
        lead="Cano rebentado, água a sair de uma parede ou do chão em {w}? Cortamos a água, localizamos o ponto e reparamos. "
             "Atendimento telefónico 24h/24, 7 dias por semana.",
        immed=[
            "Feche a torneira de segurança (torneira geral) da casa.",
            "Se a água estiver perto de tomadas ou aparelhos elétricos, desligue a eletricidade no quadro.",
            "Recolha a água e afaste móveis e tapetes do ponto de fuga.",
            "Tire fotos ou vídeos: podem ser úteis para o seu seguro.",
            "Ligue para o 928 484 451 e informe a morada e onde vê a água.",
        ],
        causes=["Desgaste de tubagem antiga ou com pontos de corrosão.",
                "Fugas encastradas que acabam por abrir o tubo.",
                "No inverno, o gelo pode fragilizar tubagens expostas.",
                "Ligações e acessórios deteriorados."],
        steps=["Confirmamos por telefone a janela de chegada e a tarifa aplicável.",
               "No local, verificamos a origem da água e o estado da tubagem.",
               "Fazemos o orçamento por escrito antes de qualquer intervenção.",
               "Reparamos a secção afetada ou substituímos o troço de tubagem, conforme o diagnóstico.",
               "Testamos o resultado e, no fim, recebe a fatura com NIF."],
        guide=("Guia: como detetar uma fuga de água", "/como-detetar-fuga-agua"),
        faq=[
            ("Quanto custa reparar um cano rebentado em {n}?",
             "A mão de obra é cobrada à hora e a deslocação tem um valor fixo: {preco}. Cada hora iniciada é devida. "
             "O material é indicado no orçamento, feito por escrito antes de qualquer intervenção."),
            ("O que devo fazer primeiro com um cano rebentado?",
             "Feche a torneira de segurança da casa. Se a água estiver perto de tomadas ou aparelhos, desligue a eletricidade no quadro. "
             "Evite abrir paredes antes do diagnóstico."),
            ("Reparam ou substituem a tubagem?",
             "Consoante o diagnóstico, reparamos a secção afetada ou substituímos o troço de tubagem. "
             "O orçamento é sempre feito por escrito antes de qualquer intervenção."),
            ("É preciso partir a parede?",
             "Primeiro localizamos a fuga. O acesso depende do diagnóstico no local e é explicado no orçamento escrito antes da intervenção."),
            ("Cobram a deslocação?",
             "Sim: {d30} € em dias úteis das 9h às 18h, e {d50} € à noite, aos fins de semana e feriados. A deslocação é devida quando é feita."),
            ("Intervêm fora da cidade de {n}?",
             "Sim, também nas localidades do concelho. A disponibilidade é confirmada conforme a localização e a situação operacional."),
        ]),
}


def fail(msg):
    print("STOP:", msg)
    sys.exit(1)


def pricing():
    if not FACTS.exists():
        fail(f"source prix absente : {FACTS}")
    p = json.loads(FACTS.read_text())["pricing"]
    w, nw = p["weekday_day"], p["night_weekend_holiday"]
    assert p["amounts_include_vat"] and p["started_hour_is_due"] and p["travel_fee_due_when_travel_made"]
    assert not p["zones_active"] and not p["distance_pricing_active"]
    preco = (f'{w["labor_eur_per_hour"]} €/hora + {w["travel_eur"]} € de deslocação em dias úteis (9h–18h); '
             f'{nw["labor_eur_per_hour"]} €/hora + {nw["travel_eur"]} € de deslocação à noite, aos fins de semana e feriados (valores com IVA)')
    return w, nw, preco


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def faq_html(faqs):
    return "\n".join(
        f'<details style="margin:10px 0;padding:15px;border:1px solid #ddd;border-radius:8px;background:#fafafa">'
        f'<summary style="font-weight:bold;cursor:pointer;color:{OR}">{esc(q)}</summary>'
        f'<p style="margin-top:10px;line-height:1.6">{esc(a)}</p></details>' for q, a in faqs)


def build(slug, ville, data, w, nw, preco):
    p = PB[slug]
    key = f"canalizador-{p['svc']}-{ville}"
    if key not in data or not (ROOT / f"{key}.html").exists():
        return None
    c = data[key]
    n = c["name"]
    wd = f"{n} e localidades vizinhas"
    wa = "https://wa.me/351928484451?text=" + quote(f"Olá, {p['wa']} em {n}.", safe="")
    btns = (f'<a href="tel:{TEL}" style="{BTN};background:{OR}">📞 Ligar 928 484 451</a>\n'
            f'<a href="{wa}" style="{BTN};background:#15803d">💬 WhatsApp com fotos</a>')
    fmt = dict(n=n, w=wd, preco=preco, d30=w["travel_eur"], d50=nw["travel_eur"])
    f1 = lambda s: s.format(**fmt)
    faqs = [(f1(q), f1(a)) for q, a in p["faq"]]
    url = f"{SITE}/canalizador-{slug}-{ville}"
    parent = f"{SITE}{c['page']}"
    par_h = f1(p["h1"])
    li = lambda xs, tag: "".join(f"<li>{esc(x)}</li>" for x in xs)
    sib = " · ".join(f'<a href="{h}" style="color:{OR};text-decoration:none">Canalizador {k} em {n}</a>'
                     for h, k in c["sib"] if k != p["svc"]) if c["sib"] else ""
    fregs = ""
    if c["freg"]:
        fregs = ('<section style="%s"><h2 style="color:%s">Localidades do concelho de %s</h2>'
                 '<p style="line-height:1.9">%s</p></section>' % (
                     SEC, OR, esc(c["cname"] or c["conc_name"]),
                     " · ".join(f'<a href="{h}" style="color:{OR};text-decoration:none">Canalizador em {x}</a>'
                                for h, x in c["freg"])))
    price_rows = "".join(
        f'<tr><td style="padding:8px;border:1px solid #ddd">{lab}</td>'
        f'<td style="padding:8px;border:1px solid #ddd;text-align:right">{v} €/hora</td>'
        f'<td style="padding:8px;border:1px solid #ddd;text-align:right">{d} €</td></tr>'
        for lab, v, d in [("Dias úteis, 9h–18h", w["labor_eur_per_hour"], w["travel_eur"]),
                          ("Noite, fins de semana e feriados (após as 18h)", nw["labor_eur_per_hour"], nw["travel_eur"])])
    body = f"""{BS}
<div style="background:{OR};color:#fff;padding:12px 20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
<a href="/" style="color:#fff;font-weight:bold;text-decoration:none">💧 Norte Reparos — Canalizador Urgente</a>
<a href="tel:{TEL}" style="color:#fff;font-weight:bold;text-decoration:none">📞 928 484 451</a>
</div>
<nav aria-label="Breadcrumb" style="max-width:920px;margin:12px auto 0;padding:0 20px;font-size:.85rem;color:#666"><a href="/" style="color:#666">Início</a> › <a href="{c['page']}" style="color:#666">{p['svc_t']} em {esc(n)}</a> › {esc(par_h)}</nav>
<header style="max-width:920px;margin:0 auto;padding:10px 20px 0">
<div class="cu-bandeau cu-bandeau--{p['svc']}" aria-hidden="true"></div>
<h1 style="margin:10px 0 6px">{esc(par_h)}</h1>
<p style="margin:0;font-size:1.05rem">{esc(f1(p['lead']))}</p>
</header>
<main>
<section style="background:#b91c1c10;border:2px solid #b91c1c;border-radius:12px;padding:25px;margin:30px auto;max-width:920px">
<h2 style="color:#b91c1c;margin-top:0">O que fazer já: antes de chegarmos</h2>
<ol style="line-height:1.8;margin:0">{li(p['immed'], 'li')}</ol>
<p style="margin:18px 0 0;text-align:center">
{btns}
</p>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">Preços em vigor — atualizados em {date.today():%d/%m/%Y}</h2>
<table style="border-collapse:collapse;width:100%;max-width:720px">
<tr><th style="padding:8px;border:1px solid #ddd;text-align:left">Período</th><th style="padding:8px;border:1px solid #ddd;text-align:right">Mão de obra</th><th style="padding:8px;border:1px solid #ddd;text-align:right">Deslocação</th></tr>
{price_rows}
</table>
<p style="line-height:1.6">Valores com IVA incluído. Cada hora iniciada é devida. Fora destes casos, a intervenção fica sob orçamento. Fazemos sempre orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura. A janela de chegada é confirmada por telefone e depende da situação operacional.</p>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">{esc(f1(p['h2c']))}</h2>
<ul style="line-height:1.8">{li(p['causes'], 'li')}</ul>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">Como intervimos</h2>
<ol style="line-height:1.8">{li(p['steps'], 'li')}</ol>
<p><a href="{p['guide'][1]}" style="color:{OR};font-weight:bold">{esc(p['guide'][0])}</a></p>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">Também tratamos em {esc(n)}</h2>
<p style="line-height:1.9">{sib}</p>
<p><a href="{c['page']}" style="color:{OR};font-weight:bold">{p['svc_t']} em {esc(n)}</a></p>
</section>
{fregs}
<section style="{SEC}">
<h2 style="color:{OR}">Perguntas frequentes — {esc(par_h.lower())}</h2>
{faq_html(faqs)}
</section>
<section style="background:{OR}15;border:2px solid {OR};padding:30px;border-radius:12px;margin:30px auto;max-width:920px;text-align:center">
<h2 style="color:{OR};margin-top:0">{esc(par_h)}?</h2>
<p>Atendimento telefónico 24h/24, 7 dias por semana. Orçamento por escrito antes de qualquer intervenção.</p>
{btns}
</section>
</main>
{BE}"""
    ld = "<!-- problema-ld:start -->\n" + "\n".join(
        '<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "</script>"
        for x in (
            {"@context": "https://schema.org", "@type": "Plumber", "name": "Norte Reparos — Canalizador Urgente",
             "url": url, "telephone": TEL, "areaServed": {"@type": "Place", "name": n},
             "priceRange": "€€",
             "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
                                                          "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}]},
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": f"{p['svc_t']} em {n}", "item": parent},
                {"@type": "ListItem", "position": 3, "name": par_h, "item": url}]},
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
        )) + "\n<!-- problema-ld:end -->"
    # head depuis le parent
    ph = (ROOT / f"canalizador-{p['svc']}-{ville}.html").read_text()
    m = re.search(r'<script type="application/ld\+json">(\{"@context":"https://schema.org","@graph".*?)</script>', ph, re.S)
    t, d = f1(p["title"]), f1(p["desc"])
    if len(t) > 65:
        t = f1(p["title_short"])
    if m:  # gabarit récent : WebPage + Service copiés puis adaptés
        g = json.loads(m.group(1))
    else:  # ancien gabarit pSEO : WebPage + Service minimaux, mêmes champs que le générateur parent
        print(f"  {ville}: parent sans graph LD -> WebPage/Service minimaux")
        g = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebPage", "inLanguage": "pt-PT"},
            {"@type": "Service", "provider": {"@type": "Plumber", "name": "Norte Reparos — Canalizador Urgente", "url": SITE},
             "areaServed": {"@type": "Place", "name": c["name"]}}]}
    keep = []
    for node in g["@graph"]:
        if node.get("@type") == "WebPage":
            node["@id"] = node["url"] = url
            node["name"], node["description"] = t, d
        elif node.get("@type") == "Service":
            node["url"], node["name"] = url, par_h
            node["serviceType"] = SERVICE_TYPE[slug]
        elif node.get("@type") in ("FAQPage", "BreadcrumbList"):
            continue  # remplacés par le bloc problème (jamais de FAQ « fossa » copiée)
        keep.append(node)
    g["@graph"] = keep
    graph = ('<script type="application/ld+json">' +
             json.dumps(g, ensure_ascii=False, separators=(",", ":")) + "</script>\n")
    head = ph[:ph.find(BS)]
    head = re.sub(r"<!-- cidade-ld:start -->.*?<!-- cidade-ld:end -->", "", head, flags=re.S)
    head, k = re.subn(r'<script[^>]*type="application/ld\+json"[^>]*>.*?</script>\s*', "", head, flags=re.S)
    print(f"  head: {k} ancien(s) bloc(s) LD retiré(s)")
    # retirer ancien bloc LD parent (cidade-ld) — conservé hors nouvelle zone
    subs = [(r"<title>.*?</title>", f"<title>{esc(t)}</title>"),
            (r'<meta name="description"[^>]*>', f'<meta name="description" content="{esc(d)}">'),
            (r'<meta property="og:title"[^>]*>', f'<meta property="og:title" content="{esc(t)}">'),
            (r'<meta property="og:description"[^>]*>', f'<meta property="og:description" content="{esc(d)}">'),
            (r'<meta property="og:url"[^>]*>', f'<meta property="og:url" content="{url}">'),
            (r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{url}">')]
    for pat, rep in subs:
        head, k = re.subn(pat, rep.replace("\\", "\\\\"), head, count=1)
        if k != 1:
            fail(f"substitution manquée : {pat}")
    tail = ph[ph.find(BE) + len(BE):]
    return head + graph + ld + "\n" + body + tail


BAD = re.compile(r"65 €|15 €|\bZ[1-6]\b|resposta rápida|prioritári[ao]s?|garantid[ao]|em \d+ min|\d+ minutos|ÚNICO|mesma pessoa|fala comigo|fossa|\?\?|/strong>|🚨|relacionador|gaz traçador", re.I)


def check(page):
    m0 = page.find("<!-- cidade:start -->")
    scope = re.sub(r"<style>.*?</style>|<script[^>]*>.*?</script>", " ", page[m0:], flags=re.S) + " ".join(re.findall(r"<title>.*?</title>|<meta name=\"description\"[^>]*>", page))
    hits = BAD.findall(scope)
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    types = []
    for x in lds:
        j = json.loads(x)  # lève si invalide
        for n in j.get("@graph", [j]):
            types.append(n.get("@type"))
            if n.get("@type") in ("Plumber", "Electrician") and "PostalAddress" in x:
                fail("adresse postale dans le JSON-LD")
    assert "PostalAddress" not in page, "PostalAddress"
    return hits, types


def main():
    apply = "--apply" in sys.argv
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1]
    data = json.loads(DATA.read_text())
    w, nw, preco = pricing()
    added = []
    for slug, ville in JOBS:
        if only and only != f"{slug}:{ville}":
            continue
        page = build(slug, ville, data, w, nw, preco)
        if page is None:
            print(f"ABSENT (parent ou data) : {slug} x {ville}")
            continue
        hits, types = check(page)
        fn = ROOT / f"canalizador-{slug}-{ville}.html"
        old = fn.read_text() if fn.exists() else ""
        print(f"{fn.name}: {len(page)} o / {len(set(re.sub('<[^>]+>', ' ', page).split()))} mots uniques / LD {types} / conformité {len(hits)} {hits[:5]} / "
              f"{'identique' if old == page else 'modifiée'}")
        if apply and old != page:
            fn.write_text(page)
        added.append(fn)
    if apply and added:
        # lien parent -> page problème (carte « Sanita entupida » / « Fuga de água ») : uniquement sur la page parente
        for slug, ville in JOBS:
            if only and only != f"{slug}:{ville}":
                continue
            p = PB[slug]
            if f"canalizador-{p['svc']}-{ville}" not in data or not (ROOT / f"canalizador-{p['svc']}-{ville}.html").exists():
                continue
            par_h = PB[slug]["h1"].format(n=data[f"canalizador-{p['svc']}-{ville}"]["name"])
            par = ROOT / f"canalizador-{p['svc']}-{ville}.html"
            t = par.read_text()
            new = f"/canalizador-{slug}-{ville}"
            t2 = t.replace(f'href="{p["nat"]}"', f'href="{new}"', 1)  # 1re occurrence = carte « Também tratamos »
            if f'href="{new}"' not in t2 and p["nat"] not in t:
                # gabarit sans carte problème : bloc lien dédié (idempotent, marqueur)
                M0 = f"<!-- problema-lien:{slug}-start -->"
                t2 = re.sub(r"\n" + re.escape(M0) + r".*?<!-- problema-lien:end -->", "", t, flags=re.S)
                name = data[f"canalizador-{p['svc']}-{ville}"]["name"]
                blk = (f'\n<section style="{SEC}">\n<h2 style="color:{OR}">Também tratamos: {esc(par_h)}</h2>\n'
                       f'<p style="line-height:1.6"><a href="{new}" style="color:{OR};font-weight:bold">{esc(par_h)}: '
                       f'o que fazer e como intervimos</a></p>\n</section>\n' + M0 + "<!-- problema-lien:end -->")
                h2i = t2.find("<h2")
                t2 = t2[:h2i] + blk.lstrip("\n") + "\n" + t2[h2i:]
            if t2 != t:
                par.write_text(t2)
                print(f"{par.name}: lien carte -> {new}")
        # sitemap-extra.xml idempotent
        sm = ROOT / "sitemap-extra.xml"
        s = sm.read_text()
        for fn in added:
            loc = f"{SITE}/{fn.stem}"
            s = re.sub(r"\s*<url>\s*<loc>%s</loc>.*?</url>" % re.escape(loc), "", s, flags=re.S)
            s = s.replace("</urlset>", f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{date.today():%Y-%m-%d}T12:00:00+01:00</lastmod>\n    <changefreq>monthly</changefreq>\n  </url>\n</urlset>")
        if s != sm.read_text():
            sm.write_text(s)
            print(f"sitemap-extra.xml: {len(added)} URL(s)")


if __name__ == "__main__":
    main()
