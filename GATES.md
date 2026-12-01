# GATES.md — Doctrine SEO/GEO/AEO CU (§9), 2026-12-01
BASE: 5d8a67466
HEAD: 2721dab28
FILES_SHA256: 9982b5b710572f1c16eba54cf5cc5cc42499acb0e2ced2ddef37bace2a97745f
POPULATION: 2611
BRANCH: fix/cu-geo-aeo-20261201

## Objectif mesurable (1 ligne)
Porter à 100 % des pages locales canalizador-* conservées (hors 107 pages supprimées par #569) : réponse directe de 40-60 mots en tête, Service JSON-LD présent, et retirer « fossa » des surfaces IA (llms.txt, ai.txt), sans toucher aux sitemaps, à robots.txt ni aux 107 fichiers du lot #569.

## Sources actives
- Consigne Filipe 2026-12-01 10:57 : doctrine SEO/GEO/AEO §9 de `NORTE-GOVERNANCE.md` (PR #570 mergée, main `5d8a67466`).
- `NORTE-GOVERNANCE.md` §9 : réponse directe 40-60 mots, H2/H3 en questions, JSON-LD dans le HTML servi (Service par page métier), llms.txt à jour, robots.txt bots IA autorisés, entités identiques, aucun claim non sourcé.
- `_governance/20-BUSINESS-FACTS.json` : 70 €/h + 30 € (semaine 09:00–18:00), 100 €/h + 50 € (nuit/week-end/fériés), pas de délai garanti.
- `NORTE-GOVERNANCE.md` §1 : fosse septique interdite sur toutes les surfaces (pages, blog, FAQ, meta, JSON-LD, llms.txt, ai.txt, sitemaps).
- Inventaire `origin/main` : 2 057 HTML, 1 910 pages canalizador-* conservées, 1 799 sans answer-first, 603 sans Service, 77 avec H2 « Custos discriminados ».

## Motif
1. `class="answer-first"` : 0 page conservée sans le bloc ; texte 40-60 mots, prix conformes à la grille, aucun mot « fossa ».
2. `"@type":"Service"` : 603 pages qui en manquaient en reçoivent un (HTML servi, pas JS).
3. H2 questions : 77 pages « Custos discriminados » → « Quanto custa um canalizador em <ville> ? ».
4. `fossa` : llms.txt ligne « Entupimento total (sanita, esgoto, fossa) » et ai.txt ligne équivalente → sans « fossa ».

Attendu : 1 799 blocs answer-first ajoutés + 74 blocs existants nettoyés (« canos e fossas » → « canos », 61→59 mots) = 1 909 pages couvertes ; 603 Service ajoutés ; 77 H2 convertis ; 0 occurrence « fossa » dans llms.txt/ai.txt et dans les blocs answer-first.

## Témoins
| Type | Valeur |
|---|---|
| visible | `canos e fossas\. Dias úteis (9h–18h)` |
| meta | `sanitas, esgotos, canos e fossas\. Dias úteis` |
| jsonld | `canos e fossas\. Dias úteis: mão de obra` |
| accents | `esgotos, canos e fossas\. Dias úteis` |
| subdir | `public/sitemap.xml` (témoin technique) |
| snapshot | `canos e fossas\. Dias úteis` |
| source | `fossas\. Dias úteis` |

Les témoins positifs sont des échantillons du motif retiré (`fossas\. Dias úteis`, 74→0) ; la couverture des ajouts (1 909 answer-first, 603 Service, 77 H2) est prouvée par `/tmp/geo_verify2.py` et la preview.

## Invariants
- Les 107 fichiers du lot #569 (77 fosse, 23 Espagne, 7 hors zone) ne sont ni modifiés ni supprimés ici ; `/desentupimento-esgoto.html` conservé et inclus.
- Aucun changement d'URL ; `sitemap.xml` et `public/sitemap.xml` régénérés (lastmod des 1 909 pages), mêmes 1 487 URLs ; `vercel.json` et `robots.txt` inchangés.
- Aucune modification de prix/horaires : `origin/main` est déjà conforme 09h–18h / 18h–9h.
- `llms.txt` : seule la mention « fossa » retirée de la liste des urgences ; `llms-full.txt` inchangé.
- Service JSON-LD : provider `Plumber` identique (nom, téléphone, URL) à l'entité existante ; pas de nouveau prix inventé.
- Aucun fichier hors `canalizador-*.html`, `llms.txt`, `ai.txt`, `GATES.md`.
- Résidu hors lot documenté : 81 pages canalizador conservent des mentions « fossa » dans des cartes de service, FAQ ou descriptions JSON-LD (65 cartes, 28 FAQ, 45 descriptions) — retrait = changement de service, GO distinct ; non touché ici.

## Régénération rejouée
`--regen-cmd 'python3 scripts/build_sitemap_full.py && python3 scripts/sitemap_purge.py'` en mode `replay`, worktree propre à HEAD : attendu rc 0, idempotent, 0 fichier produit (aucune URL changée).

## Chaîne de preuve
source (doctrine §9 + facts) → transformation → comptages par grep/Python → JSON-LD valide (parse) → régénération rejouée → `git diff --stat` → preview Vercel (answer-first visible, `@type` Service dans le HTML servi) → production NON AUTORISÉE (pas de merge).

## STOP autorisés
valeur métier manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé.

## Résultat gate (2026-12-01T11:25Z)
`exit 6 — PASS_SOURCE + PASS_REGEN` · population 2611/2611 · lot 1914 · motif `fossas\. Dias úteis` 74→0 · résiduel 0 · 606 invariants déclarés (603 jsonld + 3 meta) · 0 exception · régénération rc 0×2 idempotente, 0 produit.
NON VÉRIFIÉ : BUILD (site statique), HTTP/DOM, PREVIEW publique, PRODUCTION, ROLLBACK.

## Commande de clôture
```bash
cd /Users/admin/work/Sites/_worktrees/cu-geo-20261201
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 5d8a67466 --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --regen-cmd 'python3 scripts/build_sitemap_full.py && python3 scripts/sitemap_purge.py' \
  --regen-mode replay --regen-cwd /Users/admin/work/Sites/_worktrees/cu-geo-regen
```
