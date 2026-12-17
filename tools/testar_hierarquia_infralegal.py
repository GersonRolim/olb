# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Testa, por consultas SPARQL, o que a ABox de hierarquia infralegal registra na v2.1.0:
deliberação, epígrafe, publicação, vigência, aplicação obrigatória e revogação das duas Resoluções reais.
Sem expressão regular. Uso: python3 tools/testar_hierarquia_infralegal.py"""
import os, sys
from rdflib import Graph
try:
    from pyshacl import validate
except ImportError:
    print('FALHA pyshacl ausente: as verificações SHACL são obrigatórias. Instale com: pip install pyshacl')
    sys.exit(2)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, 'docs')
P = 'PREFIX olb: <https://w3id.org/olb#> PREFIX olbv: <https://w3id.org/olb/vocab#> PREFIX hi: <https://w3id.org/olb/hi#> '
g = Graph()
for n in ('hierarquia-infralegal.ttl', 'olb.ttl', 'vocab.ttl'): g.parse(os.path.join(D, n))
falhas = []
def confere(nome, ok, det=''):
    print('%-5s %s%s' % ('ok' if ok else 'FALHA', nome, ('' if ok else ' · ' + det)))
    if not ok: falhas.append(nome)
def um(q):
    r = list(g.query(P + q)); return [tuple(str(x) if x is not None else None for x in l) for l in r]
def datas(ato):
    r = um('SELECT ?d ?e ?p ?v WHERE { hi:%s olb:dataEpigrafe ?e ; olb:dataPublicacao ?p . OPTIONAL { hi:%s olb:dataDeliberacao ?d } OPTIONAL { hi:%s olb:inicioVigencia ?v } }' % (ato, ato, ato))
    return r[0] if r else None
# 1 a 3: a deliberação é distinta da epígrafe e da publicação, e vem antes ou no mesmo dia delas
d = datas('ResCNSP496_2026'); confere('1 CNSP 496: deliberação 17.08, epígrafe 17.08, publicação 18.08, vigência 18.08', d == ('2026-08-17', '2026-08-17', '2026-08-18', '2026-08-18'), str(d))
d = datas('ResSUSEP067_2025'); confere('2b SUSEP 67: deliberação 05.11.2025, epígrafe 06.11.2025, publicação 07.11.2025, vigência 08.11.2025', d == ('2025-11-05', '2025-11-06', '2025-11-07', '2025-11-08'), str(d))
d = datas('ResSUSEP081_2026'); confere('2 SUSEP 81: deliberação 25.03, epígrafe 26.03, publicação 30.03, vigência 01.04', d == ('2026-03-25', '2026-03-26', '2026-03-30', '2026-04-01'), str(d))
ordem = all(x[0] <= x[1] <= x[2] for x in [datas(a) for a in ('ResCNSP496_2026', 'ResSUSEP081_2026', 'ResCNSP407_2021', 'ResSUSEP067_2025')])
confere('3 deliberação <= epígrafe <= publicação nos quatro atos com deliberação', ordem)
# 4 a 6: aplicação obrigatória
r = um('SELECT ?a ?c WHERE { hi:ResCNSP496_2026 olb:inicioAplicacaoObrigatoria ?a ; olb:condicaoDeAplicacao ?c }')
confere('4 CNSP 496: aplicação obrigatória em 2027-01-05 com condição de aplicação', len(r) == 1 and r[0][0] == '2027-01-05' and 'formados ou renovados' in r[0][1], str(r))
r = um('SELECT ?a WHERE { hi:ResSUSEP081_2026 olb:inicioAplicacaoObrigatoria ?a }')
c = um('PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> SELECT ?c WHERE { hi:ResSUSEP081_2026 rdfs:comment ?c }')
c2 = um('SELECT ?c WHERE { hi:ResSUSEP081_2026 olb:condicaoDeAplicacao ?c }')
confere('5 SUSEP 81: sem data de aplicação separada, sem condição de aplicação, e a ausência de marco registrada em nota', r == [] and c2 == [] and len(c) == 1 and 'sem marco de aplicação separado' in c[0][0], str(r) + str(c))
r = um('SELECT ?v ?a WHERE { hi:ResCNSP496_2026 olb:inicioVigencia ?v ; olb:inicioAplicacaoObrigatoria ?a }')
confere('6 CNSP 496: a aplicação não precede a vigência e as duas datas são distintas', len(r) == 1 and r[0][0] < r[0][1], str(r))
# 7 a 9: revogação
q = 'SELECT ?o ?d ?f ?i WHERE { ?r a olb:RelacaoNormativa ; olb:tipoRelacao olbv:revoga ; olb:origem ?o ; olb:destino ?d ; olb:fundamentoLegal ?f ; olb:inicioEfeito ?i }'
rev = {(a.rsplit('#', 1)[1], b.rsplit('#', 1)[1]): (f, i) for a, b, f, i in um(q)}
confere('7 duas relações olbv:revoga, 496 sobre 407 e 81 sobre 067', set(rev) == {('ResCNSP496_2026', 'ResCNSP407_2021'), ('ResSUSEP081_2026', 'ResSUSEP067_2025')}, str(rev))
ok = True
for (o, dst), (f, i) in rev.items():
    r = um('SELECT ?vi ?fim WHERE { hi:%s olb:inicioVigencia ?vi . hi:%s olb:fimVigencia ?fim }' % (o, dst))
    ok = ok and len(r) == 1 and r[0][0] == r[0][1] == i
confere('8 o fim de vigência do ato revogado coincide com o início de vigência do ato revogador e com o início do efeito', ok)
esperado = {'ResCNSP496_2026': ('CNSP', 'SUSEP'), 'ResSUSEP081_2026': ('ConselhoDiretorSUSEP', 'SUSEP'),
            'ResCNSP407_2021': ('CNSP', 'SUSEP'), 'ResSUSEP067_2025': ('ConselhoDiretorSUSEP', 'SUSEP')}
obtido = {}
for ato in esperado:
    r = um('SELECT ?e ?p WHERE { hi:%s olb:emitidaPor ?e ; olb:tornadaPublicaPor ?p }' % ato)
    obtido[ato] = tuple(x.rsplit('#', 1)[1] for x in r[0]) if len(r) == 1 else None
confere('9 os quatro atos, inclusive os revogados, têm um emissor e um publicador registrados', obtido == esperado, str(obtido))
# 10: conformidade às regras
ok, _, txt = validate(g, shacl_graph=Graph().parse(os.path.join(D, 'shapes.ttl')), inference='none', advanced=True)
confere('10 a ABox conforma às 93 regras de shapes.ttl', ok, txt[:300])
# 11: dados inválidos nas novas propriedades: violações (R91, R92) e avisos (R93, R94)
if True:
    from rdflib import Namespace
    SH = Namespace('http://www.w3.org/ns/shacl#')
    n = Graph()
    for f in ('testes-negativos.ttl', 'olb.ttl', 'vocab.ttl'): n.parse(os.path.join(D, f))
    _, rg, _ = validate(n, shacl_graph=Graph().parse(os.path.join(D, 'shapes.ttl')), inference='none', advanced=True)
    foco = {}
    for r in rg.subjects(SH.resultMessage, None):
        m = str(rg.value(r, SH.resultMessage))[:3]
        sev = str(rg.value(r, SH.resultSeverity)).rsplit('#', 1)[1]
        if m in ('R91', 'R92', 'R93', 'R94'): foco.setdefault((m, sev), set()).add(str(rg.value(r, SH.focusNode)).rsplit('#', 1)[1])
    esp = {('R91', 'Violation'): {'T95'}, ('R92', 'Violation'): {'T93', 'T96', 'T97', 'T98', 'T99'}, ('R93', 'Warning'): {'T92'}, ('R94', 'Warning'): {'T94'}}
    confere('11 dados inválidos: R91 e R92 são violações, R93 e R94 são avisos, cada um no seu caso', foco == esp, str(foco))
# 12: severidades do catálogo da demonstração = severidades efetivas do grafo SHACL (sem depender de comentários)
import json
from rdflib import Namespace
SHN = Namespace('http://www.w3.org/ns/shacl#')
sg = Graph().parse(os.path.join(D, 'shapes.ttl'))
efetiva = {}
for no, msg in sg.subject_objects(SHN.message):
    rid = str(msg)[:3]
    sv = sg.value(no, SHN.severity)
    if sv is None:
        for pai in sg.subjects(None, no):
            sv = sg.value(pai, SHN.severity) or sv
    efetiva.setdefault(rid, set()).add(str(sv).rsplit('#', 1)[1] if sv is not None else 'Violation')
avisos_shacl = sorted(r for r, v in efetiva.items() if v == {'Warning'})
cat = json.load(open(os.path.join(D, 'demo', 'regras-catalogo.json'), encoding='utf-8'))
avisos_cat = sorted(r['regra'] for r in cat if r['severidade'] == 'aviso')
nv = sum(1 for r in cat if r['severidade'] == 'violação')
sev_cat = {r['regra']: r['severidade'] for r in cat}
ok12 = (nv == 82 and len(avisos_cat) == 11 and avisos_cat == avisos_shacl
        and sev_cat['R91'] == sev_cat['R92'] == 'violação' and sev_cat['R93'] == sev_cat['R94'] == 'aviso')
confere('12 catálogo da demonstração: 82 violações e 11 avisos, iguais às severidades do SHACL', ok12, '%d violações, avisos %s, SHACL %s' % (nv, avisos_cat, avisos_shacl))
print('%d falhas' % len(falhas)); sys.exit(1 if falhas else 0)
