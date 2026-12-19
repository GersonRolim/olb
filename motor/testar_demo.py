# Motor da OLB v2.2.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Paridade da demonstração no navegador com o motor em Python. Requer Node 18 ou superior. Rode exportar_demo.py antes, se os dados mudaram."""
import os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
codigo = 0
for js in ('paridade.js', 'paridade_roteador.js'):   # o segundo confere a porta do roteador (aba Roteador, v2.3.0)
    r = subprocess.run(['node', os.path.join(AQUI, 'testes', js)], capture_output=True, text=True)
    print(r.stdout + r.stderr); codigo = codigo or r.returncode
sys.exit(codigo)
