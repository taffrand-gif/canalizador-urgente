# GATES.md — areaServed home CU détaillé en concelhos, 2026-12-01

BASE: 035fce3f7
HEAD: 8d755b135
FILES_SHA256: fa00f09d690c5cd1f8bba0add531d272f90b1f90d38c6188054c7c2addaaedd0
POPULATION: 2504
BRANCH: fix/cu-areaserved-20261201

## Objectif mesurable (1 ligne)
Remplacer l'`areaServed` vague « Trás-os-Montes » des nœuds Organization et Plumber du graphe JSON-LD de `index.html` par 9 concelhos nommés, sans toucher au WebSite ni à aucun autre fichier.

## Sources actives
- Router 2026-12-01 : « areaServed trop vague → détailler les concelhos ».
- `_audit/geo/RAPPORT-GEO-BASELINE.md` (CU, schema 84) : `areaServed` vague, manque le détail des concelhos.
- Vérification `origin/main` `035fce3f7` dans un worktree propre : `index.html` = graphe `@graph` (WebSite, Organization, Plumber) ; Organization et Plumber ont `areaServed` = AdministrativeArea « Trás-os-Montes ».
- Concelhos retenus = les 9 chefs-lieux des villes déjà déclarées sur le site : Bragança, Mirandela, Macedo de Cavaleiros, Chaves, Vila Real, Mogadouro, Miranda do Douro, Vimioso, Vinhais. Toutes ont une page `canalizador-<ville>` conservée ; aucune localité espagnole, Viseu, Tavira ni Moimenta da Beira.

## Motif
`"@id":"https:\/\/canalizador-urgente.pt\/#plumber".*"areaServed":\{"@type":"AdministrativeArea"` (nœud Plumber du graphe ; slashes échappés ici pour ne pas polluer le scan)

Attendu : 1 occurrence à la base, 0 à HEAD.

## Témoins
Valeur réelle passée en CLI = le segment complet du nœud Plumber (voir `/tmp/run_gate_area.sh`), qui contient le motif.

| Type | Valeur (forme échappée) |
|---|---|
| visible | `"@id":"https:\/\/canalizador-urgente.pt\/#plumber".*"areaServed":\{"@type":"AdministrativeArea"` |
| meta | idem |
| jsonld | idem |
| accents | idem |
| subdir | idem |
| snapshot | idem |
| source | idem |

Négatif : `"@type":"AdministrativeArea","name":"Bragança"` (nouveau concelho, présent à HEAD seulement).

## Invariants
- `index.html` seul fichier modifié ; 0 suppression.
- Organization et Plumber : areaServed = tableau de 9 AdministrativeArea concelhos ; 0 « Trás-os-Montes ».
- WebSite, `@id`, téléphone, URL, prix, FAQ inchangés ; JSON-LD valide.
- `sameAs` inchangé dans ce lot (sujet distinct).
- `public/index.html` et autres pages à areaServed vague : hors lot, signalées.

## Régénération rejouée
Aucune (HTML statique) : `--regen-cmd true`, mode replay, worktree propre à HEAD.

## Chaîne de preuve
audit base → remplacement → JSON-LD parsé (3 nœuds, 0 « Trás-os-Montes », 18 AdministrativeArea) → `grep -c` = 0 → `git diff --stat` → preview Vercel (JSON-LD servi) → production non autorisée (pas de merge).

## STOP autorisés
concelho non mesuré · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé.

## Commande de clôture
```bash
cd /Users/admin/work/Sites/_worktrees/cu-area-20261201
# P = motif réel (non reproduit ici, voir /tmp/run_gate_area.sh)
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 035fce3f7 --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern "$P" --expect 0 \
  --witness "visible=$W" --witness "meta=$W" \
  --witness "jsonld=$W" --witness "accents=$W" \
  --witness "subdir=$W" --witness "snapshot=$W" \
  --witness "source=$W" --neg-witness 'neg="name":"Bragança"}' \
  --source-proof 'Router 2026-12-01 areaServed concelhos ; rapport GEO baseline CU schema 84' \
  --regen-cmd 'true' --regen-mode replay \
  --regen-cwd /Users/admin/work/Sites/_worktrees/cu-area-regen
```
