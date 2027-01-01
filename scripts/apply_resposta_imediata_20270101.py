#!/usr/bin/env python3
"""Lot resposta-imediata 20270101 — réponse directe visible + Q/R ajoutée au FAQPage existant.

Usage (depuis la racine du repo) :
  python3 scripts/apply-resposta-imediata-20270101.py --check
  python3 scripts/apply-resposta-imediata-20270101.py --init-baseline   # AVANT le 1er --apply
  python3 scripts/apply-resposta-imediata-20270101.py --apply
  python3 scripts/apply-resposta-imediata-20270101.py --verify

Catalogue : data/resposta-imediata-20270101.json ({site, version, phone, phone_fmt, wa, pages})
Baseline : scripts/ci/resposta-imediata-baseline-20270101.json (commitée avec le lot)
Garde-fous : title/desc/canonical/robots/H1 inchangés, corps hors bloc inchangé (hash skeleton),
JSON-LD FAQPage valide, Q/R visible == JSON-LD, idempotent (marqueur data-resposta-imediata).
"""
import argparse, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(".")
CATALOG = Path("data/resposta-imediata-20270101.json")
BASELINE = Path("scripts/ci/resposta-imediata-baseline-20270101.json")
MARK = 'data-resposta-imediata="20270101"'
STYLE = ("background:#fff;border:1px solid #ffcc80;border-left:5px solid #FF6B35;"
         "border-radius:10px;padding:20px;margin:24px auto;max-width:920px")
