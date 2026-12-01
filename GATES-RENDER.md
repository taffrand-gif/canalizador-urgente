# GATES — CU rendu réel + normalisation PT-PT (2026-12-01)

## Périmètre
- Rendu : `index.html`, `canalizador-urgente-vila-real.html`, `blog/melhores-canalizadores-braganca-2026.html`.
- PT-PT : pages HTML servies générées (hors `_archive`, `_audit`, `public`), `data/localidades.json`, `vercel.json`, sitemaps, `scripts/normalize_ptpt.py`, `scripts/gen_freguesias.py`.
- Fausse localité : `canalizador-casa-do-povo-e-sede-da-junta-de-freguesia` → 410 + retrait sitemap + maillage + donnée source.

## CHECK / EXPECT
| ID | CHECK | EXPECT |
|---|---|---|
| G1 | `rg -c 'Orçamento por formal|Orçamento formal antes|por formal antes'` sur pages servies | 0 fichier |
| G2 | `rg -c 'na documento'` sur pages servies | 0 fichier |
| G3 | `rg -c 'documento com número fiscal'` sur pages servies | 0 fichier |
| G4 | `rg -c 'a porte \('` sur pages servies | 0 fichier |
| G5 | `rg -c 'Marca interna|Identificador operativo|código interno|perfil Canalizador'` sur pages servies | 0 fichier |
| G6 | `rg -c '20 anos'` sur `entupimento.html` | 0 |
| G7 | `grep -c '<h1' canalizador-urgente-vila-real.html` | 1 |
| G8 | `grep -c '^\s*\[.*\](http' blog/melhores-canalizadores-braganca-2026.html` | 0 |
| G9 | `python3 scripts/normalize_ptpt.py --check` | exit 0 |
| G10 | `curl -s https://canalizador-urgente.pt/canalizador-casa-do-povo-e-sede-da-junta-de-freguesia` | 410 |
| G11 | `grep -c 'casa-do-povo' sitemap*.xml` | 0 |
| G12 | `grep -c 'casa-do-povo' indice-a-z.html localizacoes/index.html concelhos/penedono.html` | 0 |
| G13 | `node -e` parse JSON-LD des 3 pages rendu | 0 erreur |
| G14 | Playwright 1440x900 : `#preco` top - `.hero-cta` bottom | ≤ 170 px |
| G15 | Playwright 390x844 : hauteur bandeau cookies | ≤ 110 px |
| G16 | `git diff --check` | exit 0 |

## Preuve source
- Corruption constatée sur `origin/main` `1597fa91a` : 137 pages « Orçamento por formal », 108 « na documento », 72 « Orçamento formal antes », 15 pages « documento com número fiscal », 7 « a porte ( », 219 « Marca interna/Identificador operativo », 425 « código interno/perfil Canalizador ».
- Générateur absent du dépôt (commit Atlas `702b58dde`) : garde-fou `scripts/normalize_ptpt.py` ajouté et vérifié en mode `--check`.

## Résultats (2026-12-01, worktree `_worktrees/cu-render-20261201`, HEAD `0b6a6e1bf`)
| ID | Résultat | Preuve |
|---|---|---|
| G1 | PASS | `rg -l` = 0 fichier |
| G2 | PASS | `rg -l` = 0 fichier |
| G3 | PASS | `rg -l` = 0 fichier |
| G4 | PASS | `rg -l` = 0 fichier |
| G5 | PASS | `rg -l` = 0 fichier |
| G6 | PASS | `rg -c '20 anos' entupimento.html` = 0 |
| G7 | PASS | `grep -c '<h1'` = 1 |
| G8 | PASS | `grep -cE '^\s*\[.*\]\(http'` = 0 |
| G9 | PASS | `normalize_ptpt.py --check` : pages=2293 changed=0 residual_files=0, exit 0 |
| G10 | NON VÉRIFIÉ EN PRODUCTION | règle 410 présente dans `vercel.json` l.1739-1741 (destination `/`) ; fichier supprimé. Vérification HTTP après merge. |
| G11 | PASS | 4 sitemaps = 0 |
| G12 | PASS | 3 fichiers = 0 |
| G13 | PASS | 2+1+4 blocs JSON-LD parsés, 0 erreur |
| G14 | PASS | Playwright 1440x900 : gap 78,3 px (≤170) |
| G15 | PASS | Playwright 390x844 : bandeau 94,1 px (≤110) |
| G16 | PASS | `git diff --check` exit 0 |

Mesures rendu : desktop CTA bottom 348,0 → `#preco` top 426,4 (gap 78,3 px) ; mobile bandeau 94,1 px, CTA bottom 456,9 non recouvert au chargement (padding body 94 px).
