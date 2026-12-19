# Motor da OLB v2.2.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Caso sintético. API HTTP do motor público de busca. Somente leitura, exceto a decisão humana na fila de revisão.
import os, sys, importlib.util
from flask import Flask, jsonify, request, send_from_directory
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from roteador.roteador import Roteador, carregar_politica
from roteador.executor import Executor
from roteador.adaptadores import ParadaPorCota
from roteador.cache import CacheExato
from roteador.registro import RegistroEncadeado
spec = importlib.util.spec_from_file_location('mot', os.path.join(AQUI, 'motor.py')); mot = importlib.util.module_from_spec(spec); sys.modules['mot'] = mot; spec.loader.exec_module(mot)

def criar_app(motor=None):
    app = Flask(__name__, static_folder=os.path.join(AQUI, 'static'), static_url_path='/static')
    M = motor or mot.Motor()
    DATA_PADRAO = '2024-01-10'
    @app.get('/')
    def raiz(): return send_from_directory(app.static_folder, 'index.html')
    @app.get('/api/buscar')
    def buscar():
        q = request.args.get('q', '').strip()
        if not q: return jsonify(erro='informe a consulta (q)'), 400
        return jsonify(M.buscar(q, request.args.get('data', DATA_PADRAO), int(request.args.get('k', 5))))
    @app.get('/api/dispositivo/<path:did>')
    def dispositivo(did):
        data = request.args.get('data', DATA_PADRAO); v = M.versao_em(did, data)
        hist = [dict(r) for r in M.bd.db.execute('SELECT inicio_vigencia, fim_vigencia, texto, substr(hash_texto,1,16) hash, origem FROM versao WHERE dispositivo_id=? ORDER BY inicio_vigencia', (did,))]
        if not hist: return jsonify(erro='dispositivo não encontrado'), 404
        return jsonify({'id': did, 'rotulo': M.rotulo_disp(did), 'data': data, 'vigente': dict(v) if v else None, 'historico': hist, 'aviso': mot.AVISO})
    @app.post('/api/citador')
    def citador():
        j = request.get_json(force=True); return jsonify(M.citador(j.get('texto', ''), j.get('data', DATA_PADRAO)))
    @app.get('/api/precedentes')
    def precedentes(): return jsonify(M.precedentes(request.args.get('data', DATA_PADRAO)))
    @app.get('/api/fila')
    def fila(): return jsonify({'pendentes': M.fila(), 'historico': M.historico(), 'cadeia': M.verificar_cadeia()})
    @app.post('/api/decidir')
    def decidir():
        j = request.get_json(force=True)
        try: r = M.decidir(j.get('relacao_id', ''), j.get('autor', ''), j.get('cargo', ''), j.get('justificativa', ''), j.get('resultado', ''))
        except ValueError as e: return jsonify(erro=str(e)), 422
        return jsonify(r)
    # ---- Roteador de modelos (v2.3.0, em desenvolvimento). A decisão é sempre disponível. A execução real só com OLB_ROTEADOR_REAL=1.
    ROT = Roteador(); REG = RegistroEncadeado(); CACHE = CacheExato()
    def real_habilitado(): return os.environ.get('OLB_ROTEADOR_REAL') == '1'
    @app.get('/api/roteador/politica')
    def rot_politica(): return jsonify(ROT.p)
    @app.get('/api/roteador/estado')
    def rot_estado(): return jsonify({'real_habilitado': real_habilitado(), 'eventos_no_registro': len(REG.itens), 'cadeia_integra': REG.verificar()[0]})
    @app.post('/api/roteador/decidir')
    def rot_decidir():
        j = request.get_json(force=True)
        return jsonify(ROT.decidir(j.get('texto', ''), j.get('tarefa') or 'geral', j.get('classe'), j.get('saude') or {}))
    @app.post('/api/roteador/executar')
    def rot_executar():
        if not real_habilitado(): return jsonify(erro='execução real desligada. Defina OLB_ROTEADOR_REAL=1 ao iniciar o servidor, com o Ollama aberto.'), 403
        j = request.get_json(force=True); ex = Executor(ROT, cache=CACHE, registro=REG, mascarar_envio=True)
        try: r = ex.executar(j.get('texto', ''), j.get('tarefa') or 'geral', j.get('classe'), j.get('saude') or {})
        except ValueError as e: return jsonify(erro=str(e)), 422
        except ParadaPorCota as e: return jsonify(erro='parada por cota: ' + e.motivo), 429
        if r.get('resposta') is None: return jsonify(erro=r.get('erro', 'sem resposta') + (' (motivo: %s)' % r['decisao']['motivo_sem_rota'] if r['decisao'].get('motivo_sem_rota') else ''), decisao=r['decisao']), 200
        u = REG.itens[-1]; r['registro'] = {'seq': u['seq'], 'hash': u['hash']}; return jsonify(r)
    @app.get('/api/regras')
    def regras():
        v, origem = M.regras.validacao()
        return jsonify({'origem': origem, 'resumo': M.regras.resumo(), 'por_regra': v['por_regra'], 'avisos': v['avisos'], 'violacoes': v['violacoes']})
    @app.get('/api/regras/vigente')
    def regras_vigente():
        did = request.args.get('did', ''); data = request.args.get('data', DATA_PADRAO)
        vid, origem = M.regras.vigente(did, data)
        if vid is None: return jsonify({'did': did, 'data': data, 'versao': None, 'origem': origem})
        v = M.bd.db.execute('SELECT texto, inicio_vigencia, fim_vigencia FROM versao WHERE id=?', (vid,)).fetchone()
        return jsonify({'did': did, 'data': data, 'versao': vid, 'texto': v['texto'], 'inicio': v['inicio_vigencia'], 'fim': v['fim_vigencia'], 'origem': origem})
    @app.post('/api/regras/reexecutar')
    def regras_reexecutar():
        M.regras.materializar('reexecução pedida na interface')
        return jsonify({'origem': 'antecipada, reexecutada agora', 'resumo': M.regras.resumo()})
    @app.get('/api/estado')
    def estado(): return jsonify(M.painel())
    return app

if __name__ == '__main__':
    criar_app().run(host='127.0.0.1', port=int(os.environ.get('PORTA', '5055')))
