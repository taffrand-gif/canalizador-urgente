#!/usr/bin/env python3
"""P0 CU leaks in committed static pages (lot fix/p0-fuites-cu-20261208).

CU has no build step: every tracked file outside .vercelignore is served as is.
Most pages have no active generator, so the HTML is the source. This script
rewrites exact strings, or exact templates with a place or distance slot, and
removes JSON-LD coordinates and radius. It is idempotent: a second run changes 0 file.

Rules (Filipe, 2026-12-08; _governance/20-BUSINESS-FACTS.json):
- no operating base, no coordinates, no radius, no road distance from the base,
  no 130 km radius, no internal source note ("ficha", "base de localidades" + km);
- coverage wording = coverage.public_wording_pt_pt (AVAIL below);
- single travel fee everywhere (no zones, no distance pricing);
- addressLocality = the page's own town; other pages: addressRegion only;
- insurance: technical report for the insurer, never a coverage promise;
- no unsourced municipal licensing claim.

Usage:
  python3 scripts/fix-p0-cu-static.py                  # rewrite, print changed files count
  python3 scripts/fix-p0-cu-static.py --check          # exit 1 and list leaks if any remain
  python3 scripts/fix-p0-cu-static.py --check --root DIR  # same check on any directory
  python3 scripts/fix-p0-cu-static.py --selftest       # positive and negative witnesses
"""
import fnmatch
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AVAIL = "A disponibilidade é confirmada conforme a localização e a situação operacional."
REPORT = "relatório técnico para seguro, sem promessa de cobertura"
KM = r"\d+(?:[.,]\d+)?\s?km"
EXTS = (".html", ".txt", ".xml", ".json", ".js")

LEAK = re.compile(
    r"km por estrada|20-BUSINESS-FACT|\bOSRM\b|sedead[ao]|sede operacional|130\s?km|raio de \d|Raio \d"
    r'|"addressLocality"\s*:\s*"Macedo'
    r"|v[áa]lid[oa] para (?:o |a )?(?:companhias de )?segur|licenciamento|seguradora para reembolso"
    r"|nossa " r"base|base " r"operacional|base de trabalho|base " r"em Macedo|km da base|km " r"de Macedo|quil[óo]metros da nossa"
    r'|geoRadius|GeoCircle|GeoCoordinates|"latitude"|"longitude"|41\.538|-6\.961|130000'
    r"|708 freguesias|Deslocação Z\d"
    r"|dist[âa]ncia ROUTE|em regra entre \d+ (?:minutos|hora)"
    r"|\b\d+(?:[.,]\d+)?\s?km\b",
    re.I,
)
# Distances that are not measured from the base (place facts, competitor column).
KM_ALLOW = re.compile(
    r"[Dd]ista \d+(?:[.,]\d+)?\s?km d[ao] sede|[Dd]ista \d+(?:[.,]\d+)?\s?km a sede"
    r"|linha de \d+(?:[.,]\d+)?\s?km entre|cerca de \d+(?:[.,]\d+)?\s?km a norte de"
    r"|<td>20-50 km</td>"
)

