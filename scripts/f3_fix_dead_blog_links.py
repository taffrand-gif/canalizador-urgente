#!/usr/bin/env python3
"""F3 (2026-12-10) — retire les liens décoratifs vers des articles blog morts (site statique racine, cleanUrls).

Copie adaptée de scripts/f0_fix_dead_blog_links.py (CNR #731/#732).
Article mort = /blog/<slug> (relatif ou absolu sur le domaine) sans fichier blog/<slug>.html, ou servi en 410 par vercel.json.
Périmètre : blog/*.html ; --all : toutes les pages **/*.html (hors scripts/, node_modules/).

Un lien est « décoratif » s'il est seul dans son <li> ou son <p> (flèche/espaces tolérés), ou s'il est
une carte (<a> contenant un bloc h3/h4/strong) : l'élément est retiré entier. Aucun texte n'est réécrit.
F3 (2026-12-10) : aussi décoratifs une carte div.card dédiée (retirée entière) et un lien dont le voisin direct est
un autre lien (suite de liens, séparateur • ou | toléré : lien + un séparateur retirés).
Tout autre lien (lien dans une phrase) est « contextuel » : non modifié, listé, le script sort 2.

usage: python3 scripts/f3_fix_dead_blog_links.py [--all] [--check] [--manifest OUT.csv]
--check : sortie 1 si un fichier changerait. Idempotent.
"""
import csv
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = ROOT
BLOG = os.path.join(ROOT, "blog")


def norm(h):
    h = h.split("#")[0].split("?")[0]
    h = h[:-5] if h.endswith(".html") else h
    return h.rstrip("/")


def dead_set():
    files = {"/blog/" + os.path.basename(f)[:-5] for f in glob.glob(os.path.join(BLOG, "*.html"))}
    vj = json.load(open(os.path.join(ROOT, "vercel.json"), encoding="utf-8"))
    gone = {r["source"].rstrip("/") for r in vj.get("redirects", []) if r.get("statusCode") == 410}
    redirected = {r["source"].rstrip("/") for r in vj.get("redirects", []) if r.get("statusCode") != 410}
    return files, gone, redirected


FILES, GONE, REDIR = dead_set()


def is_dead(href):
    t = norm(href)
    if not t.startswith("/blog/") or t in REDIR:
        return False
    if t in GONE:
        return True
    return t not in FILES


def text_of(fragment):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", fragment)).strip()


# Liens contextuels : cible vivante évidente, vérifiée 200 en production le 2026-12-10.
CONTEXT_MAP = {
    "/blog/quanto-custa-quadro-fusiveis-2026": "/blog/quanto-custa-mudar-quadro-eletrico-fusiveis",
    "/blog/melhores-eletricistas-braganca-2026": "/blog/melhores-eletricistas-braganca-como-escolher",
}

A_RE = re.compile(r'<a\b[^>]*\bhref="(?:https://(?:www\.)?(?:canalizador|eletricista)-urgente\.pt)?(/blog/[^"]+)"[^>]*>(.*?)</a>', re.S)
DECO = r'(?:\s|<span\b[^>]*>\s*(?:→|&rarr;)?\s*</span>)*'


EMPTY_BLOCK = re.compile(
    r"<(section|div)\b[^>]*>\s*<h[2-4]\b[^>]*>[^<]*</h[2-4]>\s*<(ul|div)\b[^>]*>\s*</\2>\s*</\1>", re.S)


LINK_RE = re.compile(r'[ \t]*<Link href="(/blog/[^"]+)">\s*<a\b[^>]*>(.*?)</a>\s*</Link>\n?', re.S)


