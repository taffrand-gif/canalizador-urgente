#!/usr/bin/env python3
"""CU 2026-12-25 — audit des titles et descriptions sur la surface HTML servie.

Population : fichiers HTML suivis, absents de .vercelignore, sans noindex HTML ou
X-Robots-Tag et sans redirection Vercel. Les fragments et archives ne sont pas
des pages. Seuls title/meta description/og/twitter dans <head> sont écrits.
La description reprend le texte existant, nettoyé/élagué, puis seulement si
nécessaire le H1 et une invitation générique sans donnée métier nouvelle.

Usage : python3 scripts/fix_titles_cu_audit_20261225.py --check
        python3 scripts/fix_titles_cu_audit_20261225.py --apply
--check retourne 1 tant qu'un défaut reste (attendu avant correction).
"""
import fnmatch
import functools
import html as H
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAND = "Norte Reparos"
INVITE = "Contacte a nossa equipa para informar o problema e a localização"
BAD = re.compile(r"Preços Fixos|garantiz|resposta rápida|\bO\s+ÚNICO\b|"
                 r"\breviews?\b|\bavalia[cç][oõ]es\b", re.I)
EMOJI = re.compile(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D\u20E3]")
PT_BR = re.compile(r"\bvocê\b|\bcelular\b|\bgeladeira\b|\bbanheiro\b|"
                   r"\bencanador\b|\bcaminhão\b|\borcamento\b", re.I)
MARKETING = (r"(?:24h/7(?: dias|d)?|24\s*h/7 dias|or[cç]amento por escrito"
             r"(?: antes de (?:qualquer )?interven[cç][aã]o)?|pre[cç]o conhecido antes|"
             r"IVA inclu[ií]do|sem surpresas(?: na fatura)?|Diagnóstico por telefone"
             r"(?: em poucos minutos)?|em poucos minutos)")


def fail(msg):
    print("STOP:", msg)
    raise SystemExit(2)


def one_paragraph(s):
    return re.sub(r"\s+", " ", s).strip()


def sanitize(s, title=False):
    s = EMOJI.sub("", one_paragraph(H.unescape(s)))
    s = BAD.sub("", s)
    # A forbidden marketing clause ends at a separator or punctuation.
    s = re.sub(r"\bgarantiz\w*[^.!?|—–·]*", "", s, flags=re.I)
    if title:
        s = re.sub(r"(?:\s*[|—–·]\s*|\s+-\s+)" + MARKETING + r"(?=\s|[|—–·]|$)",
                   "", s, flags=re.I)
        s = re.sub(r"(?:\s*[|—–·]\s*|\s+-\s+)?" + MARKETING + r"\.?(?=$|[|—–·])",
                   "", s, flags=re.I)
    s = re.sub(r"([|—–·])(?:\s*[|—–·])+", r"\1", s)
    s = re.sub(r"\s*([—–·|])\s*", r" \1 ", s)
    s = re.sub(r"\s+", " ", s).strip(" -—–·|,.;")
    return s


def word_cut(s, n):
    """Élagage Unicode à une frontière de mot ; pas de nouvelle donnée."""
    if len(s) <= n:
        return s.strip(" -—–·|,.;")
    s = s[:n + 1].rsplit(" ", 1)[0].strip(" -—–·|,.;")
    if re.search(r"\d", s):
        # Éviter un suffixe de téléphone ou d'année amputé (928 484 / 202…).
        s = re.sub(r"(?:\s*\d+(?:\s+\d+)*)$", "", s)
    # Ne pas terminer le titre sur une préposition/conjonction isolée.
    s = re.sub(r"\s+(?:em|de|do|da|no|na|nos|nas|e|ou|a|o|para|com)$", "", s, flags=re.I)
    return s.strip(" -—–·|,.;")


def with_brand(s):
    s = re.sub(r"(?:\s*[|—–·]\s*|\s+-\s+)?" + re.escape(BRAND), "", s, flags=re.I)
    s = sanitize(s, title=True)
    if BRAND not in s:
        s = f"{s} | {BRAND}" if s else BRAND
    return s


def description_text(s):
    s = sanitize(s)
    # Les descriptions invalides trop courtes ne sont pas prolongées par leur
    # résidu de template incohérent (ex. « Profissional »). On dérive le sujet.
    if len(s) < 80 or not s:
        return ""
    return word_cut(s, 160)


