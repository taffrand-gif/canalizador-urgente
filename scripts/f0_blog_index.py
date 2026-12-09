#!/usr/bin/env python3
"""F0 funnel (2026-12-10) — génère blog/index.html (servi en /blog) depuis le gabarit concelhos/index.html.

Gabarit conservé tel quel : head (Consent Mode default denied, GA4 après consentement, call-tracking),
nav, ligne CTA tel/WhatsApp, scripts après </main> (bandeau RGPD, CTA collante).
Remplacé : title/og/twitter/canonical (« Blog »), description retirée, JSON-LD = CollectionPage/ItemList des
articles, fil d'Ariane « Blog », contenu de <main> = H1 « Blog » + ligne CTA du gabarit + liste des articles.
Ancre = H1 existant de chaque article (ou <title> sans suffixe). Aucun texte rédigé hors « Blog ».
Article = blog/<slug>.html (hors index.html), non redirigé ni servi en 410 par vercel.json.

usage: python3 scripts/f0_blog_index.py [--check]   (--check : sortie 1 si le fichier changerait). Idempotent.
"""
import glob
import html
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "concelhos", "index.html")
OUT = os.path.join(ROOT, "blog", "index.html")
LABEL = "Blog"


def text(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


def title_of(path):
    s = open(path, encoding="utf-8").read()
    m = re.search(r"<h1\b[^>]*>(.*?)</h1>", s, re.S)
    t = text(m.group(1)) if m else ""
    if not t:
        m = re.search(r"<title>(.*?)</title>", s, re.S)
        t = re.split(r"\s+[|—–-]\s+", text(m.group(1)) if m else "")[0].strip()
    return t


def sort_key(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().casefold()


def sub1(pattern, repl, s):
    new, n = re.subn(pattern, lambda m: repl, s, count=1, flags=re.S)
    assert n == 1, f"gabarit : motif absent {pattern!r}"
    return new


def main():
    tpl = open(TEMPLATE, encoding="utf-8").read()
    domain = re.search(r'<link rel="canonical" href="(https://[^/"]+)/', tpl).group(1)
    brand = text(re.search(r"<title>(.*?)</title>", tpl, re.S).group(1)).rsplit(" | ", 1)[1]
    vj = json.load(open(os.path.join(ROOT, "vercel.json"), encoding="utf-8"))
    skip = {r["source"].rstrip("/") for r in vj.get("redirects", [])}
    arts = []
    for f in sorted(glob.glob(os.path.join(ROOT, "blog", "*.html"))):
        url = "/blog/" + os.path.basename(f)[:-5]
        if url != "/blog/index" and url not in skip:
            arts.append((title_of(f), url))
    arts.sort(key=lambda x: (sort_key(x[0]), x[1]))

    page_title = f"{LABEL} | {brand}"
    canon = f"{domain}/blog"
    s = tpl
    s = sub1(r"<title>.*?</title>", f"<title>{html.escape(page_title)}</title>", s)
    s = re.sub(r'\s*<meta (?:name|property)="(?:description|og:description|twitter:description)"[^>]*>', "", s)
    s = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{canon}">', s)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*(">)', lambda m: m.group(1) + canon + m.group(2), s)
    s = re.sub(r'(<meta (?:property|name)="(?:og:title|twitter:title)" content=")[^"]*(">)',
               lambda m: m.group(1) + html.escape(page_title) + m.group(2), s)
    ld = {"@context": "https://schema.org", "@graph": [{
        "@type": "CollectionPage", "@id": canon, "name": page_title, "url": canon, "inLanguage": "pt-PT",
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(arts), "itemListElement": [
            {"@type": "ListItem", "position": i, "name": t, "url": domain + u} for i, (t, u) in enumerate(arts, 1)]}}]}
    s = sub1(r'<script type="application/ld\+json"[^>]*>.*?</script>',
             '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>", s)
    s, n = re.subn(r'(<nav role="navigation"[^>]*><a href="/"[^>]*>Início</a> » )[^<]*(</nav>)',
                   lambda m: m.group(1) + LABEL + m.group(2), s, count=1)
    assert n == 1, "gabarit : fil d'Ariane absent"
    cta = re.search(r'<p class="cta-row">.*?</p>', tpl, re.S).group(0)
    lis = "".join(f'<li><a href="{html.escape(u)}">{html.escape(t)}</a></li>' for t, u in arts)
    main_html = f"<main>\n<h1>{LABEL}</h1>\n{cta}\n<ul>{lis}</ul>\n</main>"
    s = sub1(r"<main>.*?</main>", main_html, s)

    old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else None
    print(f"articles={len(arts)} index={'identique' if old == s else 'a_ecrire'}")
    if "--check" in sys.argv:
        sys.exit(0 if old == s else 1)
    if old != s:
        open(OUT, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    main()
