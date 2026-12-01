# GATES — lot freguesias CU 2026-12-01

## Objectif
Chaque page concelho des 44 concelhos de la zone affiche la liste officielle de ses freguesias (708 au total), avec un lien vers la page freguesia quand elle existe. Les pages freguesias manquantes des concelhos ≤110 km sont créées en priorité, avec les faits officiels geoapi.pt (aire, population 2021, code postal, code INE) et la grille de prix de `20-BUSINESS-FACTS.json`.

## Définition du lot
- Source des noms : API officielle geoapi.pt (CAOP), 708 freguesias dans 44 concelhos, fichier `data/freguesias.json`.
- 46 pages freguesias simples créées (`canalizador-<slug>.html`) : concelhos dont la distance route est ≤110 km, noms sans union, sans homonyme et avec données officielles complètes.
- 44 pages `concelhos/<slug>.html` : section « Freguesias do concelho » avec la liste complète, liens vers les pages existantes (275) et nouvelles (46), 321 au total, texte simple pour les unions et homonymes non couverts.
- Sitemaps `sitemap.xml` et `public/sitemap.xml` : 46 entrées ajoutées.
- Générateur déterministe `scripts/gen_freguesias.py` ; données `data/freguesias.json`.
- Aucun prix, délai ou zone inventé. La recherche de fuite non destructive et le rapport assurance restent chez CNR (lien vers le site frère), pas chez CU.

## Checks
1. 46 pages créées, HTTP 200 en preview, 0 page en double, 0 slug hors zone.
2. 44 pages concelho avec la section `FREGUESIAS:START/END` et la liste officielle complète ; total 708 entrées, liens vers les pages existantes et nouvelles.
3. JSON-LD valide sur les 46 pages (Plumber, BreadcrumbList, FAQPage, Service) ; aucun service interdit, aucune mention Espagne, aucun délai chiffré.
4. Grille 70 €/h + 30 € jour et 100 €/h + 50 € nuit, TTC, devis écrit avant intervention, sur chaque page.
5. `sitemap.xml` et `public/sitemap.xml` : 46 nouvelles URLs, 0 doublon.
6. Gate SOURCE + RÉGÉNÉRATION : lot attendu 94 fichiers, 0 occurrence de service interdit, régénération replay sans diff.
7. `data/freguesias.json` : 708 entrées, 44 concelhos, 46 `generate:true`.

## Gate
Commande prévue dans `/tmp/run_gate_freguesias.sh` (done-gate v3.14, base `d4980ef61`, ref = commit code, regen replay dans `cu-freguesias-regen`). Le motif de contrôle est mécanique ; le lot ne supprime aucune page.
HEAD: 3c75004bc
FILES_SHA256: 29b08d2dfa5f36a465febc70bf6f3513a4d14387ac9e39ed82e1c29ce25f9b37
POPULATION: 2521
BASE: 99ba5e5b3
FINI = [commande] [population] [commit] [geoapi.pt CAOP + 20-BUSINESS-FACTS.json] [SOURCE] [production NON VÉRIFIÉE] [exceptions 0]

## Résultat gate (2026-12-01 16:48 UTC, après rebase sur main 99ba5e5b3)
`/tmp/run_gate_freguesias_v2.sh` → exit 6. POPULATION 2521 ; SOURCE résiduel 0 ; LOT 94 fichiers (94 scannés, 0 supprimé, 0 exclu) ; occurrences base 0 → HEAD 0 ; RÉGÉNÉRATION replay OK ; INVARIANTS 90 pages comparées, 41 changements ciblés admis, non couverts : aucun.
FINI = [/tmp/run_gate_freguesias_v2.sh] exit 6 | [population] 2521/2521 (lot 94) | [commit] 3c75004bcbce | [source] geoapi.pt CAOP 2021 + 20-BUSINESS-FACTS.json | [niveau] PASS_SOURCE + PASS_REGEN | [production] NON VÉRIFIÉE (PR draft) | [exceptions] 0
