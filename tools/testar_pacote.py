# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Testes de pacote da OLB 2.2.0: sintaxe de todos os arquivos Turtle, resolução local das importações pelo catálogo XML, completude das declarações
externas, regressão da correção do art. 50 (AUD-07) e preservação da temporalidade jurídica. Sem expressão regular. Uso: python3 tools/testar_pacote.py"""
import os, sys, xml.etree.ElementTree as ET
from rdflib import Graph, URIRef, Literal, Namespace, RDF, OWL, XSD
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, 'docs')
SK = 'http://www.w3.org/2004/02/skos/core#'; DC = 'http://purl.org/dc/terms/'
OLB = Namespace('https://w3id.org/olb#'); HI = Namespace('https://w3id.org/olb/hi#')
falhas = []
def confere(nome, ok, det=''):
    print('%-5s %s%s' % ('ok' if ok else 'FALHA', nome, ('' if ok else ' · ' + det)))
    if not ok: falhas.append(nome)
arqs = sorted(n for n in os.listdir(D) if n.endswith('.ttl')); G = {}
erros = []
for n in arqs:
    try:
        g = Graph(); g.parse(os.path.join(D, n), format='turtle'); G[n] = g
    except Exception as e: erros.append('%s: %s' % (n, e))
confere('1 sintaxe: todos os %d arquivos Turtle de docs/ são lidos sem erro' % len(arqs), not erros, '; '.join(erros))
cat = {}
raiz = ET.parse(os.path.join(D, 'catalog-v001.xml')).getroot()
for e in raiz:
    if e.tag.endswith('uri'): cat[e.get('name')] = e.get('uri')
confere('2 catálogo XML: bem formado, com 6 IRIs e todos os arquivos existentes', len(cat) == 6 and all(os.path.isfile(os.path.join(D, v)) for v in cat.values()), str(cat))
imps = {(n, str(o)) for n, g in G.items() for o in g.objects(None, OWL.imports)}
confere('3 importações: toda owl:imports do pacote é resolvida localmente pelo catálogo', all(o in cat for n, o in imps), str(sorted(imps)))
iri_de = {}
for n, g in G.items():
    for s in g.subjects(RDF.type, OWL.Ontology): iri_de[str(s)] = n
confere('4 catálogo: o arquivo mapeado para cada IRI declara essa mesma ontologia (quando o arquivo tem cabeçalho de ontologia)', all(iri_de.get(k, cat[k]) == cat[k] for k in cat), str(iri_de))
ext = G['olb-externos.ttl']
usados = set(); 
for n, g in G.items():
    if n in ('olb-externos.ttl', 'olb-dl.ttl', 'shapes.ttl'): continue
    for s, p, o in g:
        for t in (p, o):
            if isinstance(t, URIRef) and (str(t).startswith(SK) or str(t).startswith(DC)): usados.add(t)
decl = {s for s in ext.subjects(RDF.type, None) if (s, RDF.type, OWL.Ontology) not in ext}
confere('5 externos: toda entidade SKOS e Dublin Core usada pelos módulos está declarada (%d usadas)' % len(usados), usados <= decl, str(sorted(usados - decl)))
tipo_esperado = {SK + 'Concept': OWL.Class, SK + 'ConceptScheme': OWL.Class, SK + 'inScheme': OWL.ObjectProperty, SK + 'closeMatch': OWL.ObjectProperty, SK + 'relatedMatch': OWL.ObjectProperty, SK + 'notation': OWL.DatatypeProperty}
confere('6 externos: natureza oficial do SKOS (classes, propriedades de objeto e de dados) e anotação para os demais', all((URIRef(k), RDF.type, v) in ext for k, v in tipo_esperado.items()) and all((s, RDF.type, OWL.AnnotationProperty) in ext for s in decl if str(s) not in tipo_esperado), '')
confere('7 externos: nenhum axioma além das declarações (só rdf:type owl:*), fora o cabeçalho', all(p == RDF.type or s == URIRef('https://w3id.org/olb/externos') for s, p, o in ext), '')
hi = G['hierarquia-infralegal.ttl']; txt = open(os.path.join(D, 'hierarquia-infralegal.ttl'), encoding='utf-8').read()
c496 = ' '.join(str(o) for o in hi.objects(HI.ResCNSP496_2026, URIRef('http://www.w3.org/2000/01/rdf-schema#comment')))
confere('8 art. 50 (AUD-07): o comentário da CNSP 496 diz que os contratos anteriores observam a resolução (art. 50, parágrafo único)', 'observam a Resolução quando vinculados a planos adaptados' in c496 and 'art. 50, parágrafo único' in c496, c496)
confere('9 art. 50 (AUD-07): nenhuma ocorrência de "podem observ" na ABox (faculdade), nem de "podem observá-la"', 'podem observ' not in txt, '')
confere('10 art. 50: aplicação obrigatória em 2027-01-05 e condição registrada como texto', (HI.ResCNSP496_2026, OLB.inicioAplicacaoObrigatoria, Literal('2027-01-05', datatype=XSD.date)) in hi and any(isinstance(o, Literal) and o.datatype in (None, XSD.string) for o in hi.objects(HI.ResCNSP496_2026, OLB.condicaoDeAplicacao)), '')
datas = [(n, s, p, o) for n in ('hierarquia-infralegal.ttl', 'testes-hierarquia-infralegal.ttl') for s, p, o in G[n] if isinstance(o, Literal) and str(o)[:2] == '20' and len(str(o)) == 10 and str(o)[4] == '-']
confere('11 temporalidade: as %d datas civis das ABoxes continuam xsd:date (nenhuma convertida em dateTime ou texto)' % len(datas), len(datas) == 38 and all(o.datatype == XSD.date for n, s, p, o in datas), '%d datas' % len(datas))
def val(ato, prop): return sorted(str(o) for o in hi.objects(HI[ato], OLB[prop]))
confere('12 temporalidade: deliberação, epígrafe, publicação e vigência da CNSP 496 e da SUSEP 81 inalteradas',
        val('ResCNSP496_2026', 'dataDeliberacao') == ['2026-08-17'] and val('ResCNSP496_2026', 'dataPublicacao') == ['2026-08-18'] and val('ResCNSP496_2026', 'inicioVigencia') == ['2026-08-18'] and
        val('ResSUSEP081_2026', 'dataDeliberacao') == ['2026-03-25'] and val('ResSUSEP081_2026', 'dataEpigrafe') == ['2026-03-26'] and val('ResSUSEP081_2026', 'dataPublicacao') == ['2026-03-30'] and val('ResSUSEP081_2026', 'inicioVigencia') == ['2026-04-01'], '')
print('%d falhas' % len(falhas)); sys.exit(1 if falhas else 0)
