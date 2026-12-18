# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Testa a aciclicidade da precedência normativa entre emissores (olb:precedeNormativamente).
A propriedade é assimétrica e irreflexiva, mas isso não impede ciclos indiretos de três ou mais emissores. O teste usa um caminho SPARQL de
comprimento positivo e é aplicado (a) às ABoxes publicadas, (b) a casos sintéticos: cadeia acíclica (deve passar), laço, ciclo direto e ciclo indireto (devem ser detectados).
É um teste, não uma regra SHACL: a regra R95 seria uma mudança de contrato e fica como proposta. Sem expressão regular. Uso: python3 tools/testar_aciclicidade.py"""
import os, sys
from rdflib import Graph, URIRef
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, 'docs')
CONSULTA = 'PREFIX olb: <https://w3id.org/olb#> SELECT DISTINCT ?x WHERE { ?x olb:precedeNormativamente+ ?x }'
def ciclos(g): return sorted(str(r[0]).split('#')[-1] for r in g.query(CONSULTA))
def sintetico(arestas):
    g = Graph()
    for a, b in arestas: g.add((URIRef('https://w3id.org/olb/teste#' + a), URIRef('https://w3id.org/olb#precedeNormativamente'), URIRef('https://w3id.org/olb/teste#' + b)))
    return g
falhas = []
def confere(nome, ok, det=''):
    print('%-5s %s%s' % ('ok' if ok else 'FALHA', nome, ('' if ok else ' · ' + det)))
    if not ok: falhas.append(nome)
for n in ('hierarquia-infralegal.ttl', 'testes-hierarquia-infralegal.ttl'):
    g = Graph(); g.parse(os.path.join(D, n))
    confere('%s: nenhum ciclo de precedência' % n, ciclos(g) == [], str(ciclos(g)))
confere('sintético, cadeia A>B>C>D (acíclica): nenhum ciclo', ciclos(sintetico([('A', 'B'), ('B', 'C'), ('C', 'D')])) == [])
confere('sintético, ramificação sem ciclo (A>B, A>C, B>D, C>D): nenhum ciclo', ciclos(sintetico([('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'D')])) == [])
confere('sintético, laço A>A: detectado', ciclos(sintetico([('A', 'A')])) == ['A'])
confere('sintético, ciclo direto A>B>A: detectado', ciclos(sintetico([('A', 'B'), ('B', 'A')])) == ['A', 'B'])
confere('sintético, ciclo indireto A>B>C>A: detectado', ciclos(sintetico([('A', 'B'), ('B', 'C'), ('C', 'A')])) == ['A', 'B', 'C'])
confere('sintético, ciclo indireto de quatro (A>B>C>D>B) com cauda: detectados B, C e D', ciclos(sintetico([('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'B')])) == ['B', 'C', 'D'])
print('%d falhas' % len(falhas)); sys.exit(1 if falhas else 0)
