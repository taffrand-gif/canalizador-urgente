/**
 * Compteur d'appels first-party Norte — cu.
 * GET /r/telefone et /r/whatsapp : 302 vers le numéro, ligne comptée.
 * POST /api/r (beacon) : 204, ligne comptée.
 * Aucune donnée personnelle : date, site, type, chemin. Ni IP, ni user-agent, ni cookie.
 */
const { waitUntil } = require('@vercel/functions');

const SITE = 'cu';
const TEL = '+351928484451';
const WA = '351928484451';

async function record(row) {
  console.log(JSON.stringify({ evt: 'norte_contact', ...row }));
  const url = process.env.NORTE_COUNTER_URL;
  if (!url) return;
  try {
    await fetch(url, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(row),
      redirect: 'manual',
      signal: AbortSignal.timeout(8000)
    });
  } catch (e) {
    console.error('counter_post_failed', e && e.message);
  }
}

module.exports = async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method === 'POST') {
    let body = req.body;
    if (typeof body === 'string') { try { body = JSON.parse(body); } catch (e) { body = {}; } }
    if (!body || typeof body !== 'object') body = {};
    const kind = body.kind === 'wa' ? 'wa' : 'tel';
    const path = String(body.path || '').slice(0, 300);
    res.status(204).end();
    waitUntil(record({ ts: new Date().toISOString(), site: SITE, kind, path, src: 'beacon' }));
    return;
  }
  const kind = String((req.query && req.query.kind) || '') === 'wa' ? 'wa' : 'tel';
  let path = '';
  const ref = String(req.headers.referer || '');
  try { path = new URL(ref).pathname; } catch (e) {}
  if (req.query && req.query.path) path = String(req.query.path).slice(0, 300);
  const target = kind === 'wa'
    ? 'https://wa.me/' + WA + '?text=' + encodeURIComponent('Olá, preciso de um orçamento.')
    : 'tel:' + TEL;
  res.status(302);
  res.setHeader('Location', target);
  res.end();
  waitUntil(record({ ts: new Date().toISOString(), site: SITE, kind, path, src: 'redirect' }));
}
