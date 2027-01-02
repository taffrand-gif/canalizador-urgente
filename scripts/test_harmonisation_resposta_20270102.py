#!/usr/bin/env python3
"""Stdlib regression witnesses for the 20270102 copy-only transform."""
import argparse
import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_harmonisation_resposta_20270102 as copy

BASE = "45a82b035883570d06c59603902a103c70957784"
ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.attrs = []
        self.texts = []
        self.in_script = False

    def handle_starttag(self, tag, attrs):
        self.in_script = tag == "script"
        self.attrs.extend((tag, key, value) for key, value in attrs if value is not None)

    def handle_data(self, text):
        if not self.in_script and text.strip():
            self.texts.append(text)


def comparable(path):
    raw = subprocess.check_output(["git", "show", BASE + ":" + path], cwd=ROOT).decode("utf-8")
    p = Page()
    p.feed(raw)
    texts = []
    for text in p.texts:
        for old, new in copy.FAQ:
            text = text.replace(old, new)
        text = text.replace("Resposta imediata", copy.TITLE)
        texts.append(text)
    return p.attrs, texts


def values_with_original_boundary(payload):
    values = copy.json_values(payload)
    if len(values) == 1 and isinstance(values[0], dict):
        cleaned = re.split(r'</script>(?=\s*<script\b[^>]*\btype="application/ld\+json"[^>]*>)', payload, maxsplit=1, flags=re.I)[0]
        return values, bool(cleaned.strip() and cleaned != payload)
    return values, False


def validate(path, new, old):
    attrs, expected = comparable(path)
    p = Page()
    p.feed(new)
    assert p.attrs == attrs, "attributes changed"
    assert p.texts == expected, "non-copy content changed"
    assert new.count("<title>") == old.count("<title>")
    assert new.count("<h1") == old.count("<h1")
    assert new.count("<script") == old.count("<script")
    for old_ld, new_ld in zip(copy.LD_RE.finditer(old), copy.LD_RE.finditer(new)):
        a, prefix_a = values_with_original_boundary(old_ld.group(2))
        b, prefix_b = values_with_original_boundary(new_ld.group(2))
        assert prefix_a == prefix_b
        assert len(a) == len(b)

        def compare_json(a, b):
            if isinstance(a, dict):
                assert a.keys() == b.keys()
                for key in a:
                    compare_json(a[key], b[key])
            elif isinstance(a, list):
                assert len(a) == len(b)
                for x, y in zip(a, b):
                    compare_json(x, y)
            elif isinstance(a, str):
                for x, y in copy.FAQ:
                    a = a.replace(x, y)
                assert a == b, "unrelated JSON-LD changed"
            else:
                assert a == b

        compare_json(a, b)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--population-report", required=True)
    args = parser.parse_args()
    report = json.loads(Path(args.population_report).read_text())
    print("HTMLParser validates attributes and decoded text on the transformed in-memory pages")
    for rel in report["files_sha256"]:
        old = (ROOT / rel).read_text()
        new, _ = copy.transform(old)
        validate(rel, new, old)
        print("OK fidelity:", rel)
    fixtures = [
        '<h2 id="keep" class="keep" style="color:red">Resposta imediata</h2>',
        '<section class="resposta-imediata" aria-label="Resposta imediata" data-resposta-imediata="20270101"><h2 style="margin:0">Resposta imediata</h2></section>',
        '<p>Em emergências, prioridade absoluta.</p>',
        '<p>Chegamos após confirmação por telefone</p>',
        '<script>const untouched = "Em emergências, prioridade absoluta.";</script>',
        '<script type="application/ld+json">{"text":"Em emergências, prioridade absoluta."}</script>',
    ]
    for fixture in fixtures:
        new, changes = copy.transform(fixture)
        if "aria-label" in fixture or 'class="keep"' in fixture:
            assert re.sub(r'>[^<]+<', '><', new) == re.sub(r'>[^<]+<', '><', fixture)
            assert all(value in new for value in re.findall(r'(?:id|class|style|aria-label)="[^"]*"', fixture)[:2])
        if "Chegamos après" in fixture:
            assert new == fixture and not changes
        if '<script>' in fixture:
            assert new == fixture and not changes
        if '"ld+json"' in fixture:
            assert new == fixture and not changes
        if '<p>Em ' in fixture:
            assert new != fixture and new.startswith('<p>Em urgências')
    print("OK witnesses: attributes/class/style, legacy/section, FAQ, JSON-LD, negative, script")
    print("SELFTEST PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
