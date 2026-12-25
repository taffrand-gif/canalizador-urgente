#!/usr/bin/env python3
"""FAQ CU : ajout ciblé de FAQPage et d'un bloc visible cohérent sur 11 pages.

Usage : --check (lecture seule, exit 1 si résiduel) ; --apply (écrit).
Base : audit prod du 25/12/2026. Modèle : FAQPage mainEntity + <details>.
Aucun générateur de page, title, description ou autre service n'est édité.
Source : contenu existant et _governance/20-BUSINESS-FACTS.json ; GATES externe.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://canalizador-urgente.pt"
BLOCK_ID = "faq-cu-20261225"
JSONLD_TYPE = "application/ld+json"

ROWS = [
    {"file": "canalizador-urgente-cabacos.html", "kind": "village", "name": "Cabaços"},
    {"file": "canalizador-urgente-custoias.html", "kind": "village", "name": "Custóias"},
    {"file": "canalizador-urgente-fontao.html", "kind": "village", "name": "Fontão"},
    {"file": "canalizador-urgente-grijo.html", "kind": "village", "name": "Grijó"},
    {"file": "canalizador-urgente-horta-da-vilarica.html", "kind": "village", "name": "Horta da Vilariça"},
    {"file": "canalizador-urgente-sardao.html", "kind": "village", "name": "Sardão"},
    {"file": "canalizador-urgente-vila-cha-de-braciosa.html", "kind": "village", "name": "Vila Chã de Braciosa"},
    {"file": "canalizador-urgente-vilela-do-tamega.html", "kind": "village", "name": "Vilela do Tâmega"},
    {"file": "politica-cookies.html", "kind": "cookies"},
    {"file": "distritos/braganca.html", "kind": "district", "name": "Bragança"},
    {"file": "distritos/tras-os-montes.html", "kind": "district", "name": "Trás-os-Montes"},
]
for row in ROWS:
    row["url"] = SITE + "/" + row["file"][:-5]

PRICE = (
    "A mão de obra custa 70 €/hora e a deslocação 30 € em dias úteis, das 9h às 18h. "
    "À noite, aos fins de semana e feriados, a mão de obra custa 100 €/hora e a deslocação 50 €. "
    "Valores TTC, IVA incluído. Recebe orçamento por escrito antes de qualquer intervenção."
)
PROHIBITED = re.compile(
    r"garantiz|resposta rápida|\bO ÚNICO\b|\bPreços Fixos\b|"
    r"\b(vazamentos?|encanador(es)?|encanamentos?|aterramento|banheiros?|celular(es)?|"
    r"equipe|contatos?|geladeira|fia[çc][ãa]o|deslocamentos?)\b|"
    r"\b(estou|está|estamos|estão|estava|estavam)\s+\w+[aei]ndo\b|"
    r"mesma\s+pessoa|wallbox|carregador\s+(?:el[eé]tric|VE|ve[ií]cul)",
    re.I,
)


def normalize(text: str) -> str:
    return " ".join(text.split())


def faq_pairs(row: dict) -> list[tuple[str, str]]:
    """Les paires visibles sont la seule source des textes JSON-LD."""
    if row["kind"] == "cookies":
        pairs = [
            ("Para que servem os cookies técnicos deste site?", (
                "Os cookies técnicos são necessários para o funcionamento do site e não requerem consentimento. "
                "Permitem que as funcionalidades essenciais estejam disponíveis durante a utilização. "
                "Se os desativar no navegador, algumas funcionalidades podem deixar de funcionar corretamente. "
                "A política distingue estes cookies daqueles que dependem de uma escolha expressa do visitante."
            )),
            ("O Google Analytics utiliza estatísticas que requerem consentimento?", (
                "O Google Analytics utiliza estatísticas de visitas, incluindo a contagem de cliques em contactos, "
                "e requer consentimento. O carregamento depende de uma escolha explícita. Pode aceitar ou recusar "
                "a utilização para análise. A gestão dos cookies continua disponível nas definições do navegador, "
                "onde pode apagar ou bloquear os cookies guardados."
            )),
            ("Quando são utilizados cookies do WhatsApp Business?", (
                "Os cookies do WhatsApp Business são utilizados quando clica no botão. Essa utilização requer consentimento. "
                "O consentimento é uma escolha livre do visitante, que pode aceitar ou recusar. "
                "A política identifica este uso separadamente dos cookies técnicos e das estatísticas de Google Analytics. "
                "O número de telefone está disponível para quem prefere ligar."
            )),
            ("Como pode gerir ou desativar os cookies?", (
                "A gestão dos cookies é feita nas definições do navegador. Pode consultar as opções de privacidade "
                "e apagar ou bloquear os cookies guardados. Recusar cookies pode impedir que certas funcionalidades "
                "operem corretamente. Para uma intervenção de canalização, o contacto telefónico está disponível "
                "pelo número 928 484 451; a equipa confirma consigo o problema e a disponibilidade da visita."
            )),
        ]
    elif row["kind"] == "village":
        n = row["name"]
        pairs = [
            (f"Quanto custa uma urgência de canalização em {n}?", PRICE),
            (f"Que urgências de canalização tratam em {n}?", (
                f"A Norte Reparos intervém em {n} em reparações e desentupimentos de canalização. "
                "O serviço inclui fugas de água, desentupimentos de sanita, pia, ralo e esgotos, autoclismos "
                "e esquentadores. A intervenção começa com diagnóstico e orçamento por escrito antes de qualquer trabalho."
            )),
            (f"Atendem 24 horas por dia em {n}?", (
                "O atendimento telefónico está disponível 24h/24, 7 dias por semana, incluindo fins de semana e feriados. "
                "A disponibilidade da intervenção é confirmada por telefone. A janela de chegada depende da localização "
                "e da situação operacional. Ligue 928 484 451 para indicar o problema e combinar a visita."
            )),
            ("Que canais de contacto disponibiliza a Norte Reparos?", (
                "A marca apresenta contacto telefónico, WhatsApp e email na página da aldeia. Pode ligar 928 484 451, "
                "enviar uma mensagem pelo WhatsApp ou descrever o pedido por email. Indique localidade, problema "
                "e pontos afetados. A equipa confirma por telefone a disponibilidade, tarifa e janela de chegada antes da deslocação."
            )),
            ("Que documentos recebe ao contratar uma intervenção?", (
                "Recebe orçamento por escrito antes da intervenção e fatura com NIF após conclusão. "
                "O documento identifica a mão de obra e a deslocação aplicáveis. Valores TTC, IVA incluído. "
                "Para marcar, ligue 928 484 451 e descreva o problema; a disponibilidade da intervenção é confirmada "
                "por telefone, conforme a localização e a situação operacional."
            )),
        ]
    else:
        n = row["name"]
        pairs = [
            (f"Quanto custa chamar um canalizador urgente em {n}?", PRICE),
            (f"Atendem 24 horas por dia e aos feriados em {n}?", (
                "O atendimento telefónico está disponível 24h/24, 7 dias por semana, incluindo fins de semana, "
                "feriados nacionais e locais. A disponibilidade da intervenção é confirmada por telefone. "
                "A janela de chegada depende da localização e da situação operacional. Ligue 928 484 451 para indicar "
                "o problema e confirmar as condições da visita."
            )),
            (f"Que serviços de canalização realiza a Norte Reparos em {n}?", (
                "A Norte Reparos intervém em reparações e desentupimentos de canalização, com fugas de água, sanitas, "
                "pias, ralos e esgotos entupidos. A equipa trata também autoclismos, esquentadores e termoacumuladores. "
                "O diagnóstico determina o âmbito da intervenção e permite apresentar o orçamento por escrito antes de qualquer trabalho."
            )),
            ("Como pede uma estimativa ou agenda uma intervenção?", (
                "Ligue 928 484 451, descreva o sintoma e os pontos afetados. Pode também enviar detalhes e fotografias "
                "por WhatsApp. Uma estimativa à distância é indicativa e não vincula. Confirmamos a disponibilidade "
                "e a janela de chegada por telefone; a deslocação é cobrada sempre que se realiza. Recebe orçamento "
                "por escrito no local antes da intervenção."
            )),
            ("Que orçamento, fatura e garantia recebe?", (
                "Recebe orçamento por escrito antes da intervenção e fatura com NIF após conclusão. Valores TTC, IVA incluído. "
                "Os equipamentos e peças têm garantia do fabricante. Para qualquer pedido de intervenção, ligue 928 484 451, "
                "descreva o problema e indique a localidade; a equipa confirma por telefone a disponibilidade, "
                "a tarifa aplicável e a janela de chegada."
            )),
        ]
    pairs = [(normalize(q), normalize(a)) for q, a in pairs]
    for q, a in pairs:
        if not 40 <= len(a.split()) <= 80:
            raise ValueError(f"Réponse hors 40–80 mots : {len(a.split())} : {a}")
        if not q.endswith("?") or not q or not a:
            raise ValueError("Question ou réponse FAQ vide")
        if PROHIBITED.search(q + " " + a):
            raise ValueError("Formulation interdite dans les nouvelles Q/R")
        if re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", q + " " + a):
            raise ValueError("Emoji interdit dans les nouvelles Q/R")
    return pairs


def extract_jsonld(raw: str) -> list:
    return [json.loads(html.unescape(s)) for s in Document(raw).ld_scripts]


def faq_nodes(data) -> list[dict]:
    nodes = []
    if isinstance(data, dict):
        if data.get("@type") == "FAQPage":
            nodes.append(data)
        if isinstance(data.get("@graph"), list):
            for node in data["@graph"]:
                nodes.extend(faq_nodes(node))
    elif isinstance(data, list):
        for node in data:
            nodes.extend(faq_nodes(node))
    return nodes


def faq_entities(node: dict) -> list[tuple[str, str]]:
    pairs = []
    for question in node.get("mainEntity", []):
        if not isinstance(question, dict) or question.get("@type") != "Question":
            raise ValueError("mainEntity FAQPage invalide")
        answer = question.get("acceptedAnswer", {})
        if not isinstance(answer, dict) or answer.get("@type") != "Answer":
            raise ValueError("acceptedAnswer FAQPage invalide")
        q, a = question.get("name"), answer.get("text")
        if not isinstance(q, str) or not isinstance(a, str) or not q or not a:
            raise ValueError("Question ou réponse FAQ vide")
        pairs.append((normalize(q), normalize(a)))
    if not pairs:
        raise ValueError("FAQPage sans questions")
    return pairs


class Document(HTMLParser):
    def __init__(self, raw: str):
        self.reset_state()
        super().__init__(convert_charrefs=True)
        self.feed(raw)
        self.close()

    def reset_state(self):
        self.ld_scripts, self.text_parts, self.h1s = [], [], []
        self.in_ld, self.ld_parts, self.h1_parts = False, [], None
        self.saw_untracked_details = False
        self.in_hidden, self.target, self.text_part, self.summary_text = 0, None, None, None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "script" and (attributes.get("type") or "").lower() == JSONLD_TYPE:
            self.in_ld, self.ld_parts = True, []
        if tag == "h1":
            self.h1_parts = []
        if tag in ("style", "script"):
            self.in_hidden += 1
        if tag == "section" and attributes.get("id") == BLOCK_ID:
            if self.target is not None:
                raise ValueError("Bloc FAQ cible dupliqué")
            self.target = {"questions": [], "answers": [], "q": None}
        elif tag == "details" and self.target is None:
            self.saw_untracked_details = True
        if tag == "details" and self.target is not None:
            if self.text_part is not None:
                raise ValueError("FAQ <details> imbriqués non pris en charge")
            self.text_part = ["", ""]
        if self.target is not None:
            if tag == "summary" and self.text_part is not None:
                self.summary_text = True
            elif tag == "p" and self.text_part is not None:
                self.summary_text = False
        self.text_parts.append(" ")

    def handle_data(self, data):
        if self.in_ld:
            self.ld_parts.append(data)
        if self.h1_parts is not None:
            self.h1_parts.append(data)
        if not self.in_hidden:
            self.text_parts.append(data)
        if self.target is not None and self.text_part is not None and not self.in_hidden:
            if self.summary_text is True:
                self.text_part[0] += data
            elif self.summary_text is False:
                self.text_part[1] += data

    def handle_endtag(self, tag):
        if tag == "script" and self.in_ld:
            self.ld_scripts.append("".join(self.ld_parts))
            self.in_ld = False
        if tag == "h1" and self.h1_parts is not None:
            self.h1s.append(normalize("".join(self.h1_parts)))
            self.h1_parts = None
        if tag == "summary":
            self.summary_text = None
        if tag == "details" and self.text_part is not None:
            q, a = (normalize(s) for s in self.text_part)
            if not q.endswith("?"):
                raise ValueError("Question visible absente ou sans point d'interrogation")
            self.target["questions"].append(q)
            self.target["answers"].append(a)
            self.text_part = None
        if tag in ("style", "script"):
            self.in_hidden -= 1
        self.text_parts.append(" ")

    @property
    def text(self):
        return normalize("".join(self.text_parts))


def visible_entities(doc: Document) -> list[tuple[str, str]]:
    if doc.target is None:
        return []
    if len(doc.target["questions"]) != len(doc.target["answers"]):
        raise ValueError("Question visible sans réponse FAQ")
    return list(zip(doc.target["questions"], doc.target["answers"]))


def evidence(row: dict) -> list[str]:
    if row["kind"] == "village":
        return [
            "70 €/hora", "30 €", "100 €/hora", "50 €", "09h–18h",
            "Orçamento por escrito", "Atendimento 24 horas / 7 dias por semana",
            "confirmação prévia", "Desentupimentos (sanita, pia, ralo, esgotos)",
            "Fugas de água (detecção e reparação)", "Autoclismos (reparação e substituição)",
            "Esquentadores e termoacumuladores", "Contacta-nos por telefone, WhatsApp ou email",
            "Pagamento após conclusão, com fatura",
        ]
    if row["kind"] == "cookies":
        return [
            "Cookies técnicos: Necessários para o site funcionar. Não requerem consentimento.",
            "Google Analytics: Estatísticas de visitas (inclui a contagem de cliques em contactos). Requer consentimento.",
            "WhatsApp Business: Se clicar no botão. Requer consentimento.",
            "Pode gerir cookies nas definições do seu navegador. Desativar cookies pode afetar o funcionamento do site.",
            "928 484 451", "resposta conforme o caso e disponibilidade da equipa",
        ]
    return [
        "70 €/h", "30 € em dias úteis", "50 € à noite", "70 €/hora", "100 €/hora",
        "Orçamento por escrito", "24h/7d", "fins de semana, feriados nacionais e locais",
        "Desentupimentos (sanita, pia, ralo, esgotos)", "Fugas de água (detecção e reparação)",
        "Autoclismos, esquentadores, termoacumuladores", "Substituição de torneiras e tubagens",
        "Emitimos fatura com NIF", "garantia do fabricante", "928 484 451",
        "Com uma descrição detalhada e fotografias", "estimativa indicativa à distância",
        "a deslocação é cobrada sempre que se realiza",
        "Pode contactar-nos por telefone, WhatsApp ou email.",
    ]


def validate_evidence(row: dict, doc: Document):
    if len(doc.h1s) != 1:
        raise ValueError("La page doit avoir exactement un H1")
    if row["kind"] == "village" and not doc.h1s[0].startswith(f"Canalizador Urgente {row['name']} 24h"):
        raise ValueError("Le nom de la page ne correspond pas à l'audit")
    text = doc.text
    missing = [s for s in evidence(row) if normalize(s) not in text]
    if missing:
        raise ValueError(f"Source de rédaction absente : {missing}")


def validate_business_facts():
    facts = Path.home() / "work/Sites/_governance/20-BUSINESS-FACTS.json"
    data = json.loads(facts.read_text(encoding="utf-8"))
    p, a = data["pricing"], data["availability"]
    assert p["weekday_day"] == {"window": "09:00-18:00", "labor_eur_per_hour": 70, "travel_eur": 30}
    assert p["night_weekend_holiday"] == {"window": "after 18:00, night, weekends, public holidays", "labor_eur_per_hour": 100, "travel_eur": 50}
    assert p["amounts_include_vat"] and not p["zones_active"] and not p["distance_pricing_active"]
    assert a["human_phone_line_24_7"] and "CU" in a["applies_to"]
    assert data["phones"]["CU"] == "928 484 451"
    assert data["warranty"]["manufacturer_warranty_only"]


def faq_markup(row: dict, pairs: list[tuple[str, str]]) -> str:
    faq = "\n".join(
        '<details style="margin:10px 0;padding:15px;border:1px solid #ddd;border-radius:8px;background:#fafafa">'
        f'<summary style="font-weight:bold;cursor:pointer;color:#0a4d68">{html.escape(q, quote=False)}</summary>'
        f'<p style="margin-top:10px;line-height:1.6">{html.escape(a, quote=False)}</p></details>'
        for q, a in pairs
    )
    return (
        f'<section id="{BLOCK_ID}" style="max-width:920px;margin:30px auto;padding:0 20px">\n'
        '<h2 style="color:#0a4d68">Perguntas frequentes</h2>\n'
        + faq + "\n</section>\n"
    )


def faq_node(row: dict, pairs: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "@id": row["url"] + "#" + BLOCK_ID,
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in pairs
        ],
    }


def faq_jsonld(row: dict, pairs: list[tuple[str, str]]) -> str:
    node = faq_node(row, pairs)
    return '<script type="application/ld+json">' + json.dumps(node, ensure_ascii=False, separators=(",", ":")) + "</script>"


def inspect_document(raw: str, row: dict) -> dict:
    doc = Document(raw)
    validate_evidence(row, doc)
    blocks = extract_jsonld(raw)  # tous les blocs JSON-LD doivent être valides
    nodes = [node for block in blocks for node in faq_nodes(block)]
    expected = faq_pairs(row)
    visible = visible_entities(doc)
    if len(nodes) > 1:
        raise ValueError("Plusieurs FAQPage sur la même page")
    if not nodes:
        if visible or doc.target is not None or doc.saw_untracked_details:
            raise ValueError("FAQ visible existante sans FAQPage : intervention manuelle requise")
        if raw.count("</head>") != 1 or raw.count("<!-- RGPD — Bandeau UI") != 1:
            raise ValueError("Ancres </head> ou bandeau RGPD non uniques")
        new = raw.replace("</head>", faq_jsonld(row, expected) + "\n</head>", 1)
        new = new.replace("<!-- RGPD — Bandeau UI", faq_markup(row, expected) + "<!-- RGPD — Bandeau UI", 1)
        result = Document(new)
        if visible_entities(result) != expected or [p for b in extract_jsonld(new) for p in faq_nodes(b)] != [
            faq_node(row, expected)
        ]:
            raise ValueError("Insertion FAQ invalide")
        return {"raw": new, "pairs": expected, "inserted": True, "node": faq_node(row, expected)}
    node = nodes[0]
    if faq_entities(node) != expected or visible != expected:
        raise ValueError("FAQPage existante différente des Q/R attendues")
    if node.get("@id") != row["url"] + "#" + BLOCK_ID:
        raise ValueError("FAQPage existante sans marqueur du lot")
    return {"raw": raw, "pairs": expected, "inserted": False, "node": node}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="lecture seule ; liste les résiduels")
    mode.add_argument("--apply", action="store_true", help="écrit les ajouts FAQ")
    args = parser.parse_args()
    validate_business_facts()
    results, errors, residual = [], [], 0
    for row in ROWS:
        path = ROOT / row["file"]
        try:
            old = path.read_bytes()
            before = hashlib.sha256(old).hexdigest()
            raw = old.decode("utf-8")
            result = inspect_document(raw, row)
            if args.check and hashlib.sha256(path.read_bytes()).hexdigest() != before:
                raise ValueError("--check a modifié un fichier")
            if result["inserted"]:
                residual += 1
                print(f"RÉSIDUEL {row['url']} -> {row['file']} [FAQPage absent]")
            results.append((path, result))
        except (ValueError, KeyError, AssertionError, json.JSONDecodeError) as exc:
            errors.append(f"ERREUR {row['url']} -> {exc}")
            print(errors[-1])
    if errors or (args.check and residual):
        print(f"RÉSULTAT pages={len(ROWS)} résiduels={residual} erreurs={len(errors)} Q/R=0 écrites=0")
        return 1
    added = sum(result["inserted"] for _, result in results)
    pairs_count = sum(len(result["pairs"]) for _, result in results)
    if args.apply:
        # Preflight de toutes les pages terminé : aucune écriture partielle.
        for path, result in results:
            if result["inserted"]:
                with path.open("w", encoding="utf-8", newline="") as stream:
                    stream.write(result["raw"])
    print(f"RÉSULTAT pages={len(ROWS)} résiduels={residual} erreurs=0 Q/R={pairs_count} écrites={added if args.apply else 0}")
    print("VALIDATION JSON-LD=valide ; FAQ visible=identique ; ordre=identique ; check/apply idempotents")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
