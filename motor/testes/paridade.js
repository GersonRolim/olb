// Motor da OLB v1.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
// Paridade: o adaptador JavaScript (demonstração no navegador) deve responder como o motor em Python.
const fs = require('fs'), path = require('path');
const { criarAdaptador } = require(path.join(__dirname, '..', 'adaptador.js'));
const D = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'docs', 'demo', 'dados.json'), 'utf-8'));
const E = JSON.parse(fs.readFileSync(path.join(__dirname, 'esperado.json'), 'utf-8'));
const api = criarAdaptador(D, { agora: () => '2026-10-22T12:00:00' });
let falhas = 0;
function igual(a, b, caminho, tol) {
  if (typeof a === 'number' && typeof b === 'number') {
    const ok = Math.abs(a - b) <= tol; if (!ok) dif(caminho, a, b); return ok;
  }
  if (a === null || b === null || typeof a !== 'object' || typeof b !== 'object') { if (a !== b) { dif(caminho, a, b); return false; } return true; }
  if (Array.isArray(a) !== Array.isArray(b)) { dif(caminho, a, b); return false; }
  const ka = Object.keys(a).filter(k => a[k] !== undefined), kb = Object.keys(b);
  if (!Array.isArray(a)) { for (const k of kb) if (!ka.includes(k)) { dif(caminho + '.' + k, '(ausente)', b[k]); return false; } for (const k of ka) if (!kb.includes(k)) { dif(caminho + '.' + k, a[k], '(ausente)'); return false; } }
  else if (a.length !== b.length) { dif(caminho + '.length', a.length, b.length); return false; }
  let ok = true; for (const k of kb) ok = igual(a[k], b[k], caminho + '.' + k, k === 'score' ? 0.0011 : tol) && ok;
  return ok;
}
function dif(c, a, b) { if (falhas < 12) console.log('  diferença em', c, '\n    js:', JSON.stringify(a), '\n    py:', JSON.stringify(b)); }
function limpar(rota, resp) {
  const r = JSON.parse(JSON.stringify(resp)); delete r.__status;
  if (rota === '/api/regras') { delete r.resumo; delete r.origem; }
  if (rota === '/api/estado') { delete r.regras; }
  return r;
}
(async () => {
  let n = 0;
  for (const c of E.chamadas) {
    const o = { method: c.metodo, body: c.corpo ? JSON.stringify(c.corpo) : undefined };
    const js = await api(c.url, o); const status = js.__status || 200;
    const rota = c.url.split('?')[0];
    const ok = status === c.status && igual(limpar(rota, js), limpar(rota, c.resposta), rota, 1e-9);
    n++; if (!ok) { falhas++; console.log('FALHA', c.metodo, c.url); } else console.log('ok    ', c.metodo, c.url.slice(0, 90));
  }
  for (const [t, v] of Object.entries(E.vetores)) {
    const w = api.embutir(t); const ok = w.length === v.length && w.every((x, i) => Math.abs(x - v[i]) < 2e-6);
    n++; if (!ok) { falhas++; console.log('FALHA vetor', JSON.stringify(t)); } else console.log('ok     vetor', JSON.stringify(t));
  }
  console.log('\n' + n + ' comparações, ' + falhas + ' falhas');
  process.exit(falhas ? 1 : 0);
})();
