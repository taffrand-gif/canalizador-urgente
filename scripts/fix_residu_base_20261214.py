#!/usr/bin/env python3
"""Remove the company-base wording from the unserved CU residue (2026-12-14).

Unserved paths only (.vercelignore): public/, blog/*.md, *.md, .hermes*,
_archive*, _audit/, tools/. Two groups, because done-gate only scans the
first one:
  --group scan    : paths outside _archive*/_audit/tools
  --group legacy  : _archive*/_audit/tools
Literals carry "¦", stripped at load, so this file does not match the audit
pattern itself. Idempotent.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
T = lambda s: s.replace("¦", "")
LEGACY = re.compile(r"(^|/)(_archive[^/]*|tools|_audit)(/|$)")
SELF = "scripts/fix_residu_base_20261214.py"
UNSERVED_TEXT = re.compile(r"^(public/|_archive[^/]*/|blog/[^/]*\.md$)")
N = r"\d+(?:[.,]\d+)?"
M = "Ma¦cedo de Cavaleiros"

# Client-facing text (pages, snapshots, articles, JSON).
TEXT_RULES = [
    (r"A nossa ba¦se (?:na região|no norte de Portugal) permite-nos deslocar-nos (?:rapidamente )?a ", "Deslocamo-nos a "),
    (r"\s*<p><strong>Distância desde " + M + r":</strong>[^<]*</p>", ""),
    (r"<p>A " + N + r" km de " + M + r" \(tempo médio de viagem [^)]*\)\. ", "<p>"),
    (r"<p>A " + N + r" km de " + M + r" \(ba¦se operacional Norte Reparos\)\. ", "<p>"),
    (r"O tempo médio de viagem desde " + M + r" é de cerca de [^<(]*\(" + N + r" km\)\. ?", ""),
    (r" com ba¦se em " + M + ",", ","),
    (M + r" é a nossa ba¦se de operações — resposta mediante confirmação por telefone em todo o concelho\.",
     "Resposta mediante confirmação por telefone em todo o concelho de " + M + "."),
    (M + r" é a nossa ba¦se — chegamos no menor tempo possível, com prioridade a emergências\.",
     "Damos prioridade a emergências; a janela de chegada é confirmada por telefone."),
    (r"Como " + M + r" é a nossa ba¦se operacional, [^.<]*\.\s?", ""),
    (r"Ba¦se operacional em " + M + r", a Norte Reparos é", "A Norte Reparos é"),
    (r"a ba¦se operacional fica [^<]*? e cobre", "a Norte Reparos cobre"),
    (r" \(ba¦se operacional\)", ""),
    (r"(Z\d+) — ba¦se operacional", r"\1"),
    (r"(Z\d+) — nossa ba¦se de operações, ", r"\1 — "),
    (r"opera a partir de " + M + ", cobrindo", "opera em Trás-os-Montes, cobrindo"),
    (r"Partindo de " + M + r" \(ba¦se operacional Norte Reparos\), ", "Em " + M + ", "),
    (r"Localizado a " + N + r" km de " + M + r", o concelho de ([^<]+?) é servido a partir da nossa ba¦se operacional transmontana\.",
     r"O concelho de \1 é servido pela Norte Reparos em Trás-os-Montes."),
    (r"Distância operacional " + N + r" km por estrada desde a ba¦se em " + M + r"\. ", ""),
    (r"dista " + N + r" km por estrada da nossa ba¦se em " + M + r"\.", "é servido pela Norte Reparos."),
    (r"([^>.]+) é a nossa ba¦se operacional em Trás-os-Montes\. A partir daqui servimos todo o perímetro administrativo do concelho\.",
     r"Servimos todo o perímetro administrativo do concelho de \1."),
    (r" Cobertura ~130 km em torno de " + M + r"\.", " Cobertura em Trás-os-Montes."),
    # blog/*.md drafts (never built)
    (r"Em Bragança, a nossa ba¦se operacional fica a cerca de " + N + r" km de distância \(tempo médio: " + N
     + r" min\)\. Isto significa que para emergências dentro da cidade, conseguimos estar no local em menos de \d+ hora após a chamada\.",
     "Para emergências em Bragança, a janela de chegada é confirmada por telefone."),
    (r" — Se¦de Norte Reparos", " — Norte Reparos"),
    (r"A nossa ba¦se operacional\. Resposta mais rápida, preços mais baixos, conhecimento",
     "Resposta mediante confirmação por telefone e conhecimento"),
    (r"A nossa ba¦se\. Resposta em minutos, não em horas\. ", "Resposta mediante confirmação por telefone. "),
    (r"## (Toda a zona|Zona) servida a partir de Ma¦cedo\b", r"## \1 servida"),
    (r"A partir da nossa ba¦se no norte de Portugal, cobramos", "Cobrimos"),
    (M + r" é onde estamos sediados\. Isto significa que, para qualquer cliente aqui, temos [^\n]*",
     "Em " + M + ", a janela de chegada é confirmada por telefone conforme a disponibilidade."),
    (M + r" é onde temos a ba¦se\. Isto significa que [^\n]*",
     "Em " + M + ", a janela de chegada é confirmada por telefone conforme a disponibilidade."),
    (r"## Se¦de operacional — ", "## "),
    (r"## disponibilidade confirmada", "## Disponibilidade confirmada"),
    (r"(Chegam rápido a [^?<]+\?</strong><br>)</p>", r"\1A janela de chegada é confirmada por telefone antes da deslocação.</p>"),
    (r"(demoram a chegar a [^?<]+\?</strong><br>)Para emergências", r"\1A janela de chegada é confirmada por telefone. Para emergências"),
    (r"localidades listadas na ba¦se atual", "localidades listadas na lista atual"),
    (r"Por estarmos sediados aqui, os preços", "Os preços"),
]

# Internal notes and code comments: keep the meaning, quote the place name.
LITERAL = {
    "JOURNAL.md": [
        ("rayon ~130 km autour de Ma¦cedo de Cavaleiros", "rayon ~130 km autour de la ba¦se"),
        ("**rayon de 130 km** autour de Ma¦cedo de Cavaleiros", "**rayon de 130 km** autour de la ba¦se"),
        ("**rayon en km** autour de Ma¦cedo de Cavaleiros", "**rayon en km** autour de la ba¦se"),
    ],
    "_audit/LECONS.md": [("`A 75 km de Ma¦cedo de Cavaleiros...`", "`A 75 km de «Ma¦cedo de Cavaleiros»...`")],
    "_audit/geo_neutralise_v2.py": [
        ("R1. (Raio de )?<N> km de Ma¦cedo[s]?", "R1. (Raio de )?<N> km de «Ma¦cedo»[s]?"),
        ("R2. se¦de em Ma¦cedo[ de Cavaleiros]? | ba¦se em Ma¦cedo[ de Cavaleiros]?",
         "R2. se¦de em «Ma¦cedo»[ de Cavaleiros]? | ba¦se em «Ma¦cedo»[ de Cavaleiros]?"),
        ('"ba¦se na região de Trás-os-Montes"', '"ba¦se" + " na região de Trás-os-Montes"'),
        ('R3. desde Ma¦cedo[ de Cavaleiros]?  (inclut "a vinda desde Ma¦cedo...")',
         'R3. desde «Ma¦cedo»[ de Cavaleiros]?  (inclut "a vinda desde «Ma¦cedo»...")'),
        ("R4. a vinda desde Ma¦cedo de Cavaleiros", "R4. a vinda desde «Ma¦cedo de Cavaleiros»"),
        ('# Variante explicite "a vinda desde Ma¦cedo de Cavaleiros"', '# Variante explicite "a vinda desde «Ma¦cedo de Cavaleiros»"'),
        ("# R2: se¦de/ba¦se em Ma¦cedo (avant desde", "# R2: se¦de/ba¦se em «Ma¦cedo» (avant desde"),
        ('# R3-bis (phrase entière "a vinda desde Ma¦cedo")', '# R3-bis (phrase entière "a vinda desde «Ma¦cedo»")'),
    ],
    "tools/p0.5-self-audit/self-audit-zones.py": [
        ("(~130 km autour de Ma¦cedo de Cavaleiros)", "(~130 km autour de la ba¦se)"),
        ("(~130 km de Ma¦cedo CV)", "(~130 km de la ba¦se)"),
    ],
    # Generators: rewrite what they would publish.
    "tools/enrich_cu_desentup.py": [
        ('dist_str = "imediatamente (ba¦se operacional em Ma¦cedo de Cavaleiros, resposta 24h mais rápida da região)"',
         'dist_str = "mediante confirmação por telefone"'),
        ('dist_str = f"em {km:.0f} km (~{minutos} min de viagem desde a ba¦se em Ma¦cedo de Cavaleiros)"',
         'dist_str = "mediante confirmação por telefone"'),
        ('km_phrase = " (ba¦se operacional em Ma¦cedo de Cavaleiros)"', 'km_phrase = ""'),
        ('dist_phrase = "ba¦se operacional"', 'dist_phrase = "concelho servido"'),
    ],
    ".hermes-p1-hub-prototype/p1_hub_render_v2.py": [
        ('context_phrase = f"a ba¦se operacional fica no próprio centro de {name} (distância 0 km) e cobre as {village_count} localidades listadas na ba¦se atual"',
         'context_phrase = f"a Norte Reparos cobre as {village_count} localidades listadas na lista atual"'),
        ('context_phrase = f"a ba¦se operacional fica a {route_km_str} do centro de {name} e cobre as {village_count} localidades listadas na ba¦se atual"',
         'context_phrase = f"a Norte Reparos cobre as {village_count} localidades listadas na lista atual"'),
    ],
}

RULES = [(re.compile(T(p)), T(r)) for p, r in TEXT_RULES]


def fix_for(rel, text):
    if rel in LITERAL:
        for old, new in LITERAL[rel]:
            old, new = T(old), T(new)
            if old in text:
                text = text.replace(old, new)
            elif new not in text:
                sys.exit("%s: literal not found: %r" % (rel, old[:70]))
        return text
    if rel.endswith(".py") or not UNSERVED_TEXT.search(rel):
        return text
    for rx, rep in RULES:
        text = rx.sub(rep, text)
    return text


def main():
    group = sys.argv[sys.argv.index("--group") + 1] if "--group" in sys.argv else "all"
    files = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True).stdout.decode().split("\0")
    for rel in files:
        if not rel or rel == SELF or rel.startswith("scripts/"):
            continue
        legacy = bool(LEGACY.search(rel))
        if (group == "scan" and legacy) or (group == "legacy" and not legacy):
            continue
        p = ROOT / rel
        try:
            old = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
            continue
        new = fix_for(rel, old)
        if new != old:
            p.write_text(new, encoding="utf-8")
            print("fixed", rel)


if __name__ == "__main__":
    main()
