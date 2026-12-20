#!/usr/bin/env python3
"""Pages ville de la refonte (pilote CU, PLAN-REFONTE §5).

Source : data/refonte/<slug>.md (brouillons relus, faits sourcés dans
_audit/2026-12-07-refonte/pilote-cu/data/). Le <head> technique (consentement,
GA4 différé, JSON-LD) et les scripts de fin de page (bandeau RGPD, cta-stack)
sont repris de la page existante concelhos/<slug>.html ; seuls le titre, la
description, le canonical, le robots et le contenu visible sont remplacés.
gen_concelhos.py saute les slugs présents dans data/refonte/.
Idempotent.
"""
import glob, html, json, os, re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO, "data", "refonte")
OUT = os.path.join(REPO, "concelhos")
BASE = "https://canalizador-urgente.pt"
TAIL_MARK = '<script data-rgpd-marker="RGPD-t_'
REF_TAIL = "macedo-de-cavaleiros"  # page conforme (bandeau RGPD + cta-stack)
LOOK = '<link rel="stylesheet" href="/cu-look.css">'  # apparence ENR : toujours le dernier élément du <head>
BANDEAU = '<div class="cu-bandeau" aria-hidden="true"></div>\n'


def with_look(head):
    head = head.replace(LOOK + "\n", "").replace(LOOK, "")
    return (head if head.endswith("\n") else head + "\n") + LOOK + "\n"

STYLE = """ <style>
 body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; max-width: 800px; margin: 0 auto; padding: 2rem 1rem; line-height: 1.7; color: #333; }
 h1 { color: #1E5F8C; border-bottom: 3px solid #1E5F8C; padding-bottom: .5rem; }
 h2 { color: #1E5F8C; margin-top: 2.5rem; }
 a { color: #1a6f85; }
 table { border-collapse: collapse; width: 100%; margin: 1rem 0; }
 th, td { border: 1px solid #cfe3ea; padding: .5rem .7rem; text-align: left; }
 th { background: #f0f9ff; }
 .lead { background: #f0f9ff; padding: 1.2rem 1.5rem; border-radius: 8px; border-left: 4px solid #1E5F8C; }
 .cta-row { margin: 1.2rem 0; }
 .cta-row a { display: inline-block; background: #1E5F8C; color: #fff; font-weight: 700; padding: .7rem 1.2rem; border-radius: 6px; text-decoration: none; margin: .2rem .4rem .2rem 0; }
 .cta-row a.wa { background: #075e54; }
 </style>"""

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', s)
    return s

def cta_row(line):
    links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", line)
    out = []
    for label, href in links:
        if href.startswith("tel:"):
            out.append(f'<a href="{href}" onclick="window.trackTelClick&&trackTelClick(\'{href[4:]}\')">📞 {html.escape(label)}</a>')
        else:
            out.append(f'<a class="wa" href="{href}" onclick="window.trackWhatsAppClick&&trackWhatsAppClick(\'concelho\')">💬 {html.escape(label)}</a>')
    return '<p class="cta-row">' + "".join(out) + "</p>"

def md_to_html(md):
    lines = [l for l in re.sub(r"<!--.*?-->", "", md, flags=re.S).split("\n")]
    out, i, lead_done = [], 0, False
    while i < len(lines):
        l = lines[i].rstrip()
        if not l: i += 1; continue
        if l.startswith("# "):
            out.append(f'<h1>{inline(l[2:])}</h1>')
        elif l.startswith("## "):
            out.append(f"<h2>{inline(l[3:])}</h2>")
        elif l.startswith("[Ligar"):
            out.append(cta_row(l))
        elif l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip("|").split("|")]); i += 1
            head, body = rows[0], [r for r in rows[1:] if not set("".join(r)) <= set("-: ")]
            t = "<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
            t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(t + "</tbody></table>"); continue
        elif re.match(r"^(- |\d+\. )", l):
            tag = "ol" if l[0].isdigit() else "ul"; items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i].rstrip())); i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        else:
            para = [l]
            while i + 1 < len(lines) and lines[i+1].strip() and not re.match(r"^(#|\||- |\d+\. |\[Ligar)", lines[i+1]):
                i += 1; para.append(lines[i].rstrip())
            cls = ' class="lead"' if not lead_done and para[0].startswith("**") else ""
            lead_done = lead_done or bool(cls)
            out.append(f"<p{cls}>" + "<br>".join(inline(p) for p in para) + "</p>")
        i += 1
    return "\n".join(out)

def meta(md, key):
    m = re.search(rf"<!-- {key}[^:]*: (.+?) -->", md)
    if not m: raise SystemExit(f"meta {key} absente")
    return m.group(1).strip()

