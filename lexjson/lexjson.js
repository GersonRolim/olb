// OLB v2.0.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
// Conversores entre o LexJson e o XML do LexML, nos dois sentidos, e camada semântica da OLB sobre o LexJson.
// Porta para JavaScript de conversor.py e camada_semantica.py, com a mesma saída byte a byte.
// Roda no navegador (window.OLBLexJson) e no Node (module.exports). Sem servidor, sem rede, sem expressão regular.
// O LexJson é o formato em JSON da Secretaria Especial para Assuntos Jurídicos (SAJ), da Casa Civil da Presidência
// da República. O mérito do formato é da SAJ. Estes conversores são da obra, escritos a partir dos exemplos
// consultados (esquema 1.0), e não são oficiais.
(function (raiz) {
  'use strict';
  const NS = 'http://www.lexml.gov.br/1.0';
  const XL = 'http://www.w3.org/1999/xlink';
  const NS_PROP = 'urn:olb:lexjson';
  const FONTE_PROP = 'urn:olb:lexjson';
  const HIER = { part: 'Parte', book: 'Livro', title: 'Titulo', subtitle: 'Subtitulo', chapter: 'Capitulo', section: 'Secao', subsection: 'Subsecao' };
  const DISP = { paragraph: 'Paragrafo', inciso: 'Inciso', alinea: 'Alinea', item: 'Item', penalty: 'Pena' };
  const INLINE_IDA = { strong: 'b', emphasis: 'i', superscript: 'sup' };
  const SITUACOES = ['revogado', 'superado', 'suspenso', 'vetado', 'omissis'];
  const inverte = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [v, k]));
  const HIER_VOLTA = inverte(HIER), DISP_VOLTA = inverte(DISP), INLINE_VOLTA = inverte(INLINE_IDA);
  const tem = (o, k) => Object.prototype.hasOwnProperty.call(o, k);

  // ------------------------------------------------------------------ JSON igual ao do Python (sort_keys, ensure_ascii=False)
  function jsonPy(v) {
    if (v === null || v === undefined) return 'null';
    if (v === true) return 'true';
    if (v === false) return 'false';
    if (typeof v === 'number') return String(v);
    if (typeof v === 'string') return JSON.stringify(v);
    if (Array.isArray(v)) return '[' + v.map(jsonPy).join(', ') + ']';
    const ks = Object.keys(v).sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
    return '{' + ks.map(k => JSON.stringify(k) + ': ' + jsonPy(v[k])).join(', ') + '}';
  }
  function igual(a, b) { return jsonPy(a) === jsonPy(b); }

  // ------------------------------------------------------------------ árvore XML mínima (como a do lxml)
  function el(ns, local, attrs) { return { ns: ns, local: local, attrs: attrs || [], children: [], text: null, tail: null, nsmap: null }; }
  function sub(pai, local, attrs) { const e = el(NS, local, attrs ? Object.entries(attrs) : []); pai.children.push(e); return e; }
  function setA(e, k, v) { const i = e.attrs.findIndex(a => a[0] === k); if (i >= 0) e.attrs[i][1] = v; else e.attrs.push([k, v]); }
  function getA(e, k) { const a = e.attrs.find(x => x[0] === k); return a ? a[1] : null; }
  function escTexto(t) { return t.split('&').join('&amp;').split('<').join('&lt;').split('>').join('&gt;'); }
  function escAttr(t) { return escTexto(t).split('"').join('&quot;').split('\n').join('&#10;').split('\r').join('&#13;').split('\t').join('&#9;'); }
  function nomeQ(ns, local, pref) { const p = pref[ns]; return p ? p + ':' + local : local; }
  function serializa(e, pref) {
    const p2 = Object.assign({}, pref);
    let decl = '';
    if (e.nsmap) for (const [pfx, uri] of e.nsmap) { decl += pfx ? ' xmlns:' + pfx + '="' + uri + '"' : ' xmlns="' + uri + '"'; p2[uri] = pfx; }
    const tag = nomeQ(e.ns, e.local, p2);
    let s = '<' + tag + decl;
    for (const [k, v] of e.attrs) {
      let nome = k;
      if (k.startsWith('{')) { const f = k.indexOf('}'); nome = nomeQ(k.slice(1, f), k.slice(f + 1), p2); }
      s += ' ' + nome + '="' + escAttr(v) + '"';
    }
    if (!e.children.length && (e.text === null || e.text === '')) s += '/>';
    else {
      s += '>' + (e.text ? escTexto(e.text) : '');
      for (const c of e.children) s += serializa(c, p2);
      s += '</' + tag + '>';
    }
    if (e.tail) s += escTexto(e.tail);
    return s;
  }

  // ------------------------------------------------------------------ leitor de XML sem expressão regular
  const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
  function desesc(t) {
    if (t.indexOf('&') < 0) return t;
    let o = '', i = 0;
    while (i < t.length) {
      const c = t[i];
      if (c !== '&') { o += c; i++; continue; }
      const f = t.indexOf(';', i);
      const nome = t.slice(i + 1, f);
      if (nome[0] === '#') o += String.fromCodePoint(nome[1] === 'x' ? parseInt(nome.slice(2), 16) : parseInt(nome.slice(1), 10));
      else o += ENT[nome];
      i = f + 1;
    }
    return o;
  }
  const ESP = ' \t\n\r';
  function lerXML(txt) {
    let i = 0;
    const pilha = [];
    let raiz = null, ultimo = null;
    const pfx = [{ xml: 'http://www.w3.org/XML/1998/namespace' }];
    function anexaTexto(t) {
      if (!t) return;
      const pai = pilha[pilha.length - 1];
      if (!pai) return;
      if (ultimo && ultimo !== pai) ultimo.tail = (ultimo.tail || '') + t;
      else pai.text = (pai.text || '') + t;
    }
    while (i < txt.length) {
      if (txt[i] !== '<') {
        const f = txt.indexOf('<', i); const fim = f < 0 ? txt.length : f;
        anexaTexto(desesc(txt.slice(i, fim))); i = fim; continue;
      }
      if (txt.startsWith('<?', i)) { i = txt.indexOf('?>', i) + 2; continue; }
      if (txt.startsWith('<!--', i)) { i = txt.indexOf('-->', i) + 3; continue; }
      if (txt.startsWith('<![CDATA[', i)) { const f = txt.indexOf(']]>', i); anexaTexto(txt.slice(i + 9, f)); i = f + 3; continue; }
      if (txt.startsWith('<!', i)) { i = txt.indexOf('>', i) + 1; continue; }
      if (txt[i + 1] === '/') {
        const f = txt.indexOf('>', i); const e = pilha.pop(); pfx.pop(); ultimo = e; i = f + 1; continue;
      }
      let j = i + 1; let nome = '';
      while (ESP.indexOf(txt[j]) < 0 && txt[j] !== '>' && txt[j] !== '/') nome += txt[j++];
      const brutos = [];
      while (true) {
        while (ESP.indexOf(txt[j]) >= 0) j++;
        if (txt[j] === '>' || txt[j] === '/') break;
        let an = ''; while (txt[j] !== '=' && ESP.indexOf(txt[j]) < 0) an += txt[j++];
        while (txt[j] !== '"' && txt[j] !== "'") j++;
        const q = txt[j]; const f = txt.indexOf(q, j + 1);
        brutos.push([an, desesc(txt.slice(j + 1, f))]); j = f + 1;
      }
      const vazio = txt[j] === '/';
      i = txt.indexOf('>', j) + 1;
      const mapa = Object.assign({}, pfx[pfx.length - 1]);
      const attrs = [];
      for (const [k, v] of brutos) {
        if (k === 'xmlns') mapa[''] = v; else if (k.startsWith('xmlns:')) mapa[k.slice(6)] = v; else attrs.push([k, v]);
      }
      const resolve = (q, padrao) => { const c = q.indexOf(':'); return c < 0 ? [padrao ? mapa[''] || '' : '', q] : [mapa[q.slice(0, c)], q.slice(c + 1)]; };
      const [ns, local] = resolve(nome, true);
      const e = el(ns, local, attrs.map(([k, v]) => { const [an, al] = resolve(k, false); return [an ? '{' + an + '}' + al : al, v]; }));
      const pai = pilha[pilha.length - 1];
      if (pai) pai.children.push(e); else raiz = e;
      if (vazio) { ultimo = e; } else { pilha.push(e); pfx.push(mapa); ultimo = null; }
      if (vazio && pai) ultimo = e;
    }
    return raiz;
  }
  const itertext = e => (e.text || '') + e.children.map(c => itertext(c) + (c.tail || '')).join('');
  const acha = (e, local) => e.children.find(c => c.local === local && c.ns === NS) || null;

  // ------------------------------------------------------------------ volta: blocos
  function inlineDoXml(p) {
    const itens = [];
    if (p.text) itens.push({ kind: 'text', text: p.text });
    for (const c of p.children) {
      const t = c.local;
      if (t === 'Remissao') itens.push({ kind: 'reference', text: c.text || '', href: getA(c, '{' + XL + '}href') });
      else if (tem(INLINE_VOLTA, t)) itens.push({ kind: INLINE_VOLTA[t], text: c.text || '' });
      else if (t === 'br') itens.push({ kind: 'text', text: '\n' });
      if (c.tail) itens.push({ kind: 'text', text: c.tail });
    }
    const juntos = [];
    for (const i of itens) {
      if (juntos.length && i.kind === 'text' && juntos[juntos.length - 1].kind === 'text') juntos[juntos.length - 1] = { kind: 'text', text: juntos[juntos.length - 1].text + i.text };
      else juntos.push(i);
    }
    return juntos;
  }
  function blocoDoXml(p) {
    const itens = inlineDoXml(p);
    const texto = itens.map(i => i.text).join('');
    if (itens.every(i => i.kind === 'text')) return { text: texto };
    return { text: texto, inline: itens };
  }

  // ------------------------------------------------------------------ ida: LexJson -> XML
  function contexto(proprietario) {
    return {
      proprietario: proprietario,
      extra: { labels: {}, blocksRaw: {}, hostSynthetic: [], alterationBlocks: {} },
      relatorio: { tabelas_em_dispositivo: 0, blocos_guardados_no_proprietario: 0, alteracoes_sem_urn_de_destino: 0, nao_mapeados: {} },
      naoMapeado(k) { const r = this.relatorio.nao_mapeados; r[k] = (r[k] || 0) + 1; }
    };
  }
  function inlineParaXml(cx, p, itens) {
    let ultimo = null;
    for (const it of itens) {
      const k = it.kind;
      if (k === 'text') { if (ultimo === null) p.text = (p.text || '') + (it.text || ''); else ultimo.tail = (ultimo.tail || '') + (it.text || ''); }
      else if (k === 'reference') { ultimo = sub(p, 'Remissao'); setA(ultimo, '{' + XL + '}href', it.href || ''); ultimo.text = it.text || ''; }
      else if (tem(INLINE_IDA, k)) { ultimo = sub(p, INLINE_IDA[k]); ultimo.text = it.text || ''; }
      else cx.naoMapeado('inline:' + String(k));
    }
  }
  const textoCelula = c => c.inline ? c.inline.map(i => i.text || '').join('') : (c.text || '');
  function tabelaComoTexto(p, b) {
    const linhas = [];
    if (b.caption) linhas.push(b.caption.text || '');
    for (const r of (b.head || []).concat(b.body || [])) linhas.push((r.cells || []).map(textoCelula).join(' | '));
    linhas.forEach((l, i) => { if (i === 0) p.text = l; else { const br = sub(p, 'br'); br.tail = l; } });
  }
  function blocoParaXml(cx, pai, b, chave) {
    const p = sub(pai, 'p');
    if (b.kind === 'table') { cx.relatorio.tabelas_em_dispositivo++; tabelaComoTexto(p, b); }
    else if (b.inline && b.inline.length) inlineParaXml(cx, p, b.inline);
    else p.text = b.text || '';
    if (p.text === '') p.text = null;
    if (cx.proprietario && !igual(blocoDoXml(p), b)) { cx.extra.blocksRaw[chave] = b; cx.relatorio.blocos_guardados_no_proprietario++; }
  }
  function blocos(cx, e, n) { (n.blocks || []).forEach((b, i) => blocoParaXml(cx, e, b, n.id + '#' + i)); }
  function atributos(e, n) {
    const q = n.quote;
    if (q) { if (q.opens) setA(e, 'abreAspas', 's'); if (q.closes) setA(e, 'fechaAspas', 's'); if (q.amendmentNote) setA(e, 'notaAlteracao', q.amendmentNote); }
    if (SITUACOES.indexOf(n.status) >= 0) setA(e, 'situacao', n.status);
  }
  function no(cx, pai, n) {
    const k = n.kind;
    let e;
    if (tem(HIER, k) || k === 'group') {
      e = k === 'group' ? sub(pai, 'AgrupamentoHierarquico', { id: n.id, nome: n.kindName || '' }) : sub(pai, HIER[k], { id: n.id });
      atributos(e, n);
      if (n.label) sub(e, 'Rotulo').text = n.label;
      if (n.name) sub(e, 'NomeAgrupador').text = n.name;
      blocos(cx, e, n);
      for (const c of n.children || []) no(cx, e, c);
    } else if (k === 'article') {
      e = sub(pai, 'Artigo', { id: n.id }); atributos(e, n);
      sub(e, 'Rotulo').text = n.label || '';
      for (const c of n.children || []) no(cx, e, c);
    } else if (k === 'caput') {
      e = sub(pai, 'Caput', { id: n.id }); atributos(e, n); blocos(cx, e, n);
      if (n.label) cx.extra.labels[n.id] = n.label;
      for (const c of n.children || []) no(cx, e, c);
    } else if (tem(DISP, k)) {
      e = sub(pai, DISP[k], { id: n.id }); atributos(e, n);
      if (n.label) { if (k !== 'penalty') sub(e, 'Rotulo').text = n.label; else cx.extra.labels[n.id] = n.label; }
      blocos(cx, e, n);
      for (const c of n.children || []) no(cx, e, c);
    } else if (k === 'alteration') {
      cx.relatorio.alteracoes_sem_urn_de_destino++;
      const ps = pai.children.filter(c => c.local === 'p');
      let hosp;
      if (ps.length) hosp = ps[ps.length - 1]; else { hosp = sub(pai, 'p'); cx.extra.hostSynthetic.push(getA(pai, 'id')); }
      e = sub(hosp, 'Alteracao', { id: n.id });
      if (n.label) cx.extra.labels[n.id] = n.label;
      if (n.blocks && n.blocks.length) cx.extra.alterationBlocks[n.id] = n.blocks;
      for (const c of n.children || []) no(cx, e, c);
    } else if (k === 'omissis') {
      sub(pai, 'Omissis', { id: n.id });
      if (n.label && n.label !== '...') cx.extra.labels[n.id] = n.label;
    } else cx.naoMapeado('no:' + String(k));
  }
  function lexjsonParaLexml(doc, proprietario) {
    if (proprietario === undefined) proprietario = true;
    const cx = contexto(proprietario);
    const d = doc.document, md = d.metadata, nm = d.norm;
    const raizX = el(NS, 'LexML'); raizX.nsmap = [['', NS], ['xlink', XL]];
    const meta = sub(raizX, 'Metadado');
    sub(meta, 'Identificacao', { URN: md.identification.urn });
    const ciclo = md.lifeCycle || [];
    if (ciclo.length) {
      const cv = sub(meta, 'CicloDeVida');
      ciclo.forEach((ev, i) => {
        const e = sub(cv, 'Evento', { id: ev.id || 'evento' + (i + 1), data: ev.date || '' });
        if (ev.kind === 'creation') sub(e, 'Criacao'); else cx.naoMapeado('evento:' + String(ev.kind));
      });
    }
    const notas = md.notes || [];
    if (notas.length) { const ns = sub(meta, 'Notas'); notas.forEach((t, i) => { sub(sub(ns, 'Nota', { id: 'nota' + (i + 1) }), 'p').text = t; }); }
    const norma = sub(raizX, 'Norma');
    const ip = nm.initialPart || {};
    const pi = sub(norma, 'ParteInicial');
    if (ip.epigraph) sub(pi, 'Epigrafe', { id: 'epigrafe' }).text = ip.epigraph.text;
    if (ip.summary) sub(pi, 'Ementa', { id: 'ementa' }).text = ip.summary.text;
    if (ip.preamble) sub(sub(pi, 'Preambulo', { id: 'preambulo' }), 'p').text = ip.preamble.text;
    const art = sub(norma, 'Articulacao');
    for (const c of (nm.articulation || {}).children || []) no(cx, art, c);
    const fp = nm.finalPart || {};
    if (Object.keys(fp).length) {
      const pf = sub(norma, 'ParteFinal');
      if (fp.locationDate) sub(sub(pf, 'LocalDataFecho'), 'p').text = fp.locationDate.text;
      for (const s of fp.signatures || []) sub(sub(pf, 'AssinaturaTexto'), 'p').text = s;
    }
    if (proprietario) {
      const extra = Object.assign({}, cx.extra);
      extra.schemaVersion = tem(doc, 'schemaVersion') ? doc.schemaVersion : null;
      extra.identification = md.identification;
      for (const k of ['annexes', 'historicalArticulation', 'language']) if (tem(nm, k)) extra[k] = nm[k];
      if (tem(doc, 'conversion')) extra.conversion = doc.conversion;
      if (tem(md, 'notes')) extra.notesRaw = md.notes;
      const mp = sub(meta, 'MetadadoProprietario', { fonte: FONTE_PROP });
      const x = el(NS_PROP, 'LexJson'); x.nsmap = [['lj', NS_PROP]]; mp.children.push(x);
      x.text = jsonPy(extra);
    } else {
      for (const [k, r] of [['annexes', 'anexos embutidos'], ['historicalArticulation', 'articulação histórica'], ['language', 'idioma']])
        if (nm[k] && (typeof nm[k] !== 'object' || Object.keys(nm[k]).length)) cx.naoMapeado('sem vaga no LexML: ' + r);
      if (doc.conversion && Object.keys(doc.conversion).length) cx.naoMapeado('sem vaga no LexML: bloco de conversão (avisos e legística)');
    }
    const xml = "<?xml version='1.0' encoding='utf-8'?>\n" + serializa(raizX, { 'http://www.w3.org/XML/1998/namespace': 'xml' });
    return { xml: xml, relatorio: cx.relatorio };
  }

  // ------------------------------------------------------------------ volta: XML -> LexJson
  function soHospeda(p) { return !(p.text || '') && p.children.length > 0 && p.children.every(a => a.local === 'Alteracao' && !(a.tail || '')); }
  function conteudo(e, n, extra) {
    const bl = [], ch = [];
    const guardados = extra.blocksRaw || {};
    const hosp = new Set(extra.hostSynthetic || []);
    const usaRegra = !tem(extra, 'hostSynthetic');
    const ps = e.children.filter(c => c.local === 'p');
    for (const c of e.children) {
      const t = c.local;
      if (t === 'p') {
        const sint = usaRegra ? soHospeda(c) : (c === ps[ps.length - 1] && hosp.has(n.id));
        if (!sint) { const chave = n.id + '#' + bl.length; bl.push(tem(guardados, chave) ? guardados[chave] : blocoDoXml(c)); }
        for (const a of c.children) if (a.local === 'Alteracao') ch.push(noDoXml(a, extra));
      } else if (t === 'Rotulo' || t === 'NomeAgrupador') { /* lidos no nó */ }
      else { const r = noDoXml(c, extra); if (r) ch.push(r); }
    }
    if (bl.length) n.blocks = bl;
    if (ch.length) n.children = ch;
  }
  function noDoXml(e, extra) {
    const t = e.local, i = getA(e, 'id'), rot = extra.labels || {};
    const r = acha(e, 'Rotulo'), nome = acha(e, 'NomeAgrupador');
    const rt = r ? (r.text || '') : null;
    let n;
    if (tem(HIER_VOLTA, t) || t === 'AgrupamentoHierarquico') {
      n = { kind: tem(HIER_VOLTA, t) ? HIER_VOLTA[t] : 'group', id: i, label: rt !== null ? rt : '' };
      if (t === 'AgrupamentoHierarquico') n.kindName = getA(e, 'nome');
      if (nome) n.name = nome.text;
    } else if (t === 'Artigo') n = { kind: 'article', id: i, label: rt !== null ? rt : '' };
    else if (t === 'Caput') n = { kind: 'caput', id: i, label: tem(rot, i) ? rot[i] : '' };
    else if (tem(DISP_VOLTA, t)) n = { kind: DISP_VOLTA[t], id: i, label: rt !== null ? rt : (tem(rot, i) ? rot[i] : '') };
    else if (t === 'Alteracao') n = { kind: 'alteration', id: i, label: tem(rot, i) ? rot[i] : '' };
    else if (t === 'Omissis') return { kind: 'omissis', id: i, label: tem(rot, i) ? rot[i] : '...' };
    else return null;
    const q = {};
    if (getA(e, 'abreAspas') === 's') q.opens = true;
    if (getA(e, 'fechaAspas') === 's') q.closes = true;
    if (getA(e, 'notaAlteracao')) q.amendmentNote = getA(e, 'notaAlteracao');
    if (Object.keys(q).length) n.quote = q;
    if (getA(e, 'situacao')) n.status = getA(e, 'situacao');
    conteudo(e, n, extra);
    if (t === 'Alteracao' && tem(extra.alterationBlocks || {}, i)) n.blocks = extra.alterationBlocks[i];
    return n;
  }
  function partesDaUrn(urn) {
    const p = urn.split(':'); const r = { urn: urn };
    if (p.length >= 6) {
      r.authority = p[3]; r.species = p[4];
      const resto = p.slice(5).join(':'); const c = resto.indexOf(';');
      const dn = c < 0 ? [resto] : [resto.slice(0, c), resto.slice(c + 1)];
      r.date = dn[0]; r.year = dn[0].split('-')[0]; if (dn.length > 1) r.number = dn[1];
    }
    return r;
  }
  function lexmlParaLexjson(xml) {
    const r = lerXML(xml);
    const meta = acha(r, 'Metadado'), norma = acha(r, 'Norma');
    let extra = {};
    const mp = acha(meta, 'MetadadoProprietario');
    if (mp && getA(mp, 'fonte') === FONTE_PROP && mp.children.length && mp.children[0].text) extra = JSON.parse(mp.children[0].text);
    const urn = getA(acha(meta, 'Identificacao'), 'URN');
    const md = { identification: extra.identification || partesDaUrn(urn) };
    const cv = acha(meta, 'CicloDeVida');
    if (cv) md.lifeCycle = cv.children.map(ev => ({ id: getA(ev, 'id'), date: getA(ev, 'data'), kind: acha(ev, 'Criacao') ? 'creation' : 'outro' }));
    const nt = acha(meta, 'Notas');
    if (tem(extra, 'notesRaw')) md.notes = extra.notesRaw; else if (nt) md.notes = nt.children.map(itertext);
    const nm = {};
    const pi = acha(norma, 'ParteInicial'); const ip = {};
    if (pi) for (const [tag, chave] of [['Epigrafe', 'epigraph'], ['Ementa', 'summary'], ['Preambulo', 'preamble']]) { const x = acha(pi, tag); if (x) ip[chave] = { text: itertext(x) }; }
    nm.initialPart = ip;
    const art = acha(norma, 'Articulacao');
    if (art) nm.articulation = { children: art.children.map(x => noDoXml(x, extra)).filter(Boolean) };
    const pf = acha(norma, 'ParteFinal');
    if (pf) {
      const fp = {}; const ld = acha(pf, 'LocalDataFecho');
      if (ld) fp.locationDate = { text: itertext(ld) };
      const ass = pf.children.filter(a => a.local === 'AssinaturaTexto').map(itertext);
      if (ass.length) fp.signatures = ass;
      nm.finalPart = fp;
    }
    for (const k of ['annexes', 'historicalArticulation', 'language']) if (tem(extra, k)) nm[k] = extra[k];
    const saida = { schemaVersion: tem(extra, 'schemaVersion') ? extra.schemaVersion : '1.0', document: { metadata: md, norm: nm } };
    if (tem(extra, 'conversion')) saida.conversion = extra.conversion;
    return saida;
  }

  // ------------------------------------------------------------------ camada semântica (mesma saída de camada_semantica.py)
  const PREFIXOS = '@prefix olb:  <https://w3id.org/olb#> .\n@prefix olbv: <https://w3id.org/olb/vocab#> .\n@prefix lj:   <https://w3id.org/olb/lexjson-exemplo#> .\n@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .\n';
  const ESPECIE = { lei: 'olb:LeiOrdinaria', decreto: 'olb:Decreto' };
  const lit = t => '"' + String(t).split('\\').join('\\\\').split('"').join('\\"').split('\n').join('\\n') + '"';
  const pagina = href => { const b = (href || '').split('#')[0]; const p = b.split('/'); return p[p.length - 1]; };
  function sigla(urn) {
    const p = urn.split(':'); const especie = p.length > 4 ? p[4] : 'norma'; const s = urn.split(';');
    return ({ lei: 'L', decreto: 'D' }[especie] || 'N') + s[s.length - 1];
  }
  const remissoes = n => { const o = []; for (const b of n.blocks || []) for (const i of b.inline || []) if (i.kind === 'reference' && i.href) o.push(i); return o; };
  function folhasAlteradas(n, prefixo) {
    let o = [];
    for (const c of n.children || []) {
      if (c.kind === 'omissis') continue;
      const rel = c.id.startsWith(prefixo) ? c.id.slice(prefixo.length) : c.id;
      if (c.blocks && c.blocks.length) o.push([rel, c]);
      o = o.concat(folhasAlteradas(c, prefixo));
    }
    return o;
  }
  function conferencia(doc) {
    const conv = doc.conversion || {}; const ont = conv.ontology || {};
    const viol = (ont.violations || []).length, av = (conv.warnings || []).length;
    if (ont.ok && viol === 0) return 'conferência de legística do documento sem violações (' + av + ' aviso' + (av === 1 ? '' : 's') + ')';
    return 'conferência de legística do documento com ' + viol + ' violação(ões) e ' + av + ' aviso(s)';
  }
  function textoCitado(alt) {
    const partes = [];
    (function anda(nos) {
      for (const c of nos || []) {
        if (c.kind === 'omissis') partes.push('(...)');
        else if (c.kind === 'article' && c.label) partes.push(c.label);
        else if (c.blocks && c.blocks.length) partes.push(((c.label || '') + ' ' + c.blocks.map(b => b.text || '').join(' ')).trim());
        anda(c.children);
      }
    })(alt.children);
    return partes.join(' ');
  }
  function camadaSemantica(doc, catalogo) {
    const urnO = doc.document.metadata.identification.urn;
    const so = sigla(urnO);
    const criacao = (doc.document.metadata.lifeCycle || []).filter(e => e.kind === 'creation').map(e => e.date);
    const conf = conferencia(doc);
    const normas = {}; normas[so] = urnO;
    const artigos = {}; const relacoes = []; const fora = [];
    const epigrafe = (((doc.document.norm.initialPart || {}).epigraph) || {}).text || so;
    (function percorre(nos, artigo) {
      for (const n of nos || []) {
        const art = n.kind === 'article' ? [n.id, n.label || n.id] : artigo;
        for (const alt of (n.children || []).filter(c => c.kind === 'alteration')) {
          const rems = remissoes(n); const urns = [];
          for (const r of rems) { const u = catalogo[pagina(r.href)]; if (u && urns.indexOf(u) < 0) urns.push(u); }
          const hrefTxt = rems.map(r => r.href).join('; ') || 'nenhuma remissão';
          if (urns.length !== 1) { fora.push({ bloco: alt.id, causa: 'citação incompleta', motivo: 'A remissão (' + hrefTxt + ') não tem correspondência única no catálogo, e a URN da norma alterada não pode ser derivada.' }); continue; }
          const sa = sigla(urns[0]); normas[sa] = urns[0];
          const alvos = [];
          for (const [rel, folha] of folhasAlteradas(alt, alt.id + '_')) {
            if (!rel.startsWith('art')) { fora.push({ bloco: alt.id, causa: 'alvo não resolvido', motivo: 'O identificador ' + folha.id + ' não inclui o artigo da norma alterada.' }); continue; }
            const a = rel.split('_')[0]; if (alvos.indexOf(a) < 0) alvos.push(a);
          }
          for (const a of alvos) {
            artigos[sa + '_' + a] = [a, sa]; artigos[so + '_' + art[0]] = [art[0], so];
            relacoes.push({ origem: so + '_' + art[0], destino: sa + '_' + a, bloco: alt.id, href: hrefTxt, urn: urns[0], citado: textoCitado(alt), rotulo_origem: art[1] });
          }
        }
        percorre(n.children, art);
      }
    })((doc.document.norm.articulation || {}).children, null);
    const ord = o => Object.keys(o).sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
    const L = [PREFIXOS];
    L.push('# Gerado por lexjson/camada_semantica.py a partir de um LexJson. Só entra no grafo o que o arquivo sustenta.');
    L.push('# Caso sintético: normas, números, datas e textos inventados. Licença: CC BY 4.0. https://creativecommons.org/licenses/by/4.0/\n');
    L.push('# ============================================================ NORMAS');
    for (const sg of ord(normas)) {
      const urn = normas[sg]; const especie = urn.split(':')[4]; const data = urn.split(':')[5].split(';')[0];
      const pend = sg === so
        ? 'O LexJson registra só a criação (' + (criacao.join(', ') || 'sem data') + '). A data de publicação e o início de vigência não constam do arquivo, e nenhuma data é estimada.'
        : 'Norma conhecida só pela URN, obtida pelo catálogo. A data de publicação e o início de vigência não constam do LexJson da norma alteradora, e nenhuma data é estimada.';
      L.push('lj:' + sg + ' a ' + (ESPECIE[especie] || 'olb:Norma') + ' ; olb:urn ' + lit(urn) + ' ;\n    olb:rotulo ' + lit(sg === so ? epigrafe + ' (lida do LexJson)' : 'Norma alterada, identificada pela URN ' + urn) + ' ;\n    olb:dataEpigrafe "' + data + '"^^xsd:date ;\n    olb:pendenciaData ' + lit(pend) + ' .');
    }
    L.push('\n# ============================================================ ARTIGOS (o texto fica no caput, que exigiria versão com data)');
    for (const iri of ord(artigos)) L.push('lj:' + iri + ' a olb:Artigo ; olb:idFragmento ' + lit(artigos[iri][0]) + ' ; olb:temPaiImediato lj:' + artigos[iri][1] + ' .');
    L.push('\n# ============================================================ COMANDOS E RELAÇÕES');
    relacoes.forEach((r, i) => {
      const k = i + 1;
      L.push('lj:C' + k + ' a olb:ComandoAlteracao ; olb:enunciadoEm lj:' + r.origem + ' ; olb:alvo lj:' + r.destino + ' ;\n    olb:verbo olbv:daNovaRedacao ; olb:estado olbv:cmdPendente ; olb:causaPendencia olbv:causaTextoAnteriorAusente ;\n    olb:textoCitado ' + lit(r.citado) + ' ;\n    olb:motivoPendencia ' + lit('O LexJson da norma alteradora traz o novo texto, mas não o texto anterior do alvo. Nenhuma versão é gerada até a carga do texto oficial.') + ' .');
      L.push('lj:R' + k + ' a olb:RelacaoNormativa ; olb:origem lj:' + r.origem + ' ; olb:destino lj:' + r.destino + ' ;\n    olb:tipoRelacao olbv:altera ; olb:camadaOrigem olbv:camadaDeclarada ; olb:estado olbv:pendente ;\n    olb:derivadaDe lj:C' + k + ' ;\n    olb:pendenciaData ' + lit('O início de efeito depende da vigência da norma alteradora, que não consta do LexJson. Nenhuma data é estimada.') + ' ;\n    olb:fundamentoLegal ' + lit('Comando expresso na ' + epigrafe + ', ' + r.rotulo_origem + ' (bloco ' + r.bloco + ' do LexJson)') + ' ;\n    olb:evidencia ' + lit('LexJson: remissão ' + r.href + ', convertida pelo catálogo em ' + r.urn + '; ' + conf + '.') + ' .');
    });
    if (fora.length) {
      L.push('\n# ============================================================ FORA DO GRAFO (sem alvo, nada é fabricado)');
      for (const f of fora) L.push('# bloco ' + f.bloco + ': ' + f.causa + '. ' + f.motivo);
    }
    return { turtle: L.join('\n') + '\n', resumo: { relacoes_pendentes: relacoes.length, fora_do_grafo: fora, normas: ord(normas), conferencia: conf }, relacoes: relacoes };
  }

  const api = { lexjsonParaLexml, lexmlParaLexjson, camadaSemantica, jsonPy, igual, lerXML };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else raiz.OLBLexJson = api;
})(typeof window !== 'undefined' ? window : globalThis);
