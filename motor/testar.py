# Motor da OLB v1.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0). Caso sintético. Testes do motor (sem rede, sem modelo treinado).
import os, sys, importlib.util
import tempfile, time
os.environ['OLB_RELOGIO_FIXO'] = '1'
os.environ['OLB_MATERIALIZADO'] = os.path.join(tempfile.mkdtemp(), 'regras.json')
AQUI = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('mot', os.path.join(AQUI, 'motor.py')); mot = importlib.util.module_from_spec(s); sys.modules['mot'] = mot; s.loader.exec_module(mot)
M = mot.Motor(); falhas = []
def t(nome, cond):
    print(('ok    ' if cond else 'FALHA ') + nome); (None if cond else falhas.append(nome))
r = M.buscar('validade do registro de embarcação de recreio', '2024-01-10', 5)
ids = [x['dispositivo_id'] for x in r['resultados']]
t('T1 a redação de 2015 do art. 5º é descartada em 2024', 'L99001:art5@2015-05-12' not in [x['versao_id'] for x in r['resultados']] and 'oito anos' in [x for x in r['resultados'] if x['dispositivo_id'] == 'L99001:art5'][0]['texto'])
r15 = M.buscar('validade do registro de embarcação de recreio', '2019-01-10', 5)
t('T2 em 2019 vale a redação de cinco anos', 'cinco anos' in [x for x in r15['resultados'] if x['dispositivo_id'] == 'L99001:art5'][0]['texto'])
a5 = [x for x in r['resultados'] if x['dispositivo_id'] == 'L99001:art5'][0]
t('T3 o art. 5º traz o conflito proposto com o regulamento', any(l['tipo'] == 'conflita_com' and l['estado'] == 'proposta' for l in a5['regulamento']))
t('T4 o Acórdão 1 recebe alerta R82 e o Acórdão 2 não', [d['alerta'] is not None for d in a5['decisoes']] == [True, False])
t('T5 todo hash confere', all(x['hash_confere'] for x in r['resultados']))
# ---- motor de regras: execução antecipada e consulta online
R = M.regras
t('RG1 a execução antecipada cobre as 89 regras, sem violação, e está atualizada', R.atualizada() and R.mat['validacao']['regras_declaradas'] == 89 and R.mat['validacao']['violacoes'] == 0)
datas = ['2014-01-01', '2015-05-12', '2019-01-10', '2022-09-18', '2024-01-10', '2030-01-01']
dif = []
for d in M.bd.db.execute('SELECT id FROM dispositivo').fetchall():
    for dt in datas:
        a = R.vigente(d['id'], dt)[0]; b = M.versao_em(d['id'], dt); b = b['id'] if b else None
        if a != b: dif.append((d['id'], dt, a, b))
t('RG2 a vigência materializada coincide com a consulta ao relacional em todo dispositivo e data', not dif)
a19 = [x['relacao'] for x in R.alertas('2019-01-10')[0]]; a24 = [x['relacao'] for x in R.alertas('2024-01-10')[0]]
t('RG3 o alerta R82 aparece só depois do fim da redação interpretada', a19 == [] and len(a24) == 1)
M2 = mot.Motor()
t('RG4 uma nova partida reaproveita a materialização do disco quando nada mudou', M2.regras.eventos[0]['motivo'] == 'reaproveitada do disco')
t0 = time.perf_counter()
for _ in range(2000): R.vigente('L99001:art5', '2024-01-10')
t_on = (time.perf_counter() - t0) * 1000 / 2000
t('RG5 consultar a materialização custa uma fração do custo de executar as regras (%.3f ms contra %.0f ms)' % (t_on, R.mat['custo_ms']['total']), t_on * 100 < R.mat['custo_ms']['total'])
R.persistir = False
M.bd.db.execute("UPDATE versao SET fim_vigencia='2023-01-01' WHERE id='L99001:art5@2015-05-12'")
fresca = R.atualizada(); v, origem = R.vigente('L99001:art5', '2022-12-31')
t('RG6 entrada alterada: a materialização é dada como desatualizada e a consulta recalcula, dizendo a origem', (not fresca) and origem.startswith('online'))
M.bd.db.rollback(); R.materializar('teste'); R.persistir = True
t('RG7 desfeita a alteração, a execução antecipada volta a ser a origem da resposta', R.atualizada() and R.vigente('L99001:art5', '2024-01-10')[1] == 'antecipada')
fontes = [f for f in os.listdir(AQUI) if f.endswith('.py') and f != 'testar.py'] + ['gramatica/' + f for f in os.listdir(os.path.join(AQUI, 'gramatica')) if f.endswith('.py')]
usa_re = [f for f in fontes if any(k in open(os.path.join(AQUI, f), encoding='utf-8').read() for k in ('import re\n', 'import re,', ', re,', ' import re ', 're.match(', 're.sub(', 're.findall(', 're.compile('))]
t('RG8 nenhum código do motor usa expressão regular', not usa_re)
c = M.citador('art. 5º da Lei nº 99.001, “O registro terá validade de cinco anos, contados da data de sua emissão.”', '2024-01-10')
t('T6 citador acusa redação superada', c['achados'][0]['situacao'] == 'redação superada')
c = M.citador('art. 5º da Lei nº 99.001, “O registro terá validade de oito anos, contados da data de sua emissão.”', '2024-01-10')
t('T7 citador confere texto vigente', c['achados'][0]['situacao'] == 'confere')
c = M.citador('art. 5º da Lei nº 99.001, “O registro terá validade de dez anos.”', '2024-01-10')
t('T8 citador acusa texto inexistente', c['achados'][0]['situacao'] == 'não confere')
c = M.citador('art. 1º da Lei nº 12.345', '2024-01-10')
t('T9 norma ausente é dita ausente', c['achados'][0]['situacao'] == 'não localizada')
t('T10 a fila abre com 3 propostas', len(M.fila()) == 3)
try: M.decidir(M.fila()[0]['id'], 'A', 'B', '  ', 'aprovada'); t('T11 decisão sem justificativa é recusada', False)
except ValueError: t('T11 decisão sem justificativa é recusada', True)
rid = M.fila()[0]['id']; M.decidir(rid, 'Revisora A', 'Procuradora (sintética)', 'Confirmo o conflito.', 'aprovada')
t('T12 aprovar tira da fila e deixa a cadeia íntegra', len(M.fila()) == 2 and M.verificar_cadeia() == {'integra': True, 'elos': 1})
t('T12b a decisão humana dispara nova execução antecipada das regras', M.regras.atualizada() and M.regras.eventos[-1]['motivo'] == 'decisão humana registrada')
rid2 = M.fila()[0]['id']; M.decidir(rid2, 'Revisora A', 'Procuradora (sintética)', 'Não há superação.', 'rejeitada')
t('T13 rejeitar mantém a relação como proposta, arquivada com a decisão', M.bd.db.execute('SELECT estado FROM relacao WHERE id=?', (rid2,)).fetchone()[0] == 'proposta' and M.verificar_cadeia()['elos'] == 2)
M.bd.db.execute("UPDATE decisao_humana SET justificativa='adulterada' WHERE id=1")
t('T14 adulterar uma decisão rompe a cadeia', M.verificar_cadeia() == {'integra': False, 'rompida_em': 1})
M.bd.db.rollback()
print([v for v in M.painel()['verificacoes'] if not v['ok']]); t('T15 painel: três bancos coerentes', all(v['ok'] for v in M.painel()['verificacoes']))
print('\n%d falhas' % len(falhas)); sys.exit(1 if falhas else 0)
