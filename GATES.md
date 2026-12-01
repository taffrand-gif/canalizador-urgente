# GATES — lot zones CU 2026-12-01

## Objectif

Corriger le mapping des localités mal rattachées (audit Nominatim + OSRM, routeur 14:17) : 39 pages de localités dont le concelho réel n'est pas parmi les concelhos desservis passent en 410 réel, sortent des 4 sitemaps et du maillage ; les localités réellement dans un concelho desservi restent. Corriger la grille de déplacement 15–65 € encore servie (doctrine 30 € jour / 50 € nuit) et neutraliser la formulation « zonas fronteiriças » de la homepage.

## Définition du lot

- 39 pages supprimées (liste bare, sans préfixe URL) : mancelos, fregim, lufrei, freixo-de-cima, freixo-de-baixo, borba-de-godim, gatao, sanche, vila-cha-do-marao, chapa, fridao, olo, canadelo, salvador-do-monte, padronelo, jazente, carvalho-de-rei, folhada, gouveia-sao-simao, carnicaes, freches, vale-do-seixo, cogula, tamanhos, ribeira-do-freixo, moreira-de-rei, castaide, rio-de-mel, terrenho, torre-do-terrenho, valdujo, pena-verde, eirado, casal-do-monte, baldos, vila-garcia, monteiras, colo-de-pito, mezio.
- `data/localidades.json` : ces 39 entrées retirées des clés mondim-de-basto, mesao-frio, sernancelhe, lamego.
- `vercel.json` : 39 règles statusCode 410, destination `/`, source sans `.html`.
- `sitemap.xml`, `public/sitemap.xml`, `sitemap-villages.xml`, `public/sitemap-villages.xml` : 39 entrées retirées par fichier.
- Maillage : 0 lien résiduel vers ces pages dans les HTML servis.
- Prix : 0 occurrence de l'ancienne grille 15/25/35/45/55/65 € dans les cartes du guide, 0 « 15€ » dans le hero de la page Mirandela et les titres Castelãos/Açoreira.
- Homepage : 0 « zonas fronteiriças », 0 « fronteira galega ».

## Checks (avant code, écrits avant la modification)

1. `git diff --name-status BASE..HEAD -- '*.html'` : 39 suppressions, aucune page conservée supprimée.
2. Gate SOURCE : le motif (39 slugs, préfixe URL, `.html` optionnel, frontière `-`) doit passer de N occurrences à 0 dans `--ext html,xml` ; population 2504 → recalculée.
3. `python3` sur `data/localidades.json` : 0 entrée portant un des 39 noms ; les localités conservées (Campanhó, Bilhó, Paradança, Sobral Pichorro) restent présentes.
4. `python3` sur `vercel.json` : 39 sources 410 avec destination `/`, 0 doublon, JSON valide.
5. `grep -c` par sitemap : 0 occurrence des 39 slugs.
6. `python3` scan HTML : 0 href contenant un des 39 slugs (hors règles vercel).
7. `python3` : guide sans `<small>15 €|25 €|35 €|45 €|55 €|65 €</small>` ; page Mirandela sans `<p>15€</p>` ; titres Castelãos/Açoreira sans « 15€ ».
8. `python3` : `index.html` sans « zonas fronteiriças » ni « fronteira galega » ; phrase de disponibilité opérationnelle présente.

## Gate

Commande dans `/tmp/run_gate_zones.sh` (done-gate v3.14, base 035fce3f7, ref = commit code, ext html,xml, regen replay en worktree détaché). Le motif n'est pas recopié ici.

HEAD: deffdd9fa
FILES_SHA256: 5f0877034164a667c977f78da9e0aefa703c77a94714da406e19ed14af74aba7
POPULATION: 2414
BASE: 035fce3f71ac7d9fc7cf5332c9690d37a2af375a

FINI = [commande] [population] [commit] [audit router 14:17 + fichier ZONES-INTERVENTION-2026-12-01] [SOURCE] [production NON VÉRIFIÉE] [exceptions 0]

## Résultat gate (2026-12-01 14:40 UTC)

`/tmp/run_gate_zones2.sh` → exit 6. SOURCE : 2414 fichiers scannés, résiduel 0 ; LOT : 76 fichiers (37 scannés, 39 supprimés, 0 exclus), occurrences 259 → 0. RÉGÉNÉRATION replay au ref deffdd9fa : OK. INVARIANTS : 29 pages HTML comparées base→HEAD, 4 changements ciblés admis par `scope-manifest.json` (title Mirandela, JSON-LD homepage, liens guide, prices 4 pages via `price_changes`), non couverts : aucun. NON VÉRIFIÉ : BUILD, HTTP, DOM, PREVIEW, PRODUCTION, ROLLBACK.

FINI = [/tmp/run_gate_zones2.sh] exit 6 | [population] 2414/2414 (lot 76) | [commit] deffdd9fa97c | [source] audit router 14:17 (Nominatim + OSRM) + ZONES-INTERVENTION-2026-12-01 | [niveau] PASS_SOURCE + PASS_REGEN | [production] NON VÉRIFIÉE (PR draft, pas de merge) | [exceptions] 0