def fix(src):
    out, removed, contextual = src, [], []
    # F3 : carte JSX <Link href=mort><a>…h3…</a></Link> retirée entière.
    for m in list(LINK_RE.finditer(out))[::-1]:
        if is_dead(m.group(1)) and re.search(r"<h[1-6]\b", m.group(2)):
            out = out[: m.start()] + out[m.end():]
            removed.append((m.group(1), text_of(m.group(2))[:80], "jsx-link-carte"))
    while True:
        for m in A_RE.finditer(out):
            if is_dead(m.group(1)):
                break
        else:
            # Bloc « relacionados » vidé par les retraits : titre + conteneur vide retirés ensemble.
            for mm in list(EMPTY_BLOCK.finditer(out))[::-1]:
                removed.append(("", text_of(mm.group(0)), "bloc-vide"))
                out = out[: mm.start()] + out[mm.end():]
            return out, removed, contextual
        a = m.group(0)
        anchor = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(2))).strip()
        done = False
        for tag in ("li", "p"):
            rx = re.compile(r"<" + tag + r"\b[^>]*>" + DECO + re.escape(a) + DECO + r"</" + tag + ">", re.S)
            mm = rx.search(out)
            if mm:
                out = out[: mm.start()] + out[mm.end():]
                removed.append((m.group(1), anchor, tag))
                done = True
                break
        if not done and norm(m.group(1)) in CONTEXT_MAP:
            # F3 : lien contextuel, cible vivante évidente (même sujet, 200 vérifié) : seul l'href change.
            new_a = a.replace(m.group(1), CONTEXT_MAP[norm(m.group(1))], 1)
            out = out.replace(a, new_a, 1)
            removed.append((m.group(1), anchor, "contextuel-remplace:" + CONTEXT_MAP[norm(m.group(1))]))
            done = True
        if not done:
            # F3 : phrase de renvoi « Veja também o nosso guia sobre <a>…</a>. » vers un guide inexistant : phrase retirée.
            rx = re.compile(r"\s*Veja também o nosso guia sobre " + re.escape(a) + r"\.", re.S)
            mm = rx.search(out)
            if mm:
                out = out[: mm.start()] + out[mm.end():]
                removed.append((m.group(1), anchor, "phrase-renvoi"))
                done = True
        if not done:
            # F3 : item de liste « <li><a>Titre</a> — description</li> » dédié à l'article mort : item entier.
            rx = re.compile(r"<li\b[^>]*>\s*" + re.escape(a) + r"\s*(?:—|–|:|-)[^<]*</li>", re.S)
            mm = rx.search(out)
            if mm:
                out = out[: mm.start()] + out[mm.end():]
                removed.append((m.group(1), anchor, "li-titre-description"))
                done = True
        if not done:
            # F3 : lien seul (après retraits) dans un .links-grid de indice-a-z : lien retiré.
            rx = re.compile(r'(<div class="links-grid">\s*)' + re.escape(a) + r"\s*(?=</div>)", re.S)
            mm = rx.search(out)
            if mm:
                out = out[: mm.start()] + mm.group(1) + out[mm.end():]
                removed.append((m.group(1), anchor, "links-grid-seul"))
                done = True
        if not done:
            # F3 : carte « div.card » (icône + h3 + p + un seul lien) dédiée à l'article mort : carte entière.
            rx = re.compile(r'<div class="card">(?:(?!<div class="card">|</div></div>).)*?' + re.escape(a) + r"</div>", re.S)
            mm = rx.search(out)
            if mm and mm.group(0).count("<a ") == 1 and "<h3" in mm.group(0):
                out = out[: mm.start()] + out[mm.end():]
                removed.append((m.group(1), anchor, "div-card"))
                done = True
        if not done:
            # F3 : lien dans une suite de liens (voisin direct = autre <a>, séparateur • ou | toléré) : lien + un séparateur.
            SEP = r"\s*(?:•|&bull;|\|)?\s*"
            before = re.compile(r"</a>(" + SEP + r")" + re.escape(a), re.S)
            after = re.compile(re.escape(a) + r"(" + SEP + r")(?=<a\b)", re.S)
            mb, ma = before.search(out), after.search(out)
            if mb:
                out = out[: mb.start()] + "</a>" + out[mb.end():]
                removed.append((m.group(1), anchor, "suite-liens"))
                done = True
            elif ma:
                out = out[: ma.start()] + out[ma.end():]
                removed.append((m.group(1), anchor, "suite-liens"))
                done = True
        if not done and re.search(r"<(h[1-6]|strong|div|p)\b", m.group(2)):
            out = out.replace(a, "", 1)
            removed.append((m.group(1), anchor, "a-carte"))
            done = True
        if not done:
            contextual.append((m.group(1), anchor))
            # neutralise temporairement pour continuer la boucle, restauré ensuite
            out = out.replace(a, a.replace('href="', 'data-f0-ctx="', 1), 1)
    return out, removed, contextual


LETTER = re.compile(r'(<div class="letter-section" id="letter-[^"]+">\s*<h2>[^<(]+\()(\d+)( páginas\)</h2>\s*<div class="links-grid">)(.*?)(</div>\s*</div>)', re.S)


def recount(src):
    """indice-a-z : compteur « (N páginas) » = nombre de liens restants ; section vide retirée."""
    def one(m):
        n = len(re.findall(r"<a\b", m.group(4)))
        return "" if n == 0 else m.group(1) + str(n) + m.group(3) + m.group(4) + m.group(5)
    return LETTER.sub(one, src)


def main():
    check = "--check" in sys.argv
    man = sys.argv[sys.argv.index("--manifest") + 1] if "--manifest" in sys.argv else None
    rows, ctx_all, dirty = [], [], []
    pub = PUB
    pages = glob.glob(os.path.join(pub, "**", "*.html"), recursive=True) if "--all" in sys.argv else glob.glob(os.path.join(BLOG, "*.html"))
    if "--all" in sys.argv:
        pages = [p for p in pages if "/node_modules/" not in p and "/scripts/" not in p and "/_archive" not in p]
    for f in sorted(pages):
        src = open(f, encoding="utf-8").read()
        new, removed, ctx = fix(src)
        new = new.replace('data-f0-ctx="', 'href="')
        if new != src and 'class="letter-section"' in new:
            new = recount(new)
        name = os.path.relpath(f, ROOT)
        rows += [(name, h, a, t, "retiré") for h, a, t in removed]
        ctx_all += [(name, h, a) for h, a in ctx]
        if new != src:
            dirty.append(name)
            if not check:
                open(f, "w", encoding="utf-8").write(new)
    if man:
        with open(man, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["fichier", "lien_avant", "ancre", "element_retire", "apres"])
            w.writerows(rows)
            w.writerows([(n, h, a, "", "CONTEXTUEL_NON_TRAITE") for n, h, a in ctx_all])
    print(f"fichiers_a_changer={len(dirty)} liens_retires={len(rows)} contextuels={len(ctx_all)}")
    for c in ctx_all:
        print("CONTEXTUEL", *c, sep="\t")
    if ctx_all:
        sys.exit(2)
    sys.exit(1 if (check and dirty) else 0)


if __name__ == "__main__":
    main()
