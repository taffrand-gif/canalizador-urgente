#!/usr/bin/env python3
"""CU 2026-12-25 — pages noindex/hors sitemap + boilerplate « Preços Fixos ».

Réutilise l'auditeur scripts/fix_titles_cu_audit_20261225.py (title/description,
head-only, projection prouvée) et ajoute, sur TOUTE la surface HTML racine servie :
  - title/description/og/twitter hors 80–160 / >65 / sans marque / mots interdits
  - H1 contenant une formule interdite (« Preços Fixos », …) -> « Preços publicados »
  - footer boilerplate « … e preços fixos. » -> « … e preços publicados. »
Whitelist factuelle conservée : « Preço fixo de deslocação » et « tem preço fixo: 30 € »
(deslocação à tarif fixe par tranche horaire, source 20-BUSINESS-FACTS.json pricing).
Usage : python3 scripts/fix_noindex_cu_20261225.py --check | --apply [--only=<fichier>]
"""
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("audit", HERE / "fix_titles_cu_audit_20261225.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
ROOT = A.ROOT

BAD_BODY = re.compile(r"Preços Fixos|\bO\s+ÚNICO\b|garantiz|resposta rápida", re.I)
# « Preços Fixos » (pluriel) interdit ; « Preço fixo » singulier pour la deslocação = factuel.
BAD_PLURAL = re.compile(r"[Pp]reços\s+[Ff]ixos")

FOOTER_OLD = "com orçamento por escrito e preços fixos.</p>"
FOOTER_NEW = "com orçamento por escrito e preços publicados.</p>"

H1_FIXOS = re.compile(
    r"(\s*[—–|-]\s*)Preços\s+Fixos"
    r"(?:\s*[|—–-]\s*\+?351[\d\s]+)?", re.I)
H1_EMOJI = re.compile(r"^(\s*<h1\b[^>]*>)\s*(?:(?:[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]|&#\d+;|&#x[0-9a-fA-F]+;)+\s*)+")


def fix_body(raw):
    n = 0
    new, c = re.subn(re.escape(FOOTER_OLD), FOOTER_NEW, raw)
    raw, n = new, n + c
    raw, c = re.subn(r"[Pp]reços [Ff]ixos", lambda m: "Preços publicados" if m.group(0)[0] == "P" else "preços publicados", raw)
    n += c
    m = re.search(r"<h1\b[^>]*>.*?</h1>", raw, re.S)
    if m and BAD_BODY.search(m.group(0)):
        h1 = m.group(0)
        nh1 = H1_FIXOS.sub(r"\1Preços publicados", h1)
        nh1 = H1_EMOJI.sub(r"\1", nh1)
        if nh1 != h1:
            raw = raw[:m.start()] + nh1 + raw[m.end():]
            n += 1
    return raw, n


def population(only=None):
    res = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard",
                          "--", "*.html"], cwd=ROOT, text=True, capture_output=True, check=True)
    pop = A.Population()
    out = []
    for name in res.stdout.splitlines():
        if only and name != only:
            continue
        f = Path(name)
        if pop.excluded_file(name) or pop.nonindexable(f):
            continue
        raw = (ROOT / f).read_text(encoding="utf-8")
        if "<html" not in raw[:4096].lower():
            continue
        out.append((f, raw))
    return sorted(out)


PREP_END = re.compile(r"\s+(?:sob|sobre|em|de|do|da|no|na|e|ou|para|com|a|o)$", re.I)


def tidy(target):
    t = target["title"]
    head, sep, _ = t.rpartition(" | " + A.BRAND)
    while sep and PREP_END.search(head):
        head = PREP_END.sub("", head).strip(" -—–·|,.;")
        t = A.with_brand(head)
    if t != target["title"]:
        target = dict(target, **{k: t for k in target if k in ("title", "og:title", "twitter:title")})
    return target


def residual(raw):
    t = re.sub(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)>", " ", raw, flags=re.S | re.I)
    return len(BAD_PLURAL.findall(t))


def main():
    args = [a for a in sys.argv[1:]]
    apply = "--apply" in args
    only = next((a.split("=", 1)[1] for a in args if a.startswith("--only=")), None)
    writes = []
    skipped = []
    stats = dict(pages=0, head=0, body=0, before_bad=0, before_title=0, before_desc=0)
    for f, raw in population(only):
        stats["pages"] += 1
        stats["before_bad"] += 1 if BAD_PLURAL.search(raw) else 0
        fields = A.extract(raw)
        if "title" not in fields:
            skipped.append((f, "sans <title>"))
            print("  SKIP", f, "sans title")
            continue
        if len(fields["title"]) > 65 or A.BRAND not in fields["title"] or A.BAD.search(fields["title"]):
            stats["before_title"] += 1
        if not 80 <= len(fields["description"]) <= 160 or A.BAD.search(fields["description"]):
            stats["before_desc"] += 1
        body, nb = fix_body(raw)
        if A.noindex(raw) or nb == 0:
            # Pages noindex : pas de réécriture cosmétique title/desc (hors indexation) ;
            # indexables déjà conformes en head (audit fix_titles_cu_audit_20261225).
            if residual(body):
                A.fail(f"résidu Preços Fixos : {f}")
            if nb:
                stats["body"] += 1
                writes.append((ROOT / f, body))
            continue
        try:
            target = tidy(A.texts(body))
        except SystemExit:
            skipped.append((f, "texts() STOP"))
            print("  SKIP", f)
            continue
        new, nh, changed = A.patch(body, target)
        if residual(new):
            A.fail(f"résidu Preços Fixos : {f}")
        if changed or nb:
            stats["head"] += 1 if changed else 0
            stats["body"] += 1 if nb else 0
            writes.append((ROOT / f, new))
    after_bad = sum(1 for f, _ in population(only) if False)
    print(f"population={stats['pages']} before_bad_pages={stats['before_bad']} "
          f"before_title_defect={stats['before_title']} before_desc_defect={stats['before_desc']} "
          f"changed_pages={len(writes)} changed_head={stats['head']} changed_body={stats['body']} apply={apply}")
    for p, _ in writes[:8]:
        print("  ", p.relative_to(ROOT))
    for f, why in skipped:
        print("  SKIP", f, why)
    if not apply:
        return 1 if writes else 0
    for p, content in writes:
        p.write_text(content, encoding="utf-8", newline="")
    left = [(f, raw) for f, raw in population(only) if residual(raw)]
    ft = sum(1 for f, raw in population(only)
             if (lambda x: len(x["title"]) > 65 or A.BRAND not in x["title"] or A.BAD.search(x["title"]))(A.extract(raw)))
    fd = sum(1 for f, raw in population(only)
             if (lambda x: not 80 <= len(x["description"]) <= 160 or A.BAD.search(x["description"]))(A.extract(raw)))
    print(f"AFTER bad_pages={len(left)} title_defect={ft} desc_defect={fd}")
    for f, _ in left[:10]:
        print("  RESIDU", f)
    return 0 if not left and ft == 0 and fd == 0 and not skipped else 2


if __name__ == "__main__":
    raise SystemExit(main())
