# OLB v2.3.0 (em desenvolvimento) · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Acrescenta a aba "Roteador" à interface do motor (motor/static/index.html) e à demonstração no navegador (docs/demo).

No servidor (python3 motor/api.py) a aba chama as rotas /api/roteador/*, que usam o roteador em Python.
No navegador sem servidor, a aba usa a porta em JavaScript (docs/demo/roteador.js) e só DECIDE: o navegador não chama modelo.
Gera docs/demo/roteador.js, docs/demo/roteador-politica.json e motor/testes/esperado_roteador.json (decisões do Python para o teste de paridade).
Roda ao fim de motor/exportar_demo.py e pode ser rodado sozinho. Idempotente. Sem expressão regular."""
import os, sys, json, shutil, itertools
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO = os.path.join(RAIZ, 'docs', 'demo'); MOTOR = os.path.join(RAIZ, 'motor')
sys.path.insert(0, MOTOR)
from roteador.roteador import Roteador, carregar_politica

CPF_OK = '529.982.247-25'
TEXTOS = ['o que é um dispositivo legal', 'contribuinte %s consultou o processo' % CPF_OK, 'protocolo 529.982.247-24 sem dígito verificador correto', 'fale com maria@exemplo.org.',
          'CPF 52998224725 colado', 'chave AIza' + 'y' * 40 + ' no texto', 'GEMINI_API_KEY=AQ.' + 'x' * 50, 'email quebrado maria@exemplo e ponto final.', '', 'texto comum sem dado pessoal']
TAREFAS = ['geral', 'extracao', 'resumo', 'medico_sintetico', 'tarefa_desconhecida']
DECLARADAS = [None, 'publico', 'restrito', 'pessoal', 'invalida']
SAUDES = [{}, {'slm-local': False}, {'nuvem-gemini': False}, {'slm-local': False, 'nuvem-gemini': False}, {'dominio-medico-local': False}]

def variantes(P):
    """A política real e variantes que exercitam o limite do mínimo, a ordem de custo e o preço desconhecido."""
    import copy
    lim = copy.deepcopy(P); lim['modelos'][0]['qualidade']['geral'] = 0.8            # qualidade exatamente igual ao mínimo
    custo = copy.deepcopy(P); nb = copy.deepcopy(P['modelos'][2]); nb['id'] = 'nuvem-b'; nb['preco_mil_tokens'] = 0.1
    nc = copy.deepcopy(P['modelos'][2]); nc['id'] = 'nuvem-c'; nc['preco_mil_tokens'] = None
    custo['modelos'][2]['preco_mil_tokens'] = 0.2; custo['modelos'] += [nb, nc]
    alto = copy.deepcopy(P); alto['qualidade_minima'] = {'geral': 0.51, 'extracao': 1.0, 'resumo': 1.0001}
    semm = copy.deepcopy(P); semm['qualidade_minima']['medico_sintetico'] = 0.5   # modelo sem medida com mínimo exigido
    return [('real', P), ('limite_do_minimo', lim), ('ordem_de_custo', custo), ('minimos_altos', alto), ('sem_medida_com_minimo', semm)]

def esperado(P):
    saida = []
    for nome, Pv in variantes(P):
        R = Roteador(Pv); ids = [m['id'] for m in Pv['modelos']]; chamadas = []
        saudes = SAUDES if nome == 'real' else [{}, {ids[0]: False}]
        textos = TEXTOS if nome == 'real' else ['o que é um dispositivo legal', 'contribuinte %s' % CPF_OK]
        for tx, ta, de, sa in itertools.product(textos, TAREFAS, DECLARADAS, saudes):
            chamadas.append({'texto': tx, 'tarefa': ta, 'declarada': de, 'saude': sa, 'decisao': R.decidir(tx, ta, de, sa)})
        saida.append({'nome': nome, 'politica': Pv, 'chamadas': chamadas})
    return {'versao_politica': P['versao_politica'], 'variantes': saida}

BOTAO = ' <button role="tab" aria-selected="false" data-aba="roteador">Roteador</button>\n'
SECAO = '''<section id="roteador" hidden>
 <div class="cartao" style="margin-bottom:12px"><b>Roteador de modelos (OLB 2.3.0, em desenvolvimento).</b> Decide para qual modelo um pedido pode ir, em cinco passos ordenados:
  classe do dado, custódia e exigências legais, qualidade medida, custo e latência, disponibilidade. Os passos 1 e 2 são restrição e nunca cedem a custo, qualidade ou disponibilidade.
  <div class="meta" id="rtModo"></div></div>
 <div class="linha">
  <div style="flex:1;min-width:280px"><label for="rtTexto">Texto do pedido (use só texto sintético ou público)</label><textarea id="rtTexto" rows="3" style="width:100%">o que é um dispositivo legal</textarea></div>
  <div><label for="rtTarefa">Tarefa</label><select id="rtTarefa"><option>geral</option><option>extracao</option><option>resumo</option><option>medico_sintetico</option></select></div>
  <div><label for="rtClasse">Classe declarada</label><select id="rtClasse"><option value="">sem declaração (padrão restrito)</option><option>publico</option><option>restrito</option><option>pessoal</option></select></div>
 </div>
 <div class="linha" id="rtSaude" style="margin-top:8px"></div>
 <div class="linha" style="margin-top:8px"><button class="pri" id="rtDecidir">Decidir a rota</button><button id="rtExecutar" hidden>Executar de verdade (servidor com modelos)</button></div>
 <div id="saidaRoteador"></div>
 <h2 style="font-size:18px;margin:22px 0 6px">Qualidade medida na política</h2><div id="rtPolitica"></div>
</section>
'''
SCRIPT = '''<script>
(function(){
  const $=s=>document.querySelector(s), esc=s=>String(s==null?'':s).split('&').join('&amp;').split('<').join('&lt;').split('>').join('&gt;').split('"').join('&quot;');
  const selo=(t,c)=>`<span class="selo ${c}">${esc(t)}</span>`;
  let POL=null, MODO='servidor', REAL=false;
  async function chamar(u,o){ const r=await fetch(u,o); return r.json(); }
  async function iniciar(){
    try{
      if(window.OLB_LOCAL && window.OLBRoteador){ MODO='navegador'; POL=await (await fetch('roteador-politica.json')).json(); }
      else{ POL=await chamar('/api/roteador/politica'); const e=await chamar('/api/roteador/estado'); REAL=!!e.real_habilitado; }
    }catch(e){ $('#rtModo').textContent='Abra a demonstração por um servidor (ou rode python3 motor/api.py) para carregar a política do roteador.'; return; }
    $('#rtModo').innerHTML=MODO==='navegador'?'Modo navegador: apenas SIMULA a decisão com a porta em JavaScript. Nenhum modelo é chamado.':'Modo servidor: a decisão vem do roteador em Python.'+(REAL?' Execução real habilitada (OLB_ROTEADOR_REAL=1).':' Execução real desligada.');
    $('#rtExecutar').hidden=!REAL;
    $('#rtSaude').innerHTML='<span class="meta">Modelo fora do ar (simulação do passo 5):</span> '+POL.modelos.map(m=>`<label style="display:inline-block;margin-right:12px"><input type="checkbox" data-mid="${esc(m.id)}"> ${esc(m.rotulo)}</label>`).join('');
    const min=POL.qualidade_minima||{};
    $('#rtPolitica').innerHTML=`<div style="overflow:auto"><table><tr><th>Modelo</th><th>Onde</th><th>Tarefa</th><th>Qualidade medida</th><th>Amostra</th><th>Data</th></tr>`+POL.modelos.map(m=>{
      const ts=m.tarefas.map(t=>{ const q=(m.qualidade||{})[t]; return `<tr><td>${esc(m.rotulo)}</td><td>${esc(m.onde)}</td><td>${esc(t)}</td><td>${q===undefined?'não medida':esc(q)}</td><td>${q===undefined?'':esc(((m.medicao||{}).amostra||{})[t])}</td><td>${q===undefined?'':esc((m.medicao||{}).data)}</td></tr>`; }); return ts.join(''); }).join('')+`</table></div><div class="meta">Mínimo por tarefa: ${esc(JSON.stringify(min))}. ${esc(POL.observacao||'')}</div>`;
  }
  function pintar(d){
    const nome={publico:'neutro',restrito:'aviso',pessoal:'perigo'};
    let h=`<div class="cartao" style="margin-top:12px">Classe do dado: ${selo(d.classe,nome[d.classe]||'neutro')} ${d.passos[0].detectado.length?selo('detectado: '+d.passos[0].detectado.join(', '),'perigo'):''}<br>`+
      (d.sem_rota?`${selo('SEM ROTA','perigo')} motivo: <b>${esc(d.motivo_sem_rota)}</b>. O roteador falha fechado: nada é enviado a nenhum modelo.`:`Escolhido: <b>${esc(d.escolhido)}</b>. Reserva: ${d.reserva.length?esc(d.reserva.join(', ')):'nenhuma'}.`)+`</div>`;
    h+=d.passos.map(p=>{ const c=Object.assign({},p); delete c.passo; delete c.nome; return `<div class="cartao" style="margin-top:8px"><b>Passo ${p.passo}. ${esc(p.nome)}</b><div class="mono" style="white-space:pre-wrap">${esc(JSON.stringify(c))}</div></div>`; }).join('');
    return h;
  }
  function corpo(){ const saude={}; document.querySelectorAll('#rtSaude input').forEach(i=>{ if(i.checked) saude[i.dataset.mid]=false; }); return {texto:$('#rtTexto').value,tarefa:$('#rtTarefa').value,classe:$('#rtClasse').value||null,saude:saude}; }
  async function decidir(){
    if(!POL) return; const j=corpo(); let d;
    if(MODO==='navegador') d=window.OLBRoteador.decidir(POL,j.texto,j.tarefa,j.classe,j.saude);
    else d=await chamar('/api/roteador/decidir',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(j)});
    $('#saidaRoteador').innerHTML=pintar(d);
  }
  async function executar(){
    const j=corpo(); const r=await fetch('/api/roteador/executar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(j)}); const x=await r.json();
    $('#saidaRoteador').innerHTML=(x.erro?`<div class="cartao">${selo('não executou','perigo')} ${esc(x.erro)}</div>`:`<div class="cartao">${selo('executado','ok')} modelo: <b>${esc(x.modelo_usado)}</b>, ${esc(x.latencia_ms)} ms, registro nº ${esc((x.registro||{}).seq)}, hash ${esc(((x.registro||{}).hash||'').slice(0,16))}…<br>${esc(x.resposta)}</div>`)+(x.decisao?pintar(x.decisao):'');
  }
  document.addEventListener('DOMContentLoaded',()=>{ iniciar(); $('#rtDecidir').onclick=decidir; $('#rtExecutar').onclick=executar; });
  if(document.readyState!=='loading'){ iniciar(); $('#rtDecidir').onclick=decidir; $('#rtExecutar').onclick=executar; }
})();
</script>
'''
def injetar(html, navegador):
    if 'data-aba="roteador"' in html:
        # A demonstração é derivada de motor/static/index.html, que já traz a aba. Falta só carregar a porta em JavaScript.
        if navegador and 'src="roteador.js"' not in html and SCRIPT in html: html = html.replace(SCRIPT, '<script src="roteador.js"></script>\n' + SCRIPT, 1)
        return html
    assert '</nav>' in html and '<div class="rodape">' in html and '</body>' in html
    html = html.replace('</nav>', BOTAO + '</nav>', 1)
    html = html.replace('<div class="rodape">', SECAO + '<div class="rodape">', 1)
    return html.replace('</body>', ('<script src="roteador.js"></script>\n' if navegador else '') + SCRIPT + '</body>', 1)

def main():
    P = carregar_politica()
    shutil.copy(os.path.join(MOTOR, 'roteador', 'roteador.js'), os.path.join(DEMO, 'roteador.js'))
    json.dump(P, open(os.path.join(DEMO, 'roteador-politica.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(esperado(P), open(os.path.join(MOTOR, 'testes', 'esperado_roteador.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for caminho, nav in ((os.path.join(MOTOR, 'static', 'index.html'), False), (os.path.join(DEMO, 'index.html'), True)):
        html = open(caminho, encoding='utf-8').read(); novo = injetar(html, nav)
        if novo != html: open(caminho, 'w', encoding='utf-8').write(novo)
    print('aba Roteador montada, e esperado_roteador.json com', sum(len(v['chamadas']) for v in esperado(P)['variantes']), 'decisões do Python')

if __name__ == '__main__':
    main()
