# OLB v2.0.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Acrescenta a aba LexJson à demonstração no navegador (docs/demo) e copia os arquivos que ela usa.

Roda sozinho ou ao fim de motor/exportar_demo.py. É idempotente: se a aba já existe, só recopia os arquivos.
A aba usa apenas o LexJson sintético da obra. Nenhum arquivo da SAJ acompanha o pacote. Sem expressão regular."""
import os, shutil
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO = os.path.join(RAIZ, 'docs', 'demo')
LJ = os.path.join(RAIZ, 'lexjson')

BOTAO = ' <button role="tab" aria-selected="false" data-aba="lexjson">LexJson</button>\n'

SECAO = '''<section id="lexjson" hidden>
 <div class="cartao"><h3>LexJson, LexML e a camada semântica da OLB</h3>
  <div class="meta">O <abbr title="Formato em JSON (JavaScript Object Notation) da Secretaria Especial para Assuntos Jurídicos (SAJ), da Casa Civil da Presidência da República. O mérito do formato é da SAJ.">LexJson</abbr> é o formato estruturado da Presidência da República.
  Esta aba converte um LexJson para o <abbr title="eXtensible Markup Language: o formato do esquema oficial do LexML Brasil (versão 4.1.0)">XML</abbr> do <abbr title="Padrão brasileiro de identificação e estrutura de documentos legislativos e jurídicos">LexML</abbr>, faz a volta e mostra o que a camada semântica da OLB acrescenta.
  O documento abaixo é sintético, escrito pela obra (Lei nº 99.002, a mesma do caso das outras abas). Os conversores são da obra, escritos a partir dos exemplos consultados, e não são oficiais. Tudo roda nesta página.</div></div>
 <label for="ljEntrada">LexJson (pode editar)</label>
 <textarea id="ljEntrada" style="min-height:220px;font:12.5px/1.45 ui-monospace,Menlo,Consolas,monospace"></textarea>
 <div class="linha" style="margin-top:10px">
  <label style="display:flex;gap:6px;align-items:center;font-size:13px" title="O LexML não tem vaga para tudo o que o LexJson guarda. Com esta opção, o restante vai para o MetadadoProprietario, e a volta reconstrói o original campo por campo."><input type="checkbox" id="ljProp" checked> guardar no metadado proprietário o que o LexML não tem onde guardar</label>
 </div>
 <div class="linha">
  <button class="pri" id="bLjIda" title="LexJson para o XML do LexML">Converter para o LexML</button>
  <button class="sec" id="bLjVolta" title="XML do LexML de volta para o LexJson, comparado com o original">Fazer a volta</button>
  <button class="sec" id="bLjCamada" title="Fatos do grafo com estado e evidência: o que o LexJson não registra">Camada semântica</button>
  <button class="sec" id="bLjRestaurar">Restaurar o exemplo</button>
 </div>
 <div id="saidaLj"></div>
</section>
'''

SCRIPT = '''<script src="lexjson.js"></script>
<script>
(function(){
  const $=s=>document.querySelector(s), esc=s=>String(s==null?'':s).split('&').join('&amp;').split('<').join('&lt;').split('>').join('&gt;').split('"').join('&quot;');
  const selo=(t,c)=>`<span class="selo ${c}">${esc(t)}</span>`;
  let EXEMPLO='', CATALOGO={}, ULTIMO_XML='';
  async function carregar(){
    try{
      EXEMPLO=await (await fetch('lexjson-exemplo.json')).text();
      CATALOGO=JSON.parse(await (await fetch('lexjson-catalogo.json')).text());
      $('#ljEntrada').value=EXEMPLO;
    }catch(e){ $('#saidaLj').innerHTML='<div class="cartao">Abra a demonstração por um servidor (por exemplo, o GitHub Pages) para carregar o exemplo.</div>'; }
  }
  function ler(){ try{ return JSON.parse($('#ljEntrada').value); }catch(e){ $('#saidaLj').innerHTML=`<div class="cartao">${selo('JSON inválido','perigo')} ${esc(e.message)}</div>`; return null; } }
  function relatorio(r){
    const nm=Object.entries(r.nao_mapeados);
    return `<table><tr><th>Item</th><th>Quantidade</th></tr>
      <tr><td title="A URN da norma alterada não está no bloco de alteração do LexJson. O conversor não a inventa: a camada semântica a deriva, com estado e evidência.">Alterações sem URN de destino no arquivo</td><td>${r.alteracoes_sem_urn_de_destino}</td></tr>
      <tr><td title="O perfil rígido do LexML não admite tabela dentro de dispositivo. A tabela vai como texto, linha a linha.">Tabelas dentro de dispositivo</td><td>${r.tabelas_em_dispositivo}</td></tr>
      <tr><td>Blocos guardados no metadado proprietário</td><td>${r.blocos_guardados_no_proprietario}</td></tr>
      ${nm.map(([k,v])=>`<tr><td>${esc(k)}</td><td>${v}</td></tr>`).join('')}</table>`;
  }
  function ida(){
    const d=ler(); if(!d)return;
    const r=OLBLexJson.lexjsonParaLexml(d,$('#ljProp').checked); ULTIMO_XML=r.xml;
    $('#saidaLj').innerHTML=`<div class="cartao"><h3>XML do LexML</h3><div class="meta">Esquema 4.1.0, perfil rígido. A validação oficial no esquema roda no pacote (lexjson/testar.py), porque o esquema não acompanha a demonstração.</div>
      <pre class="mono" style="white-space:pre-wrap;font-size:12px;max-height:340px;overflow:auto">${esc(r.xml)}</pre></div>
      <div class="cartao"><h3>Relatório da conversão</h3>${relatorio(r.relatorio)}</div>`;
  }
  function volta(){
    const d=ler(); if(!d)return;
    if(!ULTIMO_XML){ ida(); }
    const prop=$('#ljProp').checked;
    const r=OLBLexJson.lexjsonParaLexml(d,prop); ULTIMO_XML=r.xml;
    const b=OLBLexJson.lexmlParaLexjson(r.xml);
    const ig=OLBLexJson.igual(b,d);
    const art=OLBLexJson.igual((b.document.norm.articulation||{}),(d.document.norm.articulation||{}));
    $('#saidaLj').innerHTML=`<div class="cartao"><h3>Volta: XML do LexML para o LexJson</h3>
      <p>${ig?selo('idêntico ao original','ok'):selo('diferente do original','aviso')} ${art?selo('estrutura e texto preservados','ok'):selo('estrutura ou texto mudaram','perigo')}</p>
      <div class="meta">${prop?'Com o metadado proprietário, a volta reconstrói o LexJson campo por campo.':'Sem o metadado proprietário, volta só o que o LexML guarda. O que faltou está no relatório da conversão.'}</div>
      <pre class="mono" style="white-space:pre-wrap;font-size:12px;max-height:300px;overflow:auto">${esc(JSON.stringify(b,null,1))}</pre></div>`;
  }
  function camada(){
    const d=ler(); if(!d)return;
    const c=OLBLexJson.camadaSemantica(d,CATALOGO);
    const rel=c.relacoes.map((r,i)=>`<div class="cartao"><h3>R${i+1}: ${esc(r.origem)} altera ${esc(r.destino)}</h3>
      <p>${selo('declarada pelo texto','neutro')} ${selo('pendente','aviso')}</p>
      <div class="meta" title="O LexJson da norma alteradora traz o novo texto, mas não o texto anterior do alvo: nenhuma versão é gerada (regras R41 e R54).">Causa da pendência: texto anterior do alvo ausente. Datas de publicação e vigência ausentes no arquivo: nenhuma data é estimada (R30 e R49).</div>
      <div class="texto">${esc(r.citado)}</div>
      <div class="meta">Evidência: remissão ${esc(r.href)}, convertida pelo catálogo em ${esc(r.urn)}.</div></div>`).join('');
    const fora=c.resumo.fora_do_grafo.map(f=>`<tr><td>${esc(f.bloco)}</td><td>${selo(f.causa,'perigo')}</td><td class="meta">${esc(f.motivo)}</td></tr>`).join('');
    $('#saidaLj').innerHTML=`<div class="cartao"><h3>O que a camada semântica acrescenta</h3><div class="meta">O LexJson guarda a estrutura, o texto e a ${esc(c.resumo.conferencia)}. A camada acrescenta a relação entre normas, com tipo, origem, estado e evidência. Só entra no grafo o que o arquivo sustenta.</div></div>`
      +(rel||'<div class="cartao">Nenhuma relação com alvo resolvido.</div>')
      +(fora?`<div class="cartao"><h3>Fora do grafo: sem alvo, nada é fabricado</h3><table><tr><th>Bloco</th><th>Causa</th><th>Motivo</th></tr>${fora}</table></div>`:'')
      +`<div class="cartao"><h3>Fatos em Turtle</h3><div class="meta">Os mesmos de docs/lexjson-exemplo.ttl, que conformam às regras de shapes.ttl.</div><pre class="mono" style="white-space:pre-wrap;font-size:12px;max-height:340px;overflow:auto">${esc(c.turtle)}</pre></div>`;
  }
  $('#bLjIda').onclick=ida; $('#bLjVolta').onclick=volta; $('#bLjCamada').onclick=camada;
  $('#bLjRestaurar').onclick=()=>{ $('#ljEntrada').value=EXEMPLO; $('#saidaLj').innerHTML=''; ULTIMO_XML=''; };
  carregar();
})();
</script>
'''

def injetar(html):
    if 'data-aba="lexjson"' in html:
        return html
    marca_nav = ' <button role="tab" aria-selected="false" data-aba="regras">Regras</button>\n'
    assert marca_nav in html
    html = html.replace(marca_nav, marca_nav + BOTAO, 1)
    marca_sec = '<div class="rodape">'
    assert marca_sec in html
    html = html.replace(marca_sec, SECAO + marca_sec, 1)
    marca_fim = '</body>'
    assert marca_fim in html
    html = html.replace(marca_fim, SCRIPT + marca_fim, 1)
    return html

def main():
    p = os.path.join(DEMO, 'index.html')
    html = open(p, encoding='utf-8').read()
    open(p, 'w', encoding='utf-8').write(injetar(html))
    shutil.copy(os.path.join(LJ, 'lexjson.js'), os.path.join(DEMO, 'lexjson.js'))
    shutil.copy(os.path.join(LJ, 'exemplos', 'lei-99002-sintetica.lexjson.json'), os.path.join(DEMO, 'lexjson-exemplo.json'))
    shutil.copy(os.path.join(LJ, 'exemplos', 'catalogo-sintetico.json'), os.path.join(DEMO, 'lexjson-catalogo.json'))
    print('aba LexJson montada em', DEMO)

if __name__ == '__main__':
    main()
