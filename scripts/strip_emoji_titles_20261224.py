#!/usr/bin/env python3
"""CU (GO Filipe 2026-12-24, décision 3): remove the leading "🚨 " from every <title>.
Same scope as the H1 lot (#671). Not touched: public/ (shadowed copies, /public/* 301),
_archive/, og:title, twitter:title, JSON-LD, body, H1.
Usage: python3 scripts/strip_emoji_titles_20261224.py [--check]
"""
import re, sys
from pathlib import Path

CHECK = "--check" in sys.argv
ROOT = Path(__file__).resolve().parent.parent
OLD, NEW = "<title>🚨 ", "<title>"
files, occ, resid = [], 0, []
for p in sorted(ROOT.rglob("*.html")):
    rel = p.relative_to(ROOT).as_posix()
    if rel.startswith(("_archive/", "public/", "node_modules/")):
        continue
    s = p.read_text(errors="ignore")
    n = s.count(OLD)
    if n:
        occ += n
        files.append(rel)
        if not CHECK:
            p.write_text(s.replace(OLD, NEW))
    if "<title>🚨" in s.replace(OLD, NEW) and OLD not in s:
        resid.append(rel)
# generator (would recreate the emoji on regeneration)
g = ROOT / "scripts" / "gen_concelhos.py"
gs = g.read_text()
gocc = gs.count(OLD)
if gocc and not CHECK:
    g.write_text(gs.replace(OLD, NEW))
print(("CHECK" if CHECK else "APPLY"), "files:", len(files), "occ:", occ, "generator:", gocc, "resid:", resid[:5])
sys.exit(0 if not resid else 2)
