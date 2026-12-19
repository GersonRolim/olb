# OLB v2.3.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Acrescenta à demonstração no navegador (docs/demo) as abas "Ciclo de vida do ato" e "Dados inválidos".

As duas leem a ABox docs/hierarquia-infralegal.ttl e as regras de docs/shapes.ttl no momento da montagem:
nada é digitado à mão, exceto os textos explicativos e as fontes, que são conferidas e citadas.
Gera docs/demo/ciclo.json e docs/demo/invalidos.json. Roda ao fim de motor/exportar_demo.py. Sem expressão regular."""
import os, json
from rdflib import Graph, Namespace, URIRef, Literal, XSD
from rdflib.namespace import RDFS
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(RAIZ, 'docs'); DEMO = os.path.join(DOCS, 'demo')
OLB = Namespace('https://w3id.org/olb#'); OLBV = Namespace('https://w3id.org/olb/vocab#'); HI = Namespace('https://w3id.org/olb/hi#')
SH = Namespace('http://www.w3.org/ns/shacl#')

ATOS = ['ResCNSP496_2026', 'ResSUSEP081_2026', 'ResCNSP407_2021', 'ResSUSEP067_2025']
PAPEL = {'ResCNSP496_2026': 'Ato vigente, com aplicação obrigatória separada', 'ResSUSEP081_2026': 'Ato vigente, sem marco de aplicação separado',
         'ResCNSP407_2021': 'Ato revogado pela Resolução CNSP nº 496/2026', 'ResSUSEP067_2025': 'Ato revogado pela Resolução SUSEP nº 81/2026'}
FONTES = {
 'ResCNSP496_2026': ['Deliberação, epígrafe, publicação no DOU, vigência (art. 54) e aplicação (arts. 46 e 50): conferidas no DOU de 16.12.2026. Art. 50, parágrafo único: os contratos anteriores observam a resolução quando vinculados a planos adaptados até 04.01.2027.'],
 'ResSUSEP081_2026': ['Preâmbulo (reunião ordinária de 25.03.2026), epígrafe e arts. 17 e 18: documento oficial hospedado pela SUSEP.', 'O texto não traz regra de transição nem data de aplicação separada: a ausência de marco é uma observação sobre a fonte e fica em nota.'],
 'ResCNSP407_2021': ['Epígrafe (29.03.2021), deliberação em sessão ordinária de 26.03.2021 (preâmbulo) e vigência em 1º.04.2021 (art. 32): documento oficial hospedado pela SUSEP.', 'Publicação em 31.03.2021, Seção 1, p. 162-163: informativo do Conselho da Justiça Federal, fonte institucional. O fac-símile do DOU não foi lido.'],
 'ResSUSEP067_2025': ['Deliberação (05.11.2025), epígrafe (06.11.2025) e vigência (art. 14, 08.11.2025): página 51 do DOU nº 213, de 07.11.2025, em reprodução do fac-símile hospedada por terceiro, e não no servidor da Imprensa Nacional.', 'A publicação em 07.11.2025, Seção 1, p. 51, consta também do art. 17 da Resolução SUSEP nº 81/2026, em documento oficial da SUSEP.']}

def val(g, s, p):
    v = g.value(s, p); return str(v) if v is not None else None

def ciclo():
    g = Graph(); g.parse(os.path.join(DOCS, 'hierarquia-infralegal.ttl'))
    atos = []
    for a in ATOS:
        s = HI[a]
        emissor = g.value(s, OLB.emitidaPor); publico = g.value(s, OLB.tornadaPublicaPor)
        passos = []
        for rot, p, dica in (('Deliberação', OLB.dataDeliberacao, 'Dia em que o órgão decidiu o ato, em sessão ou reunião.'),
                             ('Epígrafe', OLB.dataEpigrafe, 'Data que consta no título do ato.'),
                             ('Publicação no Diário Oficial da União', OLB.dataPublicacao, 'Dia em que o ato foi tornado público oficialmente.'),
                             ('Início da vigência', OLB.inicioVigencia, 'Vigorar: o ato passa a existir como norma em vigor.'),
                             ('Aplicação obrigatória', OLB.inicioAplicacaoObrigatoria, 'Aplicar: a partir de quando a regra vale para os casos a que se refere. Só aparece quando o ato separa essa data da vigência.'),
                             ('Fim da vigência', OLB.fimVigencia, 'Dia em que outro ato passou a valer no lugar deste (data exclusiva).')):
            d = val(g, s, p)
            if d: passos.append({'rotulo': rot, 'data': d, 'propriedade': g.namespace_manager.normalizeUri(p), 'dica': dica})
        rels = []
        for r in g.subjects(OLB.tipoRelacao, OLBV.revoga):
            o, d = g.value(r, OLB.origem), g.value(r, OLB.destino)
            if o == s or d == s:
                rels.append({'papel': 'revoga' if o == s else 'revogado por', 'outro': val(g, d if o == s else o, OLB.rotulo), 'inicio_efeito': val(g, r, OLB.inicioEfeito), 'fundamento': val(g, r, OLB.fundamentoLegal)})
        atos.append({'id': a, 'rotulo': val(g, s, OLB.rotulo), 'papel': PAPEL[a], 'emissor': val(g, emissor, OLB.rotulo) if emissor else None,
                     'tornou_publico': val(g, publico, OLB.rotulo) if publico else None, 'passos': passos,
                     'condicao': val(g, s, OLB.condicaoDeAplicacao), 'nota': val(g, s, RDFS.comment), 'relacoes': rels, 'fontes': FONTES[a]})
    return atos

def validar(g):
    from pyshacl import validate
    sh = Graph().parse(os.path.join(DOCS, 'shapes.ttl')); tb = Graph().parse(os.path.join(DOCS, 'olb.ttl')); cat = Graph().parse(os.path.join(DOCS, 'vocab.ttl'))
    _, rg, _ = validate(g + tb + cat, shacl_graph=sh, inference='none', advanced=True)
    out = []
    for r in rg.subjects(SH.resultMessage, None):
        out.append({'regra': str(rg.value(r, SH.resultMessage))[:3], 'severidade': str(rg.value(r, SH.resultSeverity)).rsplit('#', 1)[1], 'mensagem': str(rg.value(r, SH.resultMessage))})
    return sorted(out, key=lambda x: x['regra'])

def invalidos():
    base = Graph(); base.parse(os.path.join(DOCS, 'hierarquia-infralegal.ttl'))
    s = HI.ResCNSP496_2026
    def copia():
        g = Graph(); [g.add(t) for t in base]; return g
    def d(x): return Literal(x, datatype=XSD.date)
    casos = []
    def caso(titulo, mudanca, alterar, porque, original='', alterado=''):
        g = copia(); alterar(g); res = [r for r in validar(g) if r['regra'] in ('R91', 'R92', 'R93', 'R94')]
        casos.append({'titulo': titulo, 'mudanca': mudanca, 'original': original, 'alterado': alterado, 'resultado': res, 'porque': porque})
    casos.append({'titulo': 'Dado original, sem alteração', 'mudanca': 'Resolução CNSP nº 496/2026 como está na ABox: deliberação 17.08.2026, epígrafe 17.08.2026, vigência 18.08.2026, aplicação obrigatória 05.01.2027 com condição de aplicação.',
                  'resultado': [r for r in validar(base) if r['regra'] in ('R91', 'R92', 'R93', 'R94')], 'porque': 'Nenhuma regra nova dispara: o ato conforma a todas as regras de shapes.ttl.'})
    caso('Deliberação com duas datas', 'Acrescenta uma segunda data de deliberação, 16.08.2026, ao lado de 17.08.2026.',
         lambda g: g.add((s, OLB.dataDeliberacao, d('2026-08-16'))), 'Neste campo, a OLB admite uma única data de deliberação por ato. O exemplo acrescenta uma segunda data e viola essa restrição, o que a regra rejeita como violação.', 'olb:dataDeliberacao "2026-08-17"', 'olb:dataDeliberacao "2026-08-17", "2026-08-16"')
    def sem_condicao(g): g.remove((s, OLB.condicaoDeAplicacao, None))
    caso('Aplicação obrigatória sem condição de aplicação', 'Remove a condição de aplicação e mantém a data de 05.01.2027.', sem_condicao,
         'Uma data isolada não diz a quem a aplicação se refere. Aqui, a condição é "contratos formados ou renovados a partir de…". Sem ela, a regra rejeita como violação.', 'olb:inicioAplicacaoObrigatoria "2027-01-05" ;\nolb:condicaoDeAplicacao "Contratos de seguros de danos formados ou renovados a partir desta data…"', 'olb:inicioAplicacaoObrigatoria "2027-01-05"   (sem condição)')
    def deliberacao_tarde(g): g.remove((s, OLB.dataDeliberacao, None)); g.add((s, OLB.dataDeliberacao, d('2026-08-20')))
    caso('Deliberação posterior à epígrafe', 'Troca a deliberação de 17.08.2026 por 20.08.2026, depois da epígrafe.', deliberacao_tarde,
         'O ato costuma ser datado depois de deliberado. A ordem inversa pede conferência da fonte, e por isso é aviso, não violação.', 'olb:dataDeliberacao "2026-08-17"  (epígrafe: 2026-08-17)', 'olb:dataDeliberacao "2026-08-20"  (epígrafe: 2026-08-17)')
    def aplicacao_cedo(g): g.remove((s, OLB.inicioAplicacaoObrigatoria, None)); g.add((s, OLB.inicioAplicacaoObrigatoria, d('2026-08-01')))
    caso('Aplicação obrigatória anterior à vigência', 'Troca a aplicação de 05.01.2027 por 01.08.2026, antes da vigência de 18.08.2026.', aplicacao_cedo,
         'Em regra, um ato não se aplica antes de vigorar. Há exceções, como a norma de efeito retroativo, e por isso a regra avisa e pede conferência.', 'olb:inicioAplicacaoObrigatoria "2027-01-05"  (vigência: 2026-08-18)', 'olb:inicioAplicacaoObrigatoria "2026-08-01"  (vigência: 2026-08-18)')
    return casos

BOTOES = ' <button role="tab" aria-selected="false" data-aba="ciclo">Ciclo de vida do ato</button>\n <button role="tab" aria-selected="false" data-aba="invalidos">Dados inválidos</button>\n'
SECOES = '''<section id="ciclo" hidden>
 <div class="cartao"><h3>Da deliberação à aplicação: o ciclo de vida de quatro Resoluções reais</h3>
  <div class="meta"><b>Dados: atos reais.</b> Cada data abaixo é lida da <abbr title="ABox: a parte da ontologia que guarda os fatos (os atos e suas datas), e não as definições. Arquivo docs/hierarquia-infralegal.ttl.">ABox</abbr> de exemplo da OLB, versão 2.2.0. <abbr title="Vigorar é o ato entrar em vigor. Aplicar é a regra passar a valer para os casos a que se refere. As duas datas podem coincidir, e podem se separar.">Vigência e aplicação</abbr> são fatos distintos, e a OLB os registra em propriedades diferentes. Passe o mouse ou toque nos termos sublinhados para ler a explicação.</div></div>
 <div id="saidaCiclo"></div>
</section>
<section id="invalidos" hidden>
 <div class="cartao"><h3>O que acontece quando o dado está errado</h3>
  <div class="meta"><b>Dados: um ato real, com alterações criadas para testar as regras.</b> Cada caso parte da Resolução CNSP nº 496/2026, altera uma informação e mostra o resultado das regras de <abbr title="shapes.ttl: arquivo com as 93 regras de validação da OLB, escritas em SHACL (Shapes Constraint Language, a linguagem do W3C para validar grafos).">shapes.ttl</abbr> Os resultados foram calculados com as regras do pacote durante a geração da demonstração. Eles não são validação interativa no navegador. <abbr title="Violação: erro de preenchimento. O dado não conforma à regra e deve ser corrigido.">Violação</abbr> pede correção. <abbr title="Aviso: a combinação de dados requer conferência da fonte antes de ser aceita.">Aviso</abbr> pede conferência.</div></div>
 <div id="saidaInv"></div>
</section>
'''
SCRIPT = '''<script>
(function(){
  const $=s=>document.querySelector(s), esc=s=>String(s==null?'':s).split('&').join('&amp;').split('<').join('&lt;').split('>').join('&gt;').split('"').join('&quot;');
  const selo=(t,c)=>`<span class="selo ${c}">${esc(t)}</span>`;
  const br=d=>d?d.split('-').reverse().join('.'):'';
  const dias=(a,b)=>Math.round((new Date(b)-new Date(a))/86400000), ROT={'Deliberação':['da','a','deliberação'],'Epígrafe':['da','a','data da epígrafe'],'Publicação no Diário Oficial da União':['da','a','publicação'],'Início da vigência':['do','o','início da vigência'],'Aplicação obrigatória':['da','a','aplicação obrigatória'],'Fim da vigência':['do','o','fim da vigência']}, NUM={1:'Um dia',2:'Dois dias',3:'Três dias',4:'Quatro dias'}, apos=(n,r)=>{const x=ROT[r]; return n===0?`No mesmo dia ${x[0]} ${x[2]}.`:`${NUM[n]||n+' dias'} após ${x[1]} ${x[2]}.`;};
  async function ciclo(){
    try{
      const atos=await (await fetch('ciclo.json')).json();
      $('#saidaCiclo').innerHTML=atos.map(a=>{
        const p=a.passos;
        const lis=p.map((x,i)=>`<li><b>${esc(br(x.data))}</b> · <span title="${esc(x.dica)}" style="border-bottom:1px dotted">${esc(x.rotulo)}</span>${i>0?`<div class="meta">${esc(apos(dias(p[i-1].data,x.data),p[i-1].rotulo))}</div>`:''}<div class="mono">${esc(x.propriedade)}</div></li>`).join('');
        const rel=a.relacoes.map(r=>`<p>${selo(r.papel,'neutro')} ${esc(r.outro)}. Efeito desde ${esc(br(r.inicio_efeito))}. <span class="meta">Fundamento: ${esc(r.fundamento)}.</span></p>`).join('');
        const apl=(a.condicao?`<div class="texto" title="olb:condicaoDeAplicacao"><b>Aplicação obrigatória.</b> ${esc(a.condicao)}</div>`:'')+(a.nota?`<div class="texto" style="border-left-color:var(--ambar);background:var(--ambar2)" title="rdfs:comment"><b>${a.condicao?'Adaptação e contratos anteriores':'Nota sobre a fonte'}.</b> ${esc(a.nota)}</div>`:'');
        return `<div class="cartao"><h3>${esc(a.rotulo)}</h3><div class="meta">${esc(a.papel)}. Decidido por ${esc(a.emissor)}${a.tornou_publico?`, tornado público por ${esc(a.tornou_publico)}`:''}.</div>
          <ol class="trilha">${lis}</ol>${apl}${rel}
          <details><summary class="meta">Fontes e limites de acesso</summary>${a.fontes.map(f=>`<p class="meta">${esc(f)}</p>`).join('')}</details></div>`;
      }).join('');
    }catch(e){ $('#saidaCiclo').innerHTML='<div class="cartao">Abra a demonstração por um servidor (por exemplo, o GitHub Pages) para carregar os dados.</div>'; }
  }
  async function invalidos(){
    try{
      const cs=await (await fetch('invalidos.json')).json();
      $('#saidaInv').innerHTML=cs.map(c=>{
        const r=c.resultado.length?c.resultado.map(x=>`${selo(x.regra+' · '+(x.severidade==='Warning'?'aviso':'violação'),x.severidade==='Warning'?'aviso':'perigo')} ${esc(x.mensagem)}`).join('<br>'):selo('nenhuma regra nova dispara','ok');
        return `<div class="cartao"><h3>${esc(c.titulo)}</h3><div class="meta">O que mudou</div><div class="texto">${esc(c.mudanca)}</div>${c.original?`<div class="meta">Valor original</div><pre class="mono" style="white-space:pre-wrap">${esc(c.original)}</pre><div class="meta">Valor alterado</div><pre class="mono" style="white-space:pre-wrap">${esc(c.alterado)}</pre>`:''}<div class="meta">Resultado das regras</div><p>${r}</p><div class="meta">${c.resultado.some(x=>x.severidade!=='Warning')?'Violação: o dado não conforma à restrição do modelo e deve ser corrigido. ':(c.resultado.length?'Aviso: a combinação de datas requer conferência da fonte, e o aviso não comprova que ela seja juridicamente admissível. ':'')}Por quê: ${esc(c.porque)}</div></div>`;
      }).join('');
    }catch(e){ $('#saidaInv').innerHTML='<div class="cartao">Abra a demonstração por um servidor para carregar os casos.</div>'; }
  }
  ciclo(); invalidos();
})();
</script>
'''
def injetar(html):
    if 'data-aba="ciclo"' in html: return html
    marca = ' <button role="tab" aria-selected="false" data-aba="regras">Regras</button>\n'
    assert marca in html; html = html.replace(marca, marca + BOTOES, 1)
    assert '<div class="rodape">' in html; html = html.replace('<div class="rodape">', SECOES + '<div class="rodape">', 1)
    assert '</body>' in html; return html.replace('</body>', SCRIPT + '</body>', 1)

def main():
    json.dump(ciclo(), open(os.path.join(DEMO, 'ciclo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(invalidos(), open(os.path.join(DEMO, 'invalidos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    p = os.path.join(DEMO, 'index.html'); html = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8').write(injetar(html))
    print('abas Ciclo de vida do ato e Dados inválidos montadas em', DEMO)

if __name__ == '__main__': main()
