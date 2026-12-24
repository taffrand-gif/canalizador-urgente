#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Garde mécanique CU — conformité fosse séptica + anciens tarifs de zone.

Sources : _governance/20-BUSINESS-FACTS.json
  - services_not_offered.septic_tanks (offered=false ; forbidden_as_commercial_claim_on:
    service pages, blogs, FAQ, meta/OG/Twitter, JSON-LD, llms, sitemaps)
  - high_pressure_scope_2026_11_02 (jamais associer alta pressão/hidrojato à fosse)
  - pricing (grille unique 30/50 € ; anciennes zones 15-65 € interdites)

Usage : python3 tests/check-conformite-fossa-prix.py   (exit 0 = conformité OK)
Normalise NFC/NFD (fichiers CU mixtes).
"""
import re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {'_archive', 'node_modules', '.git', 'public'}

# Claims commerciaux fosse interdits (normalisés, minuscules)
CLAIMS = [
    r'desentupimento de fossa', r'desentupir (a )?fossa', r'limpeza de fossa',
    r'limpeza ou reparação de fossas', r'fossas? sépticas? e condutas',
    r'coletores?, caixas de visita, fossas', r'compatível com fossas? sépticas?',
    r'fossa ou saneamento', r'pedido de fossa', r'custa (limpar|resolver)[^.<]{0,30}fossa',
    r'esvaziamento (da|de) fossa', r'sinais de que a fossa', r'fossa séptica \(limpeza',
    r'poluem a fossa', r'a fossa séptica entope',
    r'sanitas, fossas', r'a fossa está cheia', r'atenção à fossa',
]
TAG_RE = re.compile(r'<(title|meta[^>]*(?:name|property)="(?:description|og:[a-z:]+|twitter:[a-z:]+)"[^>]*content)="?([^"]*)"?[^>]*>', re.I)
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
ZONE_PRICE_TITLE = re.compile(r'<title>[^<]*\b(?:15|25|35|45|55|65)\s?€', re.I)
FOSSA_RE = re.compile(r'fossa|s[ée]ptic', re.I)
FOSSA_HREF = re.compile(r'href="[^"]*(?:fossa|septica)[^"]*"', re.I)


def norm(s):
    return unicodedata.normalize('NFC', s).lower()


def files():
    for p in ROOT.rglob('*.html'):
        if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            continue
        yield p


def main():
    errors = []
    for p in sorted(files()):
        rel = p.relative_to(ROOT)
        h = p.read_text(encoding='utf-8', errors='ignore')
        t = norm(h)
        # 1. fossa dans title / meta / og / twitter
        for m in TAG_RE.finditer(h):
            val = norm(m.group(2) or '')
            if 'fossa' in val and not re.search(r'não (realizamos|instalamos|fazemos)', val):
                errors.append(f'{rel}: fossa dans <{m.group(1)[:40]}> : « {val[:90]} »')
        # 2. claims commerciaux fosse dans le corps / JSON-LD (hors mention neutre)
        body = LD_RE.sub(' ', h)
        body = re.sub(r'<[^>]+>', ' ', body)
        for src in (norm(body), t):
            for pat in CLAIMS:
                for m in re.finditer(pat, src):
                    ctx = src[max(0, m.start() - 60):m.end() + 220]
                    if any(k in ctx for k in ('não realizamos', 'não prestamos', 'não fazemos', 'não instala', 'não atendemos')):
                        continue
                    errors.append(f'{rel}: claim fosse « {pat} » → …{ctx.strip()[:110]}…')
                    break
        # 3. anciens tarifs de zone dans le title
        if ZONE_PRICE_TITLE.search(h):
            errors.append(f'{rel}: ancien tarif de zone dans <title>')
        # 4. blogs publiés : zéro mention fossa (lot blogs 2026-12-24, GSC CU 0 requête fossa)
        if rel.parts[0] == 'blog':
            n = len(FOSSA_RE.findall(t))
            if n:
                errors.append(f'{rel}: blog avec {n} mention(s) fossa/séptic')
        # 5. liens internes vers une URL fossa (indice A-Z 2026-12-24 : 53 liens morts)
        for m in FOSSA_HREF.finditer(h):
            errors.append(f'{rel}: lien vers URL fossa {m.group(0)[:80]}')
    # 6. aucun brouillon blog/fossa-septica-* (service non proposé, publiable par erreur)
    for p in (ROOT / 'blog').glob('fossa-septica*'):
        errors.append(f'blog/{p.name}: brouillon fossa interdit')
    seen, uniq = set(), []
    for e in errors:
        if e not in seen:
            seen.add(e); uniq.append(e)
    for e in uniq:
        print('FAIL', e)
    print(f'{len(uniq)} violation(s) — {"OK" if not uniq else "KO"}')
    return 1 if uniq else 0


if __name__ == '__main__':
    sys.exit(main())
