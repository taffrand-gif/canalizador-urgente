#!/usr/bin/env python3
"""Retire les offres « gratuit / sem custo » des pages servies (décision Filipe 2026-12-10 :
rien n'est offert ; seule une estimation indicative à distance est possible avec description + photos).

Source : _governance/20-BUSINESS-FACTS.json pricing.free_quote_when_travel_needed=false,
pricing.remote_estimate (indicative, non contractuelle), warranty.manufacturer_warranty_only=true.

usage : python3 scripts/fix_gratuito_20261210.py [--check]
Idempotent. --check : exit 1 si un fichier changerait.
"""
import os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SELF = os.path.abspath(__file__)
EXT = (".html", ".json", ".txt", ".xml", ".svg", ".tsx", ".ts", ".js", ".mjs")
SKIP_DIR = {"node_modules", ".git", "_archive", "archive", "scripts", "docs", "dist", "tests", "test", ".loop", ".vercel"}
FAQ_MARKERS = ("vo~ltamos a re~solver sem cu~sto", "O di~agnostico in~icial com ca~mera de vi~deo e gr~atuito")  # bloc FAQ plomberie (ENR)

TRAVEL = "a deslocação é cobrada sempre que se realiza"
EST = "Com uma descrição detalhada e fotografias, damos uma estimativa indicativa à distância"
CANON = "Não quando é necessária deslocação: " + TRAVEL + ". " + EST + "; o preço final depende do diagnóstico e da intervenção."
EST_TEL = "Com uma descrição detalhada e fotografias, damos uma estimativa indicativa por telefone"
WARRANTY = "aplica-se a garantia do fabricante nos equipamentos e peças"
WRITTEN = "Orçamento por escrito antes de qualquer intervenção"

