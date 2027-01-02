#!/usr/bin/env python3
"""Harmonisation CU copy 20270102, stdlib only.

python3 -I scripts/apply_harmonisation_resposta_20270102.py --check
python3 -I scripts/apply_harmonisation_resposta_20270102.py --apply
python3 -I scripts/apply_harmonisation_resposta_20270102.py --check --report /absolute/path.json

Population: tracked HEAD HTML minus .vercelignore, excluding _archive* and
_audit* (same is_served/load_ignore/tracked functions as check_static.py).
HTMLParser supplies text/attribute data spans, never reconstructs HTML.
Tags, ids, classes and styles stay byte-identical. JSON-LD is opaque except
for the six FAQ strings copied verbatim from the canonical replacements.
No JSON formatting, metadata, H1, title, URL, phone, price or tracking edits.
Unrecognised Chegamos copy is reported and blocks --apply (no invention).
A second --apply has the same file SHA256 values as the first.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "ci"))
import check_static as static

TITLE = "Atendimento telefónico 24h/24, 7 dias por semana"
FAQ = [
    ("Em emergências, prioridade absoluta.",
     "Em urgências, atendemos 24h/24 por telefone e confirmamos a deslocação caso a caso."),
    ("chegada tipicamente rápida após confirmação",
     "a janela de chegada é confirmada por telefone e depende da situação operacional"),
    ("Chegamos Diagnóstico por telefone em poucos minutos",
     "Diagnóstico por telefone antes da deslocação"),
    ("Chegamos com atendimento urgente", TITLE),
    ("Chegamos a Carrazeda de Anciães em aproximadamente Atendimento 24h/7 dias...",
     "Atendemos por telefone 24h/24, 7 dias por semana para Carrazeda de Anciães."),
]
CONTROL = "Chegamos após confirmação por telefone"
PATTERNS = ["Resposta imediata", "prioridade absoluta", "Chegamos"] + [
    old for old, _ in FAQ] + [new for _, new in FAQ] + [TITLE, CONTROL]
LD_RE = re.compile(r'(<script\b[^>]*type="application/ld\+json"[^>]*>)([\s\S]*?)(</script>)', re.I)


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Spans:
    def __init__(self, html):
        self.html = html
        self.spans = []
        # These pages use quoted attributes and ordinary text. Do not rebuild
        # tags: the original bytes outside value spans remain authoritative.
        token = re.compile(r'(?s)<!--.*?-->|<[^>]*>|[^<]+')
        self.h2_depth = 0
        for match in token.finditer(html):
            value = match.group(0)
            if value.startswith("<!--"):
                continue
            if value.startswith("<"):
                name = re.match(r'</?\s*([\w:-]+)', value)
                if name and name.group(1).lower() == "h2":
                    self.h2_depth += not value.startswith("</")
                    self.h2_depth -= value.startswith("</")
                if not value.startswith(("</", "<!", "<?", "<?")):
                    for attr in re.finditer(r'''(?<![\w:-])([a-zA-Z_:][\w:.-]*)\s*=\s*(["'])(.*?)\2''', value):
                        self.spans.append((match.start() + attr.start(3),
                                           match.start() + attr.end(3)))
                continue
            self.spans.append((match.start(), match.end()))


def decode(raw):
    import html
    return html.unescape(raw)


def rewrite_plain(text, h2=False, section=False):
    out = text
    if h2:
        out = out.replace("Resposta imediata", TITLE)
    if section:
        out = out.replace('"Resposta imediata"', '"' + TITLE + '"')
    for old, new in FAQ:
        out = out.replace(old, new)
    return out


def json_values(payload):
    """Some legacy pages concatenate JSON values; preserve their shape exactly."""
    payload = re.split(r'</script>(?=\s*<script\b[^>]*\btype="application/ld\+json"[^>]*>)', payload, maxsplit=1, flags=re.I)[0]
    if not payload.strip():
        return []
    try:
        return [json.loads(payload)]
    except ValueError:
        pass
    try:
        # The original inter-object newline must survive the reserialisation.
        return json.loads("[" + payload + "]")
    except ValueError:
        # The regex may stop inside a quoted JSON string because that string
        # literally contains </script>. Recognise only a JSON-prefix boundary
        # directly before another application/ld+json script tag.
        if re.match(r'\s*\{\s*"@context"\s*:\s*"https://schema.org"', payload):
            tail = re.search(r'</script>\s*<script\b[^>]*\btype="application/ld\+json"[^>]*>', payload, re.I)
            if tail:
                return [json.loads(payload[:tail.start()])]
        # raw_decode returns the position after the object, not its length.
        decoder = json.JSONDecoder()
        prefix = len(payload) - len(payload.lstrip())
        try:
            first, obj_end = decoder.raw_decode(payload, prefix)
            rest = payload[obj_end:].lstrip()
            if rest.startswith('</script>'):
                return [first]
        except ValueError:
            pass
        if re.match(r'\s*\{\s*"@context"\s*:', payload) and re.search(r'\n\s*\{[^\n]*$', payload):
            try:
                values = json.loads("[" + payload.rstrip() + "]")
            except ValueError:
                pass
            else:
                if all(isinstance(v, dict) and "@context" in v for v in values):
                    return values
        pos = len(payload.lstrip())
        for _ in range(len(payload) + 1):
            if pos >= len(payload):
                break
            try:
                value, _ = decoder.raw_decode(payload, pos)
            except ValueError:
                pass
            else:
                rest = payload[pos + len(decoder.raw_decode(payload, pos)[1]):]
                if re.match(r'\s*,?\s*<script\b[^>]*\btype="application/ld\+json"[^>]*>', rest, re.I):
                    return [value]
            if payload[pos] == "<":
                return [decoder.raw_decode(payload, pos - 1)[0]]
            pos += 1
        raise


def json_payload(values, original=""):
    if not values:
        return ""
    # Legacy unclosed <script> wrappers inside JSON strings are served as text.
    # Close every open JSON delimiter before reopening a script element.
    stack, quoted, escaped = [], False, False
    for char in original:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "[{":
            stack.append(char)
        elif char in "]}" and stack:
            stack.pop()
    closing = "".join("]" if char == "[" else "}" for char in reversed(stack))
    if len(values) == 1:
        indent = None if "\n" not in original else 2
        return json.dumps(values[0], ensure_ascii=False, indent=indent) + closing
    if "\n" in original:
        return "\n".join(json.dumps(value, ensure_ascii=False) for value in values) + closing + "\n"
    return "\n".join(json.dumps(value, ensure_ascii=False) for value in values) + closing


def rewrite_ld(payload, changes):
    count = 0

    def strings(value, pointer=""):
        nonlocal count
        if isinstance(value, dict):
            for key, child in value.items():
                strings(child, pointer + "/" + str(key))
        elif isinstance(value, list):
            for i, child in enumerate(value):
                strings(child, pointer + "/" + str(i))
        elif isinstance(value, str):
            for old, new in FAQ:
                if old in value:
                    n = value.count(old)
                    changes.append({"kind": "jsonld_faq_text", "pointer": pointer,
                                    "pattern": old, "count": n})
                    count += n
    try:
        values = json_values(payload)
    except ValueError:
        return payload, 0
    for obj in values:
        strings(obj)
    if not count:
        return payload, 0
    result = json_payload(values, payload)
    # A second serialisation is byte-identical. Never regenerate unrelated JSON.
    return result, count


def transform(html):
    edits, changes = [], []
    # Legacy pages sometimes concatenate JSON scripts with no closing tag.
    # Only serialise a payload when a canonical FAQ substring was recognised;
    # leave unrelated malformed JSON and all script markup byte-identical.
    script_open = re.compile(r'<script\b[^>]*\btype="application/ld\+json"[^>]*>', re.I)
    masked = list(html)
    for m in script_open.finditer(html):
        end = html.find("</script>", m.end())
        close_length = 9
        next_script = script_open.search(html, m.end())
        if next_script and (end < 0 or next_script.start() < end):
            end = next_script.start()
            close_length = 0
        elif end < 0:
            end = len(html)
            close_length = 0
        masked[m.end():end] = " " * (end - m.end())
        old = html[m.end():end]
        file_changes = []
        new, _ = rewrite_ld(old, file_changes)
        if new != old:
            edits.append((m.end(), end, new))
            changes.extend(file_changes)
    html_for_spans = "".join(masked)
    plain = Spans(html_for_spans)
    for start, end in plain.spans:
        if any(a <= start and end <= b for a, b, _ in edits):
            continue
        raw = html[start:end]
        text = decode(raw)
        prefix = html.rfind("<", 0, start)
        tag = re.match(r'<([\w:-]+)', html[prefix:]) if prefix >= 0 else None
        is_h2 = bool(tag and tag.group(1).lower() == "h2")
        section = bool(re.search(r'<section\b[^>]*\bclass="[^"]*\bresposta-imediata\b[^"]*"[^>]*>',
                                 html[max(0, prefix - 1024):prefix], re.I))
        out = rewrite_plain(text, is_h2, section)
        if out != text:
            new_raw = out if "&" not in out else out.replace("&", "&amp;")
            if decode(new_raw) != out:
                raise ValueError("ambiguous HTML text escaping")
            for old, new in FAQ + ([("Resposta imediata", TITLE)] if is_h2 else []):
                if old in text:
                    changes.append({"kind": "visible_text", "pattern": old,
                                    "count": text.count(old)})
            edits.append((start, end, new_raw))
    # Report only exact requested replacements, not incidental prefix counts.
    new = html
    for start, end, value in sorted(edits, reverse=True):
        if (start, end) != (0, len(html)):
            assert not any(a < end and start < b for a, b, _ in edits
                           if (a, b) != (start, end)), "overlapping spans"
        new = new[:start] + value + new[end:]
    return new, changes


def files_population(root):
    pats = static.load_ignore(str(root / ".vercelignore"))
    return [rel for rel in static.tracked(root)
            if rel.lower().endswith((".html", ".htm")) and static.is_served(rel, pats)
            and not rel.startswith(("_archive", "_audit"))]


def counts(contents):
    out = {}
    for pattern in PATTERNS:
        out[pattern] = {"occurrences": sum(t.count(pattern) for t in contents.values()),
                        "files": sum(pattern in t for t in contents.values())}
    return out


def non_faq_chegamos(contents):
    out = []
    for rel, html in contents.items():
        plain = decode(html)
        for m in LD_RE.finditer(html):
            plain = plain.replace(m.group(2), " " * len(m.group(2)))
        for m in re.finditer("Chegamos", plain):
            before = plain[m.start():m.start() + 240]
            if not before.startswith(CONTROL) and not any(before.startswith(old) for old, _ in FAQ):
                out.append({"file": rel, "context": before.split("\n", 1)[0].split("<", 1)[0]})
    return out


def run(args, root):
    rels = files_population(root)
    if not rels:
        raise RuntimeError("empty served population")
    before = {rel: (root / rel).read_bytes() for rel in rels}
    after, changes, hashes = {}, [], {}
    for rel, data in before.items():
        html = data.decode("utf-8")
        try:
            changed, file_changes = transform(html)
        except (ValueError, AssertionError) as exc:
            file_changes = [{"error": str(exc)}]
            changed = html
        after[rel] = changed.encode("utf-8")
        hashes[rel] = {"before": digest(data), "after": digest(after[rel])}
        changes.extend({"file": rel, **change} for change in file_changes)
    unresolved = non_faq_chegamos({rel: after[rel].decode("utf-8") for rel in rels})
    errors = [change for change in changes if "error" in change]
    report = {"base": args.base, "head_before": args.head, "mode": args.mode,
              "population": {"served_html": len(rels), "tracked_head": True,
                             "exclusions": [".vercelignore", "_archive*", "_audit*"]},
              "counts_before": counts({rel: text.decode("utf-8") for rel, text in before.items()}),
              "counts_after": counts({rel: text.decode("utf-8") for rel, text in after.items()}),
              "changed_files": sum(after[rel] != before[rel] for rel in rels),
              "changes": changes, "unrecognised_chegamos": unresolved,
              "files_sha256": hashes}
    if args.mode == "apply" and (unresolved or errors):
        report["status"] = "BLOCKED_UNRECOGNISED_COPY"
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1
    if args.mode == "apply":
        for rel in rels:
            if after[rel] != before[rel]:
                (root / rel).write_bytes(after[rel])
    if args.mode == "check" and all(after[rel] == before[rel] for rel in rels) and not errors:
        # Refuse a check on an unpatched tree that silently hides forbidden copy.
        if report["counts_before"]["Resposta imediata"]["occurrences"]:
            report["status"] = "PARTIEL_COPY_RESIDUE"
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 1
    report["status"] = "PASS_SOURCE" if not errors else "BLOCKED_TRANSFORM"
    if args.report:
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_const", const="check", dest="mode")
    mode.add_argument("--apply", action="store_const", const="apply", dest="mode")
    parser.add_argument("--report", help="optional absolute report path")
    parser.add_argument("--base", default="45a82b035883570d06c59603902a103c70957784")
    parser.add_argument("--head", default="")
    args = parser.parse_args()
    try:
        return run(args, Path.cwd().resolve())
    except (OSError, RuntimeError, UnicodeError, ValueError) as exc:
        print("SETUP ERROR:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
