# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Gera SHA256SUMS.txt com a soma SHA-256 dos arquivos de docs/. Rode na publicação de cada versão."""
import hashlib, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, 'docs')
linhas = []
for n in sorted(os.listdir(D)):
    c = os.path.join(D, n)
    if os.path.isfile(c) and n != '.nojekyll':
        linhas.append('%s  %s' % (hashlib.sha256(open(c, 'rb').read()).hexdigest(), 'docs/' + n))
import sys
texto = '\n'.join(linhas) + '\n'
if '--conferir' in sys.argv:
    c = os.path.join(RAIZ, 'SHA256SUMS.txt')
    ok = os.path.exists(c) and open(c, encoding='utf-8').read() == texto
    print('SHA256SUMS.txt %s' % ('confere' if ok else 'DIVERGE')); sys.exit(0 if ok else 1)
open(os.path.join(RAIZ, 'SHA256SUMS.txt'), 'w', encoding='utf-8').write(texto)
print(len(linhas), 'arquivos')
