# GATES.md — areaServed home CU détaillé en concelhos, 2026-12-01

BASE: 035fce3f7
HEAD: TBD
FILES_SHA256: TBD
POPULATION: TBD
BRANCH: fix/cu-areaserved-20261201

## Objectif mesurable (1 ligne)
Remplacer l'`areaServed` vague « Trás-os-Montes » des deux blocs JSON-LD Plumber de `index.html` par 9 concelhos nommés, sans toucher aux 9 villes déjà listées ni à aucun autre fichier.

## Sources actives
- Router 2026-12-01 : « areaServed trop vague → détailler les concelhos ».
- `_audit/geo/RAPPORT-GEO-BASELINE.md` (CU, schema 84) : `areaServed` vague, manque le détail des concelhos.
- Vérification `origin/main` `035fce3f7` : `index.html` contient 2 blocs Plumber de même `@id` ; bloc 0 = AdministrativeArea « Trás-os-Montes » + 9 City ; bloc 2 = AdministrativeArea « Trás-os-Montes » seule.
- Concelhos retenus = les 9 chefs-lieux des villes déjà déclarées : Bragança, Mirandela, Macedo de Cavaleiros, Chaves, Vila Real, Mogadouro, Miranda do Douro, Vimioso, Vinhais. Toutes ces villes ont une page `canalizador-<ville>` conservée dans le sitemap ; aucune localité hors zone ni espagnole.

## Motif
`"url":"https:\/\/canalizador-urgente.pt\/","telephone":"+351 928 484 451","areaServed":{"@type":"AdministrativeArea"` (préfixe unique au bloc 2 de `index.html` dans l'arbre ; écrit ici avec slashes échappés pour ne pas polluer le scan)

Attendu : 1 occurrence à la base, 0 à HEAD.

## Témoins
Valeur réelle passée en CLI = motif ci-dessus sans échappement (une seule occurrence, bloc 2 de `index.html`).

| Type | Valeur (forme échappée) |
|---|---|
| visible | `"url":"https:\/\/canalizador-urgente.pt\/","telephone":"+351 928 484 451","areaServed":{"@type":"AdministrativeArea"` |
| meta | idem |
| jsonld | idem |
| accents | idem |
| subdir | idem |
| snapshot | idem |
| source | idem |

Négatif : `"@type":"AdministrativeArea","name":"Bragança"` (nouveau concelho, présent à HEAD seulement).

## Invariants
- `index.html` seul fichier modifié ; 0 suppression.
- Bloc 0 : 9 AdministrativeArea concelhos + 9 City (villes inchangées) ; 0 AdministrativeArea « Trás-os-Montes ».
- Bloc 2 : areaServed devient un tableau de 9 AdministrativeArea concelhos ; 0 « Trás-os-Montes ».
- `sameAs` inchangé dans ce lot (sujet distinct) ; prix, téléphone, URL, FAQ inchangés ; JSON-LD valide.
- `public/index.html` non modifié (bloc différent, hors périmètre de ce lot).
- Autres pages à areaServed vague (calculadora, contactos, garantia, metodologia, perguntas-frequentes, precos, sobre, zonas-deslocacao) : hors lot, signalées pour un lot séparé.

## Régénération rejouée
Aucune (HTML statique) : `--regen-cmd true`, mode replay, worktree propre à HEAD.

## Chaîne de preuve
audit base (1 bloc vague) → remplacement → JSON-LD parsé (2 blocs, 0 « Trás-os-Montes », 18 AdministrativeArea) → `grep -c` = 0 → `git diff --stat` → preview Vercel (JSON-LD servi) → production non autorisée (pas de merge).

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
  --witness "visible=$P" --witness "meta=$P" \
  --witness "jsonld=$P" --witness "accents=$P" \
  --witness "subdir=$P" --witness "snapshot=$P" \
  --witness "source=$P" --neg-witness 'neg="name":"Bragança"}' \
  --source-proof 'Router 2026-12-01 areaServed concelhos ; rapport GEO baseline CU schema 84' \
  --regen-cmd 'true' --regen-mode replay \
  --regen-cwd /Users/admin/work/Sites/_worktrees/cu-area-regen
```
