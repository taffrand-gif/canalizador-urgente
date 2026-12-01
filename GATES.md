# GATES — lot zones CU 2026-12-01 (corrigé 44 concelhos)

## Objectif

Corriger le lot zones après le calcul complet des 308 concelhos PT (Overpass + Nominatim + OSRM) : 44 concelhos sont dans la zone ≤130 km. Amarante, Trancoso, Guarda, Aguiar da Beira et Fornos de Algodres sont dans la zone : leurs freguesias ne sont pas supprimées mais re-étiquetées au concelho réel. Seules restent hors zone Vila Garcia (freguesia sud de Guarda, 143,8 km), Gouveia (150,7), Borba de Godim (Felgueiras 137,1), Baldos (Moimenta da Beira 137,8), Monteiras, Colo de Pito et Mezio (Castro Daire 136,5). Les 11 concelhos manquants sont ajoutés aux données avec pages concelho.

## Définition du lot

- 34 pages freguesia re-étiquetées : 17 Amarante (Mancelos, Fregim, Lufrei, Freixo de Cima, Freixo de Baixo, Gatão, Sanche, Vila Chã do Marão, Chapa, Fridão, Olo, Canadelo, Salvador do Monte, Padronelo, Jazente, Carvalho de Rei, Folhada), Cepelos (Amarante), 12 Trancoso, Pena Verde et Eirado (Aguiar da Beira), Moreira (Aguiar da Beira), Casal do Monte (Fornos de Algodres).
- 7 pages supprimées et couvertes par des règles 410 destination `/` : borba-de-godim, vila-garcia, gouveia-sao-simao, baldos, monteiras, colo-de-pito, mezio.
- 11 concelhos ajoutés à `data/concelhos.json` (indexable) et pages `concelhos/<slug>.html` générées : Mêda, Figueira de Castelo Rodrigo, Pinhel, Trancoso, Tarouca, Amarante, Almeida, Celorico da Beira, Guarda, Aguiar da Beira, Fornos de Algodres.
- `data/localidades.json` : 34 entrées déplacées vers le bon concelho, 7 hors zone retirées, clés des 11 concelhos ajoutées.
- Sitemaps : 7 entrées retirées, 11 pages concelho ajoutées dans `sitemap.xml` et `public/sitemap.xml`.
- Maillage : liens vers les 32 pages restaurées remis dans les 24 fichiers HTML, 0 lien vers les 7 pages hors zone.
- Prix : grille doctrine 30 €/70 € jour, 50 €/100 € nuit ; 4 pages avec ancien 15 € corrigées.

## Checks

1. 34 pages présentes, 7 absentes ; 0 ancien libellé « Mondim De Basto » ou « Mesao Frio ».
2. `data/localidades.json` : 34 entrées déplacées, 7 noms hors zone absents, 44 clés indexables.
3. `vercel.json` : 7 règles 410 destination `/` pour les 7 pages hors zone, 0 règle pour les 34 pages conservées ; JSON valide.
4. `sitemap.xml` et `public/sitemap.xml` : 44 pages concelho, 0 des 7 slugs supprimés, 32 pages restaurées présentes.
5. JSON-LD valide sur les pages restaurées et les 11 nouvelles pages.
6. Gate SOURCE : 0 occurrence des 7 slugs dans la population (html, xml, json, md) ; lot de 57 fichiers HTML changés.

## Gate

Commande dans `/tmp/run_gate_zones3.sh` (done-gate v3.14, base 035fce3f7, ref cc9153de4, regen replay en worktree détaché). Le motif n'est pas recopié ici.

HEAD: cc9153de4
FILES_SHA256: 4a87b5b3cf57a2f9c3a621d6725ef201c66a8bcd90284b752e7a9a371d13bfae
POPULATION: 2458
BASE: 035fce3f71ac7d9fc7cf5332c9690d37a2af375a

FINI = [commande] [population] [commit] [audit 44 concelhos + fichier CONCELHOS-ZONE-2026-12-01] [SOURCE] [production NON VÉRIFIÉE] [exceptions 0]

## Résultat gate (2026-12-01 15:24 UTC)

`/tmp/run_gate_zones3.sh` → exit 6. POPULATION 2458 ; SOURCE résiduel 0 ; LOT 67 fichiers (60 scannés, 7 supprimés), occurrences 41 → 0 ; RÉGÉNÉRATION replay OK ; INVARIANTS 50 pages comparées, 83 changements ciblés admis par `scope-manifest.json`, non couverts : aucun.

FINI = [/tmp/run_gate_zones3.sh] exit 6 | [population] 2458/2458 (lot 67) | [commit] cc9153de44c2 | [source] audit 44 concelhos (Overpass+Nominatim+OSRM) + CONCELHOS-ZONE-2026-12-01 | [niveau] PASS_SOURCE + PASS_REGEN | [production] NON VÉRIFIÉE (PR draft) | [exceptions] 0
