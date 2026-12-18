# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Gera docs/olb-dl.ttl, a projeção OWL 2 DL da ontologia canônica docs/olb.ttl, e o manifesto docs/olb-dl-transformacoes.md.
A projeção NÃO é mantida à mão: é regenerada por este script, de forma determinística. Sem expressão regular.
Única transformação (T1): remover cada axioma de imagem (rdfs:range) de propriedade de dados cujo tipo de dado não consta do mapa de tipos de dados da OWL 2.
Identidade: a projeção tem IRI própria (https://w3id.org/olb/dl) e importa o vocabulário e o módulo de entidades externas.
Uso: python3 tools/gerar_projecao_dl.py [--saida DIRETORIO]"""
import hashlib, os, sys
from rdflib import Graph, URIRef, Literal, Namespace, RDF, RDFS, OWL, XSD
from rdflib.compare import to_canonical_graph
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(RAIZ, 'docs')
SAIDA = DOCS
if '--saida' in sys.argv: SAIDA = sys.argv[sys.argv.index('--saida') + 1]
IRI_CANONICA = URIRef('https://w3id.org/olb')
IRI_DL = URIRef('https://w3id.org/olb/dl')
IRI_VOCAB = URIRef('https://w3id.org/olb/vocab')
IRI_EXT = URIRef('https://w3id.org/olb/externos')
DCT = Namespace('http://purl.org/dc/terms/')
# Mapa de tipos de dados da OWL 2 (OWL 2 Syntax, seção 4, mapa de tipos de dados; o item 4.7 trata dos instantes temporais e não inclui `xsd:date`). xsd:date e xsd:gYear NÃO constam.
MAPA_OWL2 = {RDF.PlainLiteral, RDF.XMLLiteral, RDFS.Literal, OWL.real, OWL.rational}
for n in ('decimal integer nonNegativeInteger nonPositiveInteger positiveInteger negativeInteger long int short byte '
          'unsignedLong unsignedInt unsignedShort unsignedByte double float string normalizedString token language Name NCName NMTOKEN '
          'boolean hexBinary base64Binary anyURI dateTime dateTimeStamp').split():
    MAPA_OWL2.add(XSD[n])
def abrir(c):
    g = Graph(); g.parse(c, format='turtle'); return g
canonica = os.path.join(DOCS, 'olb.ttl')
bruto = open(canonica, 'rb').read()
g = abrir(canonica)
removidos = []
for p, d in sorted(g.subject_objects(RDFS.range)):
    if (p, RDF.type, OWL.DatatypeProperty) in g and isinstance(d, URIRef) and str(d).startswith(str(XSD)) and d not in MAPA_OWL2:
        removidos.append((p, d))
for p, d in removidos: g.remove((p, RDFS.range, d))
versao = str(g.value(IRI_CANONICA, OWL.versionInfo))
cab = {}
for p in (DCT.created, DCT.modified, DCT.license):
    cab[p] = g.value(IRI_CANONICA, p)
criadores = sorted(str(o) for o in g.objects(IRI_CANONICA, DCT.creator))
for t in list(g.triples((IRI_CANONICA, None, None))): g.remove(t)
sha = hashlib.sha256(bruto).hexdigest()
g.add((IRI_DL, RDF.type, OWL.Ontology))
g.add((IRI_DL, RDFS.label, Literal('Ontologia da Legislação Brasileira (OLB), projeção OWL 2 DL', lang='pt')))
g.add((IRI_DL, OWL.versionInfo, Literal(versao)))
g.add((IRI_DL, OWL.imports, IRI_VOCAB)); g.add((IRI_DL, OWL.imports, IRI_EXT))
for p, v in cab.items():
    if v is not None: g.add((IRI_DL, p, v))
for c in criadores: g.add((IRI_DL, DCT.creator, Literal(c)))
g.add((IRI_DL, DCT.source, IRI_CANONICA))
g.add((IRI_DL, RDFS.comment, Literal(
    'Projeção gerada automaticamente da ontologia canônica (%s, versão %s, SHA-256 %s). Remove %d axiomas de imagem de propriedades de dados cujo tipo de dado (xsd:date) não consta do mapa de tipos de dados da OWL 2. '
    'Todo o resto é idêntico à canônica. A conformidade OWL 2 DL vale para esta projeção e seu fechamento de importações, e não para todos os módulos da OLB (as ABoxes usam xsd:date). '
    'Detalhes e consequências inferenciais: docs/olb-dl-transformacoes.md.' % (IRI_CANONICA, versao, sha, len(removidos)), lang='pt')))
c = to_canonical_graph(g)
g = Graph()
for t in c: g.add(t)
for pref, ns in (('olb', 'https://w3id.org/olb#'), ('olbv', 'https://w3id.org/olb/vocab#'), ('owl', str(OWL)), ('rdf', str(RDF)), ('rdfs', str(RDFS)), ('xsd', str(XSD)), ('skos', 'http://www.w3.org/2004/02/skos/core#'), ('dcterms', str(DCT))):
    g.bind(pref, Namespace(ns), override=True)
cabecalho = ('# OLB · Projeção OWL 2 DL · v%s · GERADO AUTOMATICAMENTE por tools/gerar_projecao_dl.py. Não edite à mão.\n'
             '# Origem: docs/olb.ttl (SHA-256 %s). Transformação única: remoção dos axiomas rdfs:range para xsd:date (%d). Veja docs/olb-dl-transformacoes.md.\n'
             '# Escopo: o perfil OWL 2 DL vale para esta projeção e para o fechamento de suas importações (vocab.ttl e olb-externos.ttl). As ABoxes não estão no escopo (usam xsd:date).\n\n') % (versao, sha, len(removidos))
os.makedirs(SAIDA, exist_ok=True)
corpo = g.serialize(format='turtle')
open(os.path.join(SAIDA, 'olb-dl.ttl'), 'w', encoding='utf-8', newline='\n').write(cabecalho + corpo)
def curto(u): return 'olb:' + str(u).split('#')[-1]
L = ['# Projeção OWL 2 DL da OLB: transformações e consequências inferenciais', '',
     'Documento GERADO por `tools/gerar_projecao_dl.py`. Não edite à mão.', '',
     '- Ontologia de origem: `https://w3id.org/olb` (arquivo `docs/olb.ttl`), versão %s, SHA-256 `%s`.' % (versao, sha),
     '- Projeção: `https://w3id.org/olb/dl` (arquivo `docs/olb-dl.ttl`), versão %s.' % versao,
     '- Importações da projeção: `https://w3id.org/olb/vocab` e `https://w3id.org/olb/externos`.', '',
     '## Transformação T1: remoção de axiomas de imagem para tipos fora do mapa de tipos de dados da OWL 2', '',
     'Motivo: o perfil OWL 2 DL só admite os tipos de dados do mapa definido na especificação (OWL 2 Syntax, seção 4, mapa de tipos de dados; o item 4.7 trata dos instantes temporais e não inclui `xsd:date`). O `xsd:date` não consta dele.', '',
     'Axiomas excluídos (%d):' % len(removidos), '']
for p, d in removidos: L.append('- `DataPropertyRange(%s xsd:%s)`' % (curto(p), str(d).split('#')[-1]))
L += ['', 'Axiomas transformados: nenhum. Axiomas acrescentados: nenhum, além do cabeçalho da ontologia (IRI, versão, importações, origem).', '',
      '## Consequências inferenciais', '',
      '- Dependência inferencial não demonstrada de forma geral: a projeção tem escopo próprio e não é apresentada como logicamente equivalente à canônica. Um axioma de imagem para um tipo de dado só permitiria concluir que o valor é do tipo declarado.',
      '- A projeção deixa de declarar que os valores dessas 15 propriedades são datas. Essa verificação continua nas regras SHACL da canônica (`sh:datatype xsd:date`).',
      '- Comportamento observado no HermiT 1.4.x via ROBOT 1.9.11: uma propriedade funcional com dois valores `xsd:date` distintos não gera inconsistência. A unicidade da data (por exemplo, R91) é garantida pelo SHACL, e não pelo raciocinador. Detalhes no RVAO.', '',
      '## O que a conformidade da projeção NÃO afirma', '',
      '- Não afirma que todos os módulos da OLB estejam em OWL 2 DL. As ABoxes usam literais `xsd:date` e ficam fora do escopo, validadas por RDF, SHACL e SPARQL.',
      '- Não afirma suporte do raciocinador à semântica de `xsd:date`.', '']
open(os.path.join(SAIDA, 'olb-dl-transformacoes.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
print('projeção gerada: %d axiomas de imagem removidos, versão %s' % (len(removidos), versao))
