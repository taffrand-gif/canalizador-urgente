#!/usr/bin/env python3
"""CI guard for the static surfaces of the Norte sites (stdlib only).

Checks, on the tree checked out in the current directory:
  1. every tracked *.json file parses;
  2. every served *.html file:
     a. <script> and </script> tags are balanced,
     b. no text is left directly inside <head> (stray ">" "/>" ">>" "</script>>" leaks,
        see LECONS 2026-12-21),
     c. no empty <h1></h1> (regression 436f1a4cc, CU villages / localizacoes).

"served" = tracked by git at HEAD and not matched by .vercelignore
(anchored "/x" patterns match from the repository root, the others match any path
segment, like gitignore). Static sites deploy every tracked file, so this is the
same surface the visitors get.

Usage:
  python3 -I check_static.py               # check (CI)
  python3 -I check_static.py --served-root client/public   # React sites: only the Vite publicDir
  python3 -I check_static.py --baseline scripts/ci/static-baseline.json
                                           # ratchet: known issues pass, anything new fails
  python3 -I check_static.py --write-baseline scripts/ci/static-baseline.json
                                           # regenerate the ratchet (review the diff!)
  python3 -I check_static.py --selftest    # witnesses: broken fixtures must fail
  python3 -I check_static.py --root DIR    # check another tree (worktree)
Exit: 0 OK, 1 violations, 2 setup error.
"""
import fnmatch
import html.parser
import json
import os
import subprocess
import sys

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}
HEAD_TEXT_OK = {"title", "script", "style", "noscript", "template"}
HTML_EXT = (".html", ".htm")
# tsconfig*.json are JSONC (comments allowed, tsc accepts them): not plain JSON
JSON_SKIP = ("tsconfig.json", "tsconfig.node.json")


