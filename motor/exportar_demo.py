# Motor da OLB v2.2.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Exporta o caso sintético já calculado para a demonstração que roda inteira no navegador, sem servidor.

Gera:
  docs/demo/dados.json      tabelas do caso, vetores das versões, vigência lida do grafo e execução antecipada das regras
  docs/demo/index.html      a mesma interface do motor, ligada ao adaptador local
  docs/demo/adaptador.js    as rotas da API, portadas para JavaScript (busca, citador, precedentes, fila, regras)
  docs/demo/lexjson.js      aba LexJson (v2.0.0), montada por tools/montar_aba_lexjson.py
  docs/demo/ciclo.json e invalidos.json  abas do ciclo de vida do ato e dos dados inválidos (v2.2.0), montadas por tools/montar_aba_ciclo.py
  motor/testes/esperado.json  respostas do motor em Python, usadas pelo teste de paridade com o JavaScript
  docs/demo/roteador.js, roteador-politica.json e motor/testes/esperado_roteador.json  aba Roteador (v2.3.0), montada por tools/montar_aba_roteador.py
Sem expressão regular."""
import os, sys, json, shutil, tempfile, importlib.util
os.environ['OLB_RELOGIO_FIXO'] = '1'
os.environ['OLB_MATERIALIZADO'] = os.path.join(tempfile.mkdtemp(), 'regras.json')
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
DEMO = os.path.join(RAIZ, 'docs', 'demo')
s = importlib.util.spec_from_file_location('mot', os.path.join(AQUI, 'motor.py')); mot = importlib.util.module_from_spec(s); sys.modules['mot'] = mot; s.loader.exec_module(mot)
sa = importlib.util.spec_from_file_location('api', os.path.join(AQUI, 'api.py')); api = importlib.util.module_from_spec(sa); sys.modules['api'] = api; sa.loader.exec_module(api)
bc = mot.bc

def tabela(M, nome):
    return [dict(r) for r in M.bd.db.execute('SELECT * FROM %s ORDER BY rowid' % nome)]

def dados(M):
    d = {'versao_pacote': '2.3.0', 'aviso': mot.AVISO, 'data_padrao': '2024-01-10',
         'tabelas': {n: tabela(M, n) for n in ('norma', 'dispositivo', 'versao', 'relacao', 'decisao_judicial', 'decisao_humana', 'ingest_log')}}
    vet = {}
    for vid, linha in zip(M.ids, M.M):
        vet[vid] = [round(float(x), 7) for x in linha]
    d['vetores'] = vet
    # o salto 2 da busca lê o grafo: exporta o que a consulta SPARQL devolve para cada versão
    vig = {}
    for v in M.bd.db.execute('SELECT id FROM versao'):
        u = bc.uri_ver(v['id'])
        q = 'SELECT ?i ?f WHERE { <%s> olb:inicioVigencia ?i . OPTIONAL { <%s> olb:fimVigencia ?f } }' % (u, u)
        r = list(M.g.query(q, initNs={'olb': bc.OLB}))[0]
        vig[v['id']] = [str(r[0]), str(r[1]) if r[1] is not None else None]
    d['grafo_vigencia'] = vig
    d['regras'] = M.regras.mat
    d['painel'] = M.painel()
    return d

CENARIOS = [
    ('GET', '/api/buscar?q=validade+do+registro+de+embarca%C3%A7%C3%A3o+de+recreio&data=2024-01-10&k=5', None),
    ('GET', '/api/buscar?q=validade+do+registro+de+embarca%C3%A7%C3%A3o+de+recreio&data=2019-01-10&k=5', None),
    ('GET', '/api/buscar?q=prazo+do+regulamento+sobre+o+registro&data=2016-06-01&k=3', None),
    ('GET', '/api/buscar?q=atualiza%C3%A7%C3%A3o+do+registro+por+lei+nova&data=2023-03-15&k=4', None),
    ('GET', '/api/dispositivo/L99001:art5?data=2024-01-10', None),
    ('GET', '/api/dispositivo/L99001:art5?data=2018-01-10', None),
    ('POST', '/api/citador', {'texto': 'art. 5º da Lei nº 99.001, “O registro terá validade de cinco anos, contados da data de sua emissão.” (Acórdão sintético 1/2020).', 'data': '2024-01-10'}),
    ('POST', '/api/citador', {'texto': 'art. 5º da Lei nº 99.001, “O registro terá validade de oito anos, contados da data de sua emissão.”', 'data': '2024-01-10'}),
    ('POST', '/api/citador', {'texto': 'art. 5º da Lei nº 99.001, “O registro terá validade de dez anos.”', 'data': '2024-01-10'}),
    ('POST', '/api/citador', {'texto': 'art. 1º da Lei nº 12.345', 'data': '2024-01-10'}),
    ('POST', '/api/citador', {'texto': 'art. 5º da Lei nº 99.001', 'data': '2019-01-10'}),
    ('GET', '/api/precedentes?data=2024-01-10', None),
    ('GET', '/api/precedentes?data=2019-01-10', None),
    ('GET', '/api/regras', None),
    ('GET', '/api/regras/vigente?did=L99001:art5&data=2024-01-10', None),
    ('GET', '/api/regras/vigente?did=L99001:art5&data=2018-01-10', None),
    ('GET', '/api/regras/vigente?did=L99001:art5&data=2001-01-01', None),
    ('GET', '/api/estado', None),
    ('GET', '/api/fila', None),
]
DECISOES = [('aprovada', 'Confirmo o conflito.'), ('rejeitada', 'Não há superação.')]

def esperado():
    M = mot.Motor(); app = api.criar_app(M); c = app.test_client(); out = []
    for m, u, corpo in CENARIOS:
        r = c.get(u) if m == 'GET' else c.post(u, json=corpo)
        out.append({'metodo': m, 'url': u, 'corpo': corpo, 'status': r.status_code, 'resposta': r.get_json()})
    for res, just in DECISOES:
        f = c.get('/api/fila').get_json()['pendentes'][0]
        corpo = {'relacao_id': f['id'], 'autor': 'Revisora A', 'cargo': 'Procuradora (sintética)', 'justificativa': just, 'resultado': res}
        r = c.post('/api/decidir', json=corpo)
        out.append({'metodo': 'POST', 'url': '/api/decidir', 'corpo': corpo, 'status': r.status_code, 'resposta': r.get_json()})
        out.append({'metodo': 'GET', 'url': '/api/fila', 'corpo': None, 'status': 200, 'resposta': c.get('/api/fila').get_json()})
    corpo = {'relacao_id': 'inexistente', 'autor': 'A', 'cargo': 'B', 'justificativa': 'x', 'resultado': 'aprovada'}
    r = c.post('/api/decidir', json=corpo)
    out.append({'metodo': 'POST', 'url': '/api/decidir', 'corpo': corpo, 'status': r.status_code, 'resposta': r.get_json()})
    return out

TEXTOS = ['validade do registro de embarcação de recreio', 'Atualização do REGISTRO por lei nova', 'Ação, coração e órgão públicos', 'art. 5º, § 2º', '']
def vetores_esperados():
    return {t: [round(float(x), 7) for x in bc.embutir(t)] for t in TEXTOS}

def main():
    M = mot.Motor()
    os.makedirs(DEMO, exist_ok=True)
    json.dump(dados(M), open(os.path.join(DEMO, 'dados.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    html = open(os.path.join(AQUI, 'static', 'index.html'), encoding='utf-8').read()
    faixa = '<div class="faixa" style="background:#e3f1e6;color:#2f6b3f">Demonstração no navegador, com dados e resultados preparados a partir do pacote OLB. Reúne um caso sintético e exemplos de atos reais. As validações e consultas apresentadas foram executadas durante a geração da demonstração, e a página só serve arquivos estáticos, sem executar o motor em servidor. Nada é gravado e nenhum dado seu sai do navegador. A decisão na fila de revisão é simulada.</div>\n'
    html = html.replace('<div class="faixa">', faixa + '<div class="faixa">', 1)
    html = html.replace('<script>\nconst $=', '<script src="adaptador.js"></script>\n<script>\nconst $=', 1)
    assert 'adaptador.js' in html
    open(os.path.join(DEMO, 'index.html'), 'w', encoding='utf-8').write(html)
    shutil.copy(os.path.join(AQUI, 'adaptador.js'), os.path.join(DEMO, 'adaptador.js'))
    os.makedirs(os.path.join(AQUI, 'testes'), exist_ok=True)
    json.dump({'chamadas': esperado(), 'vetores': vetores_esperados()}, open(os.path.join(AQUI, 'testes', 'esperado.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    cab = ('# OLB · grafo projetado do caso sintético pelo motor (v2.2.0), 17 de dezembro de 2026.\n'
           '# Gerado por motor/exportar_demo.py a partir do banco relacional do caso. É a ABox que o motor valida com shapes.ttl:\n'
           '# 0 violações e 1 aviso (R82, o alerta que o livro mostra de propósito).\n'
           '# CASO SINTÉTICO: normas, números, textos, datas e pessoas inventados. Licença: CC BY 4.0. https://creativecommons.org/licenses/by/4.0/\n\n')
    open(os.path.join(RAIZ, 'docs', 'grafo-projetado.ttl'), 'w', encoding='utf-8').write(cab + M.g.serialize(format='turtle'))
    sm = importlib.util.spec_from_file_location('aba_lexjson', os.path.join(RAIZ, 'tools', 'montar_aba_lexjson.py'))
    aba = importlib.util.module_from_spec(sm); sm.loader.exec_module(aba); aba.main()   # v2.0.0: aba LexJson
    sc = importlib.util.spec_from_file_location('aba_ciclo', os.path.join(RAIZ, 'tools', 'montar_aba_ciclo.py'))
    abc = importlib.util.module_from_spec(sc); sc.loader.exec_module(abc); abc.main()   # v2.2.0: abas do ciclo de vida do ato e dos dados inválidos
    sd = importlib.util.spec_from_file_location('abas_extras', os.path.join(RAIZ, 'tools', 'montar_abas_extras.py'))
    abx = importlib.util.module_from_spec(sd); sd.loader.exec_module(abx); abx.main()   # v2.2.0: consultas, catálogo de regras e hierarquia
    sr = importlib.util.spec_from_file_location('aba_roteador', os.path.join(RAIZ, 'tools', 'montar_aba_roteador.py'))
    abr = importlib.util.module_from_spec(sr); sr.loader.exec_module(abr); abr.main()   # v2.3.0: aba Roteador e esperado do teste de paridade
    print('demo exportada em', DEMO)

if __name__ == '__main__':
    main()
