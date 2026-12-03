#!/usr/bin/env python3
"""dedupe_canonicals.py — canoniques croisés pour tuer la cannibalisation.

Contexte : 87 pages de ce site ont un jumeau sur le site frère (même intention,
même slug). Le pilier possède l'intention ; le site urgence ne gagne que sur les
slugs « urgente » ou sur domination mesurée (>= 5 impressions et >= 3x le pilier).

Ce script réécrit le `<link rel="canonical">` de chaque page perdante vers la page
gagnante (autre domaine), pour consolider les signaux au lieu de les diluer.

Entrée : `scripts/dedupe_canonicals.txt` (slug<TAB>URL cible).
Idempotent. Sortie non nulle si une page déclarée est absente.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(ROOT, "scripts", "dedupe_canonicals.txt")
CANON_RE = re.compile(r"<link\s+rel=[\"']canonical[\"'][^>]*>", re.I)
HREF_RE = re.compile(r"href=[\"']([^\"']*)[\"']", re.I)
HEAD_RE = re.compile(r"<head[^>]*>", re.I)


def page_path(slug):
    s = slug.strip("/")
    for cand in (s + ".html", os.path.join(s, "index.html"), s, os.path.join(s, "index")):
        p = os.path.join(ROOT, cand)
        if os.path.isfile(p):
            return p
    return None


def main():
    if not os.path.exists(LIST):
        print("[dedupe-canonicals] liste absente: %s" % LIST)
        return 1
    entries = []
    for line in open(LIST, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) != 2:
            print("[dedupe-canonicals] ligne invalide: %r" % line)
            return 1
        entries.append((parts[0].strip(), parts[1].strip()))

    missing, replaced, inserted, unchanged, nohead = [], 0, 0, 0, []
    for slug, target in entries:
        path = page_path(slug)
        if path is None:
            missing.append(slug)
            continue
        html = open(path, encoding="utf-8").read()
        m = CANON_RE.search(html)
        if m:
            href = HREF_RE.search(m.group(0))
            if href and href.group(1) == target:
                unchanged += 1
                continue
            new_tag = '<link rel="canonical" href="%s">' % target
            html = html[: m.start()] + new_tag + html[m.end():]
            replaced += 1
        else:
            head = HEAD_RE.search(html)
            if not head:
                nohead.append(slug)
                continue
            at = head.end()
            html = html[:at] + '\n  <link rel="canonical" href="%s">' % target + html[at:]
            inserted += 1
        open(path, "w", encoding="utf-8").write(html)

    print(
        "[dedupe-canonicals] pages=%d remplacees=%d inserees=%d deja_ok=%d absentes=%d sans_head=%d"
        % (len(entries), replaced, inserted, unchanged, len(missing), len(nohead))
    )
    if missing:
        print("[dedupe-canonicals] ECHEC — pages absentes: %s" % ", ".join(missing))
        return 1
    if nohead:
        print("[dedupe-canonicals] ECHEC — sans <head>: %s" % ", ".join(nohead))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
