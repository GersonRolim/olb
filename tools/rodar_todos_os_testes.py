# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Porta de qualidade da release: roda TODOS os testes e verificações do pacote, na ordem, e resume o resultado.
Requer pyshacl, rdflib e o ROBOT 1.9.11 (variável OLB_ROBOT). Sem expressão regular.
Uso: OLB_ROBOT=/caminho/robot.jar python3 tools/rodar_todos_os_testes.py [REVISAO_ANTERIOR_DO_GIT]"""
import os, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ant = sys.argv[1] if len(sys.argv) > 1 else None
etapas = [('manifesto SHA-256 atualizado', ['python3', 'tools/gerar_somas.py', '--conferir']),
          ('manifesto integral da árvore atualizado', ['python3', 'tools/gerar_manifesto_integral.py', '--conferir']),
          ('motor: testes', ['python3', 'motor/testar.py']), ('motor: demonstração e porta do roteador em JavaScript', ['python3', 'motor/testar_demo.py']),
          ('roteador de modelos: testes (classe do dado, cinco passos, adaptadores, máscara, caches, registro)', ['python3', 'motor/testar_roteador.py']), ('LexJson', ['python3', 'lexjson/testar.py']), ('conformidade da ABox sintética às 93 regras (motor/validar.py)', ['python3', 'motor/validar.py']),
          ('hierarquia infralegal (13 conferências, catálogo de regras)', ['python3', 'tools/testar_hierarquia_infralegal.py']),
          ('pacote: sintaxe, catálogo, externos, art. 50, temporalidade', ['python3', 'tools/testar_pacote.py']),
          ('testes negativos: 93 regras, blocos isolados, regra, nó em foco e severidade', ['python3', 'tools/testar_negativos.py']),
          ('perguntas de competência (catálogo executável e conferências de hierarquia)', ['python3', 'tools/testar_perguntas_competencia.py']),
          ('aciclicidade da precedência', ['python3', 'tools/testar_aciclicidade.py']),
          ('perfil OWL 2 DL (ROBOT) e geração determinística', ['python3', 'tools/validar_perfil_dl.py']),
          ('raciocinador (HermiT): tipos de dados, classes insatisfatíveis', ['python3', 'tools/testar_raciocinio.py'])]
if ant:
    etapas.append(('diferenças estruturais de grafo contra %s' % ant, ['python3', 'tools/comparar_versoes.py', ant]))
    etapas.append(('testes do próprio comparador (controle positivo e casos negativos)', ['python3', 'tools/testar_comparador.py', ant]))
res = []
for nome, cmd in etapas:
    if cmd[-1] == '--conferir':
        import hashlib
        linhas = open(os.path.join(RAIZ, 'SHA256SUMS.txt'), encoding='utf-8').read().splitlines(); ok = True
        for l in linhas:
            h, c = l.split('  ', 1)
            if hashlib.sha256(open(os.path.join(RAIZ, c), 'rb').read()).hexdigest() != h: ok = False
        nomes = sorted(n for n in os.listdir(os.path.join(RAIZ, 'docs')) if os.path.isfile(os.path.join(RAIZ, 'docs', n)) and n != '.nojekyll')
        ok = ok and len(nomes) == len(linhas)
        res.append((nome, 0 if ok else 1)); print('%-62s %s' % (nome, 'ok' if ok else 'FALHA')); continue
    r = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True)
    res.append((nome, r.returncode)); print('%-62s %s' % (nome, 'ok' if r.returncode == 0 else 'FALHA (código %d)' % r.returncode))
    if r.returncode: print((r.stdout + r.stderr)[-1500:])
falhou = [n for n, c in res if c]
print('\n%d etapas, %d com falha' % (len(res), len(falhou))); sys.exit(1 if falhou else 0)
