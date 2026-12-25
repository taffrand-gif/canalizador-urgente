# GATES — CU llms reliquats obsolètes (2026-12-25)

| CHECK | EXPECT | Commande |
|---|---|---|
| CH1 llms.txt servi = racine à jour | prod == llms.txt (racine) | curl -s https://canalizador-urgente.pt/llms.txt \| cmp - llms.txt |
| CH2 grille obsolète absente du repo | 0 | git grep -cE "65 ?€\|Z[1-6]" -- '*llms*' → exit 1 (aucun match) |
| CH3 fichier mort supprimé | absent | git ls-files client/public/llms.txt client/public/llms-full.txt → vide |
| CH4 aucun build ne référence les fichiers morts | 0 ref (hors scripts one-shot/_audit) | git grep -nE "client/public/llms" -- ':!scripts' ':!_audit' → vide |
| CH5 racine inchangée | 0 diff | git diff origin/main -- llms.txt llms-full.txt → vide |
