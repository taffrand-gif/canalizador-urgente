#!/usr/bin/env python3
"""Pages service × ville de la refonte (pilote CU, PLAN-REFONTE §3 et §5).

Source : data/refonte-services/<url-slug>.md (brouillons relus par Filipe ;
faits sourcés dans _audit/2026-12-07-refonte/pilote-cu/). Sortie :
<url-slug>.html à la racine, même URL que la page existante.

Le <head> technique (consentement, compteur) et les scripts de fin de page
(bandeau RGPD, cta-stack) sont repris de la page existante. Les anciens blocs
JSON-LD sont retirés et remplacés par un JSON-LD construit depuis le texte
visible (Service, FAQPage, BreadcrumbList), sans adresse postale.
Réutilise le rendu de gen_concelhos_refonte.py. Idempotent.
"""
import glob, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_concelhos_refonte as base  # noqa: E402

REPO = base.REPO
SRC = os.path.join(REPO, "data", "refonte-services")
BASE_URL = base.BASE
PHONE = "+351928484451"
COUNTER = '<script src="/counter.js" defer></script>'
JSONLD_RE = re.compile(r'\s*<script type="application/ld\+json">.*?</script>', re.S)


def plain(s):
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return re.sub(r"\*\*(.+?)\*\*", r"\1", s).strip()


def faq(md):
    sec = re.search(r"^## Perguntas frequentes.*?\n(.*?)(?=^## )", md, re.S | re.M)
    pairs = re.findall(r"^\*\*(.+?)\*\*\n(.+?)$", sec.group(1), re.M) if sec else []
    if not pairs:
        raise SystemExit("FAQ absente")
    return [(plain(q), plain(a)) for q, a in pairs]


def jsonld(md, slug, title, desc):
    h1 = re.search(r"^# (.+)$", md, re.M).group(1).strip()
    city = re.search(r" em (.+)$", h1).group(1)
    url = f"{BASE_URL}/{slug}"
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "@id": url, "url": url, "name": title,
             "description": desc, "inLanguage": "pt-PT"},
            {"@type": "Service", "name": h1, "serviceType": h1.split(" em ")[0],
             "url": url, "areaServed": {"@type": "City", "name": city},
             "provider": {"@type": "Organization", "name": "Norte Reparos",
                          "url": BASE_URL, "telephone": PHONE}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq(md)]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Início", "item": BASE_URL + "/"},
                {"@type": "ListItem", "position": 2, "name": h1, "item": url}]},
        ],
    }
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "</script>")


def build(slug):
    md = open(os.path.join(SRC, slug + ".md"), encoding="utf-8").read()
    old = open(os.path.join(REPO, slug + ".html"), encoding="utf-8").read()
    title, desc = base.meta(md, "title"), base.meta(md, "meta description")
    url = f"{BASE_URL}/{slug}"
    head = JSONLD_RE.sub("", old.split("</head>")[0])
    head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title, quote=False)}</title>", head, flags=re.S)
    for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        head = re.sub(rf'<meta {attr} content="[^"]*"\s*/?>', f'<meta {attr} content="{html.escape(desc)}">', head)
    for attr in ('property="og:title"', 'name="twitter:title"'):
        head = re.sub(rf'<meta {attr} content="[^"]*"\s*/?>', f'<meta {attr} content="{html.escape(title)}">', head)
    head = re.sub(r'<meta property="og:url" content="[^"]*"\s*/?>', f'<meta property="og:url" content="{url}">', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*"\s*/?>', f'<link rel="canonical" href="{url}">', head)
    robots = '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">'
    if re.search(r'<meta name="robots"', head):
        head = re.sub(r'<meta name="robots" content="[^"]*"\s*/?>', robots, head)
    else:
        head += "\n" + robots
    head = re.sub(r"\s*<style>.*?</style>", "", head, flags=re.S)
    head = re.sub(r"\n[ \t]*(?:\n[ \t]*)+", "\n", head).rstrip() + "\n" + base.STYLE + "\n"  # idempotence
    head = re.sub(r'\n?<script async src="https://www\.googletagmanager\.com/gtag/js\?id=[^"]+"></script>',
                  "\n<!-- GA4 gtag.js : chargé seulement après consentement explicite (bandeau RGPD, applyChoice) -->", head)
    # Compteur d'appels sans cookie (PLAN-REFONTE §8), toujours au même endroit.
    head = re.sub(r"\s*" + re.escape(COUNTER), "", head).rstrip() + "\n" + COUNTER
    head += "\n" + jsonld(md, slug, title, desc) + "\n"
    # Le repère RGPD figure aussi dans le <head> (consentement par défaut) :
    # la fin de page se cherche seulement dans le <body>.
    body_old = old.split("</head>", 1)[1]
    if base.TAIL_MARK not in body_old:
        ref = open(os.path.join(base.OUT, base.REF_TAIL + ".html"), encoding="utf-8").read()
        ref_body = ref.split("</head>", 1)[1]
        body_old = body_old.replace("</body>", ref_body[ref_body.index(base.TAIL_MARK):].split("</body>")[0] + "</body>", 1)
    tail = body_old[body_old.index(base.TAIL_MARK):]
    h1 = re.search(r"^# (.+)$", md, re.M).group(1).strip()
    nav = (' <nav role="navigation" style="font-size:.85rem;color:#666;margin-bottom:1rem">'
           '<a href="/" style="color:#2193b0;text-decoration:none">Início</a> » ' + html.escape(h1) + "</nav>")
    page = f"{head}</head>\n<body>\n{nav}\n<main>\n{base.md_to_html(md)}\n</main>\n{tail}"
    open(os.path.join(REPO, slug + ".html"), "w", encoding="utf-8").write(page)
    return slug


if __name__ == "__main__":
    done = [build(os.path.basename(p)[:-3]) for p in sorted(glob.glob(os.path.join(SRC, "*.md")))]
    print(f"pages={len(done)}", " ".join(done))
