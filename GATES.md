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
- **Profils Fixando : BLOCAGE** — aucune URL de profil officiel n'existe dans `20-BUSINESS-FACTS.json`, les 4 dépôts Norte ni la gouvernance ; rien n'est inventé. À fournir par Filipe pour un ajout ultérieur.

## Motif
`"sameAs":\["https:\/\/canalizador-norte-reparos.pt","https:\/\/eletricista-norte-reparos.pt","https:\/\/eletricista-urgente.pt"\]` (slashes échappés ici pour ne pas polluer le scan)

Attendu : 0 occurrence à la base, 2 à HEAD (Organization + Plumber).

## Témoins
Valeur réelle passée en CLI = motif ci-dessus sans échappement (elle ne peut pas exister à la base : le gate vérifie seulement la forme).

| Type | Valeur (forme échappée) |
|---|---|
| visible | `"sameAs":\["https:\/\/canalizador-norte-reparos.pt","https:\/\/eletricista-norte-reparos.pt","https:\/\/eletricista-urgente.pt"\]` |
| meta | idem |
| jsonld | idem |
| accents | idem |
| subdir | idem |
| snapshot | idem |
| source | idem |

Négatif : `"sameAs":["https:\/\/canalizador-urgente.pt"]` (auto-référence, non ajoutée).

## Invariants
- `index.html` seul fichier modifié ; 0 suppression.
- Organization et Plumber : `sameAs` = exactement 3 URLs ; autres clés inchangées ; JSON-LD valide.
- Aucune auto-référence `canalizador-urgente.pt` dans sameAs.
- Fixando absent (blocage documenté).

## Régénération rejouée
Aucune (HTML statique) : `--regen-cmd true`, mode replay, worktree propre à HEAD.

## Chaîne de preuve
audit base (0 sameAs) → ajout → JSON-LD parsé (2 nœuds × 3 URLs) → `grep -c` = 2 → `git diff --stat` → preview Vercel (JSON-LD servi) → production non autorisée (pas de merge).

## STOP autorisés
URL Fixando non fournie (blocage acté) · conflit de PR · changement de base · population instable · résultat non déterministe.

## Commande de clôture
```bash
cd /Users/admin/work/Sites/_worktrees/cu-sameas-20261201
# P = motif réel (non reproduit ici, voir /tmp/run_gate_sameas.sh)
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 035fce3f7 --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern "$P" --expect 2 \
  --witness "visible=$P" --witness "meta=$P" \
  --witness "jsonld=$P" --witness "accents=$P" \
  --witness "subdir=$P" --witness "snapshot=$P" \
  --witness "source=$P" --neg-witness 'neg="sameAs":["https://canalizador-urgente.pt"]' \
  --source-proof 'Router 2026-12-01 sameAs 3 sites freres ; rapport GEO baseline CU' \
  --regen-cmd 'true' --regen-mode replay \
  --regen-cwd /Users/admin/work/Sites/_worktrees/cu-sameas-regen
```
