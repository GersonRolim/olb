# OLB v2.0.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Testes dos conversores LexJson <-> LexML e da camada semântica, sobre o exemplo sintético. Sem expressão regular.

  python3 testar.py                       testes 1 a 6 e 8
  python3 testar.py --xsd lexml-br-rigido.xsd   também valida o XML no esquema oficial do LexML (teste 7)

O esquema do LexML não acompanha o pacote (licença GPL-2.0, repositório lexml/lexml-xml-schemas). O teste 7 usa o
xmllint e o caminho do esquema informado. O teste 5 usa o Node 18 ou superior, quando disponível.
"""
import json, os, subprocess, sys, copy
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import conversor as C
import camada_semantica as S

EX = os.path.join(AQUI, 'exemplos', 'lei-99002-sintetica.lexjson.json')
CAT = os.path.join(AQUI, 'exemplos', 'catalogo-sintetico.json')
doc = json.load(open(EX, encoding='utf-8'))
cat = json.load(open(CAT, encoding='utf-8'))
ok = True

def confere(nome, cond, detalhe=''):
    global ok
    print(('ok    ' if cond else 'FALHA ') + nome + (('  ' + detalhe) if detalhe else ''))
    ok = ok and cond

# 1. ida e volta com o metadado proprietário: o LexJson volta idêntico
xml, rel = C.lexjson_para_lexml(doc)
confere('1 ida e volta idêntica (modo proprietário)', C.lexml_para_lexjson(xml) == doc)

# 2. sem o metadado proprietário: volta o que o LexML guarda, e o relatório diz o que faltou
xml2, rel2 = C.lexjson_para_lexml(doc, proprietario=False)
v2 = C.lexml_para_lexjson(xml2)
confere('2 sem proprietário: estrutura e texto preservados',
        v2['document']['norm']['articulation'] == doc['document']['norm']['articulation'])
confere('2 sem proprietário: o relatório aponta o bloco de conversão sem vaga',
        any('bloco de conversão' in k for k in rel2['nao_mapeados']), str(rel2['nao_mapeados']))

# 3. a camada semântica gera o grafo publicado em docs/lexjson-exemplo.ttl
ttl, resumo = S.gerar(doc, cat)
publicado = open(os.path.join(RAIZ, 'docs', 'lexjson-exemplo.ttl'), encoding='utf-8').read()
confere('3 camada semântica reproduz docs/lexjson-exemplo.ttl', ttl == publicado)

# 4. nada é fabricado: sem catálogo, e com identificador sem o artigo, fica fora do grafo
_, r_sem = S.gerar(doc, {})
confere('4 remissão fora do catálogo: nenhuma relação, causa citação incompleta',
        r_sem['relacoes_pendentes'] == 0 and r_sem['fora_do_grafo'][0]['causa'] == 'citação incompleta')
d4 = copy.deepcopy(doc)
alt = d4['document']['norm']['articulation']['children'][0]['children'][0]['children'][0]
alt['children'] = [{'kind': 'paragraph', 'id': 'art1_cpt_alt1_par3', 'label': '§ 3º', 'quote': {'opens': True, 'closes': True},
                    'blocks': [{'text': 'A renovação será requerida com antecedência de sessenta dias.'}]}]
_, r_iso = S.gerar(d4, cat)
confere('4 identificador sem o artigo: nenhuma relação, causa alvo não resolvido',
        r_iso['relacoes_pendentes'] == 0 and r_iso['fora_do_grafo'][0]['causa'] == 'alvo não resolvido')

# 5. paridade com a versão em JavaScript (Node)
try:
    js = ("const L=require(%s);const fs=require('fs');const d=JSON.parse(fs.readFileSync(%s,'utf8'));"
          "const c=JSON.parse(fs.readFileSync(%s,'utf8'));const r=L.lexjsonParaLexml(d);"
          "process.stdout.write(JSON.stringify({xml:r.xml,ttl:L.camadaSemantica(d,c).turtle,volta:L.igual(L.lexmlParaLexjson(r.xml),d)}))") % (
        json.dumps(os.path.join(AQUI, 'lexjson.js')), json.dumps(EX), json.dumps(CAT))
    out = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=60).stdout)
    confere('5 JavaScript: mesmo XML, mesma camada, volta idêntica',
            out['xml'] == xml.decode('utf-8') and out['ttl'] == ttl and out['volta'])
except FileNotFoundError:
    print('pulado 5 (Node não encontrado)')

# 6. nenhum arquivo do pacote usa expressão regular
R = 're'   # os padrões são montados por partes, para que esta lista não se acuse a si mesma
proibidos = ('import ' + R + '\n', 'import ' + R + ',', ', ' + R + ',', R + '.match(', R + '.sub(', R + '.search(',
             R + '.findall(', R + '.compile(', 'Reg' + 'Exp(', '.match(' + '/', '.replace(' + '/', '.split(' + '/', '.te' + 'st(')
usa = [f for f in os.listdir(AQUI) if f.endswith(('.py', '.js')) and f != 'testar.py'
       and any(k in open(os.path.join(AQUI, f), encoding='utf-8').read() for k in proibidos)]
confere('6 sem expressão regular', not usa, ', '.join(usa))

# 7. validação no esquema oficial do LexML (opcional)
if '--xsd' in sys.argv:
    xsd = sys.argv[sys.argv.index('--xsd') + 1]
    p = os.path.join(AQUI, 'exemplos', '_saida_teste.xml')
    open(p, 'wb').write(xml)
    r = subprocess.run(['xmllint', '--noout', '--schema', xsd, p], capture_output=True, text=True)
    os.remove(p)
    confere('7 XML válido no esquema do LexML', 'validates' in r.stderr and 'fails' not in r.stderr)

# 8. o grafo gerado conforma às regras da OLB (shapes.ttl), sem alterar a ontologia
try:
    import rdflib, pyshacl
    g = rdflib.Graph().parse(data=ttl, format='turtle')
    ont = rdflib.Graph()
    for f in ('olb.ttl', 'vocab.ttl'):
        ont.parse(os.path.join(RAIZ, 'docs', f))
    sh = rdflib.Graph().parse(os.path.join(RAIZ, 'docs', 'shapes.ttl'))
    conf, _, rel_txt = pyshacl.validate(g, shacl_graph=sh, ont_graph=ont, inference='rdfs', advanced=True)
    confere('8 grafo da camada semântica conforma a shapes.ttl', conf, '' if conf else rel_txt[:400])
except ImportError:
    print('pulado 8 (rdflib e pyshacl não encontrados)')

print('conforma: %s' % ok)
sys.exit(0 if ok else 1)
