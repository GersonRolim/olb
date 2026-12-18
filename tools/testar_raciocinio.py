# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Testa, com ROBOT e HermiT, (1) o comportamento do raciocinador perante xsd:date em cinco cenários isolados e (2) a ausência de classes
insatisfatíveis e de inconsistência na projeção OWL 2 DL e na integração dela com a ABox de hierarquia infralegal.
Os cenários 1 a 4 são os pedidos pelos autores. O cenário 5 (xsd:dateTime, tipo suportado) é um controle adicional.
Não interpreta o sucesso de um teste isolado como suporte integral à semântica do tipo de dado. Sem expressão regular.
Variáveis: OLB_ROBOT (caminho do robot.jar), OLB_JAVA (opcional). Uso: python3 tools/testar_raciocinio.py"""
import os, subprocess, sys, tempfile
from rdflib import Graph, OWL, RDFS, URIRef
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, 'docs')
ROBOT = os.environ.get('OLB_ROBOT', '')
JAVA = os.environ.get('OLB_JAVA', 'java')
if not os.path.isfile(ROBOT):
    print('FALHA ROBOT ausente: defina OLB_ROBOT com o caminho do robot.jar (versão 1.9.11). A validação formal é obrigatória.'); sys.exit(2)
def robot(args):
    r = subprocess.run([JAVA, '-jar', ROBOT] + args, capture_output=True, text=True)
    saida = [l for l in (r.stdout + r.stderr).splitlines() if not l.startswith('Picked up')]
    return r.returncode, saida
falhas = []
def confere(nome, ok, det=''):
    print('%-5s %s%s' % ('ok' if ok else 'FALHA', nome, ('' if ok else ' · ' + det)))
    if not ok: falhas.append(nome)
cod, v = robot(['--version']); print('configuração:', ' '.join(v), '| raciocinador HermiT (embutido no ROBOT) | Java:', JAVA)
T = os.path.join(RAIZ, 'tools', 'testes-hermit')
tmp = tempfile.mkdtemp()
def cenario(n):
    cod, s = robot(['reason', '--input', os.path.join(T, n + '.ttl'), '--reasoner', 'HermiT', '--output', os.path.join(tmp, n + '.owl')])
    return cod, ' | '.join(l.split(' - ')[-1] for l in s if 'ERROR' in l or 'Exception' in l)[:160]
res = {n: cenario(n) for n in ('c1-funcional-inteiros-distintos', 'c2-funcional-datas-distintas', 'c3-funcional-datas-iguais', 'c4-naofuncional-datas-distintas', 'c5-funcional-datetime-distintos')}
for n, (cod, msg) in res.items(): print('  resultado %-34s %s %s' % (n, 'INCONSISTENTE' if cod else 'consistente', msg))
confere('cenário 1 (controle positivo, inteiros): HermiT detecta a inconsistência (código de saída e diagnóstico específico)', res['c1-funcional-inteiros-distintos'][0] == 1 and 'The ontology is inconsistent' in res['c1-funcional-inteiros-distintos'][1], res['c1-funcional-inteiros-distintos'][1])
confere('cenário 5 (controle, dateTime): HermiT detecta a inconsistência', res['c5-funcional-datetime-distintos'][0] == 1 and 'The ontology is inconsistent' in res['c5-funcional-datetime-distintos'][1], res['c5-funcional-datetime-distintos'][1])
confere('cenário 3 (datas iguais): consistente', res['c3-funcional-datas-iguais'][0] == 0)
confere('cenário 4 (não funcional, datas distintas): consistente', res['c4-naofuncional-datas-distintas'][0] == 0)
cod6, msg6 = cenario('c6-controle-classe-insatisfativel')
confere('controle negativo: o ROBOT/HermiT rejeita uma ontologia com classe insatisfatível (prova que a verificação de classes insatisfatíveis discrimina)', cod6 == 1 and 'unsatisfiable' in msg6 and 'teste-hermit/c6#C' in msg6, msg6)
print('  cenário 2 (funcional, datas distintas) é registrado, não julgado:', 'inconsistente' if res['c2-funcional-datas-distintas'][0] else 'consistente, ou seja, o HermiT não distingue datas distintas; a unicidade da data fica a cargo do SHACL')
cat = os.path.join(D, 'catalog-v001.xml')
def integra(nome, ontologia):
    m = os.path.join(tmp, nome + '-merge.owl'); o = os.path.join(tmp, nome + '-inf.owl')
    c1, s1 = robot(['merge', '--input', os.path.join(D, ontologia), '--input', os.path.join(D, 'hierarquia-infralegal.ttl'), '--catalog', cat, '--output', m])
    c2, s2 = robot(['reason', '--input', m, '--reasoner', 'HermiT', '--output', o])
    g = Graph(); g.parse(o)
    nothing = [s for s in set(g.subjects(OWL.equivalentClass, OWL.Nothing)) | set(g.subjects(RDFS.subClassOf, OWL.Nothing)) if isinstance(s, URIRef)]
    return c1, c2, nothing, s2
for nome, ont in (('projecao-dl', 'olb-dl.ttl'), ('canonica', 'olb.ttl')):
    c1, c2, nothing, s2 = integra(nome, ont)
    confere('%s + vocabulário + externos + ABox infralegal: fusão e raciocínio HermiT sem erro e sem inconsistência' % nome, c1 == 0 and c2 == 0, ' '.join(s2)[:200])
    confere('%s integrada: nenhuma classe nomeada insatisfatível (owl:Nothing)' % nome, not nothing, str(nothing))
print('%d falhas' % len(falhas)); sys.exit(1 if falhas else 0)
