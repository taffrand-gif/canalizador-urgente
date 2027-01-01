# GATES — CU FAQPage, 2026-12-25

## Objectif et périmètre

Ajouter une FAQ visible et son FAQPage JSON-LD cohérents à chacune des 11 URL de `~/norte-concurrents-2026-12-25/faqpage_gaps_20261225.json` (`CU`). Base Git : `origin/main`, HEAD attendu `e6e26788220dd6d8ce3e1b19ab8d882b3d83c41f`. Branche : `lot/cu-faqpage-20261225`. Worktree : `/tmp/cu-faq-wt-20261225`.

Population de l'audit : URL trouvées en suivant `sitemap.xml` (récursion de `sitemapindex`), filtrées host identique, HTTP 200 et absence de `noindex` selon les attributs des balises `<meta>`. Le manque audité est l'absence du type `FAQPage` dans les blocs JSON-LD valides. L'audit `faq_html` (nombre de `<details>`) est une mesure distincte, pas le critère de sélection des URL.

La présence de FAQ HTML préexistante n'est pas un critère d'exclusion : les deux pages `/distritos` contiennent déjà une FAQ textuelle. Le nouveau bloc doit être ajouté sans modifier cette ancienne FAQ, les autres services, le footer ou les scripts. Pour les villages et les deux districts, le modèle structurel est celui des pages CU `canalizador-desentupimento-mogadouro.html` et `canalizador-urgente-sao-mamede-de-ribatua.html` : un JSON-LD `FAQPage` avec `mainEntity` et un bloc visible `<details><summary><p>`, avec les mêmes paires. Les exemples plus anciens `canalizador-folgosa.html` et `canalizador-junqueira.html` ont été lus mais leurs incohérences Q/R et anciennes formulations ne sont pas copiées.

## Matrice CHECK / EXPECT par page

| URL | Source fichier dans le worktree | CHECK attendu |
|---|---|---|
| https://canalizador-urgente.pt/canalizador-urgente-cabacos | `canalizador-urgente-cabacos.html` | 1 FAQPage ; 5 Q/R identiques |
| https://canalizador-urgente.pt/canalizador-urgente-custoias | `canalizador-urgente-custoias.html` | 1 FAQPage ; 5 Q/R identiques |
| https://canalizador-urgente.pt/canalizador-urgente-fontao | `canalizador-urgente-fontao.html` | 1 FAQPage ; 5 Q/R identiques |
| https://canalizador-urgente.pt/canalizador-urgente-grijo | `canalizador-urgente-grijo.html` | 1 FAQPage ; 5 Q/R identiques |
| https://canalizador-urgente.pt/canalizador-urgente-horta-da-vilarica | `canalizador-urgente-horta-da-vilarica.html` | 1 FAQPage ; 5 Q/R identiques |
| https://canalizador-urgente.pt/canalizador-urgente-sardao | `canalizador-urgente-sardao.html` | 1 FAQPage ; 5 Q/R identiques |
| https://canalizador-urgente.pt/canalizador-urgente-vila-cha-de-braciosa | `canalizador-urgente-vila-cha-de-braciosa.html` | 1 FAQPage ; 5 Q/R identiques |
| https://canalizador-urgente.pt/canalizador-urgente-vilela-do-tamega | `canalizador-urgente-vilela-do-tamega.html` | 1 FAQPage ; 5 Q/R identiques |
| https://canalizador-urgente.pt/politica-cookies | `politica-cookies.html` | 1 FAQPage ; 4 Q/R identiques |
| https://canalizador-urgente.pt/distritos/braganca | `distritos/braganca.html` | 1 FAQPage ; 5 Q/R identiques |
| https://canalizador-urgente.pt/distritos/tras-os-montes | `distritos/tras-os-montes.html` | 1 FAQPage ; 5 Q/R identiques |

## Rédaction et provenance

| Famille / fichier | Q/R | Contenu des paires | Source de dérivation |
|---|---|---|---|
| Villages, 8 fichiers ci-dessus | 5 chacune | tarif jour/nuit ; services ; 24h/7j ; canaux téléphone/WhatsApp/email ; orçamento/fatura | contenu existant : `.answer-first`, `.transp`, services, FAQ et fonctionnamento ; « Contacta-nos por telefone, WhatsApp ou email » ; grille et horaires dans `~/work/Sites/_governance/20-BUSINESS-FACTS.json` → `pricing`, `availability` |
| `politica-cookies.html` | 4 | cookies techniques ; Analytics/consentement ; WhatsApp/consentement ; gestion navigateur | contenu existant : « Cookies Utilizados » et « Gestão de Cookies » ; numéro et confirmation de contact déjà présents |
| `distritos/braganca.html`, `distritos/tras-os-montes.html` | 5 chacune | tarif ; horaires/feriados ; services plomberie ; contact/agenda ; orçamento/fatura | FAQ existante, « Tarifário transparente », « Como agendar » ; faits centraux `pricing`, `availability`, `warranty` ; aucune ajout d'électricité sur CU |

Les réponses nouvelles sont courtes et déclaratives, 40 à 80 mots chacune. Aucun nouveau prix, délai, adresse, avis, service, équipement, promesse de résultat ou zone commerciale n'est créé. La disponibilité et la fenêtre de départ restent confirmées par téléphone selon localisation et situation opérationnelle. Pas de « garantiz », « resposta rápida », « O ÚNICO », « Preços Fixos », noms de concurrents ou emojis dans les nouvelles paires. PT-PT strict : `telefone`, `contacto`, `ligue`, `equipa`, `deslocação`, pas `celular`, `equipe`, `contato`, `deslocamento`, pas de gérondif PT-BR.

