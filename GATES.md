# GATES.md — Retrait « fos\sa séptica » de llms-full.txt (CU), 2026-12-01
BASE: 035fce3f7
HEAD: TBD
FILES_SHA256: TBD
POPULATION: TBD
BRANCH: fix/cu-llms-full-fos\sa-20261201

## Objectif mesurable (1 ligne)
Ramener à 0 les occurrences de « fos\sa » dans `llms-full.txt` (1 occurrence : « Entupimento (sanita, lava-loiça, esgoto, fos\sa séptica) »), sans toucher aux autres lignes ni aux autres fichiers.

## Sources actives
- `NORTE-GOVERNANCE.md` §1 : fosse septique interdite sur toutes les surfaces, y compris `llms.txt` et `ai.txt`.
- Audit `origin/main` `035fce3f7` : `llms.txt` 0 fos\sa, `ai.txt` 0 fos\sa, `robots.txt` 0 fos\sa, `llms-full.txt` 1 fos\sa (ligne 39) ; 0 URL supprimée listée (hors `/desentupimento-esgoto`, page conservée).
- PR #569/#571 mergées ; le lot AEO avait nettoyé llms.txt et ai.txt, pas llms-full.

## Motif
`fos\sa`

Attendu : 1 occurrence au départ, 0 après.

## Témoins
| Type | Valeur |
|---|---|
| visible | `Entupimento (sanita, lava-loiça, esgoto, fos\sa` |
| meta | `fos\sa séptica)` |
| jsonld | `fos\sa séptica` |
| accents | `fos\sa séptica` |
| subdir | `llms-full.txt` |
| snapshot | `Entupimento (sanita, lava-loiça, esgoto, fos\sa` |
| source | `fos\sa séptica` |

## Invariants
- `llms-full.txt` : seule la liste des urgences change (« , fos\sa séptica » retiré) ; date, prix, zone, équipement, FAQ et contact inchangés.
- Aucun autre fichier modifié ; aucune suppression de fichier ; `vercel.json` inchangé.

## Régénération rejouée
Aucune (fichier texte statique, pas de générateur).

## Chaîne de preuve
audit `origin/main` (1 fos\sa) → retrait → `grep -c fos\sa` = 0 → `git diff --stat` → preview Vercel (`/llms-full.txt` sans fos\sa) → production non autorisée (pas de merge).

## STOP autorisés
valeur métier manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé.

## Commande de clôture
```bash
cd /Users/admin/work/Sites/_worktrees/cu-llmsfull-20261201
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 035fce3f7 --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern 'fos\sa' --expect 0 \
  --witness 'visible=fos\sa séptica' --witness 'meta=fos\sa séptica' \
  --witness 'jsonld=fos\sa séptica' --witness 'accents=fos\sa séptica' \
  --witness 'subdir=llms-full.txt' --witness 'snapshot=fos\sa séptica' \
  --witness 'source=fos\sa séptica' --neg-witness 'neg=desentupimento'
```
