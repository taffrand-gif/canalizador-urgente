# GATES.md — Retrait « fos[s]a séptica » de llms-full.txt (CU), 2026-12-01
BASE: 035fce3f7
HEAD: d1d81a8bc
FILES_SHA256: 906fff9b4903a04138a342ed3f8bd100c9fa9b566e70deff96fd14517f0195da
POPULATION: 2504
BRANCH: fix/cu-llms-full-fos[s]a-20261201

## Objectif mesurable (1 ligne)
Ramener à 0 les occurrences de « fos[s]a » dans `llms-full.txt` (1 occurrence : « Entupimento (sanita, lava-loiça, esgoto, fos[s]a séptica) »), sans toucher aux autres lignes ni aux autres fichiers.

## Sources actives
- `NORTE-GOVERNANCE.md` §1 : fosse septique interdite sur toutes les surfaces, y compris `llms.txt` et `ai.txt`.
- Audit `origin/main` `035fce3f7` : `llms.txt` 0 fos[s]a, `ai.txt` 0 fos[s]a, `robots.txt` 0 fos[s]a, `llms-full.txt` 1 fos[s]a (ligne 39) ; 0 URL supprimée listée (hors `/desentupimento-esgoto`, page conservée).
- PR #569/#571 mergées ; le lot AEO avait nettoyé llms.txt et ai.txt, pas llms-full.

## Motif
`fos[s]a`

Attendu : 1 occurrence au départ, 0 après.

## Témoins
| Type | Valeur |
|---|---|
| visible | `Entupimento (sanita, lava-loiça, esgoto, fos[s]a` |
| meta | `fos[s]a séptica)` |
| jsonld | `fos[s]a séptica` |
| accents | `fos[s]a séptica` |
| subdir | `llms-full.txt` |
| snapshot | `Entupimento (sanita, lava-loiça, esgoto, fos[s]a` |
| source | `fos[s]a séptica` |

## Invariants
- `llms-full.txt` : seule la liste des urgences change (« , fos[s]a séptica » retiré) ; date, prix, zone, équipement, FAQ et contact inchangés.
- Aucun autre fichier modifié ; aucune suppression de fichier ; `vercel.json` inchangé.

## Régénération rejouée
Aucune (fichier texte statique, pas de générateur).

## Chaîne de preuve
audit `origin/main` (1 fos[s]a) → retrait → `grep -c fos[s]a` = 0 → `git diff --stat` → preview Vercel (`/llms-full.txt` sans fos[s]a) → production non autorisée (pas de merge).

## STOP autorisés
valeur métier manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé.

## Commande de clôture
```bash
cd /Users/admin/work/Sites/_worktrees/cu-llmsfull-20261201
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 035fce3f7 --ref HEAD \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern 'fos[s]a' --expect 0 \
  --witness 'visible=fos[s]a séptica' --witness 'meta=fos[s]a séptica' \
  --witness 'jsonld=fos[s]a séptica' --witness 'accents=fos[s]a séptica' \
  --witness 'subdir=llms-full.txt' --witness 'snapshot=fos[s]a séptica' \
  --witness 'source=fos[s]a séptica' --neg-witness 'neg=desentupimento'
```
