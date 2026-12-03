#!/usr/bin/env node
// Vérifie l'instrumentation du compteur (cu) — liste figée au 2026-12-03.
import fs from 'node:fs';
const files = ["index.html", "blog/contador-agua-disparado.html", "canalizador-desentupimento-mogadouro.html", "blog/canalizacao-entupida-causas-solucoes.html", "concelhos/alijo.html", "blog/cano-rebentado.html", "blog/desentupir-ralo-chuveiro.html", "canalizador-canalizacao-nova-vila-real.html", "canalizador-esquentador-vila-flor.html", "canalizador-marco-de-canaveses.html", "canalizador-tarouca.html", "canalizador-urgente-sao-salvador.html", "canalizador-urgente-sardao.html", "canalizador-urgente-valenca-do-douro.html", "canalizador-vila-pouca-de-aguiar.html", "concelhos/chaves.html", "concelhos/montalegre.html", "concelhos/valpacos.html", "villages/mirandela-paradela.html"];
const TAG = '<script src="/counter.js" defer></script>';
let ok = 0, bad = [];
for (const f of files) {
  const h = fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8');
  const n = h.split(TAG).length - 1;
  if (n === 1) ok++; else bad.push(f + ' (' + n + ')');
}
const vj = JSON.parse(fs.readFileSync(new URL('../vercel.json', import.meta.url), 'utf8'));
const rw = vj.rewrites || [];
const hasTel = rw.some(r => r.source === '/r/telefone' && r.destination === '/api/r?kind=tel');
const hasWa = rw.some(r => r.source === '/r/whatsapp' && r.destination === '/api/r?kind=wa');
console.log('pages=' + files.length + ' injectées=' + ok + ' doublons=' + (files.length - ok) + ' rewrites=' + (hasTel && hasWa ? 'OK' : 'KO'));
if (bad.length || !hasTel || !hasWa) { console.error('KO', bad, hasTel, hasWa); process.exit(1); }
