# GATES.md — Lot P0 Espagne (Andavías / Oímbra / perguntas frequentes), 2026-12-01

BASE: 1695fdda3
HEAD: 74a0c255e
FILES_SHA256: 679d5c42c04345eeb4467689feb398aebb7f894f00fe652fcfc260262da70c2e
POPULATION: 2611
BRANCH: fix/cu-p0-espagne-20261201

## Objectif mesurable (1 ligne)

Ramener à 0 les affirmations « [A]ndavías / [O]ímbra — aldeia na região de Trás-os-Montes » et la réponse « Sim » à la couverture espagnole de la FAQ, sortir les 2 pages Espagne des 4 sitemaps et les rendre noindex côté serveur, sans toucher aux autres pages ni aux prix.

## Sources actives

- `NORTE-GOVERNANCE.md` §1 : Espagne sans promesse, noindex + hors sitemap, formulation géo neutre unique « A disponibilidade é confirmada conforme a localização e a situação operacional. » ; aucune suppression sans GO.
- `_audit/conformite/PERIMETRE-2026-12-01.md` (P0 Andavías = Zamora, Oímbra = Ourense, pages CU 200 et dans les sitemaps).
- `_governance/20-BUSINESS-FACTS.json` : pas de délai garanti ; prix 70+30 / 100+50.

## Motif

`([A]ndavías|[O]ímbra) — aldeia na região|[S]im, zonas raianas cobertas`

Attendu : 3 occurrences au départ (1 [A]ndavías, 1 [O]ímbra, 1 FAQ), 0 après correction. Les 157 autres pages qui emploient « aldeia na região de Trás-os-Montes » pour des villages portugais sont hors motif (préfixe de localité exigé).

## Témoins

| Type | Valeur |
|---|---|
| visible | `[A]ndavías — aldeia na região` |
| meta | `[O]ímbra — aldeia na região` |
| jsonld | `[A]ndavías — aldeia na região` |
| accents | `[A]ndavías — aldeia na região` |
| subdir | `[O]ímbra — aldeia na região` |
| snapshot | `[S]im, zonas raianas cobertas` |
| source | `[S]im, zonas raianas cobertas` |

## Invariants

- `perguntas-frequentes.html` : seul le bloc FAQ « zonas raianas » change (question + réponse) ; les autres FAQ, prix, JSON-LD et liens restent identiques.
- `canalizador-andavas.html` / `canalizador-ombra.html` : seuls le bloc `local-ctx` et la réponse FAQ « Servem aldeias pequenas? » changent ; canonical, title, H1, JSON-LD et prix inchangés.
- `vercel.json` : 2 blocs headers ajoutés (noindex, follow), JSON valide, aucun autre en-tête modifié.
- `scripts/spain_excluded_slugs.txt` : 2 slugs ajoutés, 30 existants inchangés.
- Sitemaps : seules les 2 URLs Andavías/Oímbra retirées (sitemap.xml, sitemap-villages.xml, miroirs public/).

## Régénération rejouée

`--regen-cmd 'python3 scripts/build_sitemap_full.py && python3 scripts/sitemap_purge.py'` en mode `replay`, worktree propre à HEAD : rc 0 ×2, idempotent, 0 fichier produit après commit des sitemaps.

## Chaîne de preuve

source (audit + gouvernance) → code + purge → régénération rejouée → `git diff --stat` → HTTP production avant (200, claim servi) → preview après (noindex servi, URL absente du sitemap) → production non autorisée (pas de merge).

## STOP autorisés

valeur métier manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé.

## Commande de clôture

```bash
cd /Users/admin/work/Sites/_worktrees/cu-p0-espagne-20261201
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 1695fdda3 --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern '([A]ndavías|[O]ímbra) — aldeia na região|[S]im, zonas raianas cobertas' \
  --neg-witness 'A disponibilidade é confirmada conforme a localização' \
  --regen-cmd 'python3 scripts/build_sitemap_full.py && python3 scripts/sitemap_purge.py' \
  --regen-mode replay --regen-cwd /Users/admin/work/Sites/_worktrees/cu-p0-espagne-regen \
  --source-proof 'NORTE-GOVERNANCE.md section 1 (Espagne noindex + hors sitemap, formulation neutre) ; audit PERIMETRE-2026-12-01.md P0 Andavías/Oímbra ; 0 promesse Espagne' \
  --expect 0 --level source
```
