// Roteador da OLB v2.3.0 (em desenvolvimento) · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
// Paridade: a decisão do roteador em JavaScript (aba Roteador no navegador) deve ser igual à do Python, em todas as combinações geradas.
const fs = require('fs'), path = require('path');
const R = require(path.join(__dirname, '..', 'roteador', 'roteador.js'));
const E = JSON.parse(fs.readFileSync(path.join(__dirname, 'esperado_roteador.json'), 'utf-8'));
const P = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'roteador', 'politica.json'), 'utf-8'));
if (P.versao_politica !== E.versao_politica) { console.log('FALHA: o esperado foi gerado para outra política (' + E.versao_politica + '). Rode tools/montar_aba_roteador.py.'); process.exit(1); }
const ordenar = x => Array.isArray(x) ? x.map(ordenar) : (x && typeof x === 'object') ? Object.fromEntries(Object.keys(x).sort().map(k => [k, ordenar(x[k])])) : x;
let falhas = 0, total = 0;
for (const v of E.variantes) {
  let f = 0;
  for (const c of v.chamadas) {
    total++; const js = R.decidir(v.politica, c.texto, c.tarefa, c.declarada, c.saude);
    const a = JSON.stringify(ordenar(js)), b = JSON.stringify(ordenar(c.decisao));
    if (a !== b) { f++; falhas++; if (f <= 3) console.log('FALHA', v.nome, JSON.stringify(c.texto), c.tarefa, c.declarada, JSON.stringify(c.saude), '\n  js:', a.slice(0, 260), '\n  py:', b.slice(0, 260)); }
  }
  console.log('  variante %s: %d decisões, %d falhas', v.nome, v.chamadas.length, f);
}
console.log('roteador: ' + total + ' decisões comparadas, ' + falhas + ' falhas'); process.exit(falhas ? 1 : 0);
