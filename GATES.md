# GATES.md — Lot suppression CU (fosse / Espagne / hors zone), 2026-12-01
BASE: 96998131e
HEAD: dca732e78
FILES_SHA256: ff47612db050d44d2d33a779cc5ae93e6b841da9fd0f77137bbd87f048ef257c
POPULATION: 2504
BRANCH: fix/cu-suppression-20261201

## Objectif mesurable (1 ligne)
Ramener à 0 les liens internes et entrées sitemap vers 107 URLs supprimées (77 fosse, 23 Espagne, 7 hors zone), servir 410 par défaut et 301 uniquement pour São João de Tarouca (1 clic GSC, page commune existante), sans toucher aux pages commune conservées.

## Sources actives
- GO Filipe 2026-12-01 10:22 « GO SUPPRESSION » : 410 par défaut, 301 si page plomberie de la même ville existe ET clics GSC > 0 ou backlinks ; retirer sitemaps, liens internes, redirections ; un commit par lot.
- GO Filipe 2026-12-01 10:24 : CU reste propriétaire des pages commune, n'en supprimer aucune ; lot strict fosse/Espagne/hors zone.
- `_audit/conformite/PERIMETRE-2026-12-01.md` : 78 pages fosse dédiées, 23 pages Espagne CU, 7 pages >130 km confirmées.
- `NORTE-GOVERNANCE.md` §1 : services fosse interdits, Espagne sans promesse, zone 130 km.
- `_governance/20-BUSINESS-FACTS.json` : prix 70+30 / 100+50, pas de délai garanti.
- GSC 90 j (2026-09-02 → 2026-12-01, 606 pages) : 1 clic sur `/canalizador-fossa-septica-sao-joao-de-tarouca`, 0 sur les 106 autres ; backlinks NON VÉRIFIÉS (aucune source disponible) → 410 par défaut.

## Motif
`(href="/|<loc>https://canalizador-urgente\.pt/)(canalizador-fossa-septica|canalizador-andavas|canalizador-ombra|canalizador-cerezal-de-penahorcada|canalizador-fariza-de-sayago|canalizador-monterrei|canalizador-o-rios|canalizador-pedralba|canalizador-samir|canalizador-truchas|canalizador-urgente-a-gud|canalizador-urgente-o-ri|canalizador-urgente-pias|canalizador-urgente-pías|canalizador-urgente-vern|canalizador-urgente-vilardev|canalizador-urgente-vilarino|canalizador-urgente-vilariño|canalizador-vern|canalizador-vilardevos|canalizador-vilvestre|canalizador-distrito-de-guarda|canalizador-frende|canalizador-queiriz|canalizador-valadares|distritos/guarda|villages/mesao-frio-frende|villages/mesao-frio-valadares)`
Attendu : 238 occurrences au départ (liens HTML + entrées sitemap), 0 après. Les fichiers `_audit/*.csv|txt` (historiques) ne sont pas des surfaces servies et ne sont pas couverts par le motif (URLs nues, sans `href="` ni `<loc>`).

## Témoins
| Type | Valeur |
|---|---|
| visible | `href="/canalizador-fossa-septica-braganca"` |
| meta | `href="/canalizador-andavas"` |
| jsonld | `<loc>https://canalizador-urgente.pt/canalizador-fossa-septica-braganca` |
| accents | `href="/canalizador-urgente-pías"` |
| subdir | `href="/villages/mesao-frio-frende"` |
| snapshot | `href="/distritos/guarda"` |
| source | `<loc>https://canalizador-urgente.pt/canalizador-andavas` |

