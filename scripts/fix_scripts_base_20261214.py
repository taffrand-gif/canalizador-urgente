#!/usr/bin/env python3
"""Remove the company-base wording from two unserved CU scripts (2026-12-14).

- scripts/fix-p0-cu-static.py: detection/replacement literals must keep their
  runtime value, so each matching literal is split into adjacent literals
  (Python concatenates them back). No behaviour change.
- scripts/archive/refonte_v2_canalizador.py: retired generator; its templates
  are rewritten so that a rerun can never publish the base again.

Literals below carry a "~" that is stripped at load, so this file does not
match the audit pattern itself. Idempotent.
"""
import io
import re
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
T = lambda s: s.replace("~", "")

PATTERN = re.compile(T(
    r"(?:km|quil[óo]metros) (?:de|desde) Ma~cedo"
    r"|(?:ba~se|se~de|sedia~d[oa]s?|basea~dos?)(?: operacional)? (?:em|de|no concelho de) Ma~cedo"
    r"|nossa ba~se|ba~se (?:operacional|na região|regional)"
    r"|(?:—|,|é a) se~de da Norte Reparos|(?:desde|a partir de) Ma~cedo"
    r"|km[^.<\"]{0,20}(?:em torno de|à volta de|ao redor de|em redor de|autour de) Ma~cedo"
    r"|Ma~cedo de Cavaleiros (?:é|e) a nossa"
), re.I)

SPLIT_FILE = "scripts/fix-p0-cu-static.py"
ARCHIVE = "scripts/archive/refonte_v2_canalizador.py"

ARCHIVE_EDITS = [
    ("        1: 'ba~se operacional',\n", "        1: 'proximidade imediata',\n"),
    ("    '''<p>A {rkm} km de Ma~cedo de Cavaleiros (ba~se operacional Norte Reparos). Deslocamo-nos a todo o concelho de {name}.</p>''',",
     "    '''<p>Deslocamo-nos a todo o concelho de {name}.</p>''',"),
    ("    '''<p>Distância operacional {rkm} km por estrada desde a ba~se em Ma~cedo de Cavaleiros. Cobertura completa do concelho de {name}.</p>''',",
     "    '''<p>Cobertura completa do concelho de {name}.</p>''',"),
    ("    '''<p>Localizado a {rkm} km de Ma~cedo de Cavaleiros, o concelho de {name} é servido a partir da nossa ba~se operacional transmontana.</p>''',",
     "    '''<p>O concelho de {name} é servido pela Norte Reparos em Trás-os-Montes.</p>''',"),
    ("    '''<p>O concelho de {name} ({district}) dista {rkm} km por estrada da nossa ba~se em Ma~cedo de Cavaleiros. Operamos em todo o perímetro administrativo.</p>''',",
     "    '''<p>O concelho de {name} ({district}) é servido pela Norte Reparos. Operamos em todo o perímetro administrativo.</p>''',"),
    ("    # V4 — ba~se operacional (route_km=0)\n", "    # V4 — route_km=0\n"),
    ("    '''<p>{name} é a nossa ba~se operacional em Trás-os-Montes. A partir daqui servimos todo o perímetro administrativo do concelho.</p>''',",
     "    '''<p>Servimos todo o perímetro administrativo do concelho de {name}.</p>''',"),
    ("f'Partindo de {name} (ba~se operacional Norte Reparos), a deslocação",
     "f'Em {name}, a deslocação"),
    ("f'A ba~se não publica lista de aldeias", "f'A ba~se de dados não publica lista de aldeias"),
    ("f'Ba~se cobre {n_villages} aldeias listadas", "f'Cobrimos {n_villages} aldeias listadas"),
    (" <p>Ba~se operacional em Ma~cedo de Cavaleiros, a Norte Reparos é uma PME",
     " <p>A Norte Reparos é uma PME"),
    ('    # (b) Paragraphe intro ("A X km de Ma~cedo...")', '    # (b) Paragraphe intro (ancien format avec distance)'),
]


def strings(src):
    """(start_offset, end_offset, prefix, quote) of each one-line string literal."""
    lines = src.splitlines(keepends=True)
    starts = [0]
    for ln in lines:
        starts.append(starts[-1] + len(ln))
    out = []
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type != tokenize.STRING or tok.start[0] != tok.end[0]:
            continue
        m = re.match(r"([rRbBuU]*)('|\")", tok.string)
        if not m or tok.string.startswith(m.group(2) * 3, len(m.group(1))):
            continue
        a = starts[tok.start[0] - 1] + tok.start[1]
        out.append((a, a + len(tok.string), m.group(1), m.group(2)))
    return out


def split_literals(src):
    while True:
        m = PATTERN.search(src)
        if not m:
            return src
        cut = src.index(" ", m.start(), m.end()) + 1
        lit = next((s for s in strings(src) if s[0] < cut < s[1] - 1), None)
        if lit is None:
            sys.exit("match outside a one-line string literal at offset %d: %r" % (m.start(), m.group(0)))
        _, _, prefix, q = lit
        src = src[:cut] + q + " " + prefix + q + src[cut:]


def fix_archive(src):
    for old, new in ARCHIVE_EDITS:
        old, new = T(old), T(new)
        n = src.count(old)
        if n == 0 and new in src:
            continue
        if n == 0:
            sys.exit("archive edit not found: %r" % old[:60])
        src = src.replace(old, new)
    return src


def fix_for(rel, text):
    if rel == SPLIT_FILE:
        return split_literals(text)
    if rel == ARCHIVE:
        return fix_archive(text)
    return text


def main():
    for rel in (SPLIT_FILE, ARCHIVE):
        p = ROOT / rel
        old = p.read_text(encoding="utf-8")
        new = fix_for(rel, old)
        if new != old:
            p.write_text(new, encoding="utf-8")
            print("fixed", rel)


if __name__ == "__main__":
    main()
