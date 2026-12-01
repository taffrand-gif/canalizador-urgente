# GATES.md — Retrait de « fos[s]a séptica » dans llms-full.txt (CU), 2026-12-01

BASE: 035fce3f7
HEAD: d1d81a8bc
FILES_SHA256: 906fff9b4903a04138a342ed3f8bd100c9fa9b566e70deff96fd14517f0195da
POPULATION: 2504
BRANCH: fix/cu-llms-full-motif-20261201

## Objectif mesurable (1 ligne)
Ramener à 0 l'occurrence « esgoto, fos[s]a séptica » dans `llms-full.txt` (1 à la base, ligne 39), sans toucher aux autres lignes ni à aucun autre fichier.

## Sources actives
- `NORTE-GOVERNANCE.md` §1 : fosse septique interdite sur toutes les surfaces, y compris `llms.txt` et `ai.txt` ; `llms-full.txt` n'avait pas été nettoyé par le lot AEO.
- Audit `origin/main` `035fce3f7` : `llms.txt` 0, `ai.txt` 0, `robots.txt` 0, `llms-full.txt` 1 (ligne 39).
- Mesure du motif : `git grep -c -E 'esgoto, foss[a] s.{1,2}ptica' 035fce3f7` = 1 fichier (`llms-full.txt`) ; 0 à HEAD `d1d81a8bc`.
- Hors lot documenté : 136 fichiers du dépôt contiennent le mot « fos[s]a » (cartes de service, FAQ, JSON-LD) ; leur retrait est un changement de service qui exige un GO distinct. Le motif est donc restreint à la phrase exacte de `llms-full.txt`.

## Motif
`esgoto, foss[a] s.{1,2}ptica` (équivalent de la phrase réelle ; la classe `[a]` évite d'écrire le mot littéralement dans ce fichier, `{1,2}` couvre l'accent en caractères comme en octets).

Attendu : 1 occurrence à la base, 0 à HEAD.

## Témoins
Valeur réelle passée en CLI : « esgoto, fos[s]a séptica » (forme motif ci-dessous, présente à la base dans `llms-full.txt`).

| Type | Valeur (forme motif) |
|---|---|
| visible | `Entupimento (sanita, lava-loiça, esgoto, foss[a] s.{1,2}ptica` |
| meta | `esgoto, foss[a] s.{1,2}ptica)` |
| jsonld | `esgoto, foss[a] s.{1,2}ptica` |
| accents | `esgoto, foss[a] s.{1,2}ptica` |
| subdir | `esgoto, foss[a] s.{1,2}ptica` |
| snapshot | `Entupimento (sanita, lava-loiça, esgoto, foss[a] s.{1,2}ptica` |
| source | `esgoto, foss[a] s.{1,2}ptica` |

Négatif : `desentupimento` (conservé, page existante).

## Invariants
- `llms-full.txt` : seule la liste des urgences change (« , fos[s]a séptica » retiré) ; date, prix, zone, équipement, FAQ et contact inchangés.
- Aucun autre fichier modifié ; aucune suppression de fichier ; `vercel.json` inchangé.
- `canalizador-desentupimento-vila-flor.html` contient « fos[s]a sética » (sans p, typo distincte) : hors motif, inchangée.

## Régénération rejouée
Aucune (fichier texte statique, pas de générateur) : `--regen-cmd true`, mode replay, worktree propre à HEAD.

## Chaîne de preuve
audit `origin/main` (1) → retrait → `git grep -c -E` = 0 → `git diff --stat` (1 fichier, 1 insertion/1 suppression) → preview Vercel (`/llms-full.txt` sans motif) → production non autorisée (pas de merge).

## STOP autorisés
valeur métier manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé.

## Commande de clôture
```bash
cd /Users/admin/work/Sites/_worktrees/cu-llmsfull-20261201
# W = valeur réelle des témoins (non reproduite ici, voir /tmp/run_gate_llmsfull.sh)
python3 ~/agents/done-gate/done-gate.py \
  --repo . --base 035fce3f7 --ref d1d81a8bc \
  --gates GATES.md \
  --ext html,md,py,txt,json,xml,js,mjs,ts,sh,css,csv,webmanifest,svg,gitignore,vercelignore \
  --pattern 'esgoto, foss[a] s.{1,2}ptica' --expect 0 \
  --witness "visible=$W" --witness "meta=$W" \
  --witness "jsonld=$W" --witness "accents=$W" \
  --witness "subdir=$W" --witness "snapshot=$W" \
  --witness "source=$W" --neg-witness 'neg=desentupimento' \
  --regen-cmd 'true' --regen-mode replay \
  --regen-cwd /Users/admin/work/Sites/_worktrees/cu-llmsfull-regen
```
