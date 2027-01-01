# GATES — www → apex CU (2027-01-01)
Demande Filipe 2027-01-01 14:26 UTC : « tu peux t'occuper deumento-de-potencia et de la redirection svp ». Branche : `lot-www-20270101` (depuis origin/main `277b8bffa7`).
## Constat mesuré (14:26 UTC)
- `www.canalizador-urgente.pt/` → 200 (canonical apex) : doublon d'hôte indexable.
## Changement
`vercel.json` : nouvelle clé `redirects` — `{"source": "/(.*)", "has": [{"type": "host", "value": "www.canalizador-urgente.pt"}], "destination": "https://canalizador-urgente.pt/$1", "statusCode": 301, "permanent": true}` (redirects évalués avant rewrites).
## Checks (écrits avant le code)
| ID | CHECK | EXPECT | Preuve |
|---|---|---|---|
| W1 | JSON valide, 0 doublon | json.load OK | script |
| W2 | rewrites/headers inchangés | diff = ajout `redirects` seul | git diff |
| W3 | garde statique | 0 problème | `python3 scripts/ci/check_static.py` |
| W4 | prod après merge | www → 301 apex, apex 200 | curl |
## Hors périmètre
CNR (déjà 308), DNS, pages.

## Constat corrigé (14:29 UTC)
Les 3 vercel.json contenaient DÉJÀ des règles `has host www` (`/(.*)` l.817/3146/2491, `/:path*`) : prod mesurée → tous les chemins www = 308 apex SAUF la racine `www.x.pt/` (et `/#…`) = 200. Changement réduit à une règle racine `"/"` explicite en 1re position.
