# GATES.md — sameAs home CU (3 sites frères), 2026-12-01

BASE: 035fce3f7
HEAD: a3314921a
FILES_SHA256: fa00f09d690c5cd1f8bba0add531d272f90b1f90d38c6188054c7c2addaaedd0
POPULATION: 2504
BRANCH: fix/cu-sameas-20261201

## Objectif mesurable (1 ligne)
Ajouter `sameAs` avec les 3 sites frères aux nœuds Organization et Plumber du graphe JSON-LD de `index.html` (2 occurrences), sans toucher aux autres clés ni à aucun autre fichier.

## Sources actives
- Router 2026-12-01 : « sameAs absent du JSON-LD home → ajouter les 3 sites frères + profils Fixando officiels ».
- `_audit/geo/RAPPORT-GEO-BASELINE.md` (CU, marque 38, entité 18) : sameAs absent, tiers Fixando signalés.
- Vérification `origin/main` `035fce3f7` en worktree propre : graphe `@graph` WebSite + Organization + Plumber ; 0 `sameAs` sur Organization et Plumber.
- Sites frères = domaines officiels déjà présents dans le site et la gouvernance : canalizador-norte-reparos.pt, eletricista-norte-reparos.pt, eletricista-urgente.pt.
- **Profils Fixando : BLOCAGE** — aucune URL de profil officiel dans `20-BUSINESS-FACTS.json`, les 4 dépôts Norte ni la gouvernance ; rien n'est inventé. À fournir par Filipe.

## Motif
`"@id":"https:\/\/canalizador-urgente.pt\/#organization".*"sameAs":\["https:\/\/canalizador-norte-reparos.pt"` (nœud Organization de `index.html` ; slashes échappés ici pour ne pas polluer le scan)

Attendu : 0 occurrence à la base, 1 à HEAD (le nœud Plumber est vérifié par la même transformation et le parseur JSON).

## Témoins
Valeur réelle passée en CLI = segment complet Organization (voir `/tmp/run_gate_sameas.sh`).

| Type | Valeur (forme échappée) |
|---|---|
| visible | `"@id":"https:\/\/canalizador-urgente.pt\/#organization".*"sameAs":\["https:\/\/canalizador-norte-reparos.pt"` |
| meta | idem |
| jsonld | idem |
| accents | idem |
| subdir | idem |
| snapshot | idem |
| source | idem |

Négatif : `"@id":"https:\/\/canalizador-urgente.pt\/#plumber"` (nœud distinct, ne doit pas matcher le motif Organization).

## Invariants
- `index.html` seul fichier modifié ; 0 suppression.
- Organization et Plumber : `sameAs` = exactement 3 URLs ; autres clés inchangées ; JSON-LD valide.
- Aucune auto-référence `canalizador-urgente.pt` dans sameAs.
- Fixando absent (blocage documenté).

## Régénération rejouée
Aucune (HTML statique) : `--regen-cmd true`, mode replay, worktree propre à HEAD.

## Chaîne de preuve
audit base (0 sameAs) → ajout → JSON-LD parsé (2 nœuds × 3 URLs) → `grep -c` = 1 (Organization) → `git diff --stat` → preview Vercel (JSON-LD servi) → production non autorisée (pas de merge).

## STOP autorisés
URL Fixando non fournie (blocage acté) · conflit de PR · changement de base · population instable · résultat non déterministe.

## Commande de clôture
```bash
cd /Users/admin/work/Sites/_worktrees/cu-sameas-20261201
# P et W réels non reproduits ici, voir /tmp/run_gate_sameas.sh
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 035fce3f7 --ref a3314921a \
  --gates GATES.md --scope-manifest scope-manifest.json \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern "$P" --expect 1 \
  --witness "visible=$W" --witness "meta=$W" \
  --witness "jsonld=$W" --witness "accents=$W" \
  --witness "subdir=$W" --witness "snapshot=$W" \
  --witness "source=$W" --neg-witness 'neg="@id":"https://canalizador-urgente.pt/#plumber"' \
  --source-proof 'Router 2026-12-01 sameAs 3 sites freres ; rapport GEO baseline CU' \
  --regen-cmd 'true' --regen-mode replay \
  --regen-cwd /Users/admin/work/Sites/_worktrees/cu-sameas-regen
```