BLOCK_RE = re.compile(r'\n?<section class="resposta-imediata" aria-label="Resposta imediata" ' + re.escape(MARK) + r'[\s\S]*?</section>\n?')
LD_RE = re.compile(r'(<script\b[^>]*type="application/ld\+json"[^>]*>)([\s\S]*?)(</script>)')
H1_RE = re.compile(r"<h1\b[^>]*>([\s\S]*?)</h1>", re.I)


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def ld_dump(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def faq_items(o):
    """Retourne (liste mainEntity FAQPage ou None, ref)."""
    if not isinstance(o, dict) or o.get("@type") != "FAQPage":
        return None
    me = o.get("mainEntity", [])
    if isinstance(me, dict):
        me = [me]; o["mainEntity"] = me
    return me


def meta_sig(s):
    j = s.lower().rfind("</head>")
    head = s[:j] if j >= 0 else s
    def grab(pat):
        m = re.search(pat, head, re.I | re.S)
        return m.group(1) if m else ""
    h1 = H1_RE.search(s)
    parts = [
        grab(r"<title[^>]*>([\s\S]*?)</title>"),
        grab(r'<meta[^>]+name="description"[^>]+content="([^"]*)"') or grab(r'<meta[^>]+content="([^"]*)"[^>]+name="description"'),
        grab(r'<link[^>]+rel="canonical"[^>]+href="([^"]*)"') or grab(r'<link[^>]+href="([^"]*)"[^>]+rel="canonical"'),
        grab(r'<meta[^>]+name="robots"[^>]+content="([^"]*)"'),
        re.sub(r"\s+", " ", h1.group(1)).strip() if h1 else "",
    ]
    return sha("\x1f".join(parts))


def head_sig(s, q_text=None):
    """Head normalisé : chaque JSON-LD remplacé par sa forme canonique (sans la Q/R du lot)."""
    i = s.lower().rfind("</head>")
    head = s[:i] if i >= 0 else ""
    def rep(m):
        try:
            o = json.loads(m.group(2))
        except Exception:
            return "LD:BAD:" + sha(m.group(2))
        if "data-resposta-imediata" in m.group(1):
            return "LD:OURS"
        return "LD:" + hashlib.sha256(json.dumps(o, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return sha(LD_RE.sub(rep, head))


def body_sig(s):
    i = s.lower().find("<body")
    body = s[i:] if i >= 0 else s
    body = BLOCK_RE.sub("", body)
    body = LD_RE.sub("LD", body)  # JSON-LD n'est pas du corps
    return sha(body)


OURS_RE = re.compile(r'\n?<script\b[^>]*type="application/ld\+json"[^>]*data-resposta-imediata[^>]*>[\s\S]*?</script>\n?')


def strip_our_faq(s, q):
    """Retire la Q/R du lot de chaque FAQPage (pour recomparer aux signatures baseline)."""
    s = OURS_RE.sub("", s)
    def rep(m):
        if "data-resposta-imediata" in m.group(1):
            return ""
        try:
            o = json.loads(m.group(2))
        except Exception:
            return m.group(0)
        me = faq_items(o)
        if me is not None:
            o["mainEntity"] = [x for x in me if not (isinstance(x, dict) and x.get("@type") == "Question" and x.get("name") == q)]
        return m.group(1) + ld_dump(o) + m.group(3)
    return LD_RE.sub(rep, s)


def find_insert_point(s):
    h1 = H1_RE.search(s)
    if not h1:
        return None, "aucun H1"
    hd = re.search(r"</header>", s, re.I)
    if hd and hd.start() >= h1.end():
        return hd.end(), "apres </header>"
    return h1.end(), "apres </h1>"


def render_block(cat, entry):
    p = entry["faqs"][0]
    phone, fmt, wa = cat["phone"], cat["phone_fmt"], cat["wa"]
    return (
        f'\n<section class="resposta-imediata" aria-label="Resposta imediata" {MARK} style="{STYLE}">\n'
        f'<h2 style="margin-top:0">Resposta imediata</h2>\n'
        f'<p>{esc(entry["direct"])}</p>\n'
        f'<p><strong>{esc(p["q"])}</strong> {esc(p["a"])}</p>\n'
        f'<p><a href="tel:{phone}">{fmt}</a> · <a href="https://wa.me/{wa}">WhatsApp</a></p>\n'
        f'</section>\n'
    )


def inject(s, cat, entry):
    """Retourne (nouveau html, statut). Idempotent."""
    q = entry["faqs"][0]["q"]
    has_block = MARK in s
    # 1) FAQPage
    n_faq = 0
    first = None
    for m in LD_RE.finditer(s):
        try:
            o = json.loads(m.group(2))
        except Exception:
            continue
        me = faq_items(o)
        if me is not None:
            n_faq += 1
            if first is None:
                first = (m, o, me)
    new_html = s
    if first is None:
        jh = s.lower().rfind("</head>")
        if jh < 0:
            return s, "erreur: pas de </head> pour créer FAQPage"
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": []}
        item = {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": entry["faqs"][0]["a"]}}
        ld["mainEntity"].append(item)
        script = f'\n<script type="application/ld+json" {MARK}>{ld_dump(ld)}</script>\n'
        new_html = new_html[:jh] + script + new_html[jh:]
    else:
        m, o, me = first
        if not any(isinstance(x, dict) and x.get("name") == q for x in me):
            me.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": entry["faqs"][0]["a"]}})
            new_html = new_html[: m.start()] + m.group(1) + ld_dump(o) + m.group(3) + new_html[m.end():]
    # 2) bloc visible
    if not has_block:
        pos, why = find_insert_point(new_html)
        if pos is None:
            return s, "erreur: " + why
        new_html = new_html[:pos] + render_block(cat, entry) + new_html[pos:]
    return new_html, f"faqpage={n_faq}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--init-baseline", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args()
    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    pages = cat["pages"]
    use_faq = cat.get("faqpage", True)
    errors, changed = [], 0
    sigs = {}
    for slug, entry in pages.items():
        base = ROOT / cat.get("root", ".")
        f = base / (slug + ".html") if slug != "/" else base / "index.html"
        if not f.is_file():
            errors.append(f"{slug}: fichier absent {f}"); continue
        s = f.read_text(encoding="utf-8")
        q = entry["faqs"][0]["q"]
        if a.check:
            pos, why = find_insert_point(s)
            if pos is None:
                errors.append(f"{slug}: {why}")
            if MARK in s and not a.apply:
                print(f"  deja applique: {slug}")
        if a.init_baseline:
            sigs[slug] = {"meta": meta_sig(s), "head": head_sig(s), "body": body_sig(s)}
        if a.apply and not use_faq:
            if MARK not in s:
                pos, why = find_insert_point(s)
                if pos is None:
                    errors.append(f"{slug}: {why}")
                else:
                    f.write_text(s[:pos] + render_block(cat, entry) + s[pos:], encoding="utf-8"); changed += 1
        elif a.apply:
            new, st = inject(s, cat, entry)
            if new != s:
                f.write_text(new, encoding="utf-8"); changed += 1
        if a.verify:
            sk = strip_our_faq(s, q)
            sigs[slug] = {"meta": meta_sig(s), "head": head_sig(sk, q), "body": body_sig(sk)}
            # Q/R visible == JSON-LD
            blk = BLOCK_RE.search(s)
            if not blk:
                errors.append(f"{slug}: bloc absent"); continue
            want = f"<strong>{esc(q)}</strong> {esc(entry['faqs'][0]['a'])}"
            if want not in blk.group(0):
                errors.append(f"{slug}: Q/R visible != catalogue")
            if not use_faq:
                continue
            found = False
            for m in LD_RE.finditer(s):
                try:
                    o = json.loads(m.group(2))
                except Exception:
                    errors.append(f"{slug}: JSON-LD invalide"); continue
                for x in (faq_items(o) or []):
                    if isinstance(x, dict) and x.get("name") == q and x.get("acceptedAnswer", {}).get("text") == entry["faqs"][0]["a"]:
                        found = True
            if not found:
                errors.append(f"{slug}: Q/R absente du FAQPage")
    if a.init_baseline:
        BASELINE.write_text(json.dumps(sigs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"baseline: {len(sigs)} pages -> {BASELINE}")
    if a.verify:
        base = json.loads(BASELINE.read_text(encoding="utf-8"))
        for slug, sg in sigs.items():
            b = base.get(slug)
            if not b:
                errors.append(f"{slug}: absent de la baseline"); continue
            for k in ("meta", "head", "body"):
                if b[k] != sg[k]:
                    errors.append(f"{slug}: {k} modifié hors lot")
    print(f"{cat['site']}: pages={len(pages)} modifiees={changed} erreurs={len(errors)}")
    for e in errors[:40]:
        print("  ERR", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
