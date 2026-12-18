#!/usr/bin/env python3
"""Drop the day-only "offers" node from the JSON-LD of 10 indexable CU pages.

These pages quote only the day rate in JSON-LD ("A partir de 30€ (deslocação) +
1h min 70€/h") and leave out the evening, weekend and holiday rate. Same fix as
scripts/fix_defauts_cu_20261218.py: remove the node; priceRange and visible text
are unchanged. The 317 noindex files with the same node are out of scope.

Idempotent. Usage: python3 scripts/fix_jsonld_offre_cu_20261218.py [--check]
"""
import re
import sys

PAGES = [
    'canalizador-urgente-cabacos.html', 'canalizador-urgente-custoias.html',
    'canalizador-urgente-fontao.html', 'canalizador-urgente-grijo.html',
    'canalizador-urgente-horta-da-vilarica.html', 'canalizador-urgente-sardao.html',
    'canalizador-urgente-vila-cha-de-braciosa.html', 'canalizador-urgente-vilela-do-tamega.html',
    'politica-cookies.html', 'sinais-alerta-casa-antiga.html',
]
OFFER = re.compile(r',"offers":\{"@type":"Offer",(?:"price":"70","priceCurrency":"EUR",)?'
                   r'"description":"A partir de 30€ \(deslocação\) \+ 1h min 70€/h"\}')


def fix_for(name, text):
    """Return the fixed text of one file (used by lot_manifest.py)."""
    if name in PAGES and len(OFFER.findall(text)) == 1:
        return OFFER.sub('', text)
    return text


def main(argv):
    check = '--check' in argv
    todo = 0
    for p in PAGES:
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