# Templates with a place or distance slot. Order matters (whole elements first).
TEMPLATES = [
    # whole elements
    (re.compile(r'\s*<p>📍 Distância na região: <strong>' + KM + r'</strong> \(Deslocação para urgências\)</p>'), ""),
    (re.compile(r'\s*<tr><th>Distância da base</th><td>' + KM + r' por estrada</td></tr>'), ""),
    (re.compile(r'\s*<p><strong>Distância em Trás-os-Montes:</strong> ' + KM + r' por estrada \(~\d+ min\)</p>'), ""),
    (re.compile(r'<p>📍 Base: Trás-os-Montes — ' + KM + r' de [^<]+</p>'), ""),
    # freguesia pages (gen_freguesias.py)
    (re.compile(r"(A Norte Reparos intervém em [^<]+? \([^()<]+\)), a " + KM + r" por estrada de Macedo de Cavaleiros\."), r"\1."),
    (re.compile(r"situa-se a " + KM + r" por estrada, no concelho de "), "situa-se no concelho de "),
    # concelhos pages (gen_concelhos.py)
    (re.compile(r"A " + KM + r" de Macedo de Cavaleiros \(tempo médio de viagem ~\d+ min\)\. "), ""),
    # arrival windows computed from the base (blog guide, replay of #594 commit 01ae3e2c3e)
    (re.compile(r"O tempo de chegada depende da zona — em seguida os tempos HABITUAIS, confirmados por telefone em cada pedido:</p>\s*<ul>"
                r"(?:\s*<li>em regra [^<]*</li>)+\s*</ul>\s*<p class=\"muted\">Estas janelas são estimativas [^<]*?"
                r"O tempo efetivo é sempre confirmado por telefone antes da saída\. "),
     "A janela de chegada é confirmada nesse contacto, conforme a localização e a situação operacional.</p>\n<p class=\"muted\">"),
    # numeric travel time and distance (desentupimento pages)
    (re.compile(r"Em condições normais, a deslocação na região de Trás-os-Montes é de ~\d+ minutos \(" + KM + r"\)\. "
                r"Em horário noturno, feriado ou condições atmosféricas adversas, este tempo pode aumentar\. "), ""),
    (re.compile(r" · " + KM + r" \(janela confirmada por telefone\)"), " · janela confirmada por telefone"),
    (re.compile(r", a " + KM + r" \(janela confirmada por telefone\)"), " (janela confirmada por telefone)"),
    # village pages: internal source notes about the distance
    (re.compile(r" ?(?:Os )?" + KM + r" (?:é|são) (?:dado|referência)(?: d[ao]s?| local)?(?: base| aldeia)?(?: local)?\."), ""),
    (re.compile(r" ?Os " + KM + r" (?:vêm da|pertencem à) base de localidades(?: \(não TomTom\))?\."), ""),
    (re.compile(r" ?A distância de " + KM + r" é uma referência da ficha, não um prazo\."), ""),
    (re.compile(r"Os " + KM + r" indicam chegada\?"), "Há um prazo de chegada publicado?"),
    (re.compile(r"Não\. São uma referência da ficha local; a organização"), "Não. A organização"),
    (re.compile(r"<p>[^<>]{1,60} aparece a " + KM + r" e\. "), "<p>"),
    (re.compile(r", com rota de referência de " + KM + r" no conjunto de dados\."), "."),
    (re.compile(r", a " + KM + r"\.</p>"), ".</p>"),
    (re.compile(r" e " + KM + r"; não fornece"), "; não fornece"),
    # "A ficha local conserva N km; dias úteis ..." and variants: drop the clause
    (re.compile(r"(?:A|O) (?:ficha|fonte|base|referência|repo|dado|distância de referência)(?: d[ao] (?:concelho|base))?"
                r"(?: local)? ?(?:é|conserva|aponta|indica|regista)? ?(?:para )?" + KM + r"(?:; |\. | (?=[A-Z])|\.(?=[<\"]))"), ""),
    (re.compile(r"A referência local é " + KM + r" e a grelha coloca a deslocação (\d+) €\."), r"A deslocação custa \1 €."),
    (re.compile(r"(\. |>)dias úteis \((?=\d+h)"), r"\1Dias úteis ("),  # clause above removed before a lowercase start
    (re.compile(r" \(~?" + KM + r"(?: à sede)?\)"), ""),
]

