# Norte-OS Governance — CU

> Source de vérité locale de ce dépôt. La doctrine centrale `../_governance/` prime toujours.
> Ce fichier dit ce que CE dépôt a le droit de publier. Mis à jour le 2026-12-01.
> Plan de portefeuille : `../_coordination/PLAN-PORTEFEUILLE-2026-12.md`.

## Identité

- Dépôt : `canalizador-urgente`
- Domaine : `canalizador-urgente.pt`
- Métier : plomberie urgente
- Langue client : **PT-PT uniquement** (jamais PT-BR)

## 0. Positionnement — deux paires, deux rôles (décision Filipe, 2026-12-01)

| Site | Rôle | Catalogue |
|---|---|---|
| **CNR** | Artisan plomberie | Installation, rénovation, entretien, chauffe-eau, salle de bain |
| **CU** | Urgence plomberie | Dépannage urgent, fuites, engorgements |
| **ENR** | Artisan électricité | Installation, mise en conformité, wallbox, entretien |
| **EU** | Urgence électricité | Dépannage urgent, pannes, disjonctions |

Règles :
- Une page commune n'a qu'un seul propriétaire dans sa paire. La décision se prend sur la mesure GSC, pas sur une intuition.
- CU ne supprime aucune page commune tant que la mesure n'a pas désigné le propriétaire.
- Aucun catalogue ne déborde sur l'autre métier.

## 1. Zone d'intervention — non négociable

- Portugal uniquement. **130 km maximum par route** depuis Macedo de Cavaleiros, profil voiture.
- **125–135 km = zone tampon** : vérification manuelle, jamais une décision automatique.
- **Moimenta da Beira** (132,3–136,6 km) : noindex + hors sitemap sur les 4 sites.
- **Viseu** (164,1 km) et **Tavira** (712,4 km) : hors zone.
- **Espagne** (Verín, Puebla de Sanabria, Andavías…) : aucune promesse commerciale ; pages espagnoles noindex + hors sitemap.
- **Géo neutre** : aucune page ne promet une intervention. Formulation unique :
  « A disponibilidade é confirmada conforme a localização e a situação operacional. »
- Hors zone = **noindex + retrait du sitemap**. La suppression n'est autorisée qu'après preuve documentée, sans ambiguïté géographique, et après contrôle des redirections, liens internes et sitemaps.

## 2. Catalogue — ce que ce site a le droit de vendre

