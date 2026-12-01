# GATES.md — Normalisation 410 destination « / » (CU), 2026-12-01
BASE: 035fce3f7
HEAD: 38c4180c7
FILES_SHA256: e4475836a0f305bce46caa694ea3a7b9e57d6bf0074f0ab6f7743c45cbd3fa75
POPULATION: 2504
BRANCH: fix/cu-410-destination-20261201

## Objectif mesurable (1 ligne)
Porter les 130 règles `statusCode 410` de `vercel.json` à destination `/` (20 actuellement non racine), sans toucher aux 369 règles 301 ni à aucun autre fichier, et valider le JSON.

## Sources actives
- Consigne router 2026-12-01 : « toute suppression de fichier exige une règle redirects statusCode 410 AVEC destination "/" dans vercel.json — Vercel rejette un déploiement sans destination (cause de l'erreur EU #586, corrigée par #587) ».
- `origin/main` `035fce3f7` (#571 mergée sur #569) : 500 redirects, 130×410, 369×301, 1×None ; 20×410 avec destination non racine.
- `_audit/2026-12-01-cu-suppression/RAPPORT.md` : #569 a ajouté 107 règles 410 avec destination `/`, déjà conformes.
- `vercel.json` : destination obligatoire ; valeur ignorée pour un 410, `/` est la valeur de référence.

## Motif
`"destination": "\/[^"]+", "statusCode": 410`

Attendu : 20 occurrences au départ, 0 après. Les 110 règles déjà en `/` ne matchent pas.

## Témoins
| Type | Valeur |
|---|---|
| visible | `"destination": "\/canalizador-urgente-a-gudina", "statusCode": 410` |
| meta | `"destination": "\/canalizador-cerezal-de-penahorcada", "statusCode": 410` |
| jsonld | `"destination": "\/canalizador-gallegos-del-ro", "statusCode": 410` |
| accents | `"destination": "\/canalizador-urgente-mós", "statusCode": 410` |
| subdir | `"destination": "\/canalizador-urgente-vilardevos", "statusCode": 410` |
| snapshot | `"destination": "\/canalizador-", "statusCode": 410` |
| source | `"destination": "\/canalizador-urgente-mêda", "statusCode": 410` |

## Invariants
- 130 règles 410 : seule la valeur `destination` change (20 non racine → `/`) ; `source` et `statusCode` inchangés.
- 369 règles 301 : inchangées (aucune destination touchée).
- Aucun autre fichier modifié ; JSON valide ; aucune suppression de fichier.
- Les 107 règles 410 de #569 restent en `/`.

## Régénération rejouée
Aucune (fichier de configuration statique, pas de générateur).

## Chaîne de preuve
audit `origin/main` (130×410, 20 non racine) → normalisation → `json.load` OK → comptage 130/130 en `/` → `git diff --stat` → preview Vercel (déploiement accepté) → production non autorisée (pas de merge).

## STOP autorisés
valeur métier manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé.

## Résultat gate (2026-12-01T12:43Z)
`exit 6 — PASS_SOURCE + PASS_REGEN` · population 2504/2504 · lot 2 · motif non racine 20→0 · résiduel 0 · 130/130 règles 410 en `/` · 369×301 inchangées · 0 exception · validation JSON rejouée rc 0×2 (aucun générateur pour un fichier de configuration).
NON VÉRIFIÉ : BUILD (site statique), HTTP/DOM, PREVIEW publique, PRODUCTION, ROLLBACK.

## Commande de clôture
```bash
cd /Users/admin/work/Sites/_worktrees/cu-410-20261201
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 035fce3f7 --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern '"destination": "\/[^"]+", "statusCode": 410' --expect 0
```
