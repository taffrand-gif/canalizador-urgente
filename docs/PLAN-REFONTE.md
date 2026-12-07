# Plan de refonte des 4 sites Norte Reparos

> Copie identique dans les 4 dépôts Norte (canalizador-norte-reparos, eletricista-norte-reparos, canalizador-urgente, eletricista-urgente). Source de travail : `~/work/Sites/_audit/2026-12-07-refonte/PLAN-REFONTE.md`. La doctrine `_governance` prime. Modifier les 4 copies ensemble.

Date : 2026-12-07. Statut : **à relire par Filipe** (design validé en 3 parties dans la conversation du 2026-12-07).
Sources : audit exhaustif `~/work/Sites/_audit/2026-12-07-audit-exhaustif/RAPPORT.md`, audit search IA `~/work/Sites/_audit/2026-12-07-search-ia/RAPPORT.md`, analyse concurrents `~/work/Sites/_audit/2026-12-07-concurrents/RAPPORT.md`, doctrine `~/work/Sites/_governance/` (prime sur ce plan).

## 1. Objectif

Faire sonner le téléphone. Mesure principale : clics sur Appeler et WhatsApp, par page (compteur). Mesures secondaires : positions et clics Search Console sur « canalizador / eletricista / desentupimentos + ville », et présence dans le résumé IA de Google sur les 3 requêtes de référence du 2026-12-07.

## 2. Décisions prises (Filipe, 2026-12-07)

