# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Executa o catálogo de perguntas de competência (docs/perguntas-de-competencia.json): cada pergunta tem consulta SPARQL e resultado esperado.
Confere também que as conferências CQ-H (hierarquia infralegal) estão presentes e que o script que as executa passa. Sem expressão regular.
Uso: python3 tools/testar_perguntas_competencia.py"""
import json, os, subprocess, sys
from rdflib import Graph
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(RAIZ, 'docs')
cat = json.load(open(os.path.join(D, 'perguntas-de-competencia.json'), encoding='utf-8'))
g = Graph()
for n in cat['arquivos']: g.parse(os.path.join(D, n))
P = 'PREFIX olb: <https://w3id.org/olb#> PREFIX olbv: <https://w3id.org/olb/vocab#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> '
falhas = []
for q in cat['perguntas']:
    obtido = sorted([[str(x) if x is not None else None for x in l] for l in g.query(P + q['consulta'])], key=lambda r: [x or '' for x in r])
    ok = obtido == q['esperado']
    print('%-5s %s · %s' % ('ok' if ok else 'FALHA', q['id'], q['pergunta']))
    if not ok: falhas.append(q['id']); print('   obtido:', obtido[:3])
r = subprocess.run([sys.executable, os.path.join(RAIZ, 'tools', 'testar_hierarquia_infralegal.py')], cwd=RAIZ, capture_output=True, text=True)
linhas = [l for l in r.stdout.splitlines() if l.startswith('ok')]
ids = {h['passo'] for h in cat['perguntas_hierarquia']}
cobertos = {l.split()[1].rstrip('b') for l in linhas}
for h in cat['perguntas_hierarquia']:
    ok = r.returncode == 0 and str(h['passo']) in cobertos
    print('%-5s %s · %s' % ('ok' if ok else 'FALHA', h['id'], h['pergunta']))
    if not ok: falhas.append(h['id'])
print('\n%d perguntas executáveis novas, %d conferências de hierarquia no catálogo, %d falhas' % (len(cat['perguntas']), len(cat['perguntas_hierarquia']), len(falhas)))
sys.exit(1 if falhas else 0)
