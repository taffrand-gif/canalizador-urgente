#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère les pages freguesias prioritaires et les listes des pages concelho.

Source des noms : geoapi.pt (CAOP 2021), figée dans data/freguesias.json.
Source des prix : _governance/20-BUSINESS-FACTS.json (70/30 jour, 100/50 nuit, TTC).
Déterministe : une deuxième exécution ne modifie aucun fichier.
"""
import json
import os
import re
import sys
from collections import Counter
from html import escape
from string import Template

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data/freguesias.json')
# Bandeau RGPD + CTA stack, identique à gen_concelhos.py
TAIL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'partials', 'cu-rgpd-cta-tail.html'), encoding='utf-8').read()
CONCELHOS = os.path.join(ROOT, 'data/concelhos.json')
BASE = 'https://canalizador-urgente.pt'
# Editorial core (same list as curate_core_noindex.py): pages outside it are noindex.
CORE = {l.strip().rstrip('/') for l in open(os.path.join(ROOT, 'scripts', 'core-urls-cu.txt'), encoding='utf-8') if l.strip()}
PHONE = '+351 928 484 451'
PHONE_HREF = '+351928484451'
WA = 'https://wa.me/351928484451'
CNR = 'https://canalizador-norte-reparos.pt'
SAME_AS = [CNR, 'https://eletricista-norte-reparos.pt', 'https://eletricista-urgente.pt']

GA = '''<!-- GA4 — canalizador-urgente.pt G-65XLQV88LM -->
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('consent', 'default', {
  'ad_storage': 'denied', 'analytics_storage': 'denied', 'ad_user_data': 'denied',
  'ad_personalization': 'denied', 'functionality_storage': 'denied',
  'personalization_storage': 'denied', 'security_storage': 'granted',
  'wait_for_update': 500
});
gtag('js', new Date());
gtag('config', 'G-65XLQV88LM', {'send_page_view': true, 'anonymize_ip': true, 'cookie_flags': 'SameSite=None;Secure'});
window.trackTelClick = function(phone) { gtag('event', 'click_tel', {'event_category': 'conversion', 'event_label': phone, 'value': 1}); };
window.trackWhatsAppClick = function(source) { gtag('event', 'click_whatsapp', {'event_category': 'conversion', 'event_label': source, 'value': 1}); };
</script>'''

CSS = '''<style>
:root{--ink:#1d2b36;--muted:#5b6b78;--blue:#0a4d68;--accent:#1E5F8C;--soft:#f3f8fb;--line:#dce7ee;--red:#b03a2e}
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ink);background:#fff;line-height:1.65}
a{color:var(--accent)}.wrap{max-width:980px;margin:0 auto;padding:0 18px}
.site-header{background:var(--blue);color:#fff;padding:14px 0}.site-header .wrap{display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;color:#fff;text-decoration:none;font-weight:800;font-size:18px}.brand small{display:block;font-weight:500;font-size:12px;opacity:.9}
.header-actions{margin-left:auto;display:flex;gap:10px;flex-wrap:wrap}.btn{display:inline-block;padding:10px 16px;border-radius:999px;text-decoration:none;font-weight:800}
.btn-phone{background:#fff;color:var(--blue)}.btn-wa{background:#075e54;color:#fff}
.hero{padding:38px 0 24px;border-bottom:1px solid var(--line);background:linear-gradient(180deg,#f7fbfd,#fff)}
.kicker{margin:0 0 8px;color:var(--red);font-weight:800;text-transform:uppercase;letter-spacing:.04em;font-size:12px}
h1{font-size:clamp(28px,4vw,44px);line-height:1.15;margin:0 0 14px;color:var(--blue)}h1 span{display:block;font-size:.55em;color:var(--muted);font-weight:600;margin-top:6px}
.answer-first{font-size:18px;max-width:820px;margin:0 0 18px}.hero-actions{display:flex;gap:10px;flex-wrap:wrap}
.badges{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}.badge{background:#fff;border:1px solid var(--line);border-radius:999px;padding:6px 11px;font-size:13px;color:var(--muted)}
section{padding:30px 0;border-bottom:1px solid var(--line)}h2{color:var(--blue);font-size:26px;margin:0 0 12px}h3{margin:0 0 6px;font-size:17px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}.card{background:var(--soft);border:1px solid var(--line);border-radius:12px;padding:16px}.card p{margin:0;color:var(--muted);font-size:14px}
.table-wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:520px;font-size:15px}th,td{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left}th{background:var(--soft);color:var(--blue)}
.note{font-size:13px;color:var(--muted)}.callout{background:#fff8f0;border-left:4px solid #d68910;padding:14px 16px;border-radius:8px}
.faq details{border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin:8px 0;background:#fff}.faq summary{font-weight:800;cursor:pointer}.faq p{margin:8px 0 0;color:var(--muted)}
.freguesias-grid{list-style:none;padding:0;margin:0;columns:2;column-gap:28px}.freguesias-grid li{break-inside:avoid;padding:4px 0;border-bottom:1px dotted #e5edf2}
.cta{background:var(--blue);color:#fff;padding:28px;border-radius:14px;margin:26px 0;text-align:center}.cta h2{color:#fff;margin-bottom:8px}.cta p{margin:6px 0 16px;opacity:.95}
.footer{background:#14212b;color:#dbe6ee;padding:24px 0;font-size:13px}.footer a{color:#fff}.footer .wrap{display:flex;gap:16px;flex-wrap:wrap;justify-content:space-between}
@media(max-width:640px){.freguesias-grid{columns:1}.header-actions{width:100%}.btn{flex:1;text-align:center}}
</style>'''

PAGE = Template('''<!DOCTYPE html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>$title</title>
<meta name="description" content="$meta">
<meta name="robots" content="$robots">
<link rel="canonical" href="$canonical">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_PT">
<meta property="og:site_name" content="Norte Reparos">
<meta property="og:title" content="$h1 — Norte Reparos">
<meta property="og:description" content="$meta">
<meta property="og:url" content="$canonical">
<meta property="og:image" content="$base/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="$h1 — Norte Reparos">
<meta name="twitter:description" content="$meta">
<meta name="geo.position" content="$lat;$lon">
<meta name="geo.placename" content="$name, $concelho">
$ga
<link rel="icon" href="/favicon.ico">
<script type="application/ld+json">$jsonld_plumber</script>
<script type="application/ld+json">$jsonld_breadcrumb</script>
<script type="application/ld+json">$jsonld_faq</script>
<script type="application/ld+json">$jsonld_service</script>
$css
</head>
<body>
<header class="site-header"><div class="wrap">
<a class="brand" href="/">💧 <span>Norte Reparos<small>Canalizador urgente — Trás-os-Montes</small></span></a>
<div class="header-actions">
<a class="btn btn-phone" href="tel:$phone_href" onclick="trackTelClick('$phone_href')">📞 $phone</a>
<a class="btn btn-wa" href="$wa" onclick="trackWhatsAppClick('$slug')">💬 WhatsApp</a>
</div>
</div></header>

<main>
<div class="hero"><div class="wrap">
<p class="kicker">Urgência de canalização · $concelho</p>
<h1>Canalizador urgente em $name<span>$concelho, distrito de $district</span></h1>
<p class="answer-first">A Norte Reparos intervém em $name ($concelho). Linha humana 24h/24, 7 dias por semana, para fugas, entupimentos e falhas de água quente. Preço anunciado antes: 70 €/h + 30 € de deslocação em horário útil; 100 €/h + 50 € à noite, fins de semana e feriados, TTC. Orçamento escrito antes da intervenção.</p>
<div class="hero-actions">
<a class="btn btn-phone" href="tel:$phone_href" onclick="trackTelClick('$phone_href')">📞 Ligar agora</a>
<a class="btn btn-wa" href="$wa" onclick="trackWhatsAppClick('$slug')">💬 Pedir orçamento no WhatsApp</a>
</div>
<div class="badges"><span class="badge">Linha humana 24h/24</span><span class="badge">7 dias por semana</span><span class="badge">Preço anunciado antes</span><span class="badge">Orçamento escrito</span></div>
</div></div>

<div class="wrap">
<section>
<h2>O que resolvemos em $name</h2>
<div class="grid">
<div class="card"><h3>Fugas de água</h3><p>Localização e reparação de fugas visíveis em torneiras, autoclismos, tubagens e ligações. Quando a fuga é oculta, encaminhamos para a pesquisa de fuga não destrutiva da Norte Reparos no site irmão.</p></div>
<div class="card"><h3>Entupimentos</h3><p>Desentupimento de lavatórios, sanitas, bases de duche, pias de cozinha e caixas de esgoto, com confirmação do resultado antes de fechar a intervenção.</p></div>
<div class="card"><h3>Água quente</h3><p>Diagnóstico e reparação de esquentadores, termoacumuladores e torneiras misturadoras. Substituição de componentes quando a peça está disponível.</p></div>
<div class="card"><h3>Ruturas e reparações</h3><p>Reparação de ruturas em canalização interior e exterior, substituição de troços danificados e correção de ligações que provocam perdas de água.</p></div>
</div>
</section>

<section>
<h2>Preços em $name</h2>
<div class="table-wrap"><table>
<thead><tr><th>Período</th><th>Mão de obra</th><th>Deslocação</th></tr></thead>
<tbody>
<tr><td>Dias úteis, 09:00–18:00</td><td><strong>70 €/hora</strong></td><td>30 €</td></tr>
<tr><td>Noite, fins de semana e feriados</td><td><strong>100 €/hora</strong></td><td>50 €</td></tr>
</tbody></table></div>
<p class="note">Valores TTC. Cada hora começada é devida. A deslocação é devida quando é realizada. O orçamento é escrito antes da intervenção.</p>
</section>

<section>
<h2>Dados oficiais da freguesia</h2>
<div class="table-wrap"><table>
<tbody>
<tr><th>Concelho</th><td>$concelho</td></tr>
<tr><th>Distrito</th><td>$district</td></tr>
<tr><th>NUTS III</th><td>$nuts3</td></tr>
<tr><th>Área</th><td>$area km²</td></tr>
<tr><th>População (Censos 2021)</th><td>$pop</td></tr>
<tr><th>Alojamentos familiares (2021)</th><td>$dwell</td></tr>
<tr><th>Edifícios clássicos (2021)</th><td>$buildings</td></tr>
<tr><th>Código postal</th><td>$postal</td></tr>
<tr><th>Código INE</th><td>$ine</td></tr>
</tbody></table></div>
<p class="note">Fonte: geoapi.pt / CAOP 2021 e INE, Censos 2021. Dados publicados para identificar a freguesia; não substituem o diagnóstico no local.</p>
</section>

<section>
<h2>Cobertura e deslocação a $name</h2>
<p>$name situa-se no concelho de $concelho, distrito de $district. A disponibilidade é confirmada conforme a localização e a situação operacional; não anunciamos um tempo de chegada fixo.</p>
<p>Para pedir assistência, indique a localidade exata, o tipo de problema e, se possível, envie uma fotografia pelo WhatsApp. A confirmação da deslocação e do período tarifário é feita antes da intervenção.</p>
</section>

<section>
<h2>Pesquisa de fuga e relatório para a seguradora</h2>
<div class="callout"><p><strong>Esta intervenção é assegurada pela Norte Reparos no site irmão <a href="$cnr" rel="noopener">canalizador-norte-reparos.pt</a>.</strong> A pesquisa de fuga não destrutiva e o relatório para a seguradora exigem equipamento e método próprios; não são apresentados como serviço da canalização de urgência. Para uma fuga em $name, o primeiro contacto é a linha da CU; se o caso pedir pesquisa ou relatório, encaminhamos para a equipa da Norte Reparos.</p></div>
</section>

<section class="faq">
<h2>Perguntas frequentes — $name</h2>
<details><summary>Quanto custa um canalizador urgente em $name?</summary><p>Em horário útil (09:00–18:00), 70 €/hora de mão de obra mais 30 € de deslocação. À noite, aos fins de semana e feriados, 100 €/hora mais 50 €. Os valores são TTC; cada hora começada é devida; o orçamento é escrito antes da intervenção.</p></details>
<details><summary>Atendem de noite, fins de semana e feriados em $name?</summary><p>Sim. A linha é humana e está disponível 24 horas por dia, 7 dias por semana. À noite, aos fins de semana e feriados aplica-se a tarifa de 100 €/hora mais 50 € de deslocação.</p></details>
<details><summary>Quanto tempo demora a chegar a $name?</summary><p>Não anunciamos um tempo de chegada fixo. A disponibilidade é confirmada por telefone conforme a localização e a situação operacional.</p></details>
<details><summary>Fazem orçamento antes de intervir?</summary><p>Sim. O orçamento é escrito antes da intervenção, com a tarifa e a deslocação aplicáveis, para que o valor seja conhecido antes do trabalho começar.</p></details>
<details><summary>Fazem pesquisa de fuga e relatório para a seguradora?</summary><p>A pesquisa de fuga não destrutiva e o relatório para a seguradora são assegurados pela Norte Reparos no site irmão <a href="$cnr" rel="noopener">canalizador-norte-reparos.pt</a>. Para uma urgência em $name, o contacto é a linha da CU.</p></details>
<details><summary>Emitem fatura?</summary><p>Sim, com NIF. A fatura discrimina a mão de obra e a deslocação aplicáveis.</p></details>
</section>

<section>
<h2>Outras freguesias de $concelho</h2>
<p>O concelho de $concelho tem $count_other outras freguesias. Quando existe página própria, o nome está ligado; caso contrário, fica como referência textual.</p>
<ul class="freguesias-grid">$other_list</ul>
<p class="note">Lista oficial: geoapi.pt / CAOP 2021. As uniões de freguesias e os nomes homónimos não têm página própria nesta fase.</p>
</section>

<div class="cta"><h2>Precisa de canalizador em $name?</h2><p>Ligue ou envie uma mensagem. Indique a localidade e o problema para confirmarmos a disponibilidade e o período tarifário.</p><a class="btn btn-phone" href="tel:$phone_href" onclick="trackTelClick('$phone_href')">📞 $phone</a> <a class="btn btn-wa" href="$wa" onclick="trackWhatsAppClick('$slug')">💬 WhatsApp</a></div>
</div>
</main>

<footer class="footer"><div class="wrap"><div>© 2026 Norte Reparos — Canalizador urgente em Trás-os-Montes</div><div><a href="/">Início</a> · <a href="/concelhos/$concelho_slug">$concelho</a> · <a href="/zonas-deslocacao.html">Zonas</a> · <a href="/calculadora-de-preco.html">Calculadora</a></div></div></footer>
<script src="/call-tracking.js" defer></script>
{TAIL}</body>
</html>
''')


def pt_num(value, decimals=1):
    if value is None:
        return '—'
    s = f'{value:,.{decimals}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def json_dumps(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def main():
    data = json.load(open(DATA, encoding='utf-8'))
    rows = data['freguesias']
    invalid = [r for r in rows if any(
        marker in r['name']
        for marker in ('Casa do Povo', 'Sede da Junta', 'Junta de Freguesia')
    )]
    if invalid:
        raise SystemExit(
            'Faux noms de localité dans data/freguesias.json : '
            + ', '.join(r['name'] for r in invalid)
        )
    concelhos = [c for c in json.load(open(CONCELHOS, encoding='utf-8')) if c.get('indexable')]
    by_slug = {c['slug']: c for c in concelhos}

    existing = set()
    for f in os.listdir(ROOT):
        if f.startswith('canalizador-') and f.endswith('.html'):
            existing.add(f[len('canalizador-'):-5])
    dup = {k for k, v in Counter(r['slug'] for r in rows).items() if v > 1}
    generate = {r['slug'] for r in rows if r.get('generate')}

    # Un lien n'est posé que si la page existe (ou est générée) et n'est pas un homonyme.
    official = {r['slug'] for r in rows}
    linkable = ((existing & official) | generate) - dup

    # Vérifie les pages existantes dont le titre porte un concelho différent.
    wrong = set()
    for r in rows:
        if r['slug'] not in existing or r['slug'] in dup:
            continue
        path = os.path.join(ROOT, 'canalizador-%s.html' % r['slug'])
        text = open(path, encoding='utf-8').read()
        m = re.search(r'<title>[^<]*?\(([^)]+)\)', text)
        if m and m.group(1).strip().lower() != r['concelho'].lower():
            wrong.add(r['slug'])
    linkable -= wrong

    # 1. Pages freguesias.
    made = 0
    for r in rows:
        if not r.get('generate'):
            continue
        others = [x for x in rows if x['concelho'] == r['concelho'] and x['slug'] != r['slug']]
        other_list = ''.join(
            '<li><a href="/canalizador-%s">%s</a></li>' % (x['slug'], escape(x['name']))
            if x['slug'] in linkable else '<li>%s</li>' % escape(x['name'])
            for x in others
        )
        canonical = '%s/canalizador-%s' % (BASE, r['slug'])
        h1 = 'Canalizador urgente em %s' % r['name']
        title = 'Canalizador urgente em %s (%s) — 24h/7d | Norte Reparos' % (r['name'], r['concelho'])
        meta = ('Canalizador urgente em %s (%s): linha humana 24h/7d, fugas e entupimentos. '
                '70 €/h + 30 € dia; 100 €/h + 50 € noite, TTC. Orçamento escrito.' % (r['name'], r['concelho']))
        if len(meta) > 165:
            meta = meta[:162].rsplit(' ', 1)[0] + '.'

        plumber = {
            '@context': 'https://schema.org', '@type': 'Plumber',
            'name': 'Norte Reparos — Canalizador urgente em %s' % r['name'],
            'description': meta, 'telephone': PHONE, 'url': canonical,
            'address': {'@type': 'PostalAddress', 'addressRegion': 'Bragança', 'addressCountry': 'PT'},
            'areaServed': {'@type': 'AdministrativeArea', 'name': r['name'], 'containedInPlace': {'@type': 'AdministrativeArea', 'name': r['concelho']}},
            'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'], 'opens': '00:00', 'closes': '23:59'}],
            'priceRange': '€€', 'sameAs': SAME_AS,
        }
        breadcrumb = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': BASE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': r['concelho'], 'item': '%s/concelhos/%s' % (BASE, r['concelho_slug'])},
            {'@type': 'ListItem', 'position': 3, 'name': r['name'], 'item': canonical},
        ]}
        faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': 'Quanto custa um canalizador urgente em %s?' % r['name'], 'acceptedAnswer': {'@type': 'Answer', 'text': 'Em horário útil (09:00–18:00), 70 €/hora de mão de obra mais 30 € de deslocação. À noite, aos fins de semana e feriados, 100 €/hora mais 50 €. Valores TTC; cada hora começada é devida; orçamento escrito antes da intervenção.'}},
            {'@type': 'Question', 'name': 'Atendem de noite, fins de semana e feriados em %s?' % r['name'], 'acceptedAnswer': {'@type': 'Answer', 'text': 'Sim. A linha é humana e está disponível 24 horas por dia, 7 dias por semana. À noite, aos fins de semana e feriados aplica-se a tarifa de 100 €/hora mais 50 € de deslocação.'}},
            {'@type': 'Question', 'name': 'Quanto tempo demora a chegar a %s?' % r['name'], 'acceptedAnswer': {'@type': 'Answer', 'text': 'Não anunciamos um tempo de chegada fixo. A disponibilidade é confirmada por telefone conforme a localização e a situação operacional.'}},
            {'@type': 'Question', 'name': 'Fazem orçamento antes de intervir?', 'acceptedAnswer': {'@type': 'Answer', 'text': 'Sim. O orçamento é escrito antes da intervenção, com a tarifa e a deslocação aplicáveis.'}},
            {'@type': 'Question', 'name': 'Fazem pesquisa de fuga e relatório para a seguradora?', 'acceptedAnswer': {'@type': 'Answer', 'text': 'A pesquisa de fuga não destrutiva e o relatório para a seguradora são assegurados pela Norte Reparos no site irmão canalizador-norte-reparos.pt. Para uma urgência, o contacto é a linha da CU.'}},
            {'@type': 'Question', 'name': 'Emitem fatura?', 'acceptedAnswer': {'@type': 'Answer', 'text': 'Sim, com NIF. A fatura discrimina a mão de obra e a deslocação aplicáveis.'}},
        ]}
        service = {'@context': 'https://schema.org', '@type': 'Service', 'serviceType': 'Canalizador urgente',
                   'provider': {'@type': 'Plumber', 'name': 'Norte Reparos', 'telephone': PHONE},
                   'areaServed': {'@type': 'AdministrativeArea', 'name': r['name']},
                   'offers': {'@type': 'Offer', 'priceCurrency': 'EUR', 'description': '70 €/hora + 30 € de deslocação em horário útil; 100 €/hora + 50 € à noite, fins de semana e feriados, TTC.'}}

        html = PAGE.substitute(
            title=escape(title), h1=escape(h1), meta=escape(meta), canonical=canonical,
            robots='index,follow' if canonical.rstrip('/') in CORE else 'noindex, follow',
            name=escape(r['name']), concelho=escape(r['concelho']), concelho_slug=r['concelho_slug'],
            district=escape(r['district']), slug=r['slug'], base=BASE, phone=PHONE, phone_href=PHONE_HREF,
            wa=WA, cnr=CNR, km=pt_num(r['km']), area=pt_num(r.get('area_km2')), pop=pt_num(r.get('population_2021'), 0),
            dwell=pt_num(r.get('dwellings_2021'), 0), buildings=pt_num(r.get('buildings_2021'), 0),
            postal=escape(r.get('postal_code') or '—'), ine=escape(r.get('ine_code') or '—'),
            nuts3=escape(r.get('nuts3') or '—'), lat=r.get('lat') or '', lon=r.get('lon') or '',
            other_list=other_list, count_other=len(others), ga=GA, css=CSS,
            jsonld_plumber=json_dumps(plumber), jsonld_breadcrumb=json_dumps(breadcrumb),
            jsonld_faq=json_dumps(faq), jsonld_service=json_dumps(service),
        )
        path = os.path.join(ROOT, 'canalizador-%s.html' % r['slug'])
        old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if old != html:
            open(path, 'w', encoding='utf-8').write(html)
            made += 1

    # 2. Listes sur les pages concelho.
    updated = 0
    total_items = 0
    for c in concelhos:
        fregs = [x for x in rows if x['concelho'] == c['name']]
        total_items += len(fregs)
        items = ''.join(
            '<li><a href="/canalizador-%s">%s</a></li>' % (x['slug'], escape(x['name']))
            if x['slug'] in linkable else '<li>%s</li>' % escape(x['name'])
            for x in fregs
        )
        block = ('<!-- FREGUESIAS:START -->\n'
                 '<h2>Freguesias do concelho de %s</h2>\n'
                 '<p>O concelho de %s tem %d freguesias. A disponibilidade é confirmada conforme a localização e a situação operacional. Os nomes com ligação têm página própria; os restantes ficam como referência.</p>\n'
                 '<ul class="freguesias-grid" style="columns:2;column-gap:28px;list-style:none;padding:0">%s</ul>\n'
                 '<!-- FREGUESIAS:END -->\n' % (escape(c['name']), escape(c['name']), len(fregs), items))
        path = os.path.join(ROOT, 'concelhos', c['slug'] + '.html')
        if os.path.exists(os.path.join(ROOT, 'data', 'refonte', c['slug'] + '.md')):
            continue  # page held by gen_concelhos_refonte.py: it carries no freguesias block
        s = open(path, encoding='utf-8').read()
        if '<!-- FREGUESIAS:START -->' in s:
            s2 = re.sub(r'<!-- FREGUESIAS:START -->.*?<!-- FREGUESIAS:END -->\n?', block, s, flags=re.S)
        else:
            idx = s.find('<h2>Pre')
            if idx == -1:
                raise SystemExit('point insertion introuvable: ' + path)
            s2 = s[:idx] + block + s[idx:]
        if s2 != s:
            open(path, 'w', encoding='utf-8').write(s2)
            updated += 1

    # 3. Sitemaps.
    added = 0
    for sm in ('sitemap.xml', 'public/sitemap.xml'):
        path = os.path.join(ROOT, sm)
        s = open(path, encoding='utf-8').read()
        entries = []
        for r in rows:
            if not r.get('generate'):
                continue
            loc = '%s/canalizador-%s' % (BASE, r['slug'])
            if loc not in CORE:
                continue  # non-core pages are noindex and stay out of the sitemaps
            if '<loc>%s</loc>' % loc in s:
                continue
            entries.append('<url><loc>%s</loc><lastmod>2026-12-01</lastmod><priority>0.7</priority></url>\n' % loc)
        if entries:
            s = s.replace('</urlset>', ''.join(entries) + '</urlset>')
            open(path, 'w', encoding='utf-8').write(s)
            added += len(entries)

    print('pages écrites: %d ; concelhos modifiés: %d ; entrées sitemap: %d ; total freguesias listées: %d ; liens: %d' % (made, updated, added, total_items, len(linkable)))


if __name__ == '__main__':
    main()