# Exact strings, applied in this order (longest first where they overlap).
EXACT = [
    # insurance and licensing
    ("Fatura detalhada + orçamento por escrito válido para seguro.", "Fatura detalhada com NIF + orçamento por escrito."),
    ("relatório técnico quando aplicável. Válido para seguro e licenciamento.", REPORT + ", quando aplicável."),
    ("Fatura detalhada + orçamento por escrito quando aplicável. Válido para seguro e licenciamento.",
     "Fatura detalhada com NIF + orçamento por escrito. Quando aplicável, " + REPORT + "."),
    ("Documento detalhado com fotos, vídeo e diagnóstico. Válido para companhias de seguro.",
     "Documento detalhado com fotos, vídeo e diagnóstico, para seguro, sem promessa de cobertura."),
    ("Emitem fatura válida para seguro?", "Emitem fatura com NIF?"),
    ("Emitimos fatura detalhada + orçamento por escrito que pode apresentar à sua seguradora para reembolso.",
     "Emitimos fatura detalhada com NIF + orçamento por escrito. Quando aplicável, " + REPORT + "."),
    ("Fatura detalhada + relatório técnico válido para seguro.", "Fatura detalhada com NIF + " + REPORT + "."),
    ("📐 Projeto + Licenciamento", "📐 Projeto"),
    ("Desenhamos o projeto da rede e tratamos do licenciamento camarário quando necessário.", "Desenhamos o projeto da rede."),
    # freguesia pages (gen_freguesias.py)
    ("A base " "operacional da Norte Reparos fica em Macedo de Cavaleiros. ", ""),
    (" A zona de intervenção é definida por estrada, até 130 km da base.", ""),
    ("A Norte Reparos cobre a zona por estrada, até 130 km da base " "em Macedo de Cavaleiros.", AVAIL),
    # operating base and radius
    ("A nossa " "base " "na região permite-nos deslocar-nos rapidamente a ", "Deslocamo-nos a "),
    ("Cobramos todo o Trás-os-Montes, com base " "operacional em Macedo de Cavaleiros e raio rodoviário de cerca de 130 km.",
     "Trabalhamos em Trás-os-Montes. " + AVAIL),
    ("A base " "operacional fica em Macedo de Cavaleiros e o raio de cobertura rodoviária é de cerca de 130 km, abrangendo todo o Trás-os-Montes.",
     "Trabalhamos em todo o Trás-os-Montes. " + AVAIL),
    ("A deslocação cobre o custo de levar a viatura equipada até ao local e voltar à base. Em Trás-os-Montes, as distâncias rodoviárias entre concelhos variam, por isso trabalhamos por zonas, com valores fixos definidos pela distância de cada localidade à base " "operacional.",
     "A deslocação cobre o custo de levar a viatura equipada até ao local."),
    ("A nossa equipa cobre Trás-os-Montes num raio aproximado de 130 km em Trás-os-Montes.", "A nossa equipa trabalha em Trás-os-Montes."),
    ("Zonas Atendidas (Raio 130km)", "Zonas Atendidas"),
    ("Temos sede " "operacional em Macedo de Cavaleiros e trabalhamos com deslocação (raio até ~130 km) cobrindo:",
     "Trabalhamos com deslocação a preço único, cobrindo:"),
    (" Sede " "operacional em Macedo de Cavaleiros.", ""),
    ("Cobertura geográfica: Trás-os-Montes, raio aproximado de 130 km em Trás-os-Montes, mais de 900 localidades mapeadas.",
     "Cobertura geográfica: Trás-os-Montes."),
    ("Cobertura num raio aproximado de 130 km em Trás-os-Montes, mais de 900 localidades mapeadas, incluindo ",
     "Cobertura em Trás-os-Montes, incluindo "),
    (" e concelhos vizinhos num raio de 130km.", " e concelhos vizinhos."),
    (" e muitos outros concelhos num raio de 130km.", " e muitos outros concelhos."),
    (", e mais centenas de aldeias num raio de 130km.", ", e centenas de aldeias."),
    (", e mais centenas de aldeias num raio de 130 km.", ", e centenas de aldeias."),
    (" (~34 concelhos num raio de cerca de 130 km)", ""),
    ("Operamos num raio de cerca de 130 km em Trás-os-Montes, cobrindo a maioria dos concelhos da região.",
     "Trabalhamos em Trás-os-Montes, na maioria dos concelhos da região."),
    (", e mais de 1 000 aldeias num raio de 130 km " "em redor de Macedo de Cavaleiros.", ", e mais de 1 000 aldeias."),
    ("Atendemos em Trás-os-Montes num raio de cerca de 130 km em Trás-os-Montes:", "Atendemos em Trás-os-Montes:"),
    (" Atua em Trás-os-Montes com uma equipa técnica permanente, sede " "operacional em Macedo de Cavaleiros e cobertura de cerca de 130 km em torno da sede.",
     " Atua em Trás-os-Montes com uma equipa técnica permanente."),
    (" e restantes concelhos num raio aproximado de 130 km " "em torno de Macedo de Cavaleiros.", " e restantes concelhos."),
    (" num raio de na região de Trás-os-Montes:", ":"),
    ("Desentupimento urgente em Tarouca (Viseu), (base " "operacional em Macedo de Cavaleiros).", "Desentupimento urgente em Tarouca (Viseu)."),
    ("conforme o horário · base " "operacional<", "conforme o horário<"),
    ("<td class=\"us\">130 km (1.033 locais)</td>", "<td class=\"us\">Trás-os-Montes</td>"),
    ("A deslocação é 30 € (Macedo e concelhos limítrofes) até 30 € (concelhos mais afastados).",
     "A deslocação tem preço único em qualquer localidade servida: 30 € em dias úteis (9h–18h) e 50 € à noite, fins de semana e feriados."),
    (" Fora desse raio não nos deslocamos.", " " + AVAIL),
    # desentupir-canos.html: Portugal-only scope stays, the radius goes
    ("serviço apenas em Portugal até 130 km por estrada de Macedo.", "serviço apenas em Portugal, em Trás-os-Montes."),
    ("Macedo de Cavaleiros e localidades portuguesas até 130 km por estrada.", "Macedo de Cavaleiros e localidades portuguesas servidas."),
    ("em localidades portuguesas abrangidas, até ao máximo de 130 km por estrada em Trás-os-Montes.",
     "em localidades portuguesas abrangidas em Trás-os-Montes."),
    ("O serviço cobre apenas moradas em Portugal dentro do limite máximo de 130 km por estrada em Trás-os-Montes.",
     "O serviço cobre apenas moradas em Portugal, em Trás-os-Montes."),
    ("A cobertura é limitada a moradas portuguesas com percurso rodoviário até 130 km em Trás-os-Montes.",
     "A cobertura é limitada a moradas portuguesas em Trás-os-Montes."),
    ("A zona abrange apenas Portugal e tem um limite máximo de 130 km por estrada em Trás-os-Montes.",
     "A zona abrange apenas Portugal, em Trás-os-Montes."),
]