## Contrôles à exécuter après code

1. `python3 scripts/fix_faqpage_cu_20261225.py --check` sur la base : les 11 absences doivent être listées ; exit 1 attendu avant application, sans écriture.
2. `python3 scripts/fix_faqpage_cu_20261225.py --apply` : 11 pages ajoutées, 1 fichier script écrit.
3. Relancer `--check` : exit 0, 11/11 pages et 54/54 Q/R, 0 résiduel.
4. Relancer `--apply` : 0 page modifiée (idempotence).
5. Pour chaque bloc JSON-LD de chaque page : `json.load` valide, `@type=FAQPage`, nombre de paires attendu, champs `Question.name` et `Answer.text` non vides.
6. Extraire indépendamment les paires `<details>` par HTML parser et les comparer strictement au JSON-LD, dans l'ordre, après normalisation des espaces uniquement.
7. Pour chacune des 11 pages, comparer à `origin/main` le `<head>` moins les balises FAQPage ajoutées et le `<body>` moins la section ajoutée : égalité octet après retrait de l'insertion ciblée. Les title/description, JSON-LD existants, tel/WhatsApp, footer, bandeau RGPD et autres FAQ ne doivent pas changer.
8. Diff Git : exactement les 11 HTML et `scripts/fix_faqpage_cu_20261225.py` ; aucun sitemap, générateur existant, robots, CSS ou dépendance modifié.
9. PT-PT : utiliser les règles `pt_br`, `mesma_pessoa` et `wallbox_plomberie` lues dans `~/agents/norte-probe/probe.py` ; valider aussi la liste des phrases interdites sur le texte ajouté. Exécuter les témoins positifs et négatifs de `test_rules.py`.
10. Tests du correcteur sur copies hors dépôt : check ne modifie rien ; entrée manquante → résiduel ; JSON invalide, FAQPage sans visible, paires désaccordées, Q/R vide ou deux blocs FAQPage → erreur ; entrée déjà correcte → 0 changement. Aucun faux vert.
11. `python3 -m py_compile scripts/fix_faqpage_cu_20261225.py` ; package.json contient des dépendances seulement, aucun script build/Vite : build non applicable au site statique.
12. Commit unique avec trailer `Co-authored-by: Manus <dev-agent@manus.ai>`, push fast-forward de la branche uniquement, PR draft, base `main`. Hook pre-commit conservé ; correction si échec, jamais `--no-verify`. Aucun merge, aucun push main, aucun déploiement.

## Critères bloquants et périmètre des preuves

BLOCKED si une URL ne correspond pas à un fichier unique, une réponse nécessite un fait absent, un contrôle différentiel détecte une modification hors insertion, un JSON-LD ne charge pas, les paires diffèrent, un résiduel subsiste ou le hook échoue sans correctif autorisé. Le maintien de formulations hors périmètre de FAQ ne vaut pas autorisation de les reproduire dans le nouveau contenu ; il est explicitement hors changement.

Arbitrage : ajout strictement local et réversible, PR draft sans publication. Retour arrière : `git revert <commit-du-lot>` sur une branche dédiée, sans opération sur main. Les preuves attendues ici sont source + validations locales ; aucune promesse de Preview publique ou production.

NON VÉRIFIÉ : Preview publique Vercel, déploiement, URL servie en production, rendu DOM Playwright, indexation Google, traitement effectif des consentements et indépendance du contrôle par un autre acteur. Merge = GO Filipe, dépôt `taffrand-gif/canalizador-urgente` et numéro de PR nommés.

## Résultat de livraison — 2026-12-25 19:45Z

PASS_SOURCE. Check initial : 11 résiduels, exit 1, erreurs 0, hash 11/11 inchangé. Apply : 11 pages ajoutées ; check final : 0 résiduel, 54/54 Q/R, exit 0 ; apply final : 0 écriture. Chaque bloc JSON-LD se charge par `json.load` ; chaque paire visible est identique au JSON-LD. Le contrôle indépendant reparsed les ajouts, les retire et compare 11/11 fichiers à `origin/main` en octets : HTML hors FAQ identique, title/description et JSON-LD préexistants inchangés. Probe `pt_br`, `mesma_pessoa`, `wallbox_plomberie` : 0 hit ; `test_rules.py` : 23 cas, 0 échec. Témoins correcteur : 10 négatifs + 16 PT-PT positifs/négatifs valides. `py_compile` et `git diff --check` : exit 0. Diff : 11 HTML + script, 527 insertions, 0 suppression. Build non applicable au site statique.

Commit unique : `48b420496b2b30f12110d67472f8682ba5309f98`. PR : https://github.com/taffrand-gif/canalizador-urgente/pull/680 — OPEN, DRAFT confirmée, base `main`, head `lot/cu-faqpage-20261225`, head distant égal au commit local. `origin/main` inchangé à `e6e26788220dd6d8ce3e1b19ab8d882b3d83c41f`. Aucun merge, push main ou déploiement.

`FINI = [check --check/--apply + json.load + BeautifulSoup + bytes + py_compile + test_rules] [11 pages / 54 Q/R] [48b420496b2b30f12110d67472f8682ba5309f98] [GATES.md] [PASS_SOURCE] [NON VÉRIFIÉ : HTTP/Preview/DOM/production/indexation/consentements] [exceptions=aucune]`

**Merge = GO Filipe.**