def readable_text(fragment):
    fragment = re.sub(r"<!--.*?-->", " ", fragment, flags=re.S)
    fragment = re.sub(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)>", " ",
                      fragment, flags=re.S | re.I)
    return one_paragraph(H.unescape(re.sub(r"<[^>]+>", " ", fragment)))


def first_h1(raw):
    m = re.search(r"<h1\b[^>]*>(.*?)</h1>", raw, flags=re.S | re.I)
    return readable_text(m.group(1)) if m else ""


def subject(h1, title):
    s = h1 or title
    s = re.sub(r"\s*[|—–·]\s*" + re.escape(BRAND), "", s, flags=re.I)
    s = re.sub(r"€|\b\d+(?:[.,]\d+)?\s*€?/(?:h|hora)\b|"
               r"\b(?:em|dentro de)\s+\d+\s+minutos\b", "", s, flags=re.I)
    s = sanitize(s, title=True)
    return s or "Canalizador"


def texts(raw):
    old = extract(raw)
    title = old["title"]
    if len(title) <= 65 and BRAND in title and not BAD.search(title) and not EMOJI.search(title):
        pass
    else:
        title = sanitize(title, title=True)
        title = re.sub(r"(?:\s*[|—–·]\s*|\s+-\s+)?" + re.escape(BRAND), "", title, flags=re.I)
        title = with_brand(word_cut(title, 65 - len(BRAND) - 3))
    if PT_BR.search(title):
        fail("PT-BR dans un title source")
    if len(title) > 65 or BRAND not in title:
        fail(f"title irréductible : {title!r}")
    desc = old["description"]
    if not 80 <= len(desc) <= 160 or BAD.search(desc) or EMOJI.search(desc):
        desc = description_text(desc)
        if not desc:
            desc = f"{subject(first_h1(raw), title)}. {INVITE}"
        if len(desc) < 80:
            desc = f"{desc} {INVITE}"
        if len(desc) > 160:
            desc = word_cut(desc, 160)
    if PT_BR.search(desc):
        fail("PT-BR dans une description source")
    if not 80 <= len(desc) <= 160 or BAD.search(desc):
        fail(f"description irréductible ({len(desc)}) : {desc!r}")
    return {"title": title, "description": desc,
            "og:title": title, "og:description": desc,
            "twitter:title": title, "twitter:description": desc}


@dataclass
class HeadTag:
    key: str
    start: int
    end: int
    raw_tag: str
    raw_value: str
    value: str


class PageParser(HTMLParser):
    """Positions sur les octets décodés : aucune normalisation de newline."""

    def __init__(self, raw):
        super().__init__(convert_charrefs=False)
        self.raw = raw
        self.line_offsets = [0] + [m.end() for m in re.finditer(r"\n", raw)]
        self.in_head = False
        self.in_title = False
        self.tags = []
        self.values = {}
        self.robots = []

    def source_offset(self):
        line, col = self.getpos()
        return self.line_offsets[line - 1] + col

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        start = self.source_offset()
        rawtag = self.get_starttag_text()
        end = start + len(rawtag)
        if tag == "head":
            if self.in_head:
                fail("head imbriqué")
            self.in_head = True
        if not self.in_head:
            return
        attributes = {k.lower(): (H.unescape(v) if v is not None else None)
                      for k, v in attrs}
        if len(attributes) != len(attrs):
            fail("attribut head dupliqué")
        if tag == "meta" and attributes.get("name", "").lower() == "robots":
            self.robots.append(attributes.get("content", "") or "")
        key = None
        if tag == "title":
            if self.in_title:
                fail("title imbriqué")
            key, self.in_title = "title", True
        elif tag == "meta":
            key = {"description": "description"}.get(attributes.get("name", "").lower())
            if key is None:
                key = {"og:title": "og:title", "og:description": "og:description",
                       "twitter:title": "twitter:title", "twitter:description": "twitter:description"}.get(
                           attributes.get("property", "").lower())
                if key is None and attributes.get("name", "").lower() in (
                        "twitter:title", "twitter:description"):
                    key = attributes["name"].lower()
        if key is not None:
            if key in self.values and key in ("title", "description"):
                fail(f"{key}: occurrence dupliquée")
            if key == "title":
                self.tags.append(HeadTag(key, start, end, rawtag, "", ""))
                return
            tag_value = re.findall(r"(?:\s|^)content\s*=\s*([\"'])(.*?)\1", rawtag,
                                   flags=re.I | re.S)
            if len(tag_value) != 1:
                fail(f"{key}: content absent/non quote")
            tag_obj = HeadTag(key, start, end, rawtag, tag_value[0][1],
                              H.unescape(tag_value[0][1]).strip())
            self.tags.append(tag_obj)
            self.values.setdefault(key, tag_obj.value)

    def handle_endtag(self, tag):
        if not self.in_head:
            return
        tag = tag.lower()
        if tag == "title":
            endtag_start = self.source_offset()
            t = next((x for x in reversed(self.tags) if x.key == "title"), None)
            if not self.in_title or t is None:
                fail("fermeture title inattendue")
            t.raw_value = self.raw[t.end:endtag_start]
            if "<" in t.raw_value:
                fail("balise dans title")
            t.value = H.unescape(t.raw_value).strip()
            self.values["title"] = t.value
            self.in_title = False
        elif tag == "head":
            if self.in_title:
                fail("title non fermé")
            self.in_head = False