# JSON-LD geo: no coordinates, no radius. areaServed becomes named areas.
AREA_SERVED = ('"areaServed":[{"@type":"AdministrativeArea","name":"Trás-os-Montes"},'
               '{"@type":"AdministrativeArea","name":"Beira Interior Norte"}]')
GEO_CIRCLE_RX = re.compile(r'"areaServed"\s*:\s*\{\s*"@type"\s*:\s*"GeoCircle"\s*,\s*"geoMidpoint"\s*:\s*\{[^{}]*\}'
                           r'\s*,\s*"geoRadius"\s*:\s*"?\d+"?\s*\}')
SERVICE_AREA_RX = re.compile(r',\s*"serviceArea"\s*:\s*\{\s*"@type"\s*:\s*"GeoCircle"\s*,\s*"geoMidpoint"\s*:\s*\{[^{}]*\}'
                             r'\s*,\s*"geoRadius"\s*:\s*"?\d+"?\s*\}')
GEO_AFTER_RX = re.compile(r',\s*"geo"\s*:\s*\{\s*"@type"\s*:\s*"GeoCoordinates"[^{}]*\}')
GEO_FIRST_RX = re.compile(r'"geo"\s*:\s*\{\s*"@type"\s*:\s*"GeoCoordinates"[^{}]*\}\s*,\s*')
# Other pages naming the base as locality: region only.
LOCALITY_RX = re.compile(r'"addressLocality"\s*:\s*"Macedo de Cavaleiros"\s*,\s*')


def is_macedo_page(rel):
    return "macedo" in rel.lower()