LD_MARK = '<script type="application/ld+json" data-refonte="hub">'
ORG = {"@type": "Organization", "name": "Norte Reparos", "url": BASE, "telephone": "+351928484451"}


def ville_of(md):
    return re.search(r"^# .*? (?:em|no|na|nos|nas) (.+)$", md, re.M).group(1).strip()


def faq_pairs(md):
    """Paires Q/R visibles : ligne « **…?** » suivie de la réponse (format des brouillons)."""
    body = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    return [(q.strip(), a.strip()) for q, a in re.findall(r"^\*\*(.+?\?)\*\*\n(.+)$", body, re.M)]


def plain(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)


def hub_ld(md, slug):
    """FAQPage (FAQ visible) + Service + BreadcrumbList. Pas d'adresse postale, pas de prix en Offer."""
    ville, url = ville_of(md), f"{BASE}/concelhos/{slug}"
    graph = [
        {"@type": "Service", "@id": url + "#service", "name": f"Canalizador urgente em {ville}",
         "serviceType": "Canalizador urgente", "provider": ORG,
         "areaServed": {"@type": "AdministrativeArea", "name": f"Concelho de {ville}"},
         "availableChannel": {"@type": "ServiceChannel", "servicePhone": {"@type": "ContactPoint", "telephone": "+351928484451", "contactType": "customer service", "availableLanguage": "pt-PT"}}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Concelhos", "item": BASE + "/concelhos"},
            {"@type": "ListItem", "position": 3, "name": ville, "item": url}]},
    ]
    faqs = faq_pairs(md)
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faqs]})
    return LD_MARK + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"


def build(slug):
    md = open(os.path.join(SRC, slug + ".md"), encoding="utf-8").read()
    old = open(os.path.join(OUT, slug + ".html"), encoding="utf-8").read()
    title, desc, url = meta(md, "title"), meta(md, "meta description"), f"{BASE}/concelhos/{slug}"
    head = old.split("</head>")[0]
    head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title, quote=False)}</title>", head, flags=re.S)
    for attr in ('name="description"', 'property="og:description"'):
        head = re.sub(rf'<meta {attr} content="[^"]*">', f'<meta {attr} content="{html.escape(desc)}">', head)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(title)}">', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', head)
    head = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">', head)
    head = re.sub(r"\s*<style>.*?</style>", "", head, flags=re.S)
    head = re.sub(r"\s*" + re.escape(LD_MARK) + r".*?</script>", "", head, flags=re.S)
    head = head.rstrip() + "\n" + STYLE + "\n" + hub_ld(md, slug) + "\n"
    # Pages sans bandeau RGPD (GA4 chargé sans consentement) : retirer le chargeur
    # statique et reprendre le bandeau + cta-stack d'une page conforme.
    head = re.sub(r'\n?<script async src="https://www\.googletagmanager\.com/gtag/js\?id=[^"]+"></script>',
                  "\n<!-- GA4 gtag.js : chargé seulement après consentement explicite (bandeau RGPD, applyChoice) -->", head)
    if TAIL_MARK not in old:
        ref = open(os.path.join(OUT, REF_TAIL + ".html"), encoding="utf-8").read()
        old = old.replace("</body>", ref[ref.index(TAIL_MARK):].split("</body>")[0] + "</body>", 1)
    tail = old[old.index(TAIL_MARK):]
    body = md_to_html(md)
    nav = (' <nav role="navigation" style="font-size:.85rem;color:#666;margin-bottom:1rem">'
           '<a href="/" style="color:#1E5F8C;text-decoration:none">Início</a> » '
           '<a href="/concelhos" style="color:#1E5F8C;text-decoration:none">Concelhos</a> » '
           + html.escape(ville_of(md)) + "</nav>")
    body = body.replace("<h1>", BANDEAU + "<h1>", 1)
    head = with_look(head)
    page = f"{head}</head>\n<body>\n{nav}\n<main>\n{body}\n</main>\n{tail}"
    open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8").write(page)
    return slug

def facts():
    """Prix lus dans _governance/20-BUSINESS-FACTS.json (jamais écrits à la main)."""
    d = REPO
    while d != os.path.dirname(d):
        f = os.path.join(d, "_governance", "20-BUSINESS-FACTS.json")
        if os.path.exists(f):
            return json.load(open(f, encoding="utf-8"))["pricing"]
        d = os.path.dirname(d)
    raise SystemExit("20-BUSINESS-FACTS.json introuvable")


MONEY = [("braganca", "Bragança"), ("macedo-de-cavaleiros", "Macedo de Cavaleiros"), ("mirandela", "Mirandela"),
         ("chaves", "Chaves"), ("vila-real", "Vila Real")]