def parse(raw):
    p = PageParser(raw)
    p.feed(raw)
    p.close()
    return p


def extract(raw):
    return parse(raw).values


def noindex(raw):
    return any("noindex" in s.lower() for s in parse(raw).robots)


@functools.lru_cache(maxsize=None)
def route_regex(source):
    out, i = "", 0
    while i < len(source):
        if source.startswith("(.*)", i):
            out, i = out + ".*", i + 4
        elif source.startswith("(\\.md)", i):
            out, i = out + r"\.md", i + 6
        elif source.startswith("([^/]+)", i):
            out, i = out + "[^/]+", i + 8
        elif source[i] == ":":
            m = re.match(r":\w+(\*)?", source[i:])
            if not m:
                fail("route paramètre non supporté")
            out += "[^/]*" if m.group(1) else "[^/]+"
            i += len(m.group(0))
        elif source[i] == "\\" and i + 1 < len(source):
            out, i = out + re.escape(source[i + 1]), i + 2
        else:
            out, i = out + re.escape(source[i]), i + 1
    return re.compile("^" + out + "$")


def route_matches(rule, path):
    for condition in rule.get("has", []):
        if condition.get("type") != "host":
            fail("condition Vercel has non supportée")
        if condition.get("value") != "canalizador-urgente.pt":
            return False
    return bool(route_regex(rule["source"]).match(path))


class Population:
    def __init__(self):
        self.ignore = [x.strip() for x in (ROOT / ".vercelignore").read_text().splitlines()
                       if x.strip() and not x.lstrip().startswith("#")]
        config = json.loads((ROOT / "vercel.json").read_text())
        self.headers = config.get("headers", [])
        self.redirects = config.get("redirects", [])

    def excluded_file(self, path):
        for pattern in self.ignore:
            directory = pattern.endswith("/")
            pattern = pattern.rstrip("/").lstrip("/")
            parts = path.split("/")
            if "/" in pattern:
                match = fnmatch.fnmatchcase(path, pattern)
                match = match or fnmatch.fnmatchcase(path, pattern + "/**")
                if directory:
                    match = path == pattern or path.startswith(pattern + "/")
            else:
                match = any(fnmatch.fnmatchcase(part, pattern)
                            for part in (parts[:-1] if directory else parts))
            if match:
                return True
        return False

    def page_path(self, file):
        if file.name == "index.html":
            return "/" if len(file.parts) == 1 else "/" + str(file.parent)
        return "/" + str(file.with_suffix(""))

    def nonindexable(self, file):
        path = self.page_path(file)
        for rule in self.headers:
            if route_matches(rule, path) and any(
                    h.get("key", "").lower() == "x-robots-tag"
                    and "noindex" in h.get("value", "").lower() for h in rule.get("headers", [])):
                return True
        return any(route_matches(rule, path) for rule in self.redirects)

    def files(self):
        result = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard",
                                 "--", "*.html"], cwd=ROOT, text=True, capture_output=True, check=True)
        files = []
        for name in result.stdout.splitlines():
            file = Path(name)
            if self.excluded_file(name) or self.nonindexable(file):
                continue
            raw = (ROOT / file).read_text(encoding="utf-8")
            if "<html" not in raw[:4096].lower() or noindex(raw):
                continue
            files.append((file, raw))
        return sorted(files)


