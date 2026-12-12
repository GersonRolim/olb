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
open(os.path.join(RAIZ, 'SHA256SUMS.txt'), 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')
print(len(linhas), 'arquivos')
