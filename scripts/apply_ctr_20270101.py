#!/usr/bin/env python3
"""Lot CTR 2027-01-01 — canalizador-urgente : title + description + miroirs og/twitter (head seul).

Source : GSC 28 j, API URL Inspection (pages indexées), requêtes par page.
GO Filipe 2027-01-01 14:01 UTC : « fais les deux s'il te plaît ». GATES : GATES-ctr-20270101.md.
Usage : python3 scripts/apply_ctr_20270101.py [--apply]   (défaut : --check, exit 2 si erreur)
NEW = {chemin relatif au dépôt : (title | None, description | None)} ; None = champ inchangé.
"""
import html
import re
import sys
from pathlib import Path

MODE_APPLY = "--apply" in sys.argv
ROOT = Path(__file__).resolve().parent.parent
NEW = {'blog/contador-agua-disparado.html': ['Contador de Água Disparado: Onde Está a Fuga?', None], 'blog/desentupir-sanita.html': ['Desentupir Sanita Entupida: Causas e Métodos', None], 'blog/canalizacao-entupida-causas-solucoes.html': ['Canalização Entupida: Causas, Soluções e O Que Fazer', None], 'blog/banheira-entupida-desentupir.html': ['Banheira Entupida: Como Desentupir com Segurança', None], 'blog/infiltracoes-parede-arranjar.html': ['Infiltrações na Parede: Causas, Arranjo e Prevenção', 'Infiltrações na parede: 6 causas (telhado, fuga em cano, humidade, condensação, fachada, janelas), como arranjar e prevenir o bolor.'], 'blog/ruidos-canalizacao-diagnostico.html': ['Ruídos na Canalização: 9 Tipos, Causas e Soluções', None], 'concelhos/macedo-de-cavaleiros.html': ['Canalizador Urgente em Macedo de Cavaleiros, 24h', None], 'blog/instalar-banheira.html': ['Instalar Banheira: Preparação, Ligações e Testes', None], 'blog/pressao-agua-zero-urgencia.html': ['Sem Pressão de Água em Casa: Causas e O Que Fazer', None]}
FORBID = ['\\bLigue\\b', '\\b932\\b', '\\b928\\b', '€', '\\d+\\s?%', 'você|tremula|cadê|banheiro|celular', 'resposta rápida|prioritária', 'garantia', 'fossa|wallbox|solar|Ridgid|FLIR|Fluke|ROLeak', '\\b20\\d\\d\\b', 'imediatamente|rápido|rápida', 'DGEG|TRIESP', '\\bLigue\\b.*\\d']
META_KEYS = ("description", "og:title", "og:description", "twitter:title", "twitter:description")
T_MIN, T_MAX, D_MIN, D_MAX = 25, 60, 110, 155


def attr(tag, name):
    m = re.search(r'\b%s="([^"]*)"' % re.escape(name), tag)
    return html.unescape(m.group(1)) if m else None


def split_head(s):
    i = s.find("</head>")
    return (s[:i], s[i:]) if i > 0 else (None, None)


def patch(s, T, D):
    """Retourne (nouveau, erreurs, n_tags_modifiés)."""
    errs, n = [], 0
    head, rest = split_head(s)
    if head is None:
        return s, ["pas de </head>"], 0
    if head.count("<title>") != 1:
        return s, ["<title> count %d" % head.count("<title>")], 0
    if T is not None:
        head = re.sub(r"<title>.*?</title>", "<title>%s</title>" % html.escape(T, quote=False), head, count=1, flags=re.S)
        n += 1
    if D is not None:
        tags = re.findall(r"<meta\b[^>]*>", head)
        hit = 0
        for tag in tags:
            k = attr(tag, "name") or attr(tag, "property")
            if k in META_KEYS and (k == "description" or k.endswith("description")):
                if attr(tag, "content") is None:
                    errs.append("meta %s sans content" % k)
                    continue
                head = head.replace(tag, re.sub(r'\bcontent="[^"]*"', 'content="%s"' % html.escape(D, quote=True), tag, count=1), 1)
                hit += 1
        if hit == 0:
            head = re.sub(r"(</title>\s*)", r'\1<meta name="description" content="%s">\n  ' % html.escape(D, quote=True), head, count=1)
        n += hit
    if T is not None:
        for tag in re.findall(r"<meta\b[^>]*>", head):
            k = attr(tag, "name") or attr(tag, "property")
            if k in ("og:title", "twitter:title") and attr(tag, "content") is not None:
                head = head.replace(tag, re.sub(r'\bcontent="[^"]*"', 'content="%s"' % html.escape(T, quote=True), tag, count=1), 1)
                n += 1
    return head + rest, errs, n


def fingerprints(s):
    h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    canon = re.findall(r'<link[^>]*rel="canonical"[^>]*>', s)
    ld = s.count("application/ld+json")
    ctas = len(re.findall(r'href="(?:tel:|https://wa\.me/)', s))
    return (h1, canon, ld, ctas)


errors, changed, rows = [], 0, []
seen_desc = {}
for rel, (T, Dc) in NEW.items():
    p = ROOT / rel
    if not p.is_file():
        errors.append("%s : fichier absent" % rel)
        continue
    old = p.read_text(encoding="utf-8")
    head, _ = split_head(old)
    cur_t = html.unescape(re.search(r"<title>(.*?)</title>", head, re.S).group(1))
    m = [t for t in re.findall(r"<meta\b[^>]*>", head) if (attr(t, "name") or attr(t, "property")) == "description"]
    cur_d = attr(m[0], "content") if m else None
    eff_d = Dc if Dc is not None else cur_d
    for label, txt in (("title", T), ("desc", Dc)):
        if txt is None:
            continue
        if label == "title" and not (T_MIN <= len(txt) <= T_MAX):
            errors.append("%s : title %d car." % (rel, len(txt)))
        if label == "desc" and not (D_MIN <= len(txt) <= D_MAX):
            errors.append("%s : desc %d car." % (rel, len(txt)))
        for f in FORBID:
            if re.search(f, txt, re.I):
                errors.append("%s : %s interdit « %s »" % (rel, label, f))
    if eff_d:
        seen_desc.setdefault(eff_d, []).append(rel)
    new, errs, n = patch(old, T, Dc)
    errors += ["%s : %s" % (rel, e) for e in errs]
    if fingerprints(new) != fingerprints(old):
        errors.append("%s : invariant touché (H1/canonical/JSON-LD/tel/WhatsApp)" % rel)
    if n == 0 and new == old:
        rows.append((rel, "inchangé", 0))
        continue
    if new != old:
        changed += 1
        rows.append((rel, "MODIFIE" if MODE_APPLY else "à modifier", n))
        if MODE_APPLY:
            p.write_text(new, encoding="utf-8")
for d, rels in seen_desc.items():
    if len(rels) > 1:
        errors.append("desc dupliquée : %s" % ", ".join(rels))
print("%s : %d page(s), %d changée(s), %d erreur(s)" % ("APPLY" if MODE_APPLY else "CHECK", len(NEW), changed, len(errors)))
for r in rows:
    print("  %-11s %-62s tags=%d" % (r[1], r[0], r[2]))
for e in errors:
    print("  ERREUR", e)
sys.exit(2 if errors else 0)
