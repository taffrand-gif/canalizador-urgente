# GATES.md — CU, audit titles/descriptions 2026-12-25

<!-- Avant code. Baseline production externe + lecture du dépôt origin/main ; pas de merge autorisé. -->

BASE: 75be04458
HEAD: EN_ATTENTE_COMMIT_DU_LOT
FILES_SHA256: EN_ATTENTE_DIFF_DU_LOT
POPULATION: 338 fichiers HTML indexables de la surface locale servie (338 URL cleanUrls)
BRANCH: lot/cu-titles-audit-20261225

## Objectif mesurable (1 ligne)

Sur les pages HTML indexables servies, title ≤ 65 caractères et contenant « Norte Reparos », description 80–160 caractères, zéro modification hors des six champs SEO head autorisés et zéro merge/main push.

## Source active (preuve chemin:ligne)

- Population de référence : `/Users/admin/norte-concurrents-2026-12-25/audit_4sites_20261225.json`, `CU_pages` ; statut 200 et `noindex:false`, 267 pages sitemap, 70 titles >65, 5 titles sans marque, 60 descriptions hors [80,160].
- Surface : `.vercelignore:1-96` exclut `scripts/`, `public/`, archives, audits et outils ; `vercel.json:1-5` active cleanUrls, trailingSlash:false et résolution `/$1.html`.
- Head réel : `canalizador-abacas.html:34-35`, `canalizador-desentupimento-alijo.html:32,57-58`, `conteúdo` réel lu également (`index.html:300`, `distritos/braganca.html:33-36`).
- Style existant lu : `scripts/fix_titles_cu_20261225.py:70-104`, `scripts/gen_problema_cu_20261225.py:258-299`.
- Doctrine : `../_governance/30-CONTENT-DOCTRINE.md:5-11,23-24,28-36` ; faits lus, aucun nouveau prix/ville/délai injecté. Générateurs historiques des pages de masse absents du dépôt : correction head uniquement de la sortie statique, réintroduction future à contrôler, non autorisée comme preuve de régénération.

## Gate — CHECK / EXPECT

1. **CHECK titre long** : `len(title) > 65` pour chaque page servie non noindex. **EXPECT après : 0.**
2. **CHECK marque** : `"Norte Reparos" not in title`. **EXPECT après : 0.**
3. **CHECK description** : `not (80 <= len(description) <= 160)`. **EXPECT après : 0.**
4. **CHECK champs interdits** : présence dans les six champs de `Preços Fixos`, `garantiz`, `resposta rápida`, `O ÚNICO`, emoji, review/avis, noms concurrents. **EXPECT après : 0.**
5. **CHECK projection head-only** : pour chaque fichier modifié, une fois les six champs neutralisés, le HTML doit être octet pour octet identique à HEAD. **EXPECT après : 0 écart.**
6. **CHECK noindex/no-indexable** : tous les fichiers conservent leurs robots, canonical et JSON-LD ; les fichiers non retenus ne sont jamais écrits. **EXPECT après : 0 violation.**
7. **CHECK factuel** : aucun prix/délai/localité ajouté par le script ; dérivé H1 et texte existant, sanitisation/élagage uniquement, marque ajoutée si nécessaire. **EXPECT après : 0 donnée nouvelle.**
8. **CHECK idempotence** : deuxième exécution `--apply`. **EXPECT après : changed 0.**
9. **CHECK Git** : seuls GATES.md, script d’audit et fichiers HTML autorisés modifiés ; `git diff --stat`, échantillon `git diff -U0` sur trois fichiers, commit unique, trailer prescrit, push branche et PR draft. **EXPECT après : aucun merge, aucun push main, aucun Ready.**

### Baseline / état initial

Audit production : **267 pages indexables, titles >65 = 70 ; sans marque = 5 ; descriptions hors bornes = 60**.

