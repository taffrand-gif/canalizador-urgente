/* Compteur d'appels Norte — first-party, sans cookie, sans donnée personnelle.
   Écoute les clics sur les liens tel: et WhatsApp et envoie une ligne agrégée. */
(function () {
  if (window.__norteContactCounter) return;
  window.__norteContactCounter = true;
  var ENDPOINT = '/api/r';
  function send(kind) {
    var payload = JSON.stringify({ kind: kind, path: location.pathname });
    try {
      if (navigator.sendBeacon) {
        navigator.sendBeacon(ENDPOINT, new Blob([payload], { type: 'application/json' }));
      } else {
        fetch(ENDPOINT, { method: 'POST', body: payload, keepalive: true, headers: { 'content-type': 'application/json' } });
      }
    } catch (e) {}
  }
  document.addEventListener('click', function (event) {
    var el = event.target;
    while (el && el.tagName !== 'A') el = el.parentElement;
    if (!el || !el.getAttribute) return;
    var href = el.getAttribute('href') || '';
    if (/^tel:/i.test(href)) send('tel');
    else if (/(?:wa\.me|api\.whatsapp\.com)/i.test(href)) send('wa');
  }, true);
})();
