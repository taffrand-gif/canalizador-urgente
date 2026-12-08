# GATES — CU maillage + mots-clés (2026-12-08)

BASE: 32d5fd1b0b
HEAD: a4239f6661 (commit de code du lot ; ce commit GATES suit)
BRANCH: feat/maillage-cu-20261208
Mesures : `_audit/2026-12-08-maillage-mots-cles/` (crawl.py DOM Playwright + routage vercel.json émulé ; analyze.py)

## Objectif mesurable
URLs des 4 sitemaps orphelines (DOM, depuis /) : 227/334 → 0. Pages d'argent du sitemap à profondeur > 3 → 0.

## Source active
Site statique servi à la racine (pas de build). Hubs : `concelhos/index.html` (profondeur 1) et `concelhos/{slug}.html` (profondeur 2).
Bloc injecté entre `<!-- maillage:start -->` / `<!-- maillage:end -->` par `scripts/inject_hub_maillage.py` (non servi : `/scripts` dans .vercelignore),
depuis `data/hub-maillage.json` (non servi : `/data`), produit par `~/agents/maillage/gen_hub.py` à partir des sitemaps.

## Gate
- CHECK-1 régénération : `python3 scripts/inject_hub_maillage.py --check` → EXPECT `fichiers_a_changer=0`.
- CHECK-2 crawl : crawl.py + analyze.py → EXPECT `sitemap_orphelines = 0`, `money_profondeur_gt3 = 0`, `sitemap_non_200 = 0`.
- CHECK-3 diff : seules les lignes entre marqueurs changent dans concelhos/*.html (`git diff -U0 concelhos | grep '^[-+]' | grep -v maillage` = liens du bloc seulement, 0 ligne supprimée).
- CHECK-4 liens ajoutés : 0 lien ajouté vers 404/410 (crawl `liens_casses` n'augmente pas sur les cibles du bloc).
- Témoin positif : /concelhos/braganca lie /canalizador-urgente-braganca et ses freguesias.
- Témoin négatif : title, H1, meta, canonical, robots, JSON-LD, tel, WhatsApp, GA4/Consent inchangés.
- Invariants : aucun prix, délai ou zone ajouté ; ancre = H1 de la page cible (ou <title> si H1 vide).

## Chaîne de preuve visée
source → DOM local (crawl) → Preview Vercel (1 par lot) → production : NON (GO nommé Filipe).

## STOP
valeur métier manquante · 301 · conflit de PR · changement de base · périmètre dépassé.
