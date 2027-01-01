#!/usr/bin/env python3
"""Lot fix GA4 20270101 v2 — couverture bandeau RGPD + call-tracking.js.

Usage (depuis la racine d'un repo Norte) :
  python3 scripts/apply-ga4-fix-20270101.py --check
  python3 scripts/apply-ga4-fix-20270101.py --apply
  python3 scripts/apply-ga4-fix-20270101.py --verify

Kinds par page publique avec lien tel/WA :
  ALREADY        bandeau + call-tracking.js présents -> rien
  TRACK          bandeau, sans call-tracking.js      -> + <script src="/call-tracking.js" defer>
  BANNER_PARTIAL consent default sans bandeau        -> + bloc bandeau (verbatim) [+ track]
  BANNER_FULL    ni bandeau ni consent default       -> + script consent default + bandeau [+ track]
Pas d'ajout de click_tel/click_whatsapp : call-tracking.js émet déjà phone_click/whatsapp_click.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

ROOT = Path.cwd()
SCRIPT_RE = re.compile(r"<script\b[^>]*>.*?</script>", re.S)
TRACK = '<script data-ga4-fix="20270101" src="/call-tracking.js" defer></script>'
EXCL = ("_archive/", "_audit/", "scripts/", "node_modules/", ".vercel/", "dist/", "client/dist/", "_worktrees/")

SITES = {
    "canalizador-urgente": {"k": "cu", "ga": "G-65XLQV88LM", "root": ".",
        "ref": "blog/agua-amarela-torneira.html"},
    "canalizador-norte-reparos": {"k": "cnr", "ga": "G-VWSWFQB71H", "root": "client/public",
        "ref": "client/public/areas-atuacao.html"},
    "eletricista-urgente": {"k": "eu", "ga": "G-ZWNCKFYGRK", "root": ".",
        "ref": "eletricista-salselas.html"},
    "eletricista-norte-reparos": {"k": "enr", "ga": "G-P0521CSGHY", "root": "client/public",
        "ref": "client/public/4-documentos-instalacao-eletrica-quem-emite-quem-recebe.html"},
}



LOADER = ('<script data-ga4-fix="20270101-loader">(function(){var K="rgpd-consent-%s-v1",ID="%s";'
    "function ld(){if(window.__ga4Loaded)return;window.__ga4Loaded=1;var g=document.createElement('script');g.async=true;"
    "g.onload=function(){gtag('js',new Date());gtag('config',ID,{send_page_view:true,anonymize_ip:true});};"
    "g.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(g);}"
    "var v=null;try{v=localStorage.getItem(K)}catch(e){}if(v==='granted')ld();"
    "var o=window.gtag;window.gtag=function(){var a=arguments;"
    "if(a[0]==='consent'&&a[1]==='update'&&a[2]&&a[2].analytics_storage==='granted')ld();"
    "if(typeof o==='function')return o.apply(window,a);(window.dataLayer=window.dataLayer||[]).push(a);};})();</script>")


def site_conf():
    # identification fiable : call-tracking.js du repo porte SITE = "<K maj>"
    for name, c in SITES.items():
        for ct in ROOT.glob("**/call-tracking.js"):
            if "_worktrees" in str(ct) or "node_modules" in str(ct):
                continue
            if ('SITE = "%s"' % c["k"].upper()) in ct.read_text(encoding="utf-8", errors="ignore"):
                return name, c
    for name, c in SITES.items():
        if (ROOT / c["ref"]).exists() and (ROOT / "client/public").exists() == c["ref"].startswith("client/public"):
            return name, c
    sys.exit("repo non reconnu")


def pages(cfg):
    out = subprocess.run(["git", "ls-files", "*.html"], capture_output=True, text=True, check=True).stdout.split()
    root = cfg["root"]
    res = []
    for p in out:
        if any(p.startswith(e) for e in EXCL):
            continue
        if p == "client/index.html":  # template SPA
            continue
        if root != "." and not p.startswith(root + "/"):
            continue
        res.append(p)
    return sorted(res)


def ref_scripts(cfg):
    h = (ROOT / cfg["ref"]).read_text(encoding="utf-8")
    scripts = [m.group(0) for m in SCRIPT_RE.finditer(h)]
    key = "rgpd-consent-%s-v1" % cfg["k"]
    banner = [s for s in scripts if key in s]
    if not banner:
        sys.exit("référence %s sans bloc bandeau %s" % (cfg["ref"], key))
    marker = [s for s in scripts if "data-rgpd-marker" in s and key not in s]
    inline_cfg = [s for s in scripts if ("send_page_view" in s or "__ga4Loaded" in s)
                  and key not in s and "data-rgpd-marker" not in s]
    return marker, banner + inline_cfg


def has_tel(h):
    return ('href="tel:' in h or "href='tel:" in h or "wa.me/" in h or "whatsapp.com/send" in h)


def plan(cfg):
    marker, block = ref_scripts(cfg)
    key = "rgpd-consent-%s-v1" % cfg["k"]
    items, skips = [], []
    for p in pages(cfg):
        h = (ROOT / p).read_text(encoding="utf-8")
        if not has_tel(h):
            skips.append((p, "NO_TEL")); continue
        if "</body>" not in h:
            skips.append((p, "NO_BODY")); continue
        has_b, has_t = key in h, "call-tracking.js" in h
        if has_b and has_t and "gtag/js" in h:
            items.append((p, "ALREADY"))
        elif has_b:
            items.append((p, "BANNER_ONLY"))
        elif "data-rgpd-marker" in h:
            items.append((p, "BANNER_PARTIAL"))
        else:
            items.append((p, "BANNER_FULL"))
    return items, skips, marker, block


def additions(kind, h, marker, block, cfg):
    add = []
    if kind == "TRACK":
        return [TRACK]
    if kind == "BANNER_PARTIAL" or kind == "BANNER_FULL":
        add += block
        if kind == "BANNER_FULL":
            add += list(marker)
    if "call-tracking.js" not in h:
        add.append(TRACK)
    if "gtag/js" not in h:
        add.append(LOADER % (cfg["k"], cfg["ga"]))
    return add


def apply_page(p, kind, marker, block, cfg):
    f = ROOT / p
    h = f.read_text(encoding="utf-8")
    i = h.rfind("</body>")
    f.write_text(h[:i] + "\n" + "\n".join(additions(kind, h, marker, block, cfg)) + "\n" + h[i:], encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args()
    name, cfg = site_conf()
    items, skips, marker, block = plan(cfg)
    counts = {}
    for _, k in items + skips:
        counts[k] = counts.get(k, 0) + 1
    print(json.dumps({"site": name, "ga": cfg["ga"], "pop": counts}, ensure_ascii=False))
    for s in block:
        if "G-" in s and cfg["ga"] not in s:
            sys.exit("bloc de référence avec un autre ID GA4")
    if a.check:
        for p, k in skips:
            print("  skip", k, p)
        return 0
    if a.apply:
        todo = [(p, k) for p, k in items if k != "ALREADY"]
        for p, k in todo:
            apply_page(p, k, marker, block, cfg)
        print("modifiées:", len(todo), "déjà:", counts.get("ALREADY", 0))
        return 0
    if a.verify:
        err = 0
        key = "rgpd-consent-%s-v1" % cfg["k"]
        for p, k in items:
            h = (ROOT / p).read_text(encoding="utf-8")
            if h.count("call-tracking.js") != 1:
                print("ERR call-tracking", h.count("call-tracking.js"), p); err += 1
            hb = re.sub(r'<script data-ga4-fix="20270101-loader">.*?</script>', "", h, flags=re.S)
            if hb.count(key) != 1:
                print("ERR bandeau", h.count(key), p); err += 1
            if "denied" not in h or cfg["ga"] not in h or "gtag/js" not in h:
                print("ERR consent/id", p); err += 1
            if "data-ga4-clicks" in h:
                print("ERR doublon click_tel", p); err += 1
            if len(re.findall(r"<script\b", h)) != h.count("</script>"):
                print("ERR balance script", p); err += 1
            for m in re.finditer(r'<script data-ga4-fix="20270101[^"]*"[^>]*>', h):
                if "</script>" not in h[m.end():m.end() + 4000]:
                    print("ERR tag non fermé", p); err += 1
        it2, _, _, _ = plan(cfg)
        left = [p for p, k in it2 if k != "ALREADY"]
        if left:
            print("ERR non idempotent", len(left), left[:3]); err += len(left)
        print("verify erreurs:", err)
        return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
