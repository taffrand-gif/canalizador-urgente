#!/usr/bin/env python3
"""Fix three known CU defects (2026-12-18).

1. canalizador-desentupimento-mogadouro.html has no RGPD banner: insert the
   standard CU banner block (byte-identical to the 1,872 other pages) before </body>.
2. canalizador-desentupimento-chaves.html does not load /call-tracking.js: insert
   the usual tag before </head>.
3. The 17 urgente pages of the service x locality lot (scripts/servico_cu_data_20261218.json)
   keep an "offers" node in their @graph JSON-LD that quotes the day rate only
   ("A partir de 30€ (deslocação) + 1h min 70€/h") while the page shows both
   time slots. Drop that "offers" node, as on the 60 other pages of the lot.

Idempotent. Usage: python3 scripts/fix_defauts_cu_20261218.py [--check]
"""
import hashlib
import json
import os
import re
import sys

MOGADOURO = 'canalizador-desentupimento-mogadouro.html'
CHAVES = 'canalizador-desentupimento-chaves.html'
BANNER_REF = 'canalizador-desentupimento-vinhais.html'
BANNER_SHA1 = '322e3e53d5'
BANNER_RE = re.compile(
    r'<!-- RGPD — Bandeau UI \(t_639f45fd, CU G-65XLQV88LM\) -->\n.*?<!-- /RGPD Bandeau UI -->\n', re.S)
CT_TAG = '<script src="/call-tracking.js" defer></script>\n'
OFFER = (',"offers":{"@type":"Offer","price":"70","priceCurrency":"EUR",'
         '"description":"A partir de 30€ (deslocação) + 1h min 70€/h"}')
DATA = 'scripts/servico_cu_data_20261218.json'


def urgente_pages():
    with open(DATA, encoding='utf-8') as fh:
        d = json.load(fh)
    vals = d.values() if isinstance(d, dict) else d
    out = set()
    for v in vals:
        if v['svc'] == 'urgente':
            p = v['page'].lstrip('/')
            out.add(p if p.endswith('.html') else p + '.html')
    return out


def banner():
    with open(BANNER_REF, encoding='utf-8') as fh:
        block = BANNER_RE.search(fh.read()).group(0)
    assert hashlib.sha1(block.encode()).hexdigest()[:10] == BANNER_SHA1, 'banner block changed'
    return block


def fix_for(name, text):
    """Return the fixed text of one file (used by lot_manifest.py)."""
    if name == MOGADOURO:
        if 'rgpd-banner-cu' in text or text.count('</body>') != 1:
            return text
        i = text.index('</body>')
        return text[:i] + banner() + text[i:]
    if name == CHAVES:
        if 'call-tracking.js' in text or text.count('</head>') != 1:
            return text
        i = text.index('</head>')
        tag = CT_TAG if text[i - 1:i] == '\n' else CT_TAG.rstrip('\n')
        return text[:i] + tag + text[i:]
    if name in urgente_pages() and text.count(OFFER) == 1:
        return text.replace(OFFER, '')
    return text


def main(argv):
    check = '--check' in argv
    todo = 0
    for p in sorted({MOGADOURO, CHAVES} | urgente_pages()):
        with open(p, encoding='utf-8') as fh:
            old = fh.read()
        new = fix_for(p, old)
        if new != old:
            todo += 1
            if not check:
                with open(p, 'w', encoding='utf-8', newline='') as fh:
                    fh.write(new)
    print('files to fix: %d%s' % (todo, '' if check else ' (written)'))
    return 1 if (check and todo) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
