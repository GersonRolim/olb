# OLB v2.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Acrescenta à demonstração no navegador as abas Consultas, Catálogo de regras e Órgãos emissores.

Tudo é calculado na montagem, a partir dos arquivos do pacote: consultas SPARQL rodadas sobre a ABox, as 93 regras de
shapes.ttl com seus testes negativos executados de verdade, e os níveis e as precedências lidos de olb.ttl e da ABox.
Gera docs/demo/consultas.json, regras-catalogo.json e hierarquia.json. Sem expressão regular."""
import os, json
from rdflib import Graph, Namespace
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(RAIZ, 'docs'); DEMO = os.path.join(DOCS, 'demo')
SH = Namespace('http://www.w3.org/ns/shacl#')
PFX = 'PREFIX olb: <https://w3id.org/olb#> PREFIX olbv: <https://w3id.org/olb/vocab#> PREFIX hi: <https://w3id.org/olb/hi#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>\n'

def abox():
    g = Graph()
    for n in ('hierarquia-infralegal.ttl', 'olb.ttl', 'vocab.ttl'): g.parse(os.path.join(DOCS, n))
    return g

def linhas(g, q):
    res = g.query(PFX + q); cols = [str(v) for v in res.vars]
    out = []
    for r in res:
        out.append([('' if x is None else str(x).rsplit('#', 1)[-1] if str(x).startswith('https://w3id.org/olb/hi#') else str(x)) for x in r])
    return cols, out

def consultas(g):
    base = [
     ('Quais Resoluções registradas vigoravam em uma data?', 'Vigência lida de olb:inicioVigencia e olb:fimVigencia. O fim da vigência é exclusivo: no dia em que o ato revogador passa a valer, o revogado já não vigora.',
      'SELECT ?rotulo WHERE {\n  ?r a olb:Resolucao ; olb:rotulo ?rotulo ; olb:inicioVigencia ?i .\n  OPTIONAL { ?r olb:fimVigencia ?f }\n  FILTER (?i <= "%s"^^xsd:date && (!BOUND(?f) || ?f > "%s"^^xsd:date))\n} ORDER BY ?rotulo', True),
     ('Que atos foram revogados, por quem, e desde quando?', 'As revogações são relações do tipo olbv:revoga, com origem, destino, início do efeito e fundamento legal.',
      'SELECT ?revogador ?revogado ?desde ?fundamento WHERE {\n  ?rel a olb:RelacaoNormativa ; olb:tipoRelacao olbv:revoga ; olb:origem ?o ; olb:destino ?d ;\n       olb:inicioEfeito ?desde ; olb:fundamentoLegal ?fundamento .\n  ?o olb:rotulo ?revogador . ?d olb:rotulo ?revogado .\n} ORDER BY ?desde', False),
     ('Que atos têm aplicação obrigatória separada da vigência?', 'Só aparece quando o ato separa as duas datas. A Resolução SUSEP nº 81/2026 não aparece: o texto não traz marco de aplicação separado.',
      'SELECT ?rotulo ?vigencia ?aplicacao ?condicao WHERE {\n  ?r olb:rotulo ?rotulo ; olb:inicioVigencia ?vigencia ; olb:inicioAplicacaoObrigatoria ?aplicacao ;\n     olb:condicaoDeAplicacao ?condicao .\n}', False),
     ('Quais são as datas de cada ato, da deliberação à publicação?', 'Quatro datas distintas, cada uma em sua propriedade. A deliberação e a epígrafe podem coincidir.',
      'SELECT ?rotulo ?deliberacao ?epigrafe ?publicacao ?vigencia WHERE {\n  ?r a olb:Resolucao ; olb:rotulo ?rotulo ; olb:dataDeliberacao ?deliberacao ; olb:dataEpigrafe ?epigrafe ;\n     olb:dataPublicacao ?publicacao ; olb:inicioVigencia ?vigencia .\n} ORDER BY ?epigrafe', False),
     ('Quem decidiu e quem tornou público cada ato?', 'O Conselho Diretor da SUSEP decide em reunião, e o Superintendente torna público o ato (preâmbulo da Resolução SUSEP nº 81/2026).',
      'SELECT ?rotulo ?decidiu ?tornouPublico WHERE {\n  ?r a olb:Resolucao ; olb:rotulo ?rotulo ; olb:emitidaPor ?e ; olb:tornadaPublicaPor ?p .\n  ?e olb:rotulo ?decidiu . ?p olb:rotulo ?tornouPublico .\n} ORDER BY ?rotulo', False),
     ('Que órgão precede normativamente outro?', 'A precedência declarada entre emissores fundamenta a análise, e a regra R88 sinaliza a combinação para revisão.',
      'SELECT ?precede ?precedido WHERE {\n  ?a olb:precedeNormativamente ?b . ?a olb:rotulo ?precede . ?b olb:rotulo ?precedido .\n}', False),
    ]
    out = []
    for titulo, nota, q, por_data in base:
        if por_data:
            casos = []
            for d, leg in (('2026-03-31', '31.03.2026'), ('2026-04-01', '01.04.2026'), ('2026-08-17', '17.08.2026'), ('2026-08-18', '18.08.2026'), ('2025-11-07', '07.11.2025'), ('2025-11-08', '08.11.2025')):
                c, l = linhas(g, q % (d, d)); casos.append({'data': d, 'legivel': leg, 'colunas': c, 'linhas': l})
            out.append({'titulo': titulo, 'nota': nota, 'sparql': q % ('2026-04-01', '2026-04-01'), 'por_data': casos})
        else:
            c, l = linhas(g, q); out.append({'titulo': titulo, 'nota': nota, 'sparql': q, 'colunas': c, 'linhas': l})
    return out

def regras():
    s = open(os.path.join(DOCS, 'shapes.ttl'), encoding='utf-8').read()
    sev = {}
    cat = {}; i = 0
    while True:
        i = s.find('sh:message "R', i)
        if i < 0: break
        j = s.index('"@pt', i); msg = s[i + len('sh:message "'):j]
        if msg[:3] not in cat: cat[msg[:3]] = msg
        else:
            resto = msg[msg.index('. ') + 2:]
            if resto not in cat[msg[:3]]: cat[msg[:3]] += ' ' + resto
        i = j
    def blocos_de(arquivo):
        neg = open(os.path.join(DOCS, arquivo), encoding='utf-8').read().split('\n'); res = {}; k = 0
        while k < len(neg):
            ln = neg[k]
            if ln.startswith('# ') and ' · ' in ln:
                partes = [x.strip() for x in ln[2:].split(' · ')]
                tid = next((x.split(' ')[0] for x in partes if x[:1] in ('T', 'H') and x.split(' ')[0][1:].replace('T', '').isdigit()), None)
                rid = next((x.split(' ')[0] for x in partes if x[:1] == 'R' and x.split(' ')[0][1:].isdigit()), None)
                if tid and rid:
                    corpo = []; k += 1
                    while k < len(neg) and neg[k].strip() != '' and not neg[k].startswith('#'): corpo.append(neg[k]); k += 1
                    k -= 1
                    res.setdefault(rid, []).append({'teste': tid, 'descricao': partes[-1], 'turtle': '\n'.join(corpo), 'arquivo': arquivo})
            k += 1
        return res
    from pyshacl import validate
    disp = {}
    for arquivo, extras in (('testes-negativos.ttl', []), ('testes-hierarquia-infralegal.ttl', ['hierarquia-infralegal.ttl'])):
        g = Graph()
        for n in [arquivo] + extras + ['olb.ttl', 'vocab.ttl']: g.parse(os.path.join(DOCS, n))
        _, rg, _ = validate(g, shacl_graph=Graph().parse(os.path.join(DOCS, 'shapes.ttl')), inference='none', advanced=True)
        for r in rg.subjects(SH.resultMessage, None):
            m = str(rg.value(r, SH.resultMessage))[:3]; disp.setdefault(m, set()).add(str(rg.value(r, SH.focusNode)).rsplit('#', 1)[-1]); sev.setdefault(m, set()).add(str(rg.value(r, SH.resultSeverity)).rsplit('#', 1)[-1])
    blocos = blocos_de('testes-negativos.ttl')
    for rid, l in blocos_de('testes-hierarquia-infralegal.ttl').items(): blocos.setdefault(rid, []).extend(l)
    sem = sorted(r for r in cat if r not in sev)
    if sem: raise RuntimeError('regras sem resultado nos testes, severidade indeterminada: %s' % sem)
    out = []
    for rid in sorted(cat):
        out.append({'regra': rid, 'mensagem': cat[rid], 'severidade': 'aviso' if sev.get(rid) == {'Warning'} else 'violação',
                    'testes': [dict(b, disparou=any(b['teste'] in f for f in disp.get(rid, set()))) for b in blocos.get(rid, [])]})
    return out

def hierarquia(g):
    c1, niveis = linhas(g, 'SELECT ?nivel ?rotulo WHERE { ?c olb:nivelHierarquico ?nivel ; rdfs:label ?rotulo } ORDER BY ?nivel ?rotulo')
    c2, prec = linhas(g, 'SELECT ?precede ?precedido WHERE { ?a olb:precedeNormativamente ?b . ?a olb:rotulo ?precede . ?b olb:rotulo ?precedido }')
    c3, vinc = linhas(g, 'SELECT ?orgao ?vinculado WHERE { ?a olb:vinculadoA ?b . ?a olb:rotulo ?orgao . ?b olb:rotulo ?vinculado }')
    c4, emis = linhas(g, 'SELECT ?orgao ?papel ?ato WHERE { { ?r olb:emitidaPor ?o . BIND("decidiu" AS ?papel) } UNION { ?r olb:tornadaPublicaPor ?o . BIND("tornou público" AS ?papel) } ?r a olb:Resolucao ; olb:rotulo ?ato . ?o olb:rotulo ?orgao } ORDER BY ?orgao ?papel ?ato')
    return {'niveis': niveis, 'precedencias': prec, 'vinculacoes': vinc, 'autoria': emis}

BOTOES = ' <button role="tab" aria-selected="false" data-aba="consultas">Consultas</button>\n <button role="tab" aria-selected="false" data-aba="catalogo">Catálogo de regras</button>\n <button role="tab" aria-selected="false" data-aba="hierarquia">Órgãos emissores e suas relações</button>\n'
SECOES = '''<section id="consultas" hidden>
 <div class="cartao"><h3>Perguntas que a ontologia responde</h3>
  <div class="meta">Cada pergunta é uma consulta em <abbr title="SPARQL Protocol and RDF Query Language: a linguagem do W3C para consultar grafos de conhecimento.">SPARQL</abbr>, rodada sobre a <abbr title="ABox: a parte da ontologia que guarda os fatos (os atos e suas datas). Arquivo docs/hierarquia-infralegal.ttl.">ABox</abbr> da OLB 2.1.0 durante a geração da demonstração. <b>Dados: atos reais.</b> O texto da consulta e o resultado foram calculados com os arquivos do pacote. Não são consultas interativas no navegador.</div></div>
 <div id="saidaConsultas"></div>
</section>
<section id="catalogo" hidden>
 <div class="cartao"><h3>As 93 regras de validação e seus testes</h3>
  <div class="meta"><abbr title="Violação: erro de preenchimento, o dado deve ser corrigido.">Violação</abbr> pede correção. <abbr title="Aviso: a combinação de dados requer conferência da fonte.">Aviso</abbr> pede conferência. O teste negativo é um trecho de dados sintético, feito para violar a regra de propósito. Cada teste mostra o resultado esperado (a regra deve disparar) e o efetivamente executado durante a geração da demonstração.</div>
  <div class="linha" style="margin-top:10px"><div><label for="rgBusca">Buscar na regra</label><input type="text" id="rgBusca" placeholder="ex.: vigência, versão, R88"></div>
  <div><label for="rgSev">Tipo</label><select id="rgSev"><option value="">todos</option><option>violação</option><option>aviso</option></select></div></div></div>
 <div id="saidaCatalogo"></div>
</section>
<section id="hierarquia" hidden>
 <div class="cartao"><h3>Órgãos emissores e suas relações</h3>
  <div class="meta"><b>Dados: atos e órgãos reais.</b> Quatro relações diferentes, que não se confundem: autoria e publicação (quem decidiu e quem tornou público), vinculação administrativa (a que órgão pertence), precedência normativa (quem fixa as diretrizes que outro executa) e o nível da espécie do ato. A <abbr title="Nível hierárquico: posição da espécie normativa na pirâmide. Nível 0 é a Constituição. Nível menor prevalece sobre nível maior.">hierarquia</abbr> decide primeiro pela espécie do ato. Entre atos do mesmo nível, a <abbr title="Precedência normativa: um órgão fixa as diretrizes que outro executa. Diferente de prevalência, que é o resultado da escolha entre duas normas.">precedência declarada entre emissores</abbr> fundamenta a análise. Quando o critério hierárquico não está registrado, a regra R88 requer revisão.</div></div>
 <div id="saidaHierarquia"></div>
</section>
'''
SCRIPT = '''<script>
(function(){
  const $=s=>document.querySelector(s), esc=s=>String(s==null?'':s).split('&').join('&amp;').split('<').join('&lt;').split('>').join('&gt;').split('"').join('&quot;');
  const selo=(t,c)=>`<span class="selo ${c}">${esc(t)}</span>`;
  const tabela=(cols,ls)=>ls.length?`<div style="overflow:auto"><table><tr>${cols.map(c=>`<th>${esc(c)}</th>`).join('')}</tr>${ls.map(l=>`<tr>${l.map(x=>`<td>${esc(x)}</td>`).join('')}</tr>`).join('')}</table></div>`:'<p class="meta">Nenhum resultado: nenhum ato registrado atende à pergunta nessa condição.</p>';
  async function consultas(){
    try{
      const cs=await (await fetch('consultas.json')).json();
      $('#saidaConsultas').innerHTML=cs.map((c,i)=>{
        let res;
        if(c.por_data){ res=`<label for="selData${i}">Data</label><select id="selData${i}">${c.por_data.map((x,j)=>`<option value="${j}">${esc(x.legivel)}</option>`).join('')}</select><div id="resData${i}"></div>`; }
        else res=tabela(c.colunas,c.linhas);
        return `<div class="cartao"><h3>${esc(c.titulo)}</h3><div class="meta">${esc(c.nota)}</div><div class="meta">Fonte dos dados: docs/hierarquia-infralegal.ttl e olb.ttl, com as conferências registradas na aba Ciclo de vida do ato.</div><details><summary class="meta">Ver a consulta SPARQL</summary><pre class="mono" style="white-space:pre-wrap;font-size:12px">${esc(c.sparql)}</pre></details>${res}</div>`;
      }).join('');
      cs.forEach((c,i)=>{ if(c.por_data){ const f=()=>{ const x=c.por_data[$('#selData'+i).value]; $('#resData'+i).innerHTML=tabela(x.colunas,x.linhas); }; $('#selData'+i).onchange=f; $('#selData'+i).value=1; f(); } });
    }catch(e){ $('#saidaConsultas').innerHTML='<div class="cartao">Abra a demonstração por um servidor para carregar as consultas.</div>'; }
  }
  let REGRAS=[];
  function pintar(){
    const q=$('#rgBusca').value.toLowerCase(), sv=$('#rgSev').value;
    const l=REGRAS.filter(r=>(!sv||r.severidade===sv)&&(!q||(r.regra+' '+r.mensagem).toLowerCase().includes(q)));
    $('#saidaCatalogo').innerHTML=`<p class="meta">${l.length} de ${REGRAS.length} regras. ${REGRAS.filter(r=>r.testes.length).length} têm ao menos um teste negativo dedicado, num total de ${REGRAS.reduce((a,r)=>a+r.testes.length,0)} testes.</p>`+l.map(r=>`<div class="cartao"><h3>${esc(r.regra)} ${selo(r.severidade,r.severidade==='aviso'?'aviso':'perigo')}</h3><div>${esc(r.mensagem.slice(r.regra.length+1).trim())}</div>
      ${r.testes.map(t=>`<details><summary class="meta">Teste negativo ${esc(t.teste)}: ${esc(t.descricao)} ${selo('esperado: '+r.regra+' dispara','neutro')} ${t.disparou?selo('executado: disparou','ok'):selo('executado: não disparou','perigo')}</summary><pre class="mono" style="white-space:pre-wrap;font-size:12px">${esc(t.turtle)}</pre></details>`).join('')||'<p class="meta">Sem teste negativo dedicado nesta versão. Dados: testes sintéticos.</p>'}</div>`).join('');
  }
  async function catalogo(){
    try{ REGRAS=await (await fetch('regras-catalogo.json')).json(); $('#rgBusca').oninput=pintar; $('#rgSev').onchange=pintar; pintar(); }
    catch(e){ $('#saidaCatalogo').innerHTML='<div class="cartao">Abra a demonstração por um servidor para carregar o catálogo.</div>'; }
  }
  async function hierarquia(){
    try{
      const h=await (await fetch('hierarquia.json')).json();
      const porNivel={}; h.niveis.forEach(([n,r])=>{(porNivel[n]=porNivel[n]||[]).push(r);});
      $('#saidaHierarquia').innerHTML=`<div class="cartao"><h3>Autoria e publicação</h3><div class="meta">${selo('olb:emitidaPor','neutro')} quem decidiu o ato. ${selo('olb:tornadaPublicaPor','neutro')} quem o tornou público.</div>${tabela(['Órgão','Papel','Ato'],h.autoria)}</div>
        <div class="cartao"><h3>Vinculação administrativa</h3><div class="meta">${selo('olb:vinculadoA','ok')} o órgão pertence a outro. Não implica precedência normativa.</div>${tabela(['Órgão','Vinculado a'],h.vinculacoes)}</div>
        <div class="cartao"><h3>Precedência normativa entre emissores</h3><div class="meta">${selo('olb:precedeNormativamente','aviso')} fixa as diretrizes que o outro executa. Quando dois atos de mesmo nível conflitam, esta relação fundamenta a análise, e a regra R88 sinaliza o conflito para revisão quando o critério hierárquico não está registrado.</div>${tabela(['Precede','Precedido'],h.precedencias)}</div>
        <div class="cartao"><h3>Níveis das espécies normativas</h3><div class="meta">${selo('olb:nivelHierarquico','neutro')} lido de olb.ttl. A Resolução, a Portaria e a Instrução Normativa compartilham o nível 4: a espécie, sozinha, nada decide entre elas.</div>
        ${Object.keys(porNivel).sort().map(n=>`<p>${selo('nível '+n,'neutro')} ${porNivel[n].map(esc).join(', ')}</p>`).join('')}</div>`;
    }catch(e){ $('#saidaHierarquia').innerHTML='<div class="cartao">Abra a demonstração por um servidor para carregar a hierarquia.</div>'; }
  }
  consultas(); catalogo(); hierarquia();
})();
</script>
'''
def injetar(html):
    if 'data-aba="consultas"' in html: return html
    marca = ' <button role="tab" aria-selected="false" data-aba="invalidos">Dados inválidos</button>\n'
    assert marca in html; html = html.replace(marca, marca + BOTOES, 1)
    assert '<div class="rodape">' in html; html = html.replace('<div class="rodape">', SECOES + '<div class="rodape">', 1)
    return html.replace('</body>', SCRIPT + '</body>', 1)

def main():
    g = abox()
    json.dump(consultas(g), open(os.path.join(DEMO, 'consultas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(regras(), open(os.path.join(DEMO, 'regras-catalogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(hierarquia(g), open(os.path.join(DEMO, 'hierarquia.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    p = os.path.join(DEMO, 'index.html'); html = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8').write(injetar(html))
    print('abas Consultas, Catálogo de regras e Órgãos emissores e suas relações montadas em', DEMO)

if __name__ == '__main__': main()
