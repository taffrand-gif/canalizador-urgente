# GATES.md — Lot 2, ménage technique du dépôt CU (2026-12-01)

BASE: 00fbde8c8
HEAD: a-remplir-apres-commits
FILES_SHA256: a-remplir-par-print-gates
POPULATION: 2383
BRANCH: chore/cu-menage-20261201

## Objectif mesurable (1 ligne)

Supprimer 7 fichiers morts et versionnés (3 briefs d'agents retirés, 4 scripts sans appelant), ranger 2 générateurs de sitemap concurrents dans `scripts/archive/`, sans modifier une seule page servie ni un sitemap.

## Source active (preuve chemin:ligne)

- Doctrine : `_governance/00-AUTHORITY.md` § « Agents retirés » (Hermes/OpenClaw/MiniMax retirés le 2026-11-24) et § « Décisions réservées ».
- Preuve d'absence d'appelant : `grep -rln '<nom>' --exclude-dir=.git --exclude-dir=_archive .` = 0 référence hors auto-référence, `__pycache__` et journaux historiques (JOURNAL.md, _audit/LECONS.md).
- `sw.js` : `grep -rn 'sw\.js' --include='*.html' .` = 0 (aucun enregistrement de service worker).

## Gate

- Motif exact : `MISSION_HERMES|commit_batches|inject_stickybar|scripts/gen_sitemap\.py|scripts/build_sitemap_(full|root)\.py`
- Attendu (résiduel) : 0 sur la surface servie et les chemins suivis.
- Témoins positifs (ne doivent pas bouger) : `sticky-mobile.js` (1 415 HTML), `call-tracking.js` (2 433 HTML), `vercel-ignore.sh` (ignoreCommand), `.loop/` (8 scripts vivants).
- Témoin négatif légitime : `index.html`, `sitemap.xml`, `vercel.json` inchangés octet pour octet.
- Invariants protégés : aucune page HTML servie modifiée ; aucun sitemap modifié ; canonical, robots, JSON-LD, tel, WhatsApp, CTA, GA4, Consent Mode, RGPD, liens, prix, séparation des métiers inchangés.
- Régénération : sans objet (aucun fichier généré dans ce lot).

## Chaîne de preuve visée

source → `git diff --stat` → `git ls-files` → HTTP production (inchangée, non déployée) → DOM non requis (aucune page servie touchée) → production non autorisée (pas de merge).

## STOP autorisés

valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · résultat non déterministe · périmètre dépassé.

## Commande de clôture

```
python3 ~/agents/done-gate/done-gate.py \
  --repo /Users/admin/work/Sites/_worktrees/cu-menage-20261201 \
  --base 00fbde8c8 --ref HEAD \
  --gates GATES.md --served \
  --pattern 'MISSION_HERMES|commit_batches|inject_stickybar|scripts/gen_sitemap\.py|scripts/build_sitemap_(full|root)\.py' \
  --expect 0 --level source
```
