# Carte des docs — canalizador-urgente

La doctrine est dans `../_governance/` (prime sur tout). Ce dépôt ne porte que des adaptations locales et des journaux. Cette page dit quoi lire, quoi croire et quoi ignorer.

## Normatif (fait autorité dans ce dépôt)

| Doc | Rôle | Dernière mise à jour |
|---|---|---|
| `AGENTS.md` | Adaptation locale de la doctrine : périmètre CU, interdits DGEG, modèle tarifaire, règles git | 2026-10-08 |
| `SEO_PLAN.md` | Plan SEO vivant du site | 2026-09-25 |
| `PRICING.md` | Rappel du modèle tarifaire central (la source reste `20-BUSINESS-FACTS.json`) | 2026-10-08 |
| `MARKETING.md` | Contexte éditorial local | 2026-07-01 |

## Process et portes

| Doc | Rôle | Statut |
|---|---|---|
| `GATES.md` | Portes du lot en cours, écrites avant le code | Vivant, réécrit à chaque lot |
| `GATES.coverage-source-20261126.md` | Portes du lot de couverture géographique du 26/11 | Historique |

## Journaux (non normatifs)

| Doc | Rôle | Note |
|---|---|---|
| `JOURNAL.md` | Journal chronologique du site (198 Ko) | Lire en dernier recours, pas une source |
| `LECONS.md` | Leçons techniques (42 Ko) | Historique, la doctrine prime |
| `context.md` | État du workflow `/loop`, réécrit par les scripts `.loop/` | Ne pas éditer à la main |

## Anciens

| Doc | Statut |
|---|---|
| `STRUCTURE.md` | Description de juin 2026, à confirmer avant usage |
| `README.md` | Vide (24 octets) |

## Supprimés le 2026-12-01

Trois briefs de mission de juillet 2026 (phases P0.5, P0.5B et P0.6) écrits pour un agent retiré de Norte le 2026-11-24. Récupérables dans l'historique git : `git log --all --name-only --diff-filter=D | grep 'P0\.5'`.
