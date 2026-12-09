# GATES.md — F0 funnel « débloquer l'entrée blog » — CU
<!-- Écrit AVANT application des scripts (2026-12-09). BASE/HEAD/FILES_SHA256/POPULATION complétés après commit depuis le manifeste done-gate. -->

BASE: fec0c0d816a7a0bce1eeb9814c4e14eaab142d90
HEAD: <à compléter après commit>
FILES_SHA256: <à compléter>
POPULATION: <à compléter>
BRANCH: fix/funnel-f0-20261210

## Objectif mesurable (1 ligne)
CU : index blog = 54/54 articles vivants liés ; sitemap = 100 % des articles indexables (curation noyau inchangée, décision Filipe 2026-12-09) ; 0 lien interne cassé dans le périmètre ; 0 prix/CTA/claim/texte éditorial modifié.

## Source active
- Index : nouveau `blog/index.html` (racine servie, cleanUrls, trailingSlash false → `/blog`), généré par `scripts/f0_blog_index.py` (scripts/ exclu par .vercelignore) depuis le gabarit existant `concelhos/index.html` (head GA4/Consent Mode, nav, CTA tel/WhatsApp, pied de page) ; contenu = H1 « Blog » + liste des titres existants (H1 de chaque article).
- Liens menu : fil d'Ariane `…/blog/` des articles → 308 `/blog` → 200 après création. Aucune page article modifiée pour cela.
- Sitemaps : non modifiés (100 % des articles indexables déjà déclarés).

## Gate
- CHECK `/blog` local et Preview : 200 ; `/blog/` : 308 → `/blog` 200.
- CHECK index : EXPECT tous les articles liés (CU 54/54, EU 70/70).
- CHECK sitemap : indexables ∖ sitemap EXPECT 0 ; noindex ∩ sitemap EXPECT 0.
- Témoin positif : un article noindex présent dans l'index ; DOM : H1, CTA tel + WhatsApp visibles, Consent Mode default denied.
- Témoin négatif : pages articles et concelhos/index.html octet pour octet identiques (sauf CU 1 fichier contacto).
- Idempotence : 2e exécution = 0 fichier modifié.
- CU uniquement : `blog/hidrojato-quando-chamar-guia-pratico.html` 2 × `https://canalizador-urgente.pt/contacto.html` → `https://canalizador-urgente.pt/contactos` (200 direct, forme sans .html du site). EXPECT 0 occurrence `contacto.html` dans le dépôt servi.

## Chaîne de preuve visée
source → généré (rejoué) → build (CNR/ENR) → HTTP local → DOM → Preview Vercel. Production : NON autorisée (merge = GO nommé Filipe).

## STOP autorisés
valeur métier manquante · lien contextuel sans cible vivante évidente · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · non déterministe · périmètre dépassé

## Commande de clôture
python3 ~/agents/done-gate/done-gate.py --repo <worktree> --base <BASE> --ref fix/funnel-f0-20261210 --gates GATES.funnel-f0-20261210.md … (commande exacte consignée dans le rapport)
