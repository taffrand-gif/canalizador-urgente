#!/usr/bin/env python3
"""Dettes CU 2027-01-02 — liens internes cassés, redirects, canonical 404.

Usage :
  apply_dettes_cu_20270102.py --lot maillage|redirects|canonical404 [--check]

Sans --check : applique (idempotent). Avec --check : n'écrit rien, exit 0 si tout
est déjà dans l'état cible (ou applicable), 1 sinon.
GATES : _audit/2027-01-02-cu-dettes/GATES.md
"""
import json, sys, argparse
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# (fichier, ancien, nouveau, occurrences attendues)
REPL = {
    'maillage': [],
    'redirects': [],
    'canonical404': [
        ('404.html', '\n<link rel="canonical" href="/">\n', '\n', 1),
    ],
}

for f in ['canalizador-aguas-vivas', 'canalizador-cicuiro', 'canalizador-constantim',
          'canalizador-duas-igrejas', 'canalizador-genisio', 'canalizador-ifanes',
          'canalizador-malhadas', 'canalizador-sendim']:
    REPL['maillage'].append((f + '.html',
                             '<a href="/canalizador-fermoselle">Fermoselle</a>', 'Fermoselle', 1))
REPL['maillage'] += [
    ('canalizador-urgente-carrazeda-de-anciaes.html',
     '<a href="/areas-atuacao">Áreas</a>', '<a href="/zona-intervencao">Áreas</a>', 1),
    ('guia-eletricidade.html', 'href="/zonas-de-intervencao.html"', 'href="/zona-intervencao"', 1),
    ('guia-eletricidade.html', '<li><a href="/eletricista-urgente-braganca.html">Urgência Bragança</a></li>', '', 1),
]
for s in ['mirandela', 'chaves', 'vila-real']:
    REPL['maillage'].append(('guia-eletricidade.html',
                             f'href="/eletricista-{s}.html"',
                             f'href="https://eletricista-urgente.pt/eletricista-{s}"', 1))
REPL['maillage'].append(('recursos-gratuitos.html',
                         '<a href="/guia-manutencao-casa.html">Ler Guia</a>', '', 1))

# vercel.json : insertions texte
REDIRECTS = {
    'maillage': [('/indice-a-z', '/')],
    'redirects': [('/contacto', '/contactos'),
                  ('/canalizador-ale-de-nta', '/canalizador-vale-de-anta'),
                  ('/canalizador-ama-de-rcos', '/canalizador-lama-de-arcos')],
}
REWRITE_CONTACTO = '''    {
      "source": "/contacto",
      "destination": "/contactos.html"
    },
'''
DELETE_FILES = {
    'maillage': ['indice-a-z.html'],
    'redirects': ['canalizador-ale-de-nta.html', 'canalizador-ama-de-rcos.html'],
    'canonical404': [],
}


def redirect_block(src, dest):
    return (f'    {{\n      "source": "{src}",\n      "destination": "{dest}",\n'
            f'      "statusCode": 301\n    }},\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lot', required=True, choices=sorted(REPL))
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    errors, changes = [], 0

    for fname, old, new, n in REPL[a.lot]:
        p = REPO / fname
        if not p.exists():
            errors.append(f'{fname}: fichier absent')
            continue
        txt = p.read_text()
        c = txt.count(old)
        if c == n:
            changes += c
            if not a.check:
                p.write_text(txt.replace(old, new))
        elif c == 0 and new and new in txt:
            pass  # déjà appliqué
        elif c == 0 and not new:
            pass  # suppression déjà appliquée
        else:
            errors.append(f'{fname}: {c} occurrence(s) de {old[:60]!r} (attendu {n})')

    # vercel.json
    vp = REPO / 'vercel.json'
    vt = vp.read_text()
    orig = vt
    v = json.loads(vt)
    sources = {r['source'] for r in v.get('redirects', [])}
    to_add = [rd for rd in REDIRECTS.get(a.lot, []) if rd[0] not in sources]
    if len(to_add) != len(REDIRECTS.get(a.lot, [])):
        pass  # déjà présents
    if a.lot == 'redirects':
        if REWRITE_CONTACTO in vt:
            vt = vt.replace(REWRITE_CONTACTO, '', 1)
            changes += 1
        elif not any(r['source'] == '/contacto' for r in v['rewrites']):
            pass  # déjà retiré
        else:
            errors.append('vercel.json: rewrite /contacto introuvable tel quel')
    if to_add:
        anchor = '  "redirects": [\n'
        if anchor not in vt:
            errors.append('vercel.json: ancre "redirects": [ introuvable')
        else:
            vt = vt.replace(anchor, anchor + ''.join(redirect_block(s, d) for s, d in to_add), 1)
            changes += len(to_add)
    if vt != orig:
        try:
            nv = json.loads(vt)
        except json.JSONDecodeError as e:
            errors.append(f'vercel.json invalide après patch: {e}')
        else:
            srcs = [r['source'] for r in nv['redirects']]
            if len(srcs) != len(set(srcs)):
                errors.append('vercel.json: doublon source redirects')
            if not a.check:
                vp.write_text(vt)

    # suppressions de fichiers
    for fname in DELETE_FILES.get(a.lot, []):
        p = REPO / fname
        if p.exists():
            changes += 1
            if not a.check:
                p.unlink()

    mode = 'CHECK' if a.check else 'APPLY'
    if errors:
        print(f'{mode} lot={a.lot}: {len(errors)} ERREUR(S)')
        for e in errors:
            print('  -', e)
        sys.exit(1)
    print(f'{mode} lot={a.lot}: OK, {changes} changement(s)' + (' (rien écrit)' if a.check else ''))


if __name__ == '__main__':
    main()
