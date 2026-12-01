# GATES.md — Refonte llms.txt CU (piliers, villes, prix conformes), 2026-12-01

BASE: 035fce3f7
HEAD: 78ffb376b
FILES_SHA256: 734af844ae1b8cab31bebd273023978f8d859e5198e9dc3d358f24834b81038a
POPULATION: 2504
BRANCH: fix/cu-llms-txt-20261201

## Objectif mesurable (1 ligne)
Ramener à 0 les marqueurs français de `llms.txt` (`Voir : [precos`, `Grille officielle`, `selon`, `rayon`, `Pronom`, `Géo-neutre`) et le mot « fossa », corriger les prix vers la grille 70/30 et 100/50 TTC, et y ajouter 11 piliers et 10 villes.

## Sources actives
- Router 2026-12-01 : « llms.txt sans pages villes → ajouter les 11 piliers + villes » ; rappel doctrine localités (20-BUSINESS-FACTS.json coverage, 130 km par route, Portugal uniquement, pas de GBP).
- `NORTE-GOVERNANCE.md` §1 et §9 : PT-PT uniquement, fosse interdite, prix semaine 09:00–18:00 = 70 €/h + 30 €, nuit/week-end/fériés = 100 €/h + 50 €, TTC.
- `20-BUSINESS-FACTS.json` : rayon 130 km par route depuis Macedo de Cavaleiros ; formulation géo neutre ; Viseu et Tavira non desservies.
- Audit `origin/main` `035fce3f7` : `llms.txt` 5 458 B, 7 services, 0 page ville, prix 65 €/h + zones Z1-Z6, 6 marqueurs français, 1 « fossa » ligne 47, liens `.html`.
- Villes retenues : les 9 villes déjà déclarées dans le JSON-LD home (`Bragança`, `Mirandela`, `Macedo de Cavaleiros`, `Chaves`, `Vila Real`, `Mogadouro`, `Miranda do Douro`, `Vimioso`, `Vinhais`) ; toutes ont une page `canalizador-<ville>` conservée dans le sitemap.
- 11 piliers vérifiés présents : `desentupir-canos`, `desentupimento-esgoto`, `desentupir-sanita`, `detecao-fuga-agua`, `esquentador-avaria`, `fuga-de-gas`, `precos`, `contactos`, `perguntas-frequentes`, `zona-intervencao`, `calculadora-de-preco`.

## Motif
`Voir : .precos` (marqueur français, unique à `llms.txt` dans l'arbre)

Attendu : 1 occurrence à la base, 0 à HEAD.

## Témoins
| Type | Valeur |
|---|---|
| visible | `Voir : [precos.html](https://canalizador-urgente.pt/precos.html)` |
| meta | `Voir : [precos` |
| jsonld | `Voir : [precos.html]` |
| accents | `Voir : [precos.html](https://canalizador-urgente.pt/precos.html)` |
| subdir | `Voir : [precos` |
| snapshot | `Voir : [precos.html](` |
| source | `Voir : [precos.html](https://canalizador-urgente.pt/precos.html)` |

Négatif : `[Tabela de preços completa](https://canalizador-urgente.pt/precos)` (lien conservé, sans « Voir : »).

## Invariants
- `llms.txt` seul fichier modifié ; aucune suppression de fichier.
- PT-PT uniquement ; 0 « fossa » ; 0 « 65 €/h » ; 0 « valores sem IVA » ; 0 lien `.html`.
- Prix : 70 €/h + 30 € (semaine 09:00–18:00), 100 €/h + 50 € (nuit/week-end/fériés), TTC.
- 11 liens piliers et 10 liens villes présents, URLs canoniques sans `.html`.
- Aucune localité espagnole, Viseu, Tavira ni Moimenta da Beira ; pas de promesse publique de couverture.
- `vercel.json`, sitemaps, HTML inchangés.

## Régénération rejouée
Aucune (fichier texte statique) : `--regen-cmd true`, mode replay, worktree propre à HEAD.

## Chaîne de preuve
audit base → réécriture → `grep -c` marqueurs = 0 → comptage 11 piliers / 10 villes → `git diff --stat` → preview Vercel `/llms.txt` → production non autorisée (pas de merge).

## STOP autorisés
valeur métier manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé.

## Commande de clôture
```bash
cd /Users/admin/work/Sites/_worktrees/cu-llms-20261201
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 035fce3f7 --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern 'Voir : .precos' --expect 0 \
  --witness 'visible=Voir : [precos.html](https://canalizador-urgente.pt/precos.html)' \
  --witness 'meta=Voir : [precos' \
  --witness 'jsonld=Voir : [precos.html]' \
  --witness 'accents=Voir : [precos.html](https://canalizador-urgente.pt/precos.html)' \
  --witness 'subdir=Voir : [precos' \
  --witness 'snapshot=Voir : [precos.html](' \
  --witness 'source=Voir : [precos.html](https://canalizador-urgente.pt/precos.html)' \
  --neg-witness 'neg=[Tabela de preços completa](https://canalizador-urgente.pt/precos)' \
  --source-proof 'Router 2026-12-01 llms.txt piliers+villes ; NORTE-GOVERNANCE section 1 et 9 ; 20-BUSINESS-FACTS coverage 130 km' \
  --regen-cmd 'true' --regen-mode replay \
  --regen-cwd /Users/admin/work/Sites/_worktrees/cu-llms-regen
```
