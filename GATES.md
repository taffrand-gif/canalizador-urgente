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

## Gate : non applicable
Le défaut est une **absence** de clé (`sameAs`), pas une chaîne mesurable : aucun motif de défaut ne peut distinguer `index.html` des 656 pages qui portent déjà un sameAs frères. Le gate `done-gate.py` exige un motif absent à HEAD ; il ne peut pas prouver une addition. Preuve déterministe à la place (ci-dessous), conformément à la Definition of Done (« vérification par commande »).

## Preuve déterministe
```bash
python3 - <<'PY'
import io, json, re
t = io.open('index.html', encoding='utf-8').read()
d = json.loads(re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)[0])
for g in d['@graph']:
    if g['@type'] in ('Organization', 'Plumber'):
        assert g['sameAs'] == ['https://canalizador-norte-reparos.pt', 'https://eletricista-norte-reparos.pt', 'https://eletricista-urgente.pt'], g['sameAs']
print('sameAs OK 2 noeuds x 3 URLs')
PY
```

Résultat : `sameAs OK 2 noeuds x 3 URLs` ; `git diff --stat` = `index.html | 2 +-` (1 insertion, 1 suppression).

## Invariants
- `index.html` seul fichier modifié ; 0 suppression.
- Organization et Plumber : `sameAs` = exactement 3 URLs ; autres clés inchangées ; JSON-LD valide.
- Aucune auto-référence `canalizador-urgente.pt` dans sameAs.
- Fixando absent (blocage documenté).

## Chaîne de preuve
audit base (0 sameAs) → ajout → JSON-LD parsé (2 nœuds × 3 URLs) → `git diff --stat` → preview Vercel (JSON-LD servi) → production non autorisée (pas de merge).

## STOP autorisés
URL Fixando non fournie (blocage acté) · conflit de PR · changement de base · résultat non déterministe.