def replace_ranges(raw, ranges):
    for start, end, value in sorted(ranges, reverse=True):
        raw = raw[:start] + value + raw[end:]
    return raw


def restore_ranges(raw, ranges):
    """Restitue les valeurs originales, avec décalage cumulé des plages."""
    offsets = {}
    shift = 0
    for (start, _, original), (_, _, replacement) in sorted(
            ranges, key=lambda item: item[0][0]):
        offsets[start] = shift
        shift += len(replacement) - len(original)
    for (start, _, original), (_, _, replacement) in sorted(
            ranges, key=lambda item: item[0][0], reverse=True):
        start += offsets[start]
        raw = raw[:start] + original + raw[start + len(replacement):]
    return raw


def replace_value(tag, value):
    matches = list(re.finditer(r"(?:\s|^)content\s*=\s*([\"'])(.*?)\1", tag.raw_tag,
                               flags=re.I | re.S))
    if len(matches) != 1:
        fail(f"{tag.key}: content ambigu")
    m = matches[0]
    a, b = tag.start + m.start(2), tag.start + m.end(2)
    return a, b, H.escape(value, quote=True)


def patch(raw, target):
    p = parse(raw)
    if "title" not in p.values or "description" not in p.values:
        fail("title/description absent : aucune insertion hors des six champs demandés")
    if not p.tags:
        fail("aucun champ head trouvé")
    title_changed = p.values["title"] != target["title"]
    desc_changed = p.values["description"] != target["description"]
    if not title_changed and not desc_changed and not BAD.search(
            " ".join(p.values.get(k, "") for k in target)):
        return raw, 0, False
    if not title_changed and len(p.values["title"]) > 65:
        fail("title long non corrigé")
    if not desc_changed and not 80 <= len(p.values["description"]) <= 160:
        fail("description hors bornes non corrigée")
    ranges, restores = [], []
    for tag in p.tags:
        if tag.key == "title":
            start = tag.end
            end = start + len(tag.raw_value)
            new = H.escape(target["title"], quote=False)
            changed = new != tag.raw_value
        else:
            start, end, new = replace_value(tag, target[tag.key])
            changed = new != tag.raw_value
        if changed:
            ranges.append((start, end, new))
            restores.append((start, end, tag.raw_value))
    if not ranges:
        return raw, 0, False
    new_raw = replace_ranges(raw, ranges)
    if restore_ranges(new_raw, list(zip(restores, ranges))) != raw:
        fail("projection head-only non prouvée")
    fields = extract(new_raw)
    if fields["title"] != target["title"] or fields["description"] != target["description"]:
        fail("extraction après patch incohérente")
    # Le parseur ne normalise pas le body, CSS, scripts, JSON-LD ou CTA.
    return new_raw, len(ranges), True


def scan(population):
    records = []
    for file, raw in population.files():
        fields = extract(raw)
        records.append((file, raw, fields))
    counts = (sum(len(f.get("title", "")) > 65 for _, _, f in records),
              sum(BRAND not in f.get("title", "") for _, _, f in records),
              sum(not 80 <= len(f.get("description", "")) <= 160 for _, _, f in records))
    return records, counts


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("--check", "--apply"):
        fail("usage: --check | --apply")
    apply = sys.argv[1] == "--apply"
    population = Population()
    records, before = scan(population)
    changed = fields = 0
    writes = []
    for file, raw, _ in records:
        new, n, did_change = patch(raw, texts(raw))
        if did_change:
            changed += 1
            fields += n
            writes.append((ROOT / file, new))
    print(f"population={len(records)} changed_pages={changed} changed_fields={fields} apply={apply}")
    print(f"BEFORE titles_gt65={before[0]} titles_without_brand={before[1]} descriptions_outside_80_160={before[2]}")
    for path, _ in writes:
        print(" ", path.relative_to(ROOT))
    if apply:
        for path, content in writes:
            # Écriture uniquement après validation de TOUTES les pages.
            path.write_text(content, encoding="utf-8", newline="")
        _, after = scan(population)
        print(f"AFTER titles_gt65={after[0]} titles_without_brand={after[1]} descriptions_outside_80_160={after[2]}")
        if any(after):
            fail("résidu après application")
    if not apply:
        return 1 if any(before) else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
