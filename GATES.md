# GATES.md — Lot 2, ménage technique du dépôt CU (2026-12-01)

BASE: 00fbde8c8
HEAD: b2c0df3e3
FILES_SHA256: 84adef3faa622a2f99064f6a5da3756cafa11ebffc7907ad6c4614355d38894b
POPULATION: 2609
BRANCH: chore/cu-menage-20261201

## Objectif mesurable (1 ligne)

Supprimer 7 fichiers morts et versionnés (3 briefs d'agents retirés, 4 scripts sans appelant), archiver 2 générateurs de sitemap concurrents dans `scripts/archive/`, adopter `NORTE-GOVERNANCE.md` (2026-12-01) — sans modifier une seule page HTML servie ni un sitemap.

## Source active (preuve chemin:ligne)

- Doctrine : `_governance/00-AUTHORITY.md` § « Agents retirés » (Hermes/OpenClaw/MiniMax retirés le 2026-11-24) et § « Décisions réservées ».
- `NORTE-GOVERNANCE.md` : copie exacte du dépôt principal (77 lignes, 5 008 octets, sha256 `16410129bc400f24ab0ba4d924811223fbe90074bbab2764cded9e8d2a34c365`), seul écart documenté ligne 73 (AGENTS.md de `main` porte déjà 09:00–18:00).
- Preuve d'absence d'appelant : `grep -rln '<nom>' --exclude-dir=.git --exclude-dir=_archive .` = 0 référence hors auto-référence, `__pycache__` et journaux historiques (JOURNAL.md, _audit/LECONS.md).
- `sw.js` : `grep -rn 'sw\.js' --include='*.html' .` = 0 (aucun enregistrement de service worker).

## Limite connue : pourquoi pas `--served`

En mode `--served`, `.vercelignore` exclut `*.md`, `*.py` et `/scripts` : les 12 fichiers du lot seraient « exclus du scan » → `STOP_PERIMETRE_DEPASSE` (passe 1, run `20261130-234608-11039cd7`, exit 4). Le lot porte précisément sur des fichiers non servis : `--served` ne peut pas exprimer ce type de ménage. Mode retenu : legacy, `--ext` = toutes les extensions texte présentes dans le dépôt ; `_audit/`, `tools/`, `_archive*` restent exclus par la regex `EXCLUDE` codée en dur du gate (173 fichiers), ce qui écarte de la population les journaux de mission.

## Motif

Motif exact, écrit entre crochets pour ne pas se détecter lui-même (idiome grep) :

`[M]ISSION_HERMES|[c]ommit_batches|[i]nject_stickybar|[g]en_sitemap[.]py|[b]uild_sitemap_(full|root)[.]py`

Il couvre les 3 briefs d'agents de juillet 2026 (phases P0.5, P0.5B, P0.6) et les 4 scripts supprimés, ainsi que les 2 générateurs déplacés.

## Résiduel attendu : 5 (historique, hors lot)

- `GATES.coverage-source-20261126.md` : 3 occurrences — rapport de porte du 26/11, non réécrit (un rapport de gate passé ne se falsifie pas).
- `JOURNAL.md` : 2 occurrences — journal append-only, mentions historiques du 2 juillet 2026.
- Fichiers du lot : 0 attendu (6 mesurées à la base → 0 après réécriture de ce fichier ; les valeurs de témoins ci-dessous sont en contexte autorisé `--allow-ctx`).

## Témoins positifs (le motif doit les détecter)

| Témoin | Valeur |
|---|---|
| Témoin visible | `MISSION_HERMES_P0.5_2026-07-02.md` |
| Témoin meta | `MISSION_HERMES_P0.5B_2026-07-02.md` |
| Témoin jsonld | `MISSION_HERMES_P0.6_DOMINATION_2026-07-03.md` |
| Témoin accents | `commit_batches.py` |
| Témoin subdir | `inject_stickybar.py` |
| Témoin snapshot | `scripts/gen_sitemap.py` |
| Témoin source | `scripts/build_sitemap_full.py` |

Témoins négatifs légitimes (le motif ne doit jamais les détecter) : `sticky-mobile.js`, `call-tracking.js`.

## Invariants protégés

Aucune page HTML servie modifiée ; aucun sitemap modifié ; `vercel.json`, `vercel-ignore.sh`, `sticky-mobile.js` (1 415 HTML), `call-tracking.js` (2 433 HTML) inchangés octet pour octet ; canonical, robots, JSON-LD, tel, WhatsApp, CTA, GA4, Consent Mode, RGPD, liens, prix, séparation des métiers inchangés.

## Régénération

Sans objet : aucun fichier généré dans ce lot (aucun sitemap, aucune page).

## Chaîne de preuve visée

source → `git diff --stat` → `git ls-files` → HTTP production (inchangée, non déployée) → DOM non requis (aucune page servie touchée) → production non autorisée (pas de merge).

## STOP autorisés

valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · résultat non déterministe · périmètre dépassé.

## Commande de clôture

```bash
cd /Users/admin/work/Sites/_worktrees/cu-menage-20261201
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 00fbde8c8 --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern '[M]ISSION_HERMES|[c]ommit_batches|[i]nject_stickybar|[g]en_sitemap[.]py|[b]uild_sitemap_(full|root)[.]py' \
  --witness 'visible=MISSION_HERMES_P0.5_2026-07-02.md' \
  --witness 'meta=MISSION_HERMES_P0.5B_2026-07-02.md' \
  --witness 'jsonld=MISSION_HERMES_P0.6_DOMINATION_2026-07-03.md' \
  --witness 'accents=commit_batches.py' \
  --witness 'subdir=inject_stickybar.py' \
  --witness 'snapshot=scripts/gen_sitemap.py' \
  --witness 'source=scripts/build_sitemap_full.py' \
  --neg-witness 'sticky-mobile.js' \
  --neg-witness 'call-tracking.js' \
  --allow-ctx 'witness|moin' \
  --source-proof 'menage: 7 fichiers supprimes sur grep 0-appelant (GATES.md section Source active) ; NORTE-GOVERNANCE.md copie du depot principal sha256 16410129bc400f24ab0ba4d924811223fbe90074bbab2764cded9e8d2a34c365 ; 0 page HTML et 0 sitemap modifies' \
  --expect 5 --level source
```

Le run porte sur le commit de code `aa6fb504e` (12 fichiers). Ce fichier est commité juste après l'exécution : une réexécution doit utiliser `--ref aa6fb504e`, pas le HEAD de la branche.
