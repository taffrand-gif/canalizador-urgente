# GATES — CU titles legacy (2026-12-25)

But : 13 pages CU indexables (sitemap.xml) issues du gabarit legacy « Preços Fixos » avec title cassé / H1 emoji 🔥 / og:title emoji / description « A partir de 100€ » : title, og:title, twitter:title, description, og/twitter:description et H1 propres, conformes à 20-BUSINESS-FACTS.pricing. Les 199 autres pages à title legacy sont noindex → hors périmètre.

Population (13) : canalizador-{mondim-de-basto, armamar, carrazeda-de-ansiaes, freixo-de-espada-a-cinta, alijo, valpacos, boticas, murca, distrito-de-vila-real, desentupimento-mondim-de-basto, vila-pouca-de-aguiar, montalegre, ribeira-de-pena}.html

| CHECK | EXPECT | Commande |
|---|---|---|
| C1 AVANT : title legacy sur la population | 13/13 contiennent « sob orçamento por escrito » | grep -c |
| C2 APRÈS : title legacy | 0/13 | grep |
| C3 Title ≤ 65 chars, finit par « \| Norte Reparos » | 13/13 | python |
| C4 Aucun &#128293; / 🔥 dans title/og:title/twitter:title/H1 | 0 | grep |
| C5 « Preços Fixos » dans og:title/H1 | 0 | grep |
| C6 Meta robots inchangé (aucun noindex ajouté) ; pages toujours dans sitemap.xml | 13/13 | grep |
| C7 Idempotence ×2 | 2e run : 0 fichier modifié | git status |
| C8 Diff minimal : seuls les 13 .html + scripts/fix_titles_cu_20261225.py | 14 fichiers | git diff --name-only |
| C9 Conformité PT-PT / interdits (norte-probe pt_br, garantiz, resposta rápida…) | 0 hit | probe |
| C10 Prix == 20-BUSINESS-FACTS.pricing (70/30, 100/50, IVA) | exact | grep |
| C11 HTTP 200 preview/prod des 13 URL | 13/13 | curl |