def build_index(slugs):
    """Hub /concelhos : les concelhos indexables (un brouillon data/refonte/ chacun), triés par nom."""
    pr = facts(); d, n = pr["weekday_day"], pr["night_weekend_holiday"]
    villes = sorted(((ville_of(open(os.path.join(SRC, s + ".md"), encoding="utf-8").read()), s) for s in slugs),
                    key=lambda v: v[0].replace("Á", "A").replace("É", "E"))
    ref = open(os.path.join(OUT, REF_TAIL + ".html"), encoding="utf-8").read()
    url, title = f"{BASE}/concelhos", f"Canalizador urgente: {len(villes)} concelhos servidos | Norte Reparos"
    desc = (f"Canalizador urgente em {len(villes)} concelhos. Deslocação {d['travel_eur']} € "
            f"ou {n['travel_eur']} €, igual em todos. Orçamento por escrito antes de intervir.")
    head = ref.split("</head>")[0]
    head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title, quote=False)}</title>", head, flags=re.S)
    for attr in ('name="description"', 'property="og:description"'):
        head = re.sub(rf'<meta {attr} content="[^"]*">', f'<meta {attr} content="{html.escape(desc)}">', head)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(title)}">', head)
    head = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', head)
    head = re.sub(r'\s*<script type="application/ld\+json"[^>]*>.*?</script>', "", head, flags=re.S)
    head = re.sub(r'<meta name="geo.placename" content="[^"]*">', '<meta name="geo.placename" content="Trás-os-Montes, Portugal">', head)
    distr = {}
    for v, s in villes:
        g = re.search(r'geo.placename" content="[^"]*, ([^"]+)"', open(os.path.join(OUT, s + ".html"), encoding="utf-8").read())
        distr[g.group(1)] = distr.get(g.group(1), 0) + 1
    prep = {"Guarda": "da Guarda", "Porto": "do Porto"}
    dl = [f"{c} do distrito {prep.get(k, 'de ' + k)}" for k, c in sorted(distr.items(), key=lambda x: (-x[1], x[0]))]
    dtxt = ", ".join(dl[:-1]) + " e " + dl[-1]
    lista = " · ".join(f"[{v}](/concelhos/{s})" for v, s in villes)
    money = "\n".join(f"- **{v}**: [desentupimentos](/canalizador-desentupimento-{s}) · [deteção de fugas de água](/canalizador-fuga-agua-{s}) · [página do concelho](/concelhos/{s})" for s, v in MONEY)
    md = f"""# Canalizador urgente: os concelhos onde intervimos

**Fuga de água, cano rebentado, sanita ou esgoto entupido: atendemos em {len(villes)} concelhos. A deslocação custa {d['travel_eur']} € em dias úteis, das 9h às 18h, e {n['travel_eur']} € à noite, ao fim de semana e nos feriados. É igual em todos os concelhos desta lista. A hora de trabalho custa {d['labor_eur_per_hour']} € ou {n['labor_eur_per_hour']} €, conforme o horário. Valores TTC, IVA incluído. Orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura.**

[Ligar 928 484 451](tel:+351928484451) · [WhatsApp](https://wa.me/351928484451)

Atendimento telefónico 24h/24, 7 dias por semana. A janela de chegada é confirmada por telefone e depende da situação operacional.

## Um só preço em {len(villes)} concelhos

Intervimos em {len(villes)} concelhos do interior norte: {dtxt}. A lista abaixo é a lista completa. Se o seu concelho está nela, a deslocação custa o mesmo na sede do concelho e em qualquer freguesia: {d['travel_eur']} € ou {n['travel_eur']} €, conforme o horário. Não há zonas, não há suplemento por distância e não há um preço diferente para as aldeias.

Cada página de concelho foi escrita para esse concelho: as freguesias, o clima, o tipo de casas e os problemas de canalização que aparecem com mais frequência nesse território, com as perguntas que nos fazem ao telefone.

## Os {len(villes)} concelhos servidos

{lista}

Cada página de concelho indica as freguesias, as situações mais comuns no local e as respostas às perguntas que mais ouvimos ao telefone.

## Cinco cidades com páginas por serviço

Em Bragança, Macedo de Cavaleiros, Mirandela, Chaves e Vila Real temos, além da página do concelho, uma página para cada um dos dois serviços que mais exigem equipamento: o desentupimento e a deteção de fugas de água. Explicam o método, os sinais a que deve estar atento e os primeiros gestos enquanto espera.

{money}

Para desentupir usamos a máquina Ridgid K9-102 e, quando é preciso ver dentro do tubo, a câmara endoscópica. Para procurar fugas de água escondidas usamos a localização acústica de fugas de água com ROLeak Aqua 3 Plus da Rothenberger e microfone de solo, quando adequado à instalação, a câmara térmica FLIR E96 e o detetor de humidade. O objetivo é localizar antes de abrir, para abrir o mínimo.

## Prazos: o que dizemos ao telefone

Atendemos 24h/24, 7 dias por semana, e uma pessoa da equipa ouve o que se passa antes de marcar a visita. A janela de chegada depende da situação operacional: a hora do pedido, os trabalhos já em curso e a localidade. Não prometemos minutos. Ao telefone dizemos-lhe com franqueza quando conseguimos estar aí, e se não conseguirmos a tempo também lho dizemos.

Enquanto espera, cada página de concelho e de serviço tem os primeiros gestos para limitar os estragos: fechar a água no corte geral, parar de usar o ponto entupido, fotografar a fuga ou o ralo.

## Valores

| | Dias úteis, 9h–18h | Noite, fim de semana, feriado |
|---|---|---|
| Deslocação | {d['travel_eur']} € | {n['travel_eur']} € |
| Mão de obra, por hora | {d['labor_eur_per_hour']} € | {n['labor_eur_per_hour']} € |

Paga-se cada hora iniciada. O material é faturado à parte, como indicado no orçamento escrito. Fatura com NIF.

## Como escolher um canalizador urgente

Numa urgência, a tentação é ligar ao primeiro número que aparece. Antes de aceitar uma visita, faça estas perguntas, a nós ou a quem for:

- **Quanto custa a deslocação e a hora?** O preço deve ser dito antes de alguém sair, e não depender da sua aflição.
- **Há orçamento por escrito antes de começar?** Um orçamento escrito evita surpresas e permite-lhe recusar.
- **Passam fatura com NIF?** Sem fatura não há prova do trabalho feito, nem para si nem para o seguro.
- **Com que equipamento localizam a fuga ou o entupimento?** Localizar antes de abrir poupa paredes e chão.
- **Têm seguro de responsabilidade civil?** O nosso cobre até 50.000 €.
- **Prometem chegar em poucos minutos?** Desconfie: ninguém sabe ao certo o trânsito, a estrada e o trabalho em curso.

## Perguntas frequentes

**A deslocação é mais cara numa aldeia?**
Não. Nos {len(villes)} concelhos desta lista e nas respetivas freguesias, a deslocação custa {d['travel_eur']} € em dias úteis, das 9h às 18h, e {n['travel_eur']} € à noite, ao fim de semana e nos feriados.

**Quanto tempo demoram a chegar?**
A janela de chegada é confirmada por telefone e depende da situação operacional. Não prometemos minutos.

**Fazem orçamento grátis?**
Não quando é preciso deslocação: a deslocação e a mão de obra são devidas. Uma estimativa à distância, com fotografias, é indicativa. No local, o orçamento é escrito antes de qualquer intervenção.

**Que trabalhos fazem?**
Fugas de água, canos rebentados, desentupimentos de sanitas, canos e esgotos, e avarias de esquentador. A nossa equipa realiza intervenções em esquentadores elétricos e a gás, com a habilitação necessária. Não fazemos trabalhos de eletricidade nem fossas sépticas.

**O meu concelho não está na lista. Podem vir?**
Ligue na mesma e diga-nos a localidade. Confirmamos por telefone se conseguimos lá ir e em que condições.

**Passam fatura com NIF?**
Sim, com a mão de obra e o material, IVA incluído.

## O seu concelho não está na lista?

Ligue na mesma e diga-nos a localidade. Confirmamos por telefone se conseguimos lá ir e em que condições.

[Ligar 928 484 451](tel:+351928484451) · [WhatsApp](https://wa.me/351928484451)
"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url, "name": title, "url": url, "inLanguage": "pt-PT",
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(villes), "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": v, "url": f"{BASE}/concelhos/{s}"} for i, (v, s) in enumerate(villes)]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Concelhos", "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(r)}} for q, r in faq_pairs(md)]}]}
    head = head.rstrip() + "\n" + LD_MARK + json.dumps(ld, ensure_ascii=False) + "</script>\n"
    tail = ref[ref.index(TAIL_MARK):]
    nav = (' <nav role="navigation" style="font-size:.85rem;color:#666;margin-bottom:1rem">'
           '<a href="/" style="color:#1E5F8C;text-decoration:none">Início</a> » Concelhos</nav>')
    head = re.sub(r"\s*<style>.*?</style>", "", head, flags=re.S).rstrip() + "\n" + STYLE + "\n"
    head = with_look(head)
    page = f"{head}</head>\n<body>\n{nav}\n<main>\n{md_to_html(md)}\n</main>\n{tail}"
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(page)


if __name__ == "__main__":
    done = [build(os.path.basename(p)[:-3]) for p in sorted(glob.glob(os.path.join(SRC, "*.md")))]
    build_index(done)
    print("refonte écrites:", len(done), done, "+ concelhos/index.html")