Scan local préliminaire de tous les `.html` sans `noindex` (comprenait le fragment non servi `scripts/partials/cu-rgpd-cta-tail.html`) : **339 fichiers, titles >65 = 86 ; sans marque = 22 ; descriptions hors bornes = 86**. Après exclusion du fragment, des dossiers .vercelignore, robots meta noindex, X-Robots-Tag noindex et redirections Vercel : **338 pages, titles >65 = 86 ; sans marque = 21 ; descriptions hors bornes = 85**. Le check avant écriture prévoit **142 pages / 434 champs** à modifier. Les champs déjà conformes restent octet pour octet identiques. La surface locale comprend 71 pages non présentes dans `CU_pages` (sitemap/audit externe) ; le périmètre demandé « tous les .html indexables » est donc traité intégralement, sans conclusion sur leur publication externe.

### Témoins positifs / négatifs

- Témoin long et marque existante : `canalizador-vila-cha-de-braciosa.html` (titre 72), conservation des accents et de la localité existante.
- Témoin marque absente : `index.html`, `preco-canalizador-urgente-chaves-2026.html`, articles blog et `concelhos/celorico-da-beira.html`.
- Témoin sous-dossier : `concelhos/index.html`, `blog/*.html`, `distritos/braganca.html`.
- Témoin négatif : fichier noindex, fragment partial, fichier exclu `public/`, `scripts/`, `tools/`, `_archive/` : ne doit jamais être écrit ; H1, body, canonical, robots et JSON-LD intacts dans les témoins modifiés.
- Témoin de sanité scanner : un HTML court/absent marque/description ne doit pas être classé « 0 défaut ».

### Invariants et périmètre

Autorisés : uniquement `<title>`, `<meta name="description">`, `og:title`, `og:description`, `twitter:title`, `twitter:description` **dans le `<head>`**. Tous les attributs/corps H1/robots/canonical/JSON-LD/scripts/CSS/liens/CTA/tracking/RGPD doivent rester identiques. Aucune nouvelle valeur métier. Pas de modification massive de texte ou d’indexation. Le lot prépare uniquement une PR draft, **merge = GO Filipe**, pas de production.

### Arbitrage et retour arrière

Arbitrage : correction interne, réversible, en worktree isolé ; champs conformes préservés, tête existante élaguée et simplifiée seulement si non conforme, marque limitée à un suffixe court. La longueur se mesure en caractères Unicode du texte décodé, pas en octets. Si une page n’a pas assez de contenu existant pour produire une description honnête de 80 caractères, STOP et signaler le cas, sans invention. Une invitation générique demande le problème et la localisation, sans promesse commerciale, prix, délai ni localité nouvelle.

Retour arrière : `git revert <sha_du_commit>` sur une branche future ; aucune écriture main/production.

Coordination : réservation en cours ; worktree `/tmp/cu-audit-wt-20261225`, branche `lot/cu-titles-audit-20261225`, fichiers head de pages HTML servies, scripts et GATES de ce lot uniquement. Travail parents/external audits en lecture seule.

## Commande de contrôle

```sh
python3 scripts/fix_titles_cu_audit_20261225.py --check
python3 scripts/fix_titles_cu_audit_20261225.py --apply
python3 scripts/fix_titles_cu_audit_20261225.py --check
python3 scripts/fix_titles_cu_audit_20261225.py --apply  # changed 0
```

## Chaîne de preuve visée

SOURCE → HEADERLOCAL → HEADONLY → IDEMPOTENCE → DRAFT

NON VÉRIFIÉ : HTTP/DOM/Preview/Production, exécution du done-gate, régénération des générateurs historiques absents. Aucun claim de validation complète ou de publication.

## STOP autorisés

Source de contenu insuffisante pour description factuelle · conflit de PR/fichier réservé · base changée · population instable · réécriture head invalide · périmètre dépassé · hook légitime bloquant.

## Auto-évaluation

À compléter à la clôture : note /10 · ce qui a raté · leçon.
