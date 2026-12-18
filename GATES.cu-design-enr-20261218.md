# GATES — Accueil CU aligné sur l'apparence ENR (2026-12-18)

BASE: 9df5301ab
HEAD: (rempli après le commit du lot)
FILES_SHA256: (rempli après le commit du lot)
BRANCH: design/cu-accueil-style-enr-20261218

## Objectif mesurable (1 ligne)
L'accueil `/` (index.html, statique) prend l'apparence d'ENR (Poppins auto-hébergée, hero photo centré, boutons arrondis, tuiles, cartes ombrées). Texte visible, title, meta, canonical, robots, JSON-LD, liens, tel:, WhatsApp, GA4/consentement et prix inchangés ; aucune autre page HTML modifiée.

## Source active
- `index.html` : fichier servi tel quel pour `/` (aucun générateur ne l'écrit).

## Gate
- Contrôle 1 : index.html hors blocs <style> identique base/HEAD.
- Contrôle 2 : `git diff --name-only` base..HEAD = index.html + fonts/ + images/home/ + ce fichier.
- Contrôle 3 : 390 px et 1440 px sans débordement horizontal (Playwright).
- Contrôle 4 : Preview `/` = index.html du commit ; assets 200 ; GA4 0 collect avant consentement.

## Arbitrages
- Photo de banque CC0 (Wikimedia Commons, « 247 Home Rescue sink tap plumbing water running ») : GO explicite Filipe 2026-12-18.
- Poppins auto-hébergée (/fonts) : aucune requête tierce, CSP font-src 'self'.
- Rouge d'appel conservé : site urgence (DESIGN_SYSTEM).

## Production
NON sans GO nommé (dépôt + numéro de PR).
