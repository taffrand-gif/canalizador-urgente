# GATES — lot liens internes CU 2026-12-01

## Objectif
Supprimer les liens internes cassés des pages servies de `canalizador-urgente.pt`, en particulier les 3 211 liens morts de `indice-a-z.html`, et retirer les liens qui pointent vers des pages 410 ou des localités espagnoles hors zone. Aucun contenu commercial, prix ou promesse de délai n'est ajouté.

## Définition du lot
- `indice-a-z.html` : suppression des ancres dont la cible n'existe pas ou répond 410 ; suppression des sections devenues vides ; compteur mis à jour.
- Pages servies (hors `_archive`) : correction des fautes de slug évidentes (`canalizador-gradssimo` → `canalizador-gradissimo`, `distritos/bragana` → `distritos/braganca`, `canalizador-urgente-macedo` → `canalizador-urgente-macedo-de-cavaleiros`, `contacto` → `contactos`, `zonas-de-intervencao` → `zonas-deslocacao`).
- Liens vers des pages 410, des localités espagnoles ou des articles de blog supprimés : ancre retirée, texte conservé.
- Liens électriques présents dans les guides CU : ancre retirée, le site CU ne revendique pas le service électrique.
- Aucun fichier `_archive` modifié.

## Checks
1. `python3 /tmp/check_links_served.py` : 0 lien interne cassé sur les 2 378 pages servies (avant : 3 601).
2. `python3 /tmp/check_410_links.py` : 0 lien vers une des 137 règles 410 (avant : 1).
3. `indice-a-z.html` : toutes les ancres restantes résolvent un fichier servi ; plus aucune section vide ; compteur = nombre d'ancres.
4. Diff limité aux balises `<a>` et au compteur de l'indice ; 0 modification de prix, titre, description ou JSON-LD.
5. Gate SOURCE : motif `canalizador-gradssimo` = 0 occurrence dans le lot.

## Gate
Commande : `python3 ~/agents/done-gate/done-gate.py --repo . --base 1597fa91a --ref b04bcef2a --gates GATES.md --scope-manifest scope-manifest.json --ext html,md --pattern 'href="/canalizador-gradssimo"' --expect 0 --lot-files-expect 268 --witness 'visible=href="/canalizador-gradssimo"' --witness 'meta=href="/canalizador-gradssimo"' --witness 'jsonld=href="/canalizador-gradssimo"' --witness 'accents=href="/canalizador-gradssimo"' --witness 'subdir=href="/canalizador-gradssimo"' --witness 'snapshot=href="/canalizador-gradssimo"' --witness 'source=href="/canalizador-gradssimo"' --neg-witness 'neg=href="/canalizador-gradissimo"' --source-proof 'audit liens internes 2026-12-01 : 3 601 casses avant, 0 apres sur 2 378 pages servies ; verificateur /tmp/check_links_served.py' --regen-cmd 'true' --regen-mode replay --regen-cwd /Users/admin/work/Sites/_worktrees/cu-links-regen`.
HEAD: b04bcef2a
FILES_SHA256: b64954ce7cdd08a12f6d58a15a96acd793d2baf09d3d8b1ec3924d6f45ce28f5
POPULATION: 2490
BASE: 1597fa91a

## Résultat gate (2026-12-01 17:22 UTC)
`done-gate` → **exit 6** : POPULATION 2490 ; SOURCE résiduel 0 ; LOT 268 fichiers (267 HTML + GATES, 0 exclu) ; motif `href="/canalizador-gradssimo"` 120 → 0 ; RÉGÉNÉRATION replay OK ; INVARIANTS 267 pages comparées, 211 changements `links` admis, non couverts : aucun.
FINI = [commande] exit 6 | [population] 2490/2490 (lot 268) | [commit] b04bcef2a618 | [source] audit liens 2026-12-01 + /tmp/check_links_served.py | [niveau] PASS_SOURCE + PASS_REGEN | [production] NON VÉRIFIÉE | [exceptions] 0