## Invariants
- 107 fichiers HTML supprimés (77 fosse + 23 Espagne + 7 hors zone) ; `/desentupimento-esgoto.html` CONSERVÉ (page desentupimento légitime, H1 « Desentupimento de esgoto », déclare « o esvaziamento da fossa não é um serviço nosso » — exclue du lot, 77 et non 78).
- 31 des 77 pages fosse sont des doublons ville à H1 corrompu « Fossa Septica <Ville> » ; chacune a une jumelle propre `/canalizador-<ville>` conservée → 410, aucune perte de page commune.
- `/canalizador-fossa-septica-sao-joao-de-tarouca` → 301 `/canalizador-sao-joao-de-tarouca` (1 clic GSC, jumelle existante) ; les 76 autres fosse → 410.
- 23 pages Espagne → 410 ; 7 pages hors zone (>130 km confirmés) → 410.
- `vercel.json` : 107 entrées ajoutées en tête de `redirects` (1×301 + 106×410), 9 redirections existantes pointant vers une page supprimée converties en 410, 2 blocs headers Andavías/Oímbra retirés (pages supprimées) ; JSON valide.
- `scripts/spain_excluded_slugs.txt` : +6 slugs Espagne (lot 2) et +7 hors zone (lot 3), existants inchangés.
- Sitemaps : 0 entrée vers les 107 URLs après `build_sitemap_full.py && sitemap_purge.py` ; totaux attendus 1487→1457 (sitemap.xml), 1372→1343 (villages), 28→27 (blog), 298→294 (extra).
- Liens internes : `indice-a-z.html`, `canalizador-urgente-indexnow-urls.txt`, 12 pages listant Fariza de Sayago, 2 articles hidrojato, 1 fil d'Ariane `/distritos/guarda`, 1 carte fosse Macedo — retirés ; aucune autre page touchée.
- Pages commune : aucune suppression hors 107 ; les 31 jumelles propres restent intactes.

## Régénération rejouée
`--regen-cmd 'python3 scripts/build_sitemap_full.py && python3 scripts/sitemap_purge.py'` en mode `replay`, worktree propre à HEAD : rc 0 ×2, idempotent, 0 fichier produit après commit des sitemaps.

## Chaîne de preuve
source (GO + audit + GSC) → suppression + 410/301 + purge → régénération rejouée → `git diff --stat` → HTTP production avant (200 sur 3 échantillons, sitemaps contiennent les URLs) → preview après (410/301 servis, 0 URL dans les sitemaps) → production non autorisée (pas de merge).

## STOP autorisés
valeur métier manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé.

## Commande de clôture
```bash
cd /Users/admin/work/Sites/_worktrees/cu-suppression-20261201
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 96998131e --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern '(href="/|<loc>https://canalizador-urgente\.pt/)(canalizador-fossa-septica|canalizador-andavas|canalizador-ombra|canalizador-cerezal-de-penahorcada|canalizador-fariza-de-sayago|canalizador-monterrei|canalizador-o-rios|canalizador-pedralba|canalizador-samir|canalizador-truchas|canalizador-urgente-a-gud|canalizador-urgente-o-ri|canalizador-urgente-pias|canalizador-urgente-pías|canalizador-urgente-vern|canalizador-urgente-vilardev|canalizador-urgente-vilarino|canalizador-urgente-vilariño|canalizador-vern|canalizador-vilardevos|canalizador-vilvestre|canalizador-distrito-de-guarda|canalizador-frende|canalizador-queiriz|canalizador-valadares|distritos/guarda|villages/mesao-frio-frende|villages/mesao-frio-valadares)' \
  --witness 'visible=href="/canalizador-fossa-septica-braganca"' \
  --witness 'meta=href="/canalizador-andavas"' \
  --witness 'jsonld=<loc>https://canalizador-urgente.pt/canalizador-fossa-septica-braganca' \
  --witness 'accents=href="/canalizador-urgente-pías"' \
  --witness 'subdir=href="/villages/mesao-frio-frende"' \
  --witness 'snapshot=href="/distritos/guarda"' \
  --witness 'source=<loc>https://canalizador-urgente.pt/canalizador-andavas' \
  --neg-witness 'href="/desentupimento-esgoto"' \
  --scope-manifest /Users/admin/work/Sites/_audit/2026-12-01-cu-suppression/scope-manifest.json \
  --allow-ctx 'witness|Témoins|\| (visible|meta|jsonld|accents|subdir|snapshot|source) \|' \
  --regen-cmd 'python3 scripts/build_sitemap_full.py && python3 scripts/sitemap_purge.py' \
  --regen-mode replay --regen-cwd /Users/admin/work/Sites/_worktrees/cu-suppression-regen \
  --source-proof 'GO Filipe 2026-12-01 10:22 suppression fosse/Espagne/hors zone ; audit PERIMETRE-2026-12-01.md ; GSC 90j 1 clic Sao Joao de Tarouca ; 0 backlink verifie' \
  --expect 0 --level source
```