def vercelignore():
    p = ROOT / ".vercelignore"
    return [l.strip() for l in p.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def ignored(rel, pats):
    parts = rel.split("/")
    for pat in pats:
        q = pat.strip("/")
        if fnmatch.fnmatch(rel, q) or fnmatch.fnmatch(parts[-1], q) or \
                any(fnmatch.fnmatch("/".join(parts[:i]), q) for i in range(1, len(parts))):
            return True
    return False


def files():
    """Tracked text files served by Vercel (no build: root minus .vercelignore). -z: accented names."""
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    pats = vercelignore()
    return [f for f in out.split("\0") if f.endswith(EXTS) and not ignored(f, pats)]


def dir_files(root):
    root = Path(root).resolve()
    pats = vercelignore()
    return [(p.relative_to(root).as_posix(), p) for p in sorted(root.rglob("*"))
            if p.is_file() and p.suffix in EXTS and not ignored(p.relative_to(root).as_posix(), pats)]


def fix(rel, text):
    for rx, repl in TEMPLATES:
        text = rx.sub(repl, text)
    for old, new in EXACT:
        text = text.replace(old, new)
    text = GEO_CIRCLE_RX.sub(lambda m: AREA_SERVED, text)
    text = SERVICE_AREA_RX.sub("", text)
    text = GEO_AFTER_RX.sub("", text)
    text = GEO_FIRST_RX.sub("", text)
    if not is_macedo_page(rel):
        text = LOCALITY_RX.sub("", text)
    return text


def leaks(rel, text):
    found = []
    allowed = {m.start() + m.group(0).find("km") for m in KM_ALLOW.finditer(text)}
    for m in LEAK.finditer(text):
        g = m.group(0).lower()
        if g.startswith('"addresslocality') and is_macedo_page(rel):
            continue  # the page's own town
        if g.endswith("km") and re.fullmatch(KM, m.group(0)) and m.end() - 2 in allowed:
            continue  # place fact, not a distance from the base
        found.append(text[max(0, m.start() - 60):m.end() + 40].replace("\n", " "))
    return found


WITNESS_LEAK = [
    ("x.html", '{"areaServed":{"@type":"GeoCircle","geoMidpoint":{"@type":"GeoCoordinates","latitude":41.538,"longitude":-6.961},"geoRadius":"130000"}}'),
    ("x.html", '"geo":{"@type":"GeoCoordinates","latitude":"41.5","longitude":"-7.1"}'),
    ("x.html", "<p>A base " "operacional da Norte Reparos fica em Macedo de Cavaleiros.</p>"),
    ("x.html", "<p>📍 Distância na região: <strong>91.2 km</strong> (Deslocação para urgências)</p>"),
    ("x.html", "<p>Os 7.4 km são dado da base.</p>"),
    ("x.html", '"addressLocality":"Macedo de Cavaleiros"'),
    ("x.html", "Válido para seguro e licenciamento."),
    ("x.html", "Estas janelas são estimativas com base na distância ROUTE real a Macedo de Cavaleiros."),
    ("x.html", "<li>em regra entre 30 minutos e 1 hora após confirmação</li>"),
]
WITNESS_CLEAN = [
    ("x.html", AREA_SERVED),
    ("hidrojato-macedo-de-cavaleiros.html", '"addressLocality":"Macedo de Cavaleiros"'),
    ("x.html", "Fatura com NIF e " + REPORT + "."),
    ("x.html", "cuja sede dista 4,2 km da sede do concelho."),
]

# Leaks in their real context: fix() must clean each one.
WITNESS_FIX = [
    ("x.html", '{"name":"N","geo":{"@type":"GeoCoordinates","latitude":"41.5","longitude":"-7.1"},' + WITNESS_LEAK[0][1][1:]),
    ("x.html", "<p>A base " "operacional da Norte Reparos fica em Macedo de Cavaleiros. Arcos situa-se a 48,0 km por estrada, "
               "no concelho de Tabuaço. A zona de intervenção é definida por estrada, até 130 km da base.</p>"),
    ("x.html", WITNESS_LEAK[3][1]),
    ("x.html", "<p>Janela confirmada por telefone. Os 7.4 km são dado da base.</p>"),
    ("x.html", '"address":{"@type":"PostalAddress","addressLocality":"Macedo de Cavaleiros","addressRegion":"Bragança"}'),
    ("x.html", "Sim, sempre. Fatura detalhada + orçamento por escrito quando aplicável. Válido para seguro e licenciamento."),
    ("x.html", "<p>A nossa equipa confirma a deslocação por telefone antes de sair. O tempo de chegada depende da zona — em seguida os tempos "
               "HABITUAIS, confirmados por telefone em cada pedido:</p>\n<ul>\n<li>em regra a equipa chega rapidamente após confirmação</li>\n"
               "<li>em regra entre 30 minutos e 1 hora após confirmação</li>\n</ul>\n<p class=\"muted\">Estas janelas são estimativas com base "
               "na distância ROUTE real a Macedo de Cavaleiros e tráfego habitual — não constituem um compromisso de tempo exato. O tempo "
               "efetivo é sempre confirmado por telefone antes da saída. Não cobramos taxa de deslocação se a intervenção não avançar por nossa decisão.</p>"),
]


def selftest():
    bad = [w for w in WITNESS_LEAK if not leaks(*w)] + [w for w in WITNESS_CLEAN if leaks(*w)]
    for rel, text in WITNESS_FIX:
        fixed = fix(rel, text)
        if fixed == text or leaks(rel, fixed):
            bad.append(("fix", fixed))
    print("P0_CU_SELFTEST_OK" if not bad else f"P0_CU_SELFTEST_FAIL {bad}")
    sys.exit(0 if not bad else 1)


def report(items, check):
    remaining = 0
    for rel, text in items:
        for ctx in leaks(rel, text):
            remaining += 1
            if check:
                print(f"LEAK {rel}: …{ctx}…")
    return remaining


def main():
    if "--selftest" in sys.argv:
        selftest()
    if "--root" in sys.argv:
        items = [(rel, p.read_text(encoding="utf-8", errors="replace"))
                 for rel, p in dir_files(sys.argv[sys.argv.index("--root") + 1])]
        remaining = report(items, True)
        print("P0_CU_OK 0 fuite" if not remaining else f"P0_CU_FAIL {remaining} fuites")
        sys.exit(0 if not remaining else 1)
    check = "--check" in sys.argv
    changed, items = 0, []
    for rel in files():
        p = ROOT / rel
        text = p.read_text(encoding="utf-8")
        if not check:
            new = fix(rel, text)
            if new != text:
                p.write_text(new, encoding="utf-8")
                changed += 1
                text = new
        items.append((rel, text))
    remaining = report(items, check)
    if check:
        print("P0_CU_OK 0 fuite" if not remaining else f"P0_CU_FAIL {remaining} fuites")
        sys.exit(0 if not remaining else 1)
    print(f"changed={changed} remaining={remaining}")


if __name__ == "__main__":
    main()