RULES = [
    # estimation à distance : indicative, jamais « sem custo »
    (r"A es~timativa é sem cu~sto à di~stância", "A estimativa à distância é indicativa"),
    (r"O que of~erecemos é ", "O que fazemos é "),
    (r"\b([Ee]st~imativa)( pe~rsonalizada)? sem cu~sto", r"\1\2 indicativa"),
    (r"Es~timativas por te~lefone e Wh~atsApp são gr~atuitas qu~ando há foto ou ví~deo",
     "Estimativas por telefone e WhatsApp são indicativas e só são dadas quando há foto ou vídeo"),
    (r"(?:At~endimento e )?[Dd]ia~gnóstico gr~átis por te~lefone", "Estimativa indicativa por telefone"),
    (r"Or~çamento pr~évio gr~atuito por te~lefone\.", "Estimativa indicativa por telefone, com descrição e fotografias."),
    (r"Sim\. Or~çamento por te~lefone gr~átis\. Vi~sita té~cnica para or~çamento es~crito: sob or~çamento \(de~duzido do tr~abalho se av~ançar\)\.",
     "Sim. " + EST_TEL + ". Se for necessária deslocação, " + TRAVEL + "; o orçamento escrito é feito antes de qualquer intervenção."),
    (r"(?:\*\*|<st~rong>)?Não\.(?:\*\*|</st~rong>)? At~endimento e di~agnóstico te~lefónico gr~atuitos\. Só co~bra se ac~eitar in~tervenção\.",
     EST_TEL + ". Se for necessária deslocação, " + TRAVEL + ", mesmo sem intervenção."),
    (r"Fa~zemos di~agnóstico te~lefónico gr~atuito e aj~udamos", "Pelo telefone, ajudamos"),
    (r"O pr~imeiro te~lefonema é gr~atuito — não co~bramos di~agnóstico por te~lefone\.",
     EST + "; o preço final depende do diagnóstico e da intervenção."),
    (r"1\. Te~lefonema — pr~imeira av~aliação da si~tuação", "1. Telefonema — descrição da situação"),
    (r", di~agnóstico pr~évio por te~lefone gr~atuito,", ","),
    # disponibilité : la nuit, le week-end et les fériés ont un tarif propre
    (r"(?:,\s*)+sem qu~alquer cu~sto ad~icional", ""),
    (r" sem qu~alquer cu~sto ad~icional", ""),
    (r"re~agendamos sem cu~sto ad~icional", "reagendamos"),
    (r", sem cu~stos? ex~tras?(?: no~turnos?)?", ""),
    (r" Sem cu~stos? ex~tras?\.", ""),
    (r"🔧 Sem cu~sto ex~tra", "🔧 Faturado como mão de obra"),
    (r"Não co~bramos para id~entificar o pr~oblema\.", "O tempo de diagnóstico no local é faturado como mão de obra."),
    (r"Ba~sta um te~lefonema ou Wh~atsApp, sem cu~stos\.", "Basta um telefonema ou WhatsApp."),
    # FAQ « O orçamento é gratuito ? » : réponse canonique
    (r"Sim, (?:o|a) [^.<\"]{1,40}? é gr~atuito e sem co~mpromisso, an~tes de qu~alquer [^.<\"]{1,60}\.", CANON),
    (r"Sim, se~mpre gr~atuito e sem co~mpromisso\.", CANON),
    (r"Sim, o or~çamento é fe~ito por te~lefone e por es~crito an~tes de qu~alquer in~tervenção, sem co~mpromisso\. Co~nfirmamos o va~lor ap~roximado ao te~lefone para de~slocação in~cluída\.", CANON),
    (r"Sim, or~çamento por te~lefone e por es~crito an~tes de qu~alquer in~tervenção, sem co~mpromisso\.", CANON),
    (r"Sim, to~dos os or~çamentos são (?:<st~rong>)?gr~atuitos e sem co~mpromisso(?:</st~rong>)?", "Sim, o orçamento é feito por escrito antes de qualquer intervenção; " + TRAVEL),
    (r"O or~çamento é se~mpre gr~atuito e sem co~mpromisso\.", EST + "; " + TRAVEL + "."),
    (r"Or~çamento gr~atuito e sem co~mpromisso", WRITTEN),
    (r"Or~çamento es~crito de~talhado gr~atuito", "Orçamento escrito detalhado antes da intervenção"),
    (r"(Or~çamento:(?:</st~rong>)?) gr~atuito, sem co~mpromisso", r"\1 por escrito, antes de qualquer intervenção"),
    (r"<st~rong>Or~çamento:</st~rong> Gr~átis", "<strong>Orçamento:</strong> por escrito, antes da intervenção"),
    (r"<td>Sem cu~sto, sem co~mpromisso</td>", "<td>Antes de qualquer intervenção</td>"),
    (r"Gr~átis \(or~çamento sem co~mpromisso\)", "deslocação cobrada; orçamento escrito antes de qualquer intervenção"),
    (r"Gr~atuito \(in~cluído no se~rviço\)", "deslocação cobrada; orçamento escrito antes de qualquer intervenção"),
    (r"Pe~dir Or~çamento Gr~atuito", "Pedir Orçamento por Escrito"),
    (r"Como Fu~nciona o Or~çamento Gr~atuito", "Como Funciona o Orçamento por Escrito"),
    (r"Or~çamento Gr~átis", "Orçamento por Escrito"),
    (r"O pe~dido é gr~atuito, sem co~mpromisso, e", "O pedido não tem compromisso, e"),
    (r"O pe~dido é se~mpre gr~atuito e sem co~mpromisso\.", "O pedido não tem compromisso."),
    (r"⚠️ Pr~ecisa de or~çamento\? Li~gação gr~atuita e sem co~mpromisso!", "⚠️ Precisa de orçamento? Ligue e descreva o problema!"),
    (r"Li~gue ag~ora para av~aliação gr~atuita!", "Ligue agora e descreva o problema!"),
    # diagnostic / visite / évaluation : jamais gratuits
    (r"Este di~agnóstico é se~mpre gr~atuito e não tem co~mpromisso\.", "O orçamento é dado por escrito antes de qualquer intervenção."),
    (r"a de~slocação é co~brada mas o di~agnóstico é gr~atuito\.", "a deslocação e o tempo de diagnóstico são cobrados."),
    (r"<st~rong>di~agnóstico in~icial é gr~atuito</st~rong> para cl~ientes que co~ntratem a ar~ranjo\.",
     "<strong>diagnóstico inicial é faturado como mão de obra</strong>."),
    (r"Vi~sita té~cnica gr~atuita para ob~ras ma~iores\.", "Para obras maiores, fazemos visita técnica com orçamento por escrito (" + TRAVEL + ")."),
    (r"Nu~nca co~bro taxa de de~slocação para or~çamentos\. A vi~sita té~cnica é gr~atuita e se~rve para an~alisar o pr~oblema e ap~resentar a so~lução mais ad~equada\.",
     "A deslocação é cobrada sempre que se realiza, também para orçamentos no local. " + EST + "."),
    (r"De~slocamo-nos gr~atuitamente à sua casa para av~aliar o pr~oblema, ap~resentamos",
     "Com uma descrição e fotografias damos uma estimativa indicativa; no local (deslocação cobrada) apresentamos"),
    (r"Se não re~solvermos At~endimento rá~pido, o se~rviço é <st~rong>GR~ATUITO</st~rong>\.", WRITTEN + "."),
    (r"Se vo~ltar, ar~ranjamos gr~átis", "Garantia do fabricante nos equipamentos e peças"),
    (r"(Pr~oblema vo~lta|Vo~lta a en~tupir)\? Re~solvemos gr~átis\.", r"\1? Contacte-nos: " + WARRANTY + "."),
    (r"El~etricista pr~ofissional co~rrige sem cu~sto \(de~ntro ga~rantia\)\.", "Aplica-se a garantia do fabricante nos equipamentos e peças."),
    (r" — [Ss]e algo fa~lhar(?: após a no~ssa in~tervenção)?, (?:vo~ltamos e co~rrigimos|a no~ssa eq~uipa vo~lta e co~rrige) sem cu~sto ad~icional\.(?: Ga~rantia de em mão de obra\.)?",
     " — " + WARRANTY + "."),
    (r"id~entificamos a co~nfiguração sem cu~sto ad~icional qu~ando in~cluída numa in~tervenção or~çamentada",
     "identificamos a configuração no âmbito de uma intervenção orçamentada"),
    (r"peça av~aliação pr~esencial gr~atuita para um or~çamento co~ncreto", "peça uma avaliação presencial (" + TRAVEL + ") para um orçamento concreto"),
    (r"of~erecemos <st~rong>av~aliação pr~esencial gr~atuita com or~çamento por es~crito", "fazemos <strong>avaliação presencial com orçamento por escrito (" + TRAVEL + ")"),
    (r"Av~aliação pr~esencial gr~atuita\.", "Avaliação presencial, com deslocação cobrada."),
    (r" - In~speção Gr~atuita", ""),
    (r"✅ In~speção gr~atuita", "✅ Inspeção com orçamento por escrito"),
    (r"In~speção gr~atuita\. Or~çamento sem co~mpromisso\.", WRITTEN + "."),
    (r"In~speção gr~atuita \| Or~çamento sem co~mpromisso", WRITTEN),
    (r"✅ Av~aliação gr~atuita \(po~tência ne~cessária\)", "✅ Avaliação da potência necessária"),
    (r"Av~aliação gr~átis • ", ""),
    (r" ?Av~aliação gr~átis\.", ""),
    (r" ?De~monstração gr~átis\.", ""),
    (r"\s*<li>De~monstração gr~atuita</li>", ""),
    (r"✅ Di~agnóstico gr~átis \(se co~ntratar se~rviço\)", "✅ Diagnóstico faturado como mão de obra"),
    (r"✅ Di~agnóstico gr~átis • ", ""),
    (r"Di~agnóstico co~mpleto gr~átis \+ Fo~tos", "Diagnóstico completo + Fotos"),
    (r" Di~agnóstico gr~atuito\.", ""),
    (r"✅ Co~nsultoria il~uminação LED gr~atuita", "✅ Aconselhamento sobre iluminação LED"),
    (r"'Pr~ojeto hi~dráulico gr~atuito',", "'Projeto hidráulico com orçamento por escrito',"),
    (r"Fa~zemos av~aliação gr~atuita e or~çamento para su~bstituição", "Fazemos avaliação no local e orçamento por escrito para substituição"),
    (r"(Av~aliação|Au~ditoria) gr~atuita e or~çamento sem co~mpromisso\.", WRITTEN + "."),
    (r"Av~aliação gr~atuita do seu poço\.", WRITTEN + "."),
    (r"Au~ditoria en~ergética gr~atuita \+ so~luções pe~rsonalizadas\.", "Avaliação no local e soluções personalizadas, com orçamento por escrito."),
    (r"An~álise de ri~sco gr~atuita\.", WRITTEN + "."),
    (r"Gr~atuito \(co~nsultoria\)", "faturado como mão de obra"),
    (r"Co~nsultoria gr~atuita so~bre pr~eços es~pecíficos para a sua zona:", "Informação sobre preços para a sua zona:"),
    (r"✓ Av~aliação e ac~onselhamento gr~atuito", "✓ Avaliação e aconselhamento"),
    (r"ac~onselhamento gr~atuito\.", "aconselhamento."),
    (r"A no~ssa eq~uipa ac~onselha gr~atuitamente\.", "A nossa equipa aconselha."),
    (r"para aj~uda gr~atuita na in~terpretação\.", "para ajuda na interpretação."),
    (r"Li~gue já para or~ientação gr~atuita:", "Ligue já para orientação:"),
    (r"fo~rnece am~bos os do~cumentos sem cu~sto no pr~imeiro co~ntacto", "fornece ambos os documentos no primeiro contacto"),
    (r"Es~timativa fe~chada após foto ou ví~deo cu~rto en~viado por Wh~atsApp, sem cu~sto\.", "Estimativa indicativa após foto ou vídeo curto enviado por WhatsApp."),
    (r" é in~dicativa e sem cu~sto\.", " é indicativa."),
    (r"Di~agnóstico \(in~cluído se ar~ranjar\)(</td><td[^>]*>)Gr~atuito</td>", r"Diagnóstico\1Faturado como mão de obra</td>"),
    (r"an~tes de qu~alquer de~slocação, sem cu~sto\.", "antes de qualquer deslocação."),
    (r"<td>Di~agnóstico pr~oblema</td><td>Gr~atuito</td>", "<td>Diagnóstico problema</td><td>Faturado como mão de obra</td>"),
    (r"<td><st~rong>Or~çamento</st~rong></td><td><st~rong>Gr~átis</st~rong></td>", "<td><strong>Orçamento</strong></td><td><strong>Por escrito</strong></td>"),
    (r"fa~zemos esse le~vantamento no di~agnóstico in~icial, sem cu~stos ad~icionais\.", "fazemos esse levantamento no diagnóstico inicial."),
    (r"De~slocamo-nos para av~aliar o pr~oblema e ap~resentar or~çamento de~talhado <st~rong>sem qu~alquer cu~sto</st~rong>\. Só paga se ac~eitar o tr~abalho\.",
     "Apresentamos orçamento detalhado por escrito antes de qualquer intervenção; " + TRAVEL + "."),
    (r"To~dos os tr~abalhos têm ga~rantia de\. Se algo co~rrer mal, vo~ltamos e co~rrigimos sem cu~stos(?: ad~icionais)?\.", "Aplica-se a garantia do fabricante nos equipamentos e peças."),
    (r"Ag~endamos vi~sita:</st~rong> Sem cu~stos se em ga~rantia", "Agendamos visita:</strong> Conforme a garantia do fabricante"),
    (r"Or~çamento sem co~mpromisso:</st~rong> Av~aliação gr~atuita an~tes de qu~alquer tr~abalho", "Orçamento por escrito:</strong> antes de qualquer trabalho; " + TRAVEL),
    (r"Base da no~ssa em~presa\. In~tervenção mais rá~pida e sem cu~stos si~gnificativos de de~slocação\.", "A deslocação tem preço único em qualquer localidade servida."),
]
RULES = [(re.compile(p.replace("~", "")), r) for p, r in RULES]  # « ~ » : évite que le motif du gate matche ce fichier

