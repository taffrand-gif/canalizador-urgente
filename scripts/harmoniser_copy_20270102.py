#!/usr/bin/env python3
"""Lot copy CU/EU 2027-01-02 — couverture téléphonique ≠ dispatch ≠ arrivée sur place.

Wording = 20-BUSINESS-FACTS.json. Aucun prix / zone / délai inventé.
Usage : python3 scripts/harmoniser_copy_20270102.py [--check|--apply|--selftest] [--site cu|eu]
Idempotent : 2e --apply = 0 remplacement.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TELEFONE = "Atendimento telefónico 24h/24"
JANELA = "A janela de chegada é confirmada por telefone e depende da situação operacional"

COMMON = [
    ('aria-label="Resposta imediata" data-resposta-imediata="20270101"',
     f'aria-label="{TELEFONE}" data-resposta-imediata="20270101"'),
    ('aria-label="Resposta imediata" style=', f'aria-label="{TELEFONE}" style='),
    ('>Resposta imediata</h2>', f'>{TELEFONE}</h2>'),
    ('Chegamos à hora marcada.', 'Confirmamos consigo a hora marcada.'),
    ('Chegamos Atendimento 24h/7 dias', 'Atendimento 24h/7 dias'),
    ('Chegamos com atendimento urgente', 'Atendimento urgente'),
    ('Chegamos Diagnóstico por telefone em poucos minutos', 'Diagnóstico por telefone'),
    ('Em emergências, prioridade absoluta.',
     'Em emergências, ' + JANELA[0].lower() + JANELA[1:] + '.'),
    ('priorizamos a chegada no tempo mais curto possível', JANELA[0].lower() + JANELA[1:]),
    ('Chegamos a Carrazeda de Anciães 24h/7d com equipamento profissional.',
     'Atendimento telefónico 24h/7d para Carrazeda de Anciães, com equipamento profissional.'),
    ('Chegamos a Carrazeda de Anciães em aproximadamente Atendimento 24h/7 dias — ligue 928 484 451 para urgências.',
     'Atendimento 24h/7 dias — ligue 928 484 451 para urgências. ' + JANELA + '.'),
]
SITE = {
    'eu': [('<div class="dur">⏱️  min consoante zona</div>',
            '<div class="dur">Janela confirmada por telefone</div>')],
    'cu': [],
}
FORBIDDEN = ['Resposta imediata', 'Em emergências, prioridade absoluta.', 'no tempo mais curto possível',
             'Chegamos à hora marcada', 'Chegamos com atendimento urgente', 'Chegamos Atendimento',
             'Chegamos Diagnóstico', 'min consoante zona']


def pairs(site):
    return COMMON + SITE.get(site, [])


def transform(text, site):
    n = 0
    for a, b in pairs(site):
        c = text.count(a)
        if c:
            text = text.replace(a, b)
            n += c
    return text, n


def selftest(site):
    ok = True
    for a, b in pairs(site):
        t, n = transform(a, site)
        u, n2 = transform(t, site)
        good = t == b and n == 1 and n2 == 0
        ok &= good
        print("  OK " if good else "  FAIL", a[:60], "->", t[:60])
    neg = f'<p><strong>{JANELA}</strong> {TELEFONE}. Chegamos após confirmação por telefone.</p>'
    t, n = transform(neg, site)
    ok &= t == neg and n == 0
    print("  OK " if t == neg else "  FAIL", "témoin négatif (canonique + « Chegamos após confirmação ») intact")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def html_files():
    out = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files", "*.html"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.split("\n")
    return [f for f in out if f and os.path.isfile(os.path.join(ROOT, f))
            and not f.startswith(("_archive", "node_modules", "dist", ".vercel"))]


def main(argv):
    site = argv[argv.index("--site") + 1] if "--site" in argv else ("eu" if "eletricista-urgente" in subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT, capture_output=True, text=True).stdout else "cu")
    if "--selftest" in argv:
        return selftest(site)
    apply = "--apply" in argv
    changed = total = residual = 0
    files = html_files()
    for f in files:
        p = os.path.join(ROOT, f)
        t = open(p, encoding="utf-8").read()
        u, n = transform(t, site)
        total += n
        residual += sum(u.count(x) for x in FORBIDDEN)
        if u != t:
            changed += 1
            if apply:
                open(p, "w", encoding="utf-8").write(u)
    print(f"[{site}] {changed} page(s) ; {total} remplacement(s) ; {residual} formulation(s) interdite(s) restante(s) ; {len(files)} HTML")
    if not apply:
        return 1 if changed else 0
    return 1 if residual else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
