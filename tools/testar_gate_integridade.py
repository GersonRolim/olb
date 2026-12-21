# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Teste de regressão do gate: as duas primeiras etapas (integridade) precisam ACUSAR alterações deliberadas, inclusive fora de docs/.
Copia a árvore para um diretório temporário, confere que a cópia íntegra passa, e então altera: (1) README.md, (2) um arquivo de tools/, (3) um arquivo de docs/,
(4) acrescenta um arquivo novo fora de docs/, (5) remove um arquivo fora de docs/. Em cada caso o gate (--so-integridade) deve falhar.
Um gate que passa nesses casos anuncia verificar o que não verifica. Sem expressão regular. Uso: python3 tools/testar_gate_integridade.py"""
import os, shutil, subprocess, sys, tempfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def copiar(dst):
    shutil.copytree(RAIZ, dst, ignore=shutil.ignore_patterns('.git', '__pycache__', 'materializado'))
def gate(d): return subprocess.run([sys.executable, 'tools/rodar_todos_os_testes.py', '--so-integridade'], cwd=d, capture_output=True, text=True).returncode
def acrescentar(d, rel): open(os.path.join(d, rel), 'a', encoding='utf-8').write('\nalteração deliberada de teste\n')
def novo(d, rel): open(os.path.join(d, rel), 'w', encoding='utf-8').write('arquivo novo\n')
def remover(d, rel): os.remove(os.path.join(d, rel))
casos = [('árvore íntegra (controle positivo)', 0, None), ('README.md alterado', 1, lambda d: acrescentar(d, 'README.md')),
         ('arquivo de tools/ alterado', 1, lambda d: acrescentar(d, 'tools/gerar_somas.py')), ('arquivo de docs/ alterado', 1, lambda d: acrescentar(d, 'docs/vocab.ttl')),
         ('arquivo novo fora de docs/', 1, lambda d: novo(d, 'intruso.txt')), ('arquivo fora de docs/ removido', 1, lambda d: remover(d, 'NOTICE'))]
falhas = 0
for nome, esperado, mut in casos:
    t = tempfile.mkdtemp(prefix='olb-gate-'); d = os.path.join(t, 'p'); copiar(d)
    if mut: mut(d)
    cod = gate(d); ok = (cod == 0) == (esperado == 0)
    print('%-5s %s (saída %d, esperada %s)' % ('ok' if ok else 'FALHA', nome, cod, '0' if esperado == 0 else 'diferente de 0'))
    if not ok: falhas += 1
    shutil.rmtree(t, ignore_errors=True)
print('%d falhas' % falhas); sys.exit(1 if falhas else 0)
