# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Porta de qualidade da release: roda TODOS os testes e verificações do pacote, na ordem, e resume o resultado.
Requer pyshacl, rdflib e o ROBOT 1.9.11 (variável OLB_ROBOT). Sem expressão regular.
Uso: OLB_ROBOT=/caminho/robot.jar python3 tools/rodar_todos_os_testes.py [REVISAO_ANTERIOR_DO_GIT] [--so-integridade]"""
import os, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
so_integridade = '--so-integridade' in sys.argv
args = [a for a in sys.argv[1:] if a != '--so-integridade']
ant = args[0] if args else None
etapas = [('manifesto SHA-256 de docs/ (SHA256SUMS.txt) confere', ['python3', 'tools/gerar_somas.py', '--conferir']),
          ('manifesto integral da árvore (MANIFESTO-INTEGRAL.txt) confere', ['python3', 'tools/gerar_manifesto_integral.py', '--conferir']),
          ('regressão do gate de integridade (alteração deliberada fora de docs/)', ['python3', 'tools/testar_gate_integridade.py']),
          ('motor: testes', ['python3', 'motor/testar.py']), ('motor: demonstração e porta do roteador em JavaScript', ['python3', 'motor/testar_demo.py']),
          ('roteador de modelos: testes (classe do dado, cinco passos, adaptadores, máscara, caches, registro)', ['python3', 'motor/testar_roteador.py']), ('LexJson', ['python3', 'lexjson/testar.py']), ('conformidade da ABox sintética às 93 regras (motor/validar.py)', ['python3', 'motor/validar.py']),
          ('hierarquia infralegal (13 conferências, catálogo de regras)', ['python3', 'tools/testar_hierarquia_infralegal.py']),
          ('pacote: sintaxe, catálogo, externos, art. 50, temporalidade', ['python3', 'tools/testar_pacote.py']),
          ('testes negativos: 93 regras, blocos isolados, regra, nó em foco e severidade', ['python3', 'tools/testar_negativos.py']),
          ('perguntas de competência (catálogo executável e conferências de hierarquia)', ['python3', 'tools/testar_perguntas_competencia.py']),
          ('aciclicidade da precedência', ['python3', 'tools/testar_aciclicidade.py']),
          ('perfil OWL 2 DL (ROBOT) e geração determinística', ['python3', 'tools/validar_perfil_dl.py']),
          ('raciocinador (HermiT): tipos de dados, classes insatisfatíveis', ['python3', 'tools/testar_raciocinio.py'])]
if so_integridade: etapas = etapas[:2]
elif ant:
    etapas.append(('diferenças estruturais de grafo contra %s' % ant, ['python3', 'tools/comparar_versoes.py', ant]))
    etapas.append(('testes do próprio comparador (controle positivo e casos negativos)', ['python3', 'tools/testar_comparador.py', ant]))
res = []
for nome, cmd in etapas:
    r = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True)
    res.append((nome, r.returncode)); print('%-62s %s' % (nome, 'ok' if r.returncode == 0 else 'FALHA (código %d)' % r.returncode))
    if r.returncode: print((r.stdout + r.stderr)[-1500:])
falhou = [n for n, c in res if c]
print('\n%d etapas, %d com falha' % (len(res), len(falhou))); sys.exit(1 if falhou else 0)