- Plomberie urgente : fuites, engorgements, réparations, remplacements.
- Esquentadores électriques et à gaz (équipe avec l'habilitation nécessaire) :
  « A nossa equipa realiza intervenções em esquentadores elétricos e a gás, com a habilitação necessária. »
- Prix : grille unique `20-BUSINESS-FACTS.json`.

**INTERDIT sur tout le site** — pages, blog, FAQ, meta/OG/Twitter, JSON-LD, `llms.txt`, `llms-full.txt`, `ai.txt`, sitemaps, générateurs/templates :

- **Fosse septique** : réparation, installation, curage/limpeza, pompage, vidange, entretien, désengorgement spécialisé en système septique. **186 pages existent encore dans le portefeuille (110 CNR, 76 CU)** — inventaire exact en cours par le chat CONFORMITE.
- **Assainissement** (`saneamento`, curage, pompage) : non proposé.
- Mention informative tolérée **uniquement** si la page traite réellement l'intention : sans CTA, sans prix, sans « fazemos/limpamos/instalamos ». Wording neutre :
  « Não realizamos reparação, instalação, limpeza, esvaziamento ou bombagem de fossas sépticas. Para este tipo de intervenção, deverá contactar uma empresa especializada. »
- Aucun claim DGEG, TRIESP, Ficha, Termo ou wallbox sur ce site (plomberie).

## 3. Langue — PT-PT uniquement

- Jamais de PT-BR : `você`, `celular`, `geladeira`, `banheiro`, `encanador`, `caminhão`, `orçamento` sans cédille, etc.
- Avant tout merge : grep des marqueurs PT-BR + `norte-probe` (`pt_br`, `mesma_pessoa`).

## 4. Claims et prix

- Semaine 09:00–**18:00** : 70 €/h + 30 € de déplacement. Nuit, week-end, jours fériés : 100 €/h + 50 €. **TTC, IVA incluído.**
- Pas de zones Z1–Z6, pas de tarification à la distance, pas de fourchette non validée, pas de 65 €/h.
- RC professionnelle : **50 000 €** (jamais 500 000).
- Aucun avis, chantier, client ou délai inventé. Pas de « orçamento em 48h » ni de délai garanti.

## 5. Anti-cannibalisation

- Mesuré : **1 586 des 1 588 pages `canalizador-commune` de CNR existent à l'identique sur CU** (100 %). CU a la version la plus riche (ex. Mirandela : 758 mots contre 189 sur CNR).
- Règle : une page commune n'a qu'un seul propriétaire dans le portefeuille.
- **CNR vs CU sur les pages commune : décision en attente de GO explicite de Filipe.** Tant que la décision n'est pas prise, CU ne duplique aucune nouvelle page commune et ne supprime rien.

## 6. Ordre des chantiers — jamais inversé

0. **Fondations** : repo propre, build vert, structure claire.
1. **Langue** : 100 % PT-PT, preuve par grep.
2. **Périmètre** : zéro service non proposé, zéro localité hors 130 km.
3. **SEO / GEO / AEO**.
4. **Mesure** : appels et WhatsApp par page, pas les clics.

**Interdit** : optimiser le SEO d'une page qui va être supprimée ou déplacée.

## 7. Git et contrôle

- Travailler sur une branche identifiée, un but par commit, pas de drive-by edits.
- Jamais de force-push, jamais de merge ou de déploiement production sans GO explicite de Filipe.
- `NORTE-GOVERNANCE.md` et `AGENTS.md` doivent rester cohérents : en cas de désaccord, ce fichier et `_governance/` gagnent, et `AGENTS.md` est corrigé dans le même lot.
- ⚠️ `AGENTS.md` actuel dit 09:00–17:00 : **faux**, le tarif validé est 09:00–18:00. À corriger.

## 8. Synchronisation — origin est la source de vérité

- **GitHub `origin/main` est la source de vérité**, jamais le checkout local.
- Avant toute action : `git fetch origin` puis comparer `HEAD` et `origin/main` avec `~/agents/repo-doctor/repo-status.sh --fetch`.
- Un fichier écrit dans le checkout principal **n'existe pas** pour un agent qui travaille dans un worktree : le worktree a sa propre copie, sur sa propre branche.
- La production Vercel sert un SHA précis, pas `main` en direct : vérifier le déploiement avant de dire « c'est en ligne ».
- Trois états différents (local / origin / prod) = trois vérifications différentes. Ne jamais conclure de l'un pour l'autre.

## Migration documentaire

`AGENTS.md` contient encore des règles historiques qui contredisent la politique active sur les tarifs et l'autorité des fichiers. Ne pas les supprimer sans diff et archivage. Jusqu'à migration contrôlée, `_governance/` et ce fichier sont la référence active.

## 9. SEO / GEO / AEO — les trois couches (décision Filipe, 2026-12-01)

- **SEO** : indexation, canoniques, sitemaps, maillage. Socle technique déjà traité.
- **GEO** (Generative Engine Optimization) : être compris, repris et cité par ChatGPT, Perplexity, Gemini et Google AI Overviews.
- **AEO** (Answer Engine Optimization) : répondre directement à la question, dans le premier paragraphe, pour les extraits et les réponses IA.

Règles non négociables :

1. **Réponse directe en tête** : chaque page métier commence par 40 à 60 mots qui répondent à la question du titre, avant tout argumentaire.
2. **H2/H3 en questions réelles** : « Quanto custa? », « Quanto tempo demora? », « Como funciona? », « Que zonas cobre? ». Jamais de titre creux.
3. **Blocs citables** : listes, tableaux, étapes numérotées. Pas de paragraphe de plus de 150 mots.
4. **Schema JSON-LD dans le HTML servi** : LocalBusiness/Plumber/Electrician, FAQPage, Service, BreadcrumbList. Jamais uniquement injecté côté client (React/JS) — les crawlers IA ne rendent pas toujours le JavaScript.
5. **llms.txt et llms-full.txt** tenus à jour à chaque changement de périmètre, de prix ou de zone.
6. **robots.txt** : GPTBot, PerplexityBot, ClaudeBot, Google-Extended autorisés et vérifiés en prod.
7. **Entités identiques partout** : nom, ville, téléphone, zone, prix. Une seule version par fait.
8. **Aucun claim non sourcé** : pas de « 20 ans », pas de « 24h » sans preuve documentée. La source de vérité est `20-BUSINESS-FACTS.json`.
