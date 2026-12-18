# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Valida o perfil OWL 2 DL com o ROBOT (validate-profile), considerando o fechamento das importações resolvido pelo catálogo docs/catalog-v001.xml.
Conferências: (1) a projeção docs/olb-dl.ttl está no perfil, sem violações; (2) a ontologia canônica docs/olb.ttl NÃO está, e só por 15 axiomas
de imagem para xsd:date (controle: prova que o validador discrimina e que o escopo declarado é exato); (3) a projeção regenerada é idêntica, byte a byte.
Variáveis: OLB_ROBOT (caminho do robot.jar 1.9.11), OLB_JAVA (opcional). Sem expressão regular. Uso: python3 tools/validar_perfil_dl.py"""
import os, subprocess, sys, tempfile, filecmp
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, 'docs')
ROBOT = os.environ.get('OLB_ROBOT', ''); JAVA = os.environ.get('OLB_JAVA', 'java')
if not os.path.isfile(ROBOT):
    print('FALHA ROBOT ausente: defina OLB_ROBOT com o caminho do robot.jar (versão 1.9.11). A validação formal do perfil é obrigatória.'); sys.exit(2)
falhas = []
def confere(nome, ok, det=''):
    print('%-5s %s%s' % ('ok' if ok else 'FALHA', nome, ('' if ok else ' · ' + det)))
    if not ok: falhas.append(nome)
tmp = tempfile.mkdtemp()
def perfil(arq):
    saida = os.path.join(tmp, arq + '.txt')
    r = subprocess.run([JAVA, '-jar', ROBOT, 'validate-profile', '--input', os.path.join(D, arq), '--catalog', os.path.join(D, 'catalog-v001.xml'), '--profile', 'DL', '--output', saida], capture_output=True, text=True)
    return r.returncode, open(saida, encoding='utf-8').read().splitlines()
c, rel = perfil('olb-dl.ttl')
confere('projeção olb-dl.ttl e seu fechamento de importações: perfil OWL 2 DL sem violações', c == 0 and len(rel) == 1 and 'in profile' in rel[0] and 'NOT' not in rel[0], ' | '.join(rel[:3]))
c, rel = perfil('olb.ttl')
v = rel[1:]
confere('controle: a canônica olb.ttl NÃO está no perfil (exatamente 15 violações, todas de xsd:date em DataPropertyRange)', c == 1 and len(v) == 15 and all('undeclared datatype: xsd:date' in l and 'DataPropertyRange' in l for l in v), '%d violações' % len(v))
out = os.path.join(tmp, 'regerada'); os.makedirs(out)
subprocess.run([sys.executable, os.path.join(RAIZ, 'tools', 'gerar_projecao_dl.py'), '--saida', out], capture_output=True, check=True)
for n in ('olb-dl.ttl', 'olb-dl-transformacoes.md'):
    confere('geração determinística: %s regerado é idêntico ao do pacote' % n, filecmp.cmp(os.path.join(out, n), os.path.join(D, n), shallow=False))
out2 = os.path.join(tmp, 'regerada2'); os.makedirs(out2)
subprocess.run([sys.executable, os.path.join(RAIZ, 'tools', 'gerar_projecao_dl.py'), '--saida', out2], capture_output=True, check=True)
confere('geração determinística: duas execuções seguidas produzem arquivos idênticos', filecmp.cmp(os.path.join(out, 'olb-dl.ttl'), os.path.join(out2, 'olb-dl.ttl'), shallow=False))
print('%d falhas' % len(falhas)); sys.exit(1 if falhas else 0)
