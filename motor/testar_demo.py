# Motor da OLB v1.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Paridade da demonstração no navegador com o motor em Python. Requer Node 18 ou superior. Rode exportar_demo.py antes, se os dados mudaram."""
import os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
r = subprocess.run(['node', os.path.join(AQUI, 'testes', 'paridade.js')], capture_output=True, text=True)
print(r.stdout + r.stderr)
sys.exit(r.returncode)
