# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Manifesto SHA-256 INTEGRAL da árvore da versão (MANIFESTO-INTEGRAL.txt), sem circularidade: o arquivo não lista a si mesmo.
Excluídos, por serem gerados pelos testes ou pelo sistema: .git, __pycache__, motor/materializado.
O RVAO e a porta de publicação calculam o manifesto integral por fora, a partir do commit (git archive), e comparam; este arquivo é uma conferência interna.
Uso: python3 tools/gerar_manifesto_integral.py [--conferir]. Sem expressão regular."""
import hashlib, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ALVO = 'MANIFESTO-INTEGRAL.txt'
EXCLUIDOS = ('.git', '__pycache__', os.path.join('motor', 'materializado'))
def linhas():
    out = []
    for d, ds, fs in os.walk(RAIZ):
        rel = os.path.relpath(d, RAIZ)
        ds[:] = sorted(x for x in ds if x != '.git' and x != '__pycache__' and os.path.normpath(os.path.join(rel, x)) not in EXCLUIDOS)
        for f in sorted(fs):
            c = os.path.normpath(os.path.join(rel, f))
            if c == ALVO: continue
            out.append('%s  %s' % (hashlib.sha256(open(os.path.join(RAIZ, c), 'rb').read()).hexdigest(), c.replace(os.sep, '/')))
    return sorted(out, key=lambda l: l.split('  ', 1)[1])
novo = '\n'.join(linhas()) + '\n'
if '--conferir' in sys.argv:
    ok = os.path.exists(os.path.join(RAIZ, ALVO)) and open(os.path.join(RAIZ, ALVO), encoding='utf-8').read() == novo
    print('manifesto integral %s' % ('confere' if ok else 'DIVERGE')); sys.exit(0 if ok else 1)
open(os.path.join(RAIZ, ALVO), 'w', encoding='utf-8').write(novo); print(len(novo.splitlines()), 'arquivos')
