# GATES.md — Lot 3, correctifs sitemap / Espagne / H1 (2026-12-01)

BASE: 00fbde8c8
HEAD: e6954ffd2
FILES_SHA256: 1d0fc6aac826d0ec991c585f28d6f629bae0263b5635e0dcf2a1a97f712fe81e
POPULATION: 2611
BRANCH: chore/cu-menage-20261201

## Objectif mesurable (1 ligne)

Ramener à 0 le nombre de pages noindex présentes dans les 4 sitemaps et le nombre de promesses « [r]esposta imediata » sur les pages du lot ; sortir les 30 pages Espagne des sitemaps et les rendre noindex côté serveur ; sans casser canonical, robots des pages non Espagne, JSON-LD, tel, WhatsApp, CTA, GA4, Consent Mode, RGPD, liens ni prix.

## Sources actives

- `NORTE-GOVERNANCE.md` §1 (zone 130 km, Espagne sans promesse + noindex + hors sitemap, formulation géo neutre unique) et §4 (aucun délai garanti).
- `_governance/20-BUSINESS-FACTS.json` : pas de délai d'arrivée garanti, prix 70+30 / 100+50, RC 50 000 €.
- Liste Espagne : `_audit/2026-12-01-cu-menage/spain_final.json` (30 pages, 23 indexables) ; slugs figés dans `scripts/spain_excluded_slugs.txt`.
- Lot 1 : `_audit/2026-12-01-cu-menage/RAPPORT-LOT1.md` (585 URLs noindex dans les sitemaps, 2 URLs 404).

## Motif

`[r]esposta imediata` (écrit entre crochets pour ne pas se détecter lui-même).

Attendu : 1 occurrence légitime hors lot (`canalizador-canaveses.html`, phrase de dénégation « Não usamos “resposta imediata” ») ; 0 sur les pages du lot après correction.

## Résiduel attendu : 11 (tous historiques, documentés)

Le lot 3 a ramené ses 24 fichiers à 0 occurrence. Après correction des deux sources actives (`blog/eletricista-macedo-cavaleiros-sede-operacional.md`, `scripts/gen_concelhos.py`, commit `4084610ee`), le résiduel est de 11 occurrences antérieures au lot, non réécrites (mention historique, pas une promesse servie) :

- `JOURNAL.md` : 6 (journal de chantiers, dates passées, append-only)
- `SEO_PLAN.md` : 3 (plan historique citant l'ancien H1)
- `LECONS.md` : 1 (journal append-only)
- `canalizador-canaveses.html` : 1 (dénégation explicite « Não usamos “resposta imediata” »)

## Témoins positifs (le motif doit les détecter)

| Témoin | Valeur |
|---|---|
| Témoin visible | `resposta imediata` |
| Témoin meta | `Resposta imediata` |
| Témoin jsonld | `resposta imediata` |
| Témoin accents | `resposta imediata` |
| Témoin subdir | `resposta imediata` |
| Témoin snapshot | `resposta imediata` |
| Témoin source | `resposta imediata` |

Témoins négatifs : `A disponibilidade é confirmada`, `sticky-mobile.js`.

## Invariants déclarés au manifeste (changement intentionnel)

- `index.html` : H1 « Canalizador urgente 24 h/7 dias — [r]esposta imediata em Trás-os-Montes » → « Canalizador urgente 24 h/7 dias em Trás-os-Montes ». Changement intentionnel déclaré ici, mesuré par le gate (base 2 → HEAD 0).
- Aucune autre clé d'invariant ne doit changer (robots, canonical, JSON-LD, tel, WhatsApp, CTA, GA4, consent, RGPD, liens, prix).

## Régénération rejouée

`--regen-cmd 'python3 scripts/build_sitemap_full.py && python3 scripts/sitemap_purge.py'` en mode `replay`, dans un worktree propre à HEAD : rc 0 ×2, 0 fichier produit (HEAD identique à la génération, sitemaps régénérés puis commités dans `e6954ffd2`), idempotent, résiduel après = 11 (même liste historique que ci-dessus).

Le générateur réel est `scripts/build_sitemap_full.py` (lastmod git, 2 057 racine + 33 concelhos + 5 distritos = 2 095 URLs). Le lot 2 avait archivé ce générateur par erreur et gardé `build_sitemap.py` (seuil 18 Ko, lastmod uniforme, doublon) : le lot 3 corrige — générateur restauré, doublon archivé, filtre noindex ajouté.

## Chaîne de preuve visée

source → régénération rejouée (2×) → `git diff --stat` → HTTP production (inchangée, non déployée) → DOM non requis (texte/meta seulement) → production non autorisée (pas de merge).

## STOP autorisés

valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · résultat non déterministe · périmètre dépassé.

## Commande de clôture

```bash
cd /Users/admin/work/Sites/_worktrees/cu-menage-20261201
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 00fbde8c8 --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern '[r]esposta imediata' \
  --witness 'visible=resposta imediata' --witness 'meta=Resposta imediata' \
  --witness 'jsonld=resposta imediata' --witness 'accents=resposta imediata' \
  --witness 'subdir=resposta imediata' --witness 'snapshot=resposta imediata' \
  --witness 'source=resposta imediata' \
  --neg-witness 'A disponibilidade é confirmada' --neg-witness 'sticky-mobile.js' \
  --allow-ctx 'witness|moin|hors lot' \
  --regen-cmd 'python3 scripts/build_sitemap_full.py && python3 scripts/sitemap_purge.py' \
  --regen-mode replay --regen-cwd /Users/admin/work/Sites/_worktrees/cu-lot3-regen2 \
  --source-proof 'generateur scripts/build_sitemap_full.py (lastmod git) + scripts/sitemap_purge.py ; liste Espagne scripts/spain_excluded_slugs.txt ; 0 promesse de delai' \
  --expect 11 --level source
```