| Décision | Choix |
|---|---|
| Modèle de pages | Moyen terrain : une page forte par ville clé × service, plus ~20 pages problème. Environ 150 à 300 pages par site. |
| Nombre de sites | On garde les 4, chacun avec un rôle distinct (urgence / installation × plomberie / électricité). |
| Pages en trop | Retirées des dépôts (elles restent dans l'historique git). Une URL ayant eu des impressions dans Search Console redirige en 301 vers sa nouvelle page. Toute autre URL répond 410. Par lots, avec GO à chaque lot et les contrôles de la doctrine (redirections, liens internes, sitemaps, IndexNow, PR ouvertes). |
| Preuves | Filipe dicte ce que disent les clients. Seuls les avis avec accord du client sont publiés (prénom, ville, problème). Le format est soumis au GO RGPD. |
| Rythme | Par étapes, sans attendre la mesure entre deux sites. On mesure en parallèle et on corrige la recette en continu. |
| Ce qu'on ne copie pas | Faux avis, délais en minutes, pages identiques à plus de 50 %, garanties inventées. |
| FlexShaft | K9-102. |
| Expérience | Formule unique : « Mais de 20 anos de experiência profissional ». |
| Base | Jamais visible, ni sous forme de distance en km (décision 2026-11-29). |
| Google Business Profile | Exclu. |

## 3. Rôle des sites

| Site | Recherches visées | Pages |
|---|---|---|
| canalizador-urgente.pt (**pilote**) | canalizador urgente / 24h, desentupimentos, fuga de água + ville | ~40 villes × 3 services, ~20 pages problème, accueil, prix, contact |
| eletricista-urgente.pt | eletricista urgente / 24h, falta de luz, disjuntor dispara + ville | même modèle |
| canalizador-norte-reparos.pt | canalizador + ville, preço, esquentador, autoclismo, canalização nova | ~40 villes × 2-3 services, pages prix |
| eletricista-norte-reparos.pt | eletricista + ville, ficha eletrotécnica, carregador VE, certificado (DGEG TRIESP 90062) | même modèle ; **le blog est conservé** (93 % des clics ENR) et relié aux pages ville |

Anti-cannibalisation : un même mot-clé n'est jamais visé par deux sites. Au maximum 2 liens d'un site vers un autre.
Villes : les concelhos portugais de la zone de 130 km (`20-BUSINESS-FACTS.json` → `coverage`). La liste exacte (~40) est soumise à Filipe à l'étape 2. Les freguesias et villages sont cités dans la page de leur concelho, sans page propre. Pas d'Espagne, pas de hors zone.

## 4. Maillage

- Page problème → les pages ville du même service.
- Page ville → ses services, ses problèmes fréquents, 4 à 6 concelhos voisins.
- Menu : toute ville accessible en 2 clics.

## 5. Page ville type (ordre)

1. H1 service + ville ; téléphone et WhatsApp cliquables ; prix affichés : déplacement 30 € / 50 €, main d'œuvre 70 €/h / 100 €/h, orçamento por escrito avant intervention. Montants lus dans `20-BUSINESS-FACTS.json` via `norte-prices`, jamais écrits à la main.
2. Les 5 à 8 problèmes fréquents du service, avec un lien vers chaque page problème.
3. Déroulé : appel, diagnostic téléphonique, prix confirmé, devis écrit, intervention. Aucun délai chiffré.
4. Freguesias du concelho, citées par leur nom.
5. Infos locales vérifiables, **chacune avec sa source notée dans le fichier de données** (gestionnaire de l'eau ou de l'électricité, risque de gel en altitude…).
6. Avis clients de cette ville, s'il en existe un avec accord ; sinon la section est absente.
7. FAQ de 4 à 6 questions, réponses tirées des faits métier.
8. Liens vers les villes voisines.

Contraintes de chaque page :
- PT-PT, « nós / a nossa equipa » ;
- formule d'expérience unique ;
- pas de km ni de base ;
- pas de service exclu ;
- pas de minutes, de « 95 % » ni de « poupança X % » ;
- entre 1 200 et 1 800 mots ;
- au maximum 50 % de texte commun avec toute autre page ville du même site.

Fabrication :
- un fichier de données par ville (freguesias, infos locales avec source, voisines, avis) ;
- un gabarit ;
- un texte rédigé et relu par ville (skill `norte-marketing`, doctrine `30-CONTENT-DOCTRINE.md`).

## 6. Contrôle (gate)

Script de contrôle dérivé de l'audit du 2026-12-07 (`scan_pages.py`, `dom_crawl.mjs`, `lines.py`, Jev par ligne), complété par :
- la règle « distance en km » ;
- la mesure de similarité entre pages ville (≤ 50 %) ;
- la vérification que tous les montants viennent de la grille ;
- le téléphone visible sur mobile.

Pages-pièges (témoins positifs) obligatoires. Fin de lot = `done-gate.py` + `GATES.md` écrit avant le code. Séquence : local, puis Preview Vercel, puis production. Une seule mise en ligne à la fois (stratégie économique Vercel).

## 7. Étapes

| # | Étape | Durée estimée | GO Filipe |
|---|---|---|---|
| 0 | Préparation : liste des ~750 PR ouvertes à fermer ; mise à jour de `20-BUSINESS-FACTS.json` (K9-102, expérience, km) ; règle norte-probe `flexshaft_modelo_errado` corrigée | 1 jour | liste des PR, commit `_governance` |
| 1 | Compteur de clics (tel / WhatsApp, page d'origine) sur toutes les pages des 4 sites ; existe sur 87 pages depuis 2026-12-03 | 1-2 jours | mise en production |
| 2 | Pilote CU : liste des villes, fichiers de données, gabarit, 5 pages (Macedo de Cavaleiros, Bragança, Mirandela, Chaves, Vila Real) | ~1 semaine | liste des villes, relecture des 5 pages, mise en production |
| 3 | Pilote CU, suite : autres villes, 20 pages problème, retrait des pages en trop par lots | 1-2 semaines | chaque lot de retrait, mise en production |
| 4 | eletricista-urgente.pt | ~2 semaines | idem |
| 5 | canalizador-norte-reparos.pt | ~2 semaines | idem |
| 6 | eletricista-norte-reparos.pt | ~2 semaines | idem |
| // | Filipe : fiches annuaires gratuites (Fixando, PAI.pt, empresite), avis clients dictés | dès maintenant | — |

## 8. Mesure

- Compteur de clics : relevé hebdomadaire par page.
- Search Console 28 jours, avant / après à 2, 4 et 8 semaines de chaque étape (`gsc_query.py`).
- Relevé Google + résumé IA des 3 requêtes de référence : « canalizador urgente bragança », « desentupimentos macedo de cavaleiros », « canalizador macedo de cavaleiros ».
- Règle d'arrêt : si les clics d'un site baissent de plus de 30 % sur 28 jours après une étape, on arrête et on analyse avant l'étape suivante.

## 9. Risques

| Risque | Parade |
|---|---|
| Perte des positions acquises (Bragança n°1) | Redirections 301 des URL ayant des impressions ; page Bragança CU refaite en premier, sur la même URL. |
| Pages trop proches entre elles | Seuil de similarité de 50 % bloquant dans le gate. |
| Info locale inventée | Champ source obligatoire dans le fichier de données ; le gate refuse une info sans source. |
| ~750 PR en conflit | Fermeture à l'étape 0, avant toute écriture. |
| Quota Vercel | Une mise en ligne à la fois, Preview unique par lot. |
| Concurrence d'autres sessions (Manus, Cue) | Déclaration dans `_coordination/REGISTRE.md` avant d'écrire. |

## 10. Hors périmètre

Google Business Profile, publicité payante, création de comptes d'annuaires par Claude, modification des prix.