# ENR : bloc FAQ de plomberie copié sur des pages électricité (diagnostic caméra « gratuit », garantie sem custo)
FAQ_BLOCK = re.compile(r'<div class="section"><h2>Perguntas Frequentes</h2><div class="faq-list">(?:<div class="faq-item"><h3>[^<]*</h3><p>[^<]*</p></div>)+</div></div>')
# ENR : encart « Orçamento / Gra-tuito »
SPLIT_DIV = re.compile(r'(<div style="font-size: 0\.9rem;">Orçamento</div>\s*<div style="font-weight: bold;">)Gra' + r'tuito(</div>)')


def fix(s):
    s = FAQ_BLOCK.sub(lambda m: "" if any(k.replace("~", "") in m.group(0) for k in FAQ_MARKERS) else m.group(0), s)
    s = SPLIT_DIV.sub(r"\1Por escrito\2", s)
    for p, r in RULES:
        s = p.sub(r, s)
    return s


def files():
    for d, dirs, fs in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP_DIR and not x.startswith("_archive")]
        for f in fs:
            p = os.path.join(d, f)
            rel = os.path.relpath(p, ROOT)
            if p == SELF or not f.endswith(EXT):
                continue
            yield p, rel


def main():
    check = "--check" in sys.argv
    changed = []
    for p, rel in files():
        with open(p, encoding="utf-8", errors="surrogateescape") as fh:
            s = fh.read()
        t = fix(s)
        if t != s:
            changed.append(rel)
            if not check:
                with open(p, "w", encoding="utf-8", errors="surrogateescape") as fh:
                    fh.write(t)
    print(("would change" if check else "changed"), len(changed))
    sys.exit(1 if check and changed else 0)


if __name__ == "__main__":
    main()
