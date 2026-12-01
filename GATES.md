# GATES.md — 301 des 21 doublons canalizador-torneira (CU), 2026-12-01

BASE: 035fce3f7
HEAD: 7027af4b1
FILES_SHA256: 019cd5f5ff1f0bb7c60fa536822d9166f3ca44bd2a34499eb2641db50de71384
POPULATION: 2504
BRANCH: fix/cu-torneira-301-20261201

## Objectif mesurable (1 ligne)
Ramener à 0 les 21 entrées `canalizador-torneira-*` du sitemap et rediriger chacune en 301 vers la page `canalizador-<ville>` correspondante, sans toucher aux autres URLs ni aux fichiers HTML.

## Sources actives
- Router 2026-12-01 : « 21 URLs /canalizador-torneira-* self-canonical avec les mêmes titres que /canalizador-<ville> → 301 vers la page ville, retrait du sitemap ».
- `_audit/geo/RAPPORT-GEO-BASELINE.md` (CU, citabilité 81, canonicals 10/20) : 21 URLs torneira, titres identiques, canonical self ; preuve `/canalizador-torneira-braganca` → 200.
- Vérification locale `035fce3f7` : 21 `<loc>` torneira dans `sitemap.xml` (sur 1457), 21 fichiers torneira, 21 pages ville cibles présentes, 0 redirect torneira dans `vercel.json`, 14/21 titres strictement identiques et 7 variantes (même contenu, doublon confirmé).

## Motif
`<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-`

Attendu : 21 occurrences à la base, 0 à HEAD.

## Témoins
| Type | Valeur |
|---|---|
| visible | `<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-alfandega-da-fe</loc>` |
| meta | `<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-braganca</loc>` |
| jsonld | `<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-chaves</loc>` |
| accents | `<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-carrazeda-de-ansiaes</loc>` |
| subdir | `<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-vila-nova-de-foz-coa</loc>` |
| snapshot | `<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-` |
| source | `<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-vinhais</loc>` |

Négatif : `<loc>https://canalizador-urgente.pt/canalizador-braganca</loc>` (page ville conservée).

## Invariants
- 4 sitemaps (`sitemap.xml`, `public/sitemap.xml`, `sitemap-villages.xml`, `public/sitemap-villages.xml`) : 84 lignes torneira retirées (21×4) ; 1457→1436 et 1343→1322 ; XML valide, 0 doublon.
- `vercel.json` : 21 règles ajoutées `{"source":"/canalizador-torneira-<ville>","destination":"/canalizador-<ville>","statusCode":301}` ; règles existantes inchangées ; JSON valide.
- Les 21 fichiers HTML torneira ne sont pas modifiés (la redirection les rend inatteignables, le fichier reste dans git).
- Aucun autre fichier modifié ; aucune suppression de fichier.

## Régénération rejouée
Aucune (fichiers statiques édités à la main) : `--regen-cmd true`, mode replay, worktree propre à HEAD.

## Chaîne de preuve
audit base (21) → retrait sitemap + 21 redirects → `grep -c` = 0 → validation XML et JSON → `git diff --stat` → preview Vercel : `/canalizador-torneira-braganca` 301 → `/canalizador-braganca` 200, sitemap 1436 → production non autorisée (pas de merge).

## STOP autorisés
cible ville manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé.

## Commande de clôture
```bash
cd /Users/admin/work/Sites/_worktrees/cu-torneira-20261201
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 035fce3f7 --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern '<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-' --expect 0 \
  --witness 'visible=<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-alfandega-da-fe</loc>' \
  --witness 'meta=<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-braganca</loc>' \
  --witness 'jsonld=<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-chaves</loc>' \
  --witness 'accents=<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-carrazeda-de-ansiaes</loc>' \
  --witness 'subdir=<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-vila-nova-de-foz-coa</loc>' \
  --witness 'snapshot=<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-' \
  --witness 'source=<loc>https:\/\/canalizador-urgente.pt\/canalizador-torneira-vinhais</loc>' \
  --neg-witness 'neg=<loc>https://canalizador-urgente.pt/canalizador-braganca</loc>' \
  --source-proof 'Router 2026-12-01 (doublons torneira 301) + rapport GEO baseline CU (21 URLs self-canonical)' \
  --regen-cmd 'true' --regen-mode replay \
  --regen-cwd /Users/admin/work/Sites/_worktrees/cu-torneira-regen
```
