# Motor da OLB v1.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0). Caso sintético. Validação regra a regra do grafo projetado.
import os, sys, importlib.util
os.environ['OLB_RELOGIO_FIXO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('mot', os.path.join(AQUI, 'motor.py')); mot = importlib.util.module_from_spec(s); sys.modules['mot'] = mot; s.loader.exec_module(mot)
reg = mot.reg; bc = mot.bc
bc.verificar_artefatos()
M = mot.Motor(); g = M.g
val = reg.validar_por_regra(g, bc.TEC)
print('Motor da OLB v1.1.0 · validação do grafo projetado do caso sintético')
print('artefatos: olb.ttl, vocab.ttl, shapes.ttl (SHA-256 conferido contra SHA256SUMS.txt)')
print('triplas do grafo projetado: %d' % val['triplas'])
print('regras declaradas em shapes.ttl: %d' % val['regras_declaradas'])
print('%-5s %-9s %-9s %s' % ('regra', 'severid.', 'resultado', 'foco'))
for n, r in val['por_regra'].items():
    print('%-5s %-9s %-9s %s' % (n, r['severidade'], r['resultado'], ', '.join(r['focos'])))
for k, l in val['fora_da_numeracao'].items(): print('fora da numeração: %s -> %s' % (k, l))
print('violações: %d · avisos: %d · conforma: %s' % (val['violacoes'], len(val['avisos']), val['conforma']))
sys.exit(0 if val['conforma'] else 1)
