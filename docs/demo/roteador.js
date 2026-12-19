// Roteador de modelos da OLB v2.3.0 (em desenvolvimento) · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
// Porta em JavaScript da decisão do roteador (classe do dado e os cinco passos), para a aba Roteador da demonstração no navegador.
// Só DECIDE. O navegador não chama modelo nenhum. Caso sintético. Sem expressão regular. Deve responder como o Python (teste de paridade).
(function (raiz) {
  'use strict';
  const ORDEM = { publico: 0, restrito: 1, pessoal: 2 };
  const BORDAS = '.,;:()<>[]"\'';
  const ehDigito = c => c >= '0' && c <= '9';
  const ehEspaco = c => ' \t\n\r\f\v\u00a0'.indexOf(c) >= 0;
  function cpfValido(d) {
    if (d.length !== 11) return false;
    if (Array.from(d).every(c => c === d[0])) return false;
    for (const n of [9, 10]) {
      let s = 0; for (let i = 0; i < n; i++) s += Number(d[i]) * (n + 1 - i);
      if (((s * 10) % 11) % 10 !== Number(d[n])) return false;
    }
    return true;
  }
  function trechosNumericos(texto) {
    const saida = []; let atual = [];
    for (const c of texto + ' ') {
      if (ehDigito(c) || ((c === '.' || c === '-') && atual.length)) atual.push(c);
      else { if (atual.length) { while (atual.length && (atual[atual.length - 1] === '.' || atual[atual.length - 1] === '-')) atual.pop(); saida.push(atual.filter(ehDigito).join('')); } atual = []; }
    }
    return saida;
  }
  function palavras(texto) {
    const saida = []; let atual = '';
    for (const c of texto) { if (ehEspaco(c)) { if (atual) { saida.push(atual); atual = ''; } } else atual += c; }
    if (atual) saida.push(atual);
    return saida;
  }
  function aparar(s, bordas) {
    let a = 0, b = s.length;
    while (a < b && bordas.indexOf(s[a]) >= 0) a++;
    while (b > a && bordas.indexOf(s[b - 1]) >= 0) b--;
    return s.slice(a, b);
  }
  function emailValido(t) {
    const partes = t.split('@'); if (partes.length !== 2) return false;
    const x = partes[0], y = partes[1];
    return x.length > 0 && y.indexOf('.') >= 0 && !y.startsWith('.') && !y.endsWith('.');
  }
  function chaveValida(t) { return t.length >= 30 && (t.startsWith('AIza') || t.startsWith('AQ.')); }
  const contemCpf = texto => trechosNumericos(texto).some(cpfValido);
  const contemEmail = texto => palavras(texto).some(p => emailValido(aparar(p, BORDAS)));
  function contemChave(texto) {
    return palavras(texto).some(p => {
      let t = aparar(p, BORDAS + '=');
      const k = t.lastIndexOf('='); if (k >= 0) t = aparar(t.slice(k + 1), BORDAS + '=');
      return chaveValida(t);
    });
  }
  function classificar(texto, declarada, padrao) {
    const base = (declarada in ORDEM) ? declarada : padrao;
    const detectada = []; if (contemCpf(texto)) detectada.push('cpf'); if (contemEmail(texto)) detectada.push('email');
    let classe = detectada.length ? 'pessoal' : base;
    if (ORDEM[base] > ORDEM[classe]) classe = base;
    return [classe, detectada];
  }
  function chaveCusto(m) {
    const preco = m.onde === 'local' ? 0.0 : (m.preco_mil_tokens === undefined ? null : m.preco_mil_tokens);
    return [preco === null ? 1 : 0, preco === null ? 0.0 : preco, m.onde === 'local' ? 0 : 1, m.id];
  }
  function compararChaves(a, b) { for (let i = 0; i < a.length; i++) { if (a[i] < b[i]) return -1; if (a[i] > b[i]) return 1; } return 0; }
  function decidir(P, texto, tarefa, declarada, saude) {
    tarefa = tarefa || 'geral'; saude = saude || {};
    const declaradaOuNulo = (declarada === undefined) ? null : declarada;
    const [classe, detectada] = classificar(texto, declaradaOuNulo, P.padrao_sem_declaracao || 'restrito');
    const todos = P.modelos; const passos = [];
    passos.push({ passo: 1, nome: 'classe do dado', classe: classe, detectado: detectada, declarada: declaradaOuNulo });
    const permitidos = P.regras_de_custodia[classe];
    const c2 = todos.filter(m => permitidos.indexOf(m.onde) >= 0);
    passos.push({ passo: 2, nome: 'custódia e exigências legais', antes: todos.map(m => m.id), depois: c2.map(m => m.id) });
    const c2t = c2.filter(m => m.tarefas.indexOf(tarefa) >= 0);
    const minimo = (P.qualidade_minima && P.qualidade_minima[tarefa] !== undefined) ? P.qualidade_minima[tarefa] : 0.0;
    const notas = {}; const c3 = [];
    for (const m of c2t) {
      const q = (m.qualidade && m.qualidade[tarefa] !== undefined) ? m.qualidade[tarefa] : null;
      notas[m.id] = q !== null ? q : 'nao_medida';
      if ((q === null && minimo <= 0) || (q !== null && q >= minimo)) c3.push(m);
    }
    passos.push({ passo: 3, nome: 'qualidade medida', tarefa: tarefa, antes: c2.map(m => m.id), aptos_para_tarefa: c2t.map(m => m.id), depois: c3.map(m => m.id), qualidade: notas });
    const c4 = c3.slice().sort((a, b) => compararChaves(chaveCusto(a), chaveCusto(b)));
    passos.push({ passo: 4, nome: 'custo e latência', ordem: c4.map(m => m.id) });
    const c5 = c4.filter(m => saude[m.id] === undefined ? true : saude[m.id]);
    passos.push({ passo: 5, nome: 'disponibilidade e reserva', fora_do_ar: c4.filter(m => !(saude[m.id] === undefined ? true : saude[m.id])).map(m => m.id), ordem_final: c5.map(m => m.id) });
    let motivo = null;
    if (!c5.length) motivo = !c2t.length ? 'custodia' : (!c3.length ? 'qualidade' : 'disponibilidade');
    return { classe: classe, tarefa: tarefa, escolhido: c5.length ? c5[0].id : null, reserva: c5.slice(1).map(m => m.id), sem_rota: !c5.length, motivo_sem_rota: motivo, passos: passos };
  }
  const api = { decidir: decidir, classificar: classificar, contemCpf: contemCpf, contemEmail: contemEmail, contemChave: contemChave };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else raiz.OLBRoteador = api;
})(typeof self !== 'undefined' ? self : this);