class Page(html.parser.HTMLParser):
    """Collects script balance, stray head text and empty h1 on one page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.scripts_open = 0
        self.scripts_closed = 0
        self.stray = []
        self.h1_text = None
        self.empty_h1 = []

    def _inside(self, tag):
        return tag in self.stack

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.scripts_open += 1
        elif tag == "h1" and self.h1_text is None:
            self.h1_text = ""
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        if tag == "script":  # <script/> never closes a real script element
            self.scripts_open += 1

    def handle_endtag(self, tag):
        if tag == "script":
            self.scripts_closed += 1
        elif tag == "h1" and self.h1_text is not None:
            if not self.h1_text.strip():
                self.empty_h1.append(True)
            self.h1_text = "done"
        # tolerate sloppy nesting: pop up to the matching tag
        if tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass

    def handle_data(self, data):
        if self._inside("head") and not any(self._inside(t) for t in HEAD_TEXT_OK):
            if data.strip():
                self.stray.append(data.strip()[:80])
        if self.h1_text is not None and self.h1_text != "done" and self._inside("h1"):
            self.h1_text += data


def check_html(text):
    p = Page()
    try:
        p.feed(text)
        p.close()
    except Exception as e:  # html.parser is tolerant; keep the message anyway
        return [("parse", f"parse: {e}")]
    out = []
    if p.scripts_open != p.scripts_closed:
        out.append(("script", f"script: {p.scripts_open} ouvert(s) vs {p.scripts_closed} fermé(s)"))
    if p.stray:
        out.append(("head", "texte direct dans <head>: " + " | ".join(p.stray[:3])))
    if p.empty_h1:
        out.append(("h1", "h1 vide"))
    return out


def check_json(text):
    try:
        json.loads(text)
        return []
    except ValueError as e:
        return [("json", f"json: {e}")]


def load_ignore(path):
    if not os.path.exists(path):
        return []
    pats = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#"):
            pats.append(line)
    return pats


def is_served(rel, pats):
    for pat in pats:
        if pat.startswith("/"):
            q = pat[1:].rstrip("/")
            if rel == q or rel.startswith(q + "/") or fnmatch.fnmatchcase(rel, pat[1:]):
                return False
        else:
            parts = rel.split("/")
            if fnmatch.fnmatchcase(rel, pat) or any(fnmatch.fnmatchcase(p, pat) for p in parts):
                return False
    return True


def tracked(root):
    out = subprocess.run(
        ["git", "-c", "core.quotepath=false", "-C", root, "ls-tree", "-r", "-z", "--name-only", "HEAD"],
        capture_output=True, check=True)
    return [p for p in out.stdout.decode("utf-8").split("\0") if p]


def scan(root, files=None, pats=None, served_root=None):
    pats = load_ignore(os.path.join(root, ".vercelignore")) if pats is None else pats
    files = tracked(root) if files is None else files
    issues, n_json, n_html = [], 0, 0
    for rel in files:
        if rel in JSON_SKIP and "/" not in rel:
            continue
        is_json = rel.lower().endswith(".json")
        if not is_json and served_root and not rel.startswith(served_root.rstrip("/") + "/"):
            continue
        if not is_served(rel, pats):
            continue
        low = rel.lower()
        if is_json:
            n_json += 1
            errs = check_json(open(os.path.join(root, rel), encoding="utf-8").read())
        elif low.endswith(HTML_EXT):
            n_html += 1
            errs = check_html(open(os.path.join(root, rel), encoding="utf-8", errors="replace").read())
        else:
            continue
        issues += [(rel, kind, msg) for kind, msg in errs]
    return issues, n_json, n_html


def key(rel, kind):
    return f"{rel}|{kind}"


def apply_baseline(issues, baseline):
    """Known (file|kind) entries pass; any issue on a file outside the baseline fails."""
    new = [i for i in issues if key(i[0], i[1]) not in baseline]
    fixed = sorted(set(baseline) - {key(rel, kind) for rel, kind, _ in issues})
    return new, fixed


def selftest():
    cases = [
        ("page propre", '<!DOCTYPE html><html lang="pt-PT"><head><title>T</title>'
         '<meta name="x" content="a">\n<script type="application/ld+json">{"h1": "<h1></h1>"}</script>'
         '<!-- c --></head><body><h1>Olá</h1></body></html>', 0),
        ("chevron résiduel", "<html><head><title>T</title>>\n</head><body></body></html>", 1),
        ("fermeture double", "<html><head><title>T</title>></head><body></body></html>", 1),
        ("</script>>", "<html><head><title>T</title><script>x()</script>></head><body></body></html>", 1),
        ("script non fermé", "<html><head><title>T</title><script>x()</head><body></body></html>", 1),
        ("h1 vide", "<html><head><title>T</title></head><body><h1></h1></body></html>", 1),
        ("h1 nbsp", "<html><head><title>T</title></head><body><h1>&nbsp;</h1></body></html>", 1),
        ("json valide", '{"a": [1, 2]}', 0),
        ("json cassé", '{"a": [1, 2}', 1),
    ]
    bad = 0
    for name, text, expect in cases:
        got = len(check_json(text)) if name.startswith("json") else len(check_html(text))
        ok = (got > 0) == (expect > 0)
        bad += not ok
        print(f"  {'OK ' if ok else 'KO '} {name}: {'détecté' if got else 'propre'}")
    # .vercelignore semantics
    pats = ["*.md", "/scripts", "/_archive*", "/vercel-ignore.sh"]
    checks = [("blog/x.md", False), ("blog/x.html", True), ("scripts/a.py", False),
              ("tools/a.py", True), ("_archive-2026/a.html", False), ("vercel-ignore.sh", False),
              ("canalizador-chaves.html", True)]
    for rel, expect in checks:
        ok = is_served(rel, pats) == expect
        bad += not ok
        print(f"  {'OK ' if ok else 'KO '} servi {rel} = {expect}")
    print(f"selftest: {len(cases) + len(checks) - bad}/{len(cases) + len(checks)}")
    return 1 if bad else 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    root = os.getcwd()
    if "--root" in argv:
        root = os.path.abspath(argv[argv.index("--root") + 1])
    served_root = argv[argv.index("--served-root") + 1] if "--served-root" in argv else None
    baseline_path = None
    write = False
    if "--baseline" in argv:
        baseline_path = os.path.join(root, argv[argv.index("--baseline") + 1])
    if "--write-baseline" in argv:
        baseline_path = os.path.join(root, argv[argv.index("--write-baseline") + 1])
        write = True
    try:
        issues, n_json, n_html = scan(root, served_root=served_root)
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"[SETUP] {e}")
        return 2
    if write:
        entries = sorted({key(rel, kind) for rel, kind, _ in issues})
        with open(baseline_path, "w", encoding="utf-8") as f:
            json.dump({"_note": "Known issues (file|kind) at generation time. New files/kinds fail CI; "
                               "fix them, then regenerate with --write-baseline.", "entries": entries},
                      f, ensure_ascii=False, indent=1)
            f.write("\n")
        print(f"check_static: baseline écrite, {len(entries)} entrée(s) → {baseline_path}")
        return 0
    shown = issues
    baseline = {}
    if baseline_path:
        keys = json.load(open(baseline_path, encoding="utf-8"))["entries"] if os.path.exists(baseline_path) else []
        baseline = {k: True for k in keys}
        shown, fixed = apply_baseline(issues, baseline)
        if fixed:
            print(f"check_static: {len(fixed)} entrée(s) de baseline corrigée(s) — régénérer la baseline :")
            for k in fixed[:10]:
                print(f"  corrigé: {k}")
    print(f"check_static: {n_html} HTML servis, {n_json} JSON suivis, {len(issues)} problème(s), "
          f"{len(shown)} hors baseline")
    for rel, kind, err in shown[:200]:
        print(f"  {rel}: {err}")
    if len(shown) > 200:
        print(f"  … {len(shown) - 200} de plus")
    return 1 if shown else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
