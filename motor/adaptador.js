// Motor da OLB v1.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
// Adaptador local: as rotas da API do motor, portadas para JavaScript, para a demonstração que roda inteira no navegador.
// Lê dados.json (caso sintético já calculado) e responde como o servidor. Sem servidor, sem rede, sem expressão regular.
// O que depende só do conhecimento vem da execução antecipada das regras (D.regras). O que depende da data ou da pergunta
// é decidido aqui, na consulta, comparando a data com datas já materializadas.
(function (raiz) {
  'use strict';
  const DIM = 512;
  const OLBV = 'https://w3id.org/olb/vocab#';

  function criarAdaptador(D, opcoes) {
    opcoes = opcoes || {};
    const T = D.tabelas;
    const AVISO = D.aviso;
    const DATA_PADRAO = D.data_padrao;
    const norma = Object.fromEntries(T.norma.map(n => [n.id, n]));
    const disp = Object.fromEntries(T.dispositivo.map(d => [d.id, d]));
    const versoes = T.versao;
    const versaoPorId = Object.fromEntries(versoes.map(v => [v.id, v]));
    const decJud = Object.fromEntries(T.decisao_judicial.map(j => [j.id, j]));
    const relacoes = T.relacao.map(r => Object.assign({}, r));
    let humanas = T.decisao_humana.map(h => Object.assign({}, h));
    const agora = opcoes.agora || (() => {
      const d = new Date(), p = n => String(n).padStart(2, '0');
      return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + 'T' + p(d.getHours()) + ':' + p(d.getMinutes()) + ':' + p(d.getSeconds());
    });

    // ------------------------------------------------------------------ utilidades sem expressão regular
    const ESPACOS = ' \t\n\r\f\v ';
    function dividirEspacos(t) {
      const out = []; let atual = '';
      for (const c of t) {
        if (ESPACOS.indexOf(c) >= 0) { if (atual) { out.push(atual); atual = ''; } } else atual += c;
      }
      if (atual) out.push(atual);
      return out;
    }
    const ehDigito = c => c >= '0' && c <= '9';
    const soDigitos = s => s.length > 0 && Array.from(s).every(ehDigito);
    function lstrip(s, chars) { let i = 0; while (i < s.length && chars.indexOf(s[i]) >= 0) i++; return s.slice(i); }
    function stripChars(s, chars) { let i = 0, j = s.length; while (i < j && chars.indexOf(s[i]) >= 0) i++; while (j > i && chars.indexOf(s[j - 1]) >= 0) j--; return s.slice(i, j); }
    const antesDe = (s, sep) => { const i = s.indexOf(sep); return i < 0 ? s : s.slice(0, i); };
    async function sha384(t) {
      const b = await raiz.crypto.subtle.digest('SHA-384', new TextEncoder().encode(t));
      return Array.from(new Uint8Array(b)).map(x => x.toString(16).padStart(2, '0')).join('');
    }

    // ------------------------------------------------------------------ embedder determinístico (mesmo do servidor)
    function dobra(t) {
      const s = t.toLowerCase().normalize('NFD'); let o = '';
      for (const c of s) { const k = c.codePointAt(0); if (!(k >= 0x300 && k <= 0x36f)) o += c; }
      return o;
    }
    function fnv(s) {
      let h = 2166136261;
      for (const c of new TextEncoder().encode(s)) h = Math.imul(h ^ c, 16777619) >>> 0;
      return h >>> 0;
    }
    function embutir(texto) {
      const t = ' ' + dobra(texto) + ' '; const v = new Float32Array(DIM);
      const soma = (tok, peso) => { const h = fnv(tok); v[h % DIM] += peso * (((h >>> 16) & 1) ? 1 : -1); };
      const pts = Array.from(t);
      for (const n of [3, 4]) for (let i = 0; i + n <= pts.length; i++) soma(pts.slice(i, i + n).join(''), 1.0);
      for (const p of dividirEspacos(t)) soma('#' + p, 2.0);
      let nn = 0; for (let i = 0; i < DIM; i++) nn += v[i] * v[i];
      nn = Math.sqrt(nn);
      return nn ? Array.from(v, x => x / nn) : Array.from(v);
    }
    const ids = Object.keys(D.vetores);
    const matriz = ids.map(i => D.vetores[i]);

    // ------------------------------------------------------------------ rótulos
    function romano(n) {
      const t = [[10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']]; let s = '';
      for (const [v, r] of t) while (n >= v) { s += r; n -= v; }
      return s;
    }
    function rotuloDisp(did) {
      const d = disp[did]; if (!d) return did;
      const nome = antesDe(norma[d.norma_id].rotulo, ' ('); const partes = [];
      for (const seg of d.id_fragmento.split('_')) {
        if (seg.startsWith('art')) { const r = seg.slice(3); partes.push('art. ' + r + ((soDigitos(r) && parseInt(r, 10) < 10) ? 'º' : '')); }
        else if (seg === 'par1u') partes.push('parágrafo único');
        else if (seg.startsWith('par')) partes.push('§ ' + seg.slice(3) + 'º');
        else if (seg.startsWith('inc')) partes.push('inciso ' + romano(parseInt(seg.slice(3), 10)));
        else if (seg.startsWith('ali')) partes.push('alínea ' + String.fromCharCode(96 + parseInt(seg.slice(3), 10)));
        else if (seg.startsWith('ite')) partes.push('item ' + seg.slice(3));
      }
      return nome + ', ' + partes.join(', ');
    }
    function normaRot(nid) { const n = norma[nid.split('#')[0]]; return n ? antesDe(n.rotulo, ' (') : nid; }
    function versaoEm(did, data) {
      return versoes.find(v => v.dispositivo_id === did && v.inicio_vigencia <= data && (v.fim_vigencia === null || v.fim_vigencia > data)) || null;
    }
    function liga(r) {
      const o = (r.origem_id.indexOf(':') >= 0 && r.origem_id.indexOf('#') < 0) ? rotuloDisp(r.origem_id) : normaRot(r.origem_id);
      const d = (r.destino_id.indexOf(':') >= 0 && r.destino_id.indexOf('#') < 0) ? rotuloDisp(r.destino_id) : normaRot(r.destino_id);
      return { id: r.id, tipo: r.tipo, origem: o, destino: d, estado: r.estado, camada: r.camada, fundamento: r.fundamento, inicio_efeito: r.inicio_efeito, evidencia: r.evidencia };
    }

    // ------------------------------------------------------------------ execução antecipada: o que a consulta lê
    const R = D.regras;
    function r82(relacaoId, data) {
      const a = R.r82.find(x => x.relacao === relacaoId);
      return !!(a && a.superada_a_partir_de !== null && a.superada_a_partir_de <= data);
    }
    function vigenteMaterializado(did, data) {
      for (const v of (R.linha_do_tempo[did] || [])) if (v.inicio <= data && (v.fim === null || v.fim > data)) return v.versao;
      return null;
    }

    // ------------------------------------------------------------------ busca de seis saltos
    async function buscar(consulta, data, k) {
      const passos = [];
      const q = embutir(consulta);
      const s = matriz.map(l => { let x = 0; for (let i = 0; i < DIM; i++) x += l[i] * q[i]; return x; });
      const ordem = Array.from(s.keys()).sort((a, b) => s[a] - s[b]).reverse().slice(0, Math.max(k * 2, 8));
      const cand = ordem.map(i => [ids[i], s[i]]);
      const arred = x => Math.round(x * 1000) / 1000;
      passos.push({ n: 1, banco: 'vetor', operacao: 'similaridade de cosseno com todas as versões indexadas', entrada: consulta,
        saida: cand.length + ' candidatas; a melhor tem ' + cand[0][1].toFixed(2), itens: cand.slice(0, k).map(c => ({ id: c[0], score: arred(c[1]) })) });
      const vig = [], fora = [];
      for (const [vid, sc] of cand) {
        const [i, f] = D.grafo_vigencia[vid];
        ((i <= data && (f === null || f > data)) ? vig : fora).push([vid, sc, i, f]);
      }
      passos.push({ n: 2, banco: 'grafo', operacao: 'filtro de vigência na data ' + data + ' (inicioVigencia <= data < fimVigencia)', entrada: cand.length + ' candidatas',
        saida: vig.length + ' vigentes; ' + fora.length + ' descartadas por redação fora de vigência',
        itens: fora.slice(0, k).map(([v, sc, i, f]) => ({ id: v, situacao: 'descartada', motivo: 'vigência ' + i + ' a ' + (f || 'em aberto') })) });
      const vv = vig.slice(0, k);
      const ligas = {}; let nLig = 0;
      for (const [vid] of vv) {
        const did = versaoPorId[vid].dispositivo_id;
        const rels = relacoes.filter(r => (r.destino_id === did || r.origem_id === did) && ['altera', 'referencia', 'regulamenta'].includes(r.tipo));
        ligas[vid] = rels; nLig += rels.length;
      }
      passos.push({ n: 3, banco: 'grafo', operacao: 'relações de alteração, remissão e regulamentação dos dispositivos', entrada: vv.length + ' versões vigentes', saida: nLig + ' relações encontradas', itens: [] });
      const extra = {}; let nExt = 0;
      for (const [vid] of vv) {
        const did = versaoPorId[vid].dispositivo_id; const nid = disp[did].norma_id;
        const rs = relacoes.filter(r => (r.destino_id === did || r.destino_id === nid) && ['regulamenta', 'conflita_com'].includes(r.tipo));
        extra[vid] = rs; nExt += rs.length;
      }
      passos.push({ n: 4, banco: 'grafo', operacao: 'segue para o regulamento e para conflitos propostos', entrada: 'dispositivos dos resultados', saida: nExt + ' relações (propostas ficam marcadas)', itens: [] });
      const dec = {}; let nDec = 0, nAlerta = 0;
      for (const [vid] of vv) {
        const did = versaoPorId[vid].dispositivo_id; const lst = [];
        for (const r of relacoes.filter(r => r.destino_id === did && ['interpreta', 'aplica'].includes(r.tipo))) {
          const j = decJud[r.origem_id]; const vi = r.versao_interpretada_id ? versaoPorId[r.versao_interpretada_id] : null;
          const superada = r82(r.id, data);
          lst.push({ decisao: j, relacao: r, superada, alerta: superada ? ('R82. A decisão interpretou a redação vigente de ' + vi.inicio_vigencia + ' a ' + vi.fim_vigencia + '; hoje vale outra redação.') : null });
          nDec++; if (superada) nAlerta++;
        }
        dec[vid] = lst;
      }
      passos.push({ n: 5, banco: 'grafo', operacao: 'decisões que interpretam o dispositivo, com o alerta R82 lido da execução antecipada das regras', entrada: 'dispositivos dos resultados', saida: nDec + ' decisões; ' + nAlerta + ' com alerta R82', itens: [] });
      const res = []; let ok = 0;
      for (const [vid, sc] of vv) {
        const v = versaoPorId[vid]; const hok = (await sha384(v.texto)) === v.hash_texto; if (hok) ok++;
        res.push({ versao_id: vid, dispositivo_id: v.dispositivo_id, rotulo: rotuloDisp(v.dispositivo_id), texto: v.texto, score: arred(sc),
          vigencia: { inicio: v.inicio_vigencia, fim: v.fim_vigencia }, hash: v.hash_texto.slice(0, 16), hash_confere: hok,
          ligacoes: ligas[vid].map(liga), regulamento: extra[vid].map(liga),
          decisoes: dec[vid].map(d => ({ rotulo: d.decisao.rotulo, identificador: d.decisao.identificador, forca: d.decisao.forca, tese: d.decisao.tese, estado_relacao: d.relacao.estado, alerta: d.alerta })) });
      }
      passos.push({ n: 6, banco: 'relacional', operacao: 'texto literal e conferência do hash SHA-384 de cada resposta', entrada: res.length + ' respostas', saida: ok + ' de ' + res.length + ' hashes conferem', itens: [] });
      return { consulta, data, passos, resultados: res, aviso: AVISO };
    }

    // ------------------------------------------------------------------ citador
    function norm(t) { return dividirEspacos(stripChars(t.split('“').join('"').split('”').join('"').trim(), '"')).join(' '); }
    function entreAspas(t) {
      const out = []; const abre = { '“': '”', '"': '"' }; let i = 0;
      while (i < t.length) {
        if (abre[t[i]] !== undefined) { const f = t.indexOf(abre[t[i]], i + 1); if (f > 0) { out.push(t.slice(i + 1, f)); i = f; } }
        i++;
      }
      return out;
    }
    function normasCitadas(t) {
      const out = [];
      for (const nome of ['Lei', 'Decreto']) {
        let i = 0;
        for (;;) {
          i = t.indexOf(nome + ' nº ', i); if (i < 0) break;
          const j = i + (nome + ' nº ').length; let k = j;
          while (k < t.length && (ehDigito(t[k]) || t[k] === '.')) k++;
          let num = t.slice(j, k); while (num.endsWith('.')) num = num.slice(0, -1);
          if (num) out.push([nome, num]);
          i = k;
        }
      }
      return out;
    }
    function remissoes(t) {
      const out = []; let i = 0;
      for (;;) {
        i = t.indexOf('art. ', i); if (i < 0) break;
        const j = i + 5; let k = j; while (k < t.length && ehDigito(t[k])) k++;
        if (k > j) { const resto = lstrip(lstrip(t.slice(k), 'ºo '), ' \t\n'); out.push([t.slice(j, k), !(resto.startsWith('da ') || resto.startsWith('do '))]); }
        i = k;
      }
      return out;
    }
    function citador(texto, data) {
      const achados = []; const trechos = entreAspas(texto);
      for (const [nome, numero] of normasCitadas(texto)) {
        const nid = (nome.startsWith('Lei') ? 'L' : 'D') + numero.split('.').join('');
        if (!norma[nid]) { achados.push({ tipo: 'dispositivo', citacao: nome + ' nº ' + numero, situacao: 'não localizada', detalhe: 'a norma não está na base' }); continue; }
        const arts = remissoes(texto).map(x => x[0]);
        for (const a of arts.slice(0, 1)) {
          const did = nid + ':art' + a;
          if (!disp[did]) { achados.push({ tipo: 'dispositivo', citacao: 'art. ' + a + ' da ' + nome + ' nº ' + numero, situacao: 'não localizado', detalhe: 'dispositivo inexistente' }); continue; }
          const vig = versaoEm(did, data);
          for (const tr of (trechos.length ? trechos : [null])) {
            const item = { tipo: 'dispositivo', citacao: rotuloDisp(did), trecho_citado: tr, data };
            if (tr === null) Object.assign(item, { situacao: 'sem trecho', detalhe: 'a citação não traz texto para conferir; texto vigente: ' + (vig ? vig.texto : '(nenhuma versão vigente)') });
            else if (vig && norm(tr) === norm(vig.texto)) Object.assign(item, { situacao: 'confere', detalhe: 'texto literal da redação vigente em ' + data });
            else {
              const o = versoes.find(v => v.dispositivo_id === did && norm(tr) === norm(v.texto));
              if (o) Object.assign(item, { situacao: 'redação superada', detalhe: 'o trecho é literal da redação de ' + o.inicio_vigencia + ' a ' + (o.fim_vigencia || 'em aberto') + '; em ' + data + ' vale: "' + (vig ? vig.texto : '(nenhuma)') + '"' });
              else Object.assign(item, { situacao: 'não confere', detalhe: 'o trecho não é literal de nenhuma redação conhecida; texto vigente em ' + data + ': "' + (vig ? vig.texto : '(nenhuma)') + '"' });
            }
            achados.push(item);
          }
        }
      }
      for (const j of T.decisao_judicial) {
        if (texto.indexOf(antesDe(j.identificador, ',')) >= 0 || texto.indexOf(antesDe(j.rotulo, ' (')) >= 0) {
          const rels = relacoes.filter(r => r.origem_id === j.id || r.destino_id === j.id); const notas = [];
          for (const r of rels) {
            if (r.tipo === 'interpreta') {
              const vi = r.versao_interpretada_id ? versaoPorId[r.versao_interpretada_id] : null;
              if (vi && vi.fim_vigencia && vi.fim_vigencia <= data) notas.push('R82: interpretou a redação de ' + vi.inicio_vigencia + ' a ' + vi.fim_vigencia + ', já superada em ' + data);
            } else if (r.tipo === 'supera' || r.tipo === 'distingue') {
              const lado = (r.tipo === 'supera' && r.destino_id === j.id) ? 'superada por' : (r.destino_id === j.id ? 'distinguida por' : (r.tipo === 'supera' ? 'supera' : 'distingue'));
              const outro = r.destino_id === j.id ? r.origem_id : r.destino_id;
              notas.push('proposta de IA (' + r.estado + ', confiança ' + (r.confianca || 0).toFixed(2) + '), à espera de decisão humana: ' + lado + ' ' + outro);
            }
          }
          achados.push({ tipo: 'decisão', citacao: j.identificador, situacao: 'localizada', forca: j.forca, detalhe: notas.length ? notas.join('; ') : 'sem alertas', alerta: notas.some(n => n.startsWith('R82')) });
        }
      }
      return { achados, aviso: AVISO };
    }

    // ------------------------------------------------------------------ precedentes
    function precedentes(data) {
      const out = [];
      const ordenadas = T.decisao_judicial.map((j, i) => [j, i]).sort((a, b) => (a[0].data_julgamento < b[0].data_julgamento ? -1 : a[0].data_julgamento > b[0].data_julgamento ? 1 : a[1] - b[1])).map(x => x[0]);
      for (const j of ordenadas) {
        const item = { id: j.id, rotulo: j.rotulo, identificador: j.identificador, data_julgamento: j.data_julgamento, forca: j.forca, fundamento_forca: j.fundamento_forca, tese: j.tese, ementa: j.ementa, interpreta: [], relacoes_entre_decisoes: [] };
        for (const r of relacoes.filter(r => (r.origem_id === j.id || r.destino_id === j.id) && ['interpreta', 'aplica', 'supera', 'distingue'].includes(r.tipo))) {
          if (r.tipo === 'interpreta' || r.tipo === 'aplica') {
            const vi = r.versao_interpretada_id ? versaoPorId[r.versao_interpretada_id] : null; const atual = versaoEm(r.destino_id, data);
            const sup = !!(vi && vi.fim_vigencia && vi.fim_vigencia <= data);
            item.interpreta.push({ dispositivo: rotuloDisp(r.destino_id), redacao_interpretada: vi ? vi.texto : null, vigencia_interpretada: vi ? [vi.inicio_vigencia, vi.fim_vigencia] : null, redacao_atual: atual ? atual.texto : null, superada: sup, alerta: sup ? 'R82' : null });
          } else {
            const outro = r.origem_id === j.id ? r.destino_id : r.origem_id;
            const sentido = r.origem_id === j.id ? ('esta decisão ' + (r.tipo === 'supera' ? 'supera' : 'distingue')) : ('é ' + (r.tipo === 'supera' ? 'superada' : 'distinguida') + ' por');
            item.relacoes_entre_decisoes.push({ id: r.id, tipo: r.tipo, sentido, outra: outro, estado: r.estado, confianca: r.confianca, evidencia: r.evidencia });
          }
        }
        out.push(item);
      }
      return { data, decisoes: out, aviso: AVISO };
    }

    // ------------------------------------------------------------------ fila de revisão (simulação em memória)
    function fila() {
      const decididas = new Set(humanas.map(h => h.relacao_id));
      return relacoes.filter(r => r.estado === 'proposta' && !decididas.has(r.id)).map(r => Object.assign(liga(r), { confianca: r.confianca }));
    }
    async function hashDecisao(autor, cargo, dataHora, justificativa, resultado, anterior) {
      return sha384([autor, cargo, dataHora, justificativa, OLBV + resultado, anterior].join('|'));
    }
    async function verificarCadeia() {
      let ant = '', n = 0;
      for (const d of humanas) {
        const h = await hashDecisao(d.autor, d.cargo, d.data_hora, d.justificativa, d.resultado, ant);
        if (d.hash_anterior !== ant || d.hash_decisao !== h) return { integra: false, rompida_em: d.id };
        ant = h; n++;
      }
      return { integra: true, elos: n };
    }
    async function decidir(j) {
      const erro = m => ({ __status: 422, erro: m });
      if (!j.justificativa || !j.justificativa.trim()) return erro('a justificativa é obrigatória');
      if (!['aprovada', 'rejeitada'].includes(j.resultado)) return erro('resultado inválido');
      const r = relacoes.find(x => x.id === j.relacao_id);
      if (!r || r.estado !== 'proposta') return erro('só se decide sobre relação em estado proposta');
      const ant = humanas.length ? humanas[humanas.length - 1].hash_decisao : '';
      const dh = agora(); const h = await hashDecisao(j.autor, j.cargo, dh, j.justificativa, j.resultado, ant);
      humanas.push({ id: humanas.length + 1, relacao_id: j.relacao_id, autor: j.autor, cargo: j.cargo, data_hora: dh, justificativa: j.justificativa, resultado: j.resultado, hash_anterior: ant, hash_decisao: h });
      if (j.resultado === 'aprovada') r.estado = 'canonica';
      return { hash: h, anterior: ant };
    }

    // ------------------------------------------------------------------ painel e regras
    async function estado() {
      const p = JSON.parse(JSON.stringify(D.painel));
      p.relacional.decisoes_humanas = humanas.length;
      const c = await verificarCadeia();
      for (const v of p.verificacoes) if (v.teste.startsWith('cadeia')) { v.obtido = c.integra ? 'íntegra' : 'rompida'; v.ok = c.integra; }
      p.regras.origem_da_validacao = 'antecipada';
      return p;
    }
    function resumoRegras() {
      return { atualizada: true, gerado_em: R.gerado_em, motivo: R.motivo, impressao_digital: R.impressao_digital.slice(0, 16), regras_declaradas: R.validacao.regras_declaradas, violacoes: R.validacao.violacoes,
        custo_execucao_antecipada_ms: R.custo_ms.total, custo_conferir_atualidade_ms: 0, eventos: [] };
    }

    // ------------------------------------------------------------------ roteador
    const roteador = async function (url, o) {
      o = o || {}; const metodo = (o.method || 'GET').toUpperCase();
      const i = url.indexOf('?'); const caminho = i < 0 ? url : url.slice(0, i);
      const ps = new URLSearchParams(i < 0 ? '' : url.slice(i + 1));
      const corpo = o.body ? JSON.parse(o.body) : {};
      if (caminho === '/api/buscar') {
        const q = (ps.get('q') || '').trim(); if (!q) return { __status: 400, erro: 'informe a consulta (q)' };
        return buscar(q, ps.get('data') || DATA_PADRAO, parseInt(ps.get('k') || '5', 10));
      }
      if (caminho.startsWith('/api/dispositivo/')) {
        const did = decodeURIComponent(caminho.slice('/api/dispositivo/'.length)); const data = ps.get('data') || DATA_PADRAO; const v = versaoEm(did, data);
        const hist = versoes.filter(x => x.dispositivo_id === did).sort((a, b) => (a.inicio_vigencia < b.inicio_vigencia ? -1 : a.inicio_vigencia > b.inicio_vigencia ? 1 : 0))
          .map(x => ({ inicio_vigencia: x.inicio_vigencia, fim_vigencia: x.fim_vigencia, texto: x.texto, hash: x.hash_texto.slice(0, 16), origem: x.origem }));
        if (!hist.length) return { __status: 404, erro: 'dispositivo não encontrado' };
        return { id: did, rotulo: rotuloDisp(did), data, vigente: v, historico: hist, aviso: AVISO };
      }
      if (caminho === '/api/citador' && metodo === 'POST') return citador(corpo.texto || '', corpo.data || DATA_PADRAO);
      if (caminho === '/api/precedentes') return precedentes(ps.get('data') || DATA_PADRAO);
      if (caminho === '/api/fila') return { pendentes: fila(), historico: humanas, cadeia: await verificarCadeia() };
      if (caminho === '/api/decidir' && metodo === 'POST') return decidir(corpo);
      if (caminho === '/api/estado') return estado();
      if (caminho === '/api/regras') return { origem: 'antecipada', resumo: resumoRegras(), por_regra: R.validacao.por_regra, avisos: R.validacao.avisos, violacoes: R.validacao.violacoes };
      if (caminho === '/api/regras/vigente') {
        const did = ps.get('did') || ''; const data = ps.get('data') || DATA_PADRAO; const vid = vigenteMaterializado(did, data);
        if (!vid) return { did, data, versao: null, origem: 'antecipada' };
        const v = versaoPorId[vid];
        return { did, data, versao: vid, texto: v.texto, inicio: v.inicio_vigencia, fim: v.fim_vigencia, origem: 'antecipada' };
      }
      if (caminho === '/api/regras/reexecutar') return { indisponivel: 'O navegador não executa o SHACL. Nesta demonstração as regras vêm da execução antecipada, materializada no pacote com a impressão digital das entradas. Para reexecutá-las, rode o motor (python3 api.py).' };
      return { __status: 404, erro: 'rota não encontrada' };
    };
    roteador.embutir = embutir;
    return roteador;
  }

  if (typeof module !== 'undefined' && module.exports) module.exports = { criarAdaptador };
  if (typeof document !== 'undefined') {
    const pronto = fetch('dados.json').then(r => r.json()).then(D => criarAdaptador(D));
    raiz.OLB_LOCAL = (u, o) => pronto.then(f => f(u, o));
  }
})(typeof window !== 'undefined' ? window : globalThis);
