# Motor da OLB v1.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Caso sintético. Motor: busca híbrida de vários saltos, citador/verificador, fila de revisão com cadeia de hashes, painel dos três bancos.
"""O vetor encontra; o grafo filtra e liga; o relacional prova. O motor informa; não aconselha nem decide."""
import datetime, json
from rdflib import Graph, Literal, URIRef
import importlib.util, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
def _l(n, f):
    s = importlib.util.spec_from_file_location(n, os.path.join(AQUI, f)); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
ing = sys.modules.get('ing') or _l('ing', 'ingestao.py')
bc = sys.modules.get('bc') or _l('bc', 'bancos.py')
reg = sys.modules.get('reg') or _l('reg', 'regras.py')
OLB, OLBV, EX, DJ = bc.OLB, bc.OLBV, bc.EX, bc.DJ
AVISO = 'Informação, não parecer. O motor localiza, liga e confere textos; a interpretação e a decisão são de pessoa habilitada.'

class Motor:
    def __init__(self, bd=None):
        self.bd = bd or ing.ingerir_tudo()
        self.bc, self.ing = bc, ing
        self.reconstruir()
        self.regras = reg.MotorDeRegras(self)
        if not self.regras.carregar():
            self.regras.materializar('carga')
    def reconstruir(self):
        self.g = bc.construir_grafo(self.bd); bc.indexar_vetores(self.bd)
        self.ids, self.M = bc.carregar_matriz(self.bd)
    # ---------------------------------------------------------------- rótulos
    def rotulo_disp(self, did):
        d = self.bd.db.execute('SELECT * FROM dispositivo WHERE id=?', (did,)).fetchone()
        if not d: return did
        n = self.bd.db.execute('SELECT rotulo FROM norma WHERE id=?', (d['norma_id'],)).fetchone()['rotulo']
        nome = n.split(' (')[0]; frag = d['id_fragmento']; partes = []
        for seg in frag.split('_'):
            if seg.startswith('art'): partes.append('art. ' + seg[3:] + 'º' if seg[3:].isdigit() and int(seg[3:]) < 10 else 'art. ' + seg[3:])
            elif seg == 'par1u': partes.append('parágrafo único')
            elif seg.startswith('par'): partes.append('§ ' + seg[3:] + 'º')
            elif seg.startswith('inc'): partes.append('inciso ' + _romano(int(seg[3:])))
            elif seg.startswith('ali'): partes.append('alínea ' + chr(96 + int(seg[3:])))
            elif seg.startswith('ite'): partes.append('item ' + seg[3:])
        return nome + ', ' + ', '.join(partes)
    def versao_em(self, did, data):
        return self.bd.db.execute('SELECT * FROM versao WHERE dispositivo_id=? AND inicio_vigencia<=? AND (fim_vigencia IS NULL OR fim_vigencia>?)', (did, data, data)).fetchone()
    # ---------------------------------------------------------------- busca de vários saltos
    def buscar(self, consulta, data, k=5):
        passos = []; db = self.bd.db
        q = bc.embutir(consulta); s = self.M @ q; ordem = list(reversed(sorted(range(len(self.ids)), key=lambda i: s[i])))[:max(k * 2, 8)]
        cand = [(self.ids[i], float(s[i])) for i in ordem]
        passos.append({'n': 1, 'banco': 'vetor', 'operacao': 'similaridade de cosseno com todas as versões indexadas', 'entrada': consulta,
                       'saida': '%d candidatas; a melhor tem %.2f' % (len(cand), cand[0][1]), 'itens': [{'id': c, 'score': round(sc, 3)} for c, sc in cand[:k]]})
        # salto 2: grafo filtra pela vigência na data
        vig, fora = [], []
        for vid, sc in cand:
            u = bc.uri_ver(vid)
            q2 = 'SELECT ?i ?f WHERE { <%s> olb:inicioVigencia ?i . OPTIONAL { <%s> olb:fimVigencia ?f } }' % (u, u)
            r = list(self.g.query(q2, initNs={'olb': OLB}))[0]
            i = str(r[0]); f = str(r[1]) if r[1] is not None else None
            (vig if (i <= data and (f is None or f > data)) else fora).append((vid, sc, i, f))
        passos.append({'n': 2, 'banco': 'grafo', 'operacao': 'filtro de vigência na data ' + data + ' (inicioVigencia <= data < fimVigencia)', 'entrada': '%d candidatas' % len(cand),
                       'saida': '%d vigentes; %d descartadas por redação fora de vigência' % (len(vig), len(fora)),
                       'itens': [{'id': v, 'situacao': 'descartada', 'motivo': 'vigência %s a %s' % (i, f or 'em aberto')} for v, sc, i, f in fora[:k]]})
        vig = vig[:k]
        # salto 3: alterações e remissões ligadas
        ligas = {}; n_lig = 0
        for vid, sc, i, f in vig:
            did = db.execute('SELECT dispositivo_id FROM versao WHERE id=?', (vid,)).fetchone()[0]
            rels = db.execute('SELECT * FROM relacao WHERE (destino_id=? OR origem_id=?) AND tipo IN (\'altera\',\'referencia\',\'regulamenta\') ', (did, did)).fetchall()
            ligas[vid] = [dict(r) for r in rels]; n_lig += len(rels)
        passos.append({'n': 3, 'banco': 'grafo', 'operacao': 'relações de alteração, remissão e regulamentação dos dispositivos', 'entrada': '%d versões vigentes' % len(vig),
                       'saida': '%d relações encontradas' % n_lig, 'itens': []})
        # salto 4: regulamento e conflito proposto (norma do dispositivo)
        extra = {}; n_ext = 0
        for vid, sc, i, f in vig:
            did = db.execute('SELECT dispositivo_id FROM versao WHERE id=?', (vid,)).fetchone()[0]
            nid = db.execute('SELECT norma_id FROM dispositivo WHERE id=?', (did,)).fetchone()[0]
            rs = db.execute('SELECT * FROM relacao WHERE destino_id IN (?,?) AND tipo IN (\'regulamenta\',\'conflita_com\')', (did, nid)).fetchall()
            extra[vid] = [dict(r) for r in rs]; n_ext += len(rs)
        passos.append({'n': 4, 'banco': 'grafo', 'operacao': 'segue para o regulamento e para conflitos propostos', 'entrada': 'dispositivos dos resultados', 'saida': '%d relações (propostas ficam marcadas)' % n_ext, 'itens': []})
        # salto 5: decisões judiciais e alerta de redação superada
        dec = {}; n_dec = 0; n_alerta = 0
        for vid, sc, i, f in vig:
            did = db.execute('SELECT dispositivo_id FROM versao WHERE id=?', (vid,)).fetchone()[0]
            lst = []
            for r in db.execute('SELECT * FROM relacao WHERE destino_id=? AND tipo IN (\'interpreta\',\'aplica\')', (did,)).fetchall():
                j = db.execute('SELECT * FROM decisao_judicial WHERE id=?', (r['origem_id'],)).fetchone()
                vi = db.execute('SELECT * FROM versao WHERE id=?', (r['versao_interpretada_id'],)).fetchone() if r['versao_interpretada_id'] else None
                superada = self.regras.r82(r['id'], data)
                lst.append({'decisao': dict(j), 'relacao': dict(r), 'superada': superada,
                            'alerta': ('R82. A decisão interpretou a redação vigente de %s a %s; hoje vale outra redação.' % (vi['inicio_vigencia'], vi['fim_vigencia'])) if superada else None})
                n_dec += 1; n_alerta += 1 if superada else 0
            dec[vid] = lst
        passos.append({'n': 5, 'banco': 'grafo', 'operacao': 'decisões que interpretam o dispositivo, com o alerta R82 lido da execução antecipada das regras', 'entrada': 'dispositivos dos resultados',
                       'saida': '%d decisões; %d com alerta R82' % (n_dec, n_alerta), 'itens': []})
        # salto 6: prova no relacional
        res = []; ok = 0
        for vid, sc, i, f in vig:
            v = db.execute('SELECT * FROM versao WHERE id=?', (vid,)).fetchone()
            hok = ing.sha384(v['texto']) == v['hash_texto']; ok += 1 if hok else 0
            res.append({'versao_id': vid, 'dispositivo_id': v['dispositivo_id'], 'rotulo': self.rotulo_disp(v['dispositivo_id']), 'texto': v['texto'], 'score': round(sc, 3),
                        'vigencia': {'inicio': v['inicio_vigencia'], 'fim': v['fim_vigencia']}, 'hash': v['hash_texto'][:16], 'hash_confere': hok,
                        'ligacoes': [self._liga(r) for r in ligas[vid]], 'regulamento': [self._liga(r) for r in extra[vid]],
                        'decisoes': [{'rotulo': d['decisao']['rotulo'], 'identificador': d['decisao']['identificador'], 'forca': d['decisao']['forca'], 'tese': d['decisao']['tese'],
                                      'estado_relacao': d['relacao']['estado'], 'alerta': d['alerta']} for d in dec[vid]]})
        passos.append({'n': 6, 'banco': 'relacional', 'operacao': 'texto literal e conferência do hash SHA-384 de cada resposta', 'entrada': '%d respostas' % len(res), 'saida': '%d de %d hashes conferem' % (ok, len(res)), 'itens': []})
        return {'consulta': consulta, 'data': data, 'passos': passos, 'resultados': res, 'aviso': AVISO}
    def _liga(self, r):
        o = self.rotulo_disp(r['origem_id']) if ':' in r['origem_id'] and '#' not in r['origem_id'] else self._norma_rot(r['origem_id'])
        d = self.rotulo_disp(r['destino_id']) if ':' in r['destino_id'] and '#' not in r['destino_id'] else self._norma_rot(r['destino_id'])
        return {'id': r['id'], 'tipo': r['tipo'], 'origem': o, 'destino': d, 'estado': r['estado'], 'camada': r['camada'], 'fundamento': r['fundamento'], 'inicio_efeito': r['inicio_efeito'], 'evidencia': r['evidencia']}
    def _norma_rot(self, nid):
        n = self.bd.db.execute('SELECT rotulo FROM norma WHERE id=?', (nid.split('#')[0],)).fetchone()
        return n['rotulo'].split(' (')[0] if n else nid
    # ---------------------------------------------------------------- citador / verificador
    def citador(self, texto, data):
        """Procura citações de dispositivo ('art. N da Lei nº X') com trecho entre aspas, e citações de decisão. Confere o trecho literalmente."""
        db = self.bd.db; achados = []
        trechos = _entre_aspas(texto)
        for rot, propria in ing.remissoes(texto):
            pass
        for nome, numero in _normas_citadas(texto):
            nid = ('L' if nome.startswith('Lei') else 'D') + numero.replace('.', '')
            if not db.execute('SELECT 1 FROM norma WHERE id=?', (nid,)).fetchone():
                achados.append({'tipo': 'dispositivo', 'citacao': '%s nº %s' % (nome, numero), 'situacao': 'não localizada', 'detalhe': 'a norma não está na base'}); continue
            arts = [r for r, p in ing.remissoes(texto) if True]
            for a in arts[:1]:
                did = '%s:art%s' % (nid, a); disp = db.execute('SELECT 1 FROM dispositivo WHERE id=?', (did,)).fetchone()
                if not disp: achados.append({'tipo': 'dispositivo', 'citacao': 'art. %s da %s nº %s' % (a, nome, numero), 'situacao': 'não localizado', 'detalhe': 'dispositivo inexistente'}); continue
                vig = self.versao_em(did, data)
                for tr in trechos or [None]:
                    item = {'tipo': 'dispositivo', 'citacao': self.rotulo_disp(did), 'trecho_citado': tr, 'data': data}
                    if tr is None: item.update(situacao='sem trecho', detalhe='a citação não traz texto para conferir; texto vigente: ' + (vig['texto'] if vig else '(nenhuma versão vigente)'))
                    elif vig and _norm(tr) == _norm(vig['texto']): item.update(situacao='confere', detalhe='texto literal da redação vigente em %s' % data)
                    else:
                        outras = [v for v in db.execute('SELECT * FROM versao WHERE dispositivo_id=?', (did,)) if _norm(tr) == _norm(v['texto'])]
                        if outras:
                            o = outras[0]; item.update(situacao='redação superada', detalhe='o trecho é literal da redação de %s a %s; em %s vale: "%s"' % (o['inicio_vigencia'], o['fim_vigencia'] or 'em aberto', data, vig['texto'] if vig else '(nenhuma)'))
                        else: item.update(situacao='não confere', detalhe='o trecho não é literal de nenhuma redação conhecida; texto vigente em %s: "%s"' % (data, vig['texto'] if vig else '(nenhuma)'))
                    achados.append(item)
        for j in db.execute('SELECT * FROM decisao_judicial').fetchall():
            if j['identificador'].split(',')[0] in texto or j['rotulo'].split(' (')[0] in texto:
                rels = db.execute('SELECT * FROM relacao WHERE origem_id=? OR destino_id=?', (j['id'], j['id'])).fetchall(); notas = []
                for r in rels:
                    if r['tipo'] == 'interpreta':
                        vi = db.execute('SELECT * FROM versao WHERE id=?', (r['versao_interpretada_id'],)).fetchone()
                        if vi and vi['fim_vigencia'] and vi['fim_vigencia'] <= data: notas.append('R82: interpretou a redação de %s a %s, já superada em %s' % (vi['inicio_vigencia'], vi['fim_vigencia'], data))
                    elif r['tipo'] in ('supera', 'distingue'):
                        lado = 'superada por' if (r['tipo'] == 'supera' and r['destino_id'] == j['id']) else ('distinguida por' if r['destino_id'] == j['id'] else ('supera' if r['tipo'] == 'supera' else 'distingue'))
                        outro = r['origem_id'] if r['destino_id'] == j['id'] else r['destino_id']
                        notas.append('proposta de IA (%s, confiança %.2f), à espera de decisão humana: %s %s' % (r['estado'], r['confianca'] or 0, lado, outro))
                achados.append({'tipo': 'decisão', 'citacao': j['identificador'], 'situacao': 'localizada', 'forca': j['forca'], 'detalhe': '; '.join(notas) if notas else 'sem alertas', 'alerta': any(n.startswith('R82') for n in notas)})
        return {'achados': achados, 'aviso': AVISO}
    def precedentes(self, data):
        """Todas as decisões do caso, com o que interpretam, a força, o alerta R82 na data e as propostas de superação ou distinção."""
        db = self.bd.db; out = []
        for j in db.execute('SELECT * FROM decisao_judicial ORDER BY data_julgamento'):
            item = {'id': j['id'], 'rotulo': j['rotulo'], 'identificador': j['identificador'], 'data_julgamento': j['data_julgamento'], 'forca': j['forca'],
                    'fundamento_forca': j['fundamento_forca'], 'tese': j['tese'], 'ementa': j['ementa'], 'interpreta': [], 'relacoes_entre_decisoes': []}
            for r in db.execute("SELECT * FROM relacao WHERE (origem_id=? OR destino_id=?) AND tipo IN ('interpreta','aplica','supera','distingue')", (j['id'], j['id'])):
                if r['tipo'] in ('interpreta', 'aplica'):
                    vi = db.execute('SELECT * FROM versao WHERE id=?', (r['versao_interpretada_id'],)).fetchone() if r['versao_interpretada_id'] else None
                    atual = self.versao_em(r['destino_id'], data)
                    sup = bool(vi and vi['fim_vigencia'] and vi['fim_vigencia'] <= data)
                    item['interpreta'].append({'dispositivo': self.rotulo_disp(r['destino_id']), 'redacao_interpretada': vi['texto'] if vi else None, 'vigencia_interpretada': [vi['inicio_vigencia'], vi['fim_vigencia']] if vi else None,
                                               'redacao_atual': atual['texto'] if atual else None, 'superada': sup, 'alerta': 'R82' if sup else None})
                else:
                    outro = r['destino_id'] if r['origem_id'] == j['id'] else r['origem_id']
                    item['relacoes_entre_decisoes'].append({'id': r['id'], 'tipo': r['tipo'], 'sentido': 'esta decisão ' + ('supera' if r['tipo'] == 'supera' else 'distingue') if r['origem_id'] == j['id'] else 'é ' + ('superada' if r['tipo'] == 'supera' else 'distinguida') + ' por',
                                                          'outra': outro, 'estado': r['estado'], 'confianca': r['confianca'], 'evidencia': r['evidencia']})
            out.append(item)
        return {'data': data, 'decisoes': out, 'aviso': AVISO}
    # ---------------------------------------------------------------- fila de revisão
    def fila(self):
        db = self.bd.db; out = []
        for r in db.execute("SELECT * FROM relacao WHERE estado='proposta' AND id NOT IN (SELECT relacao_id FROM decisao_humana)"):
            out.append(self._liga(dict(r)) | {'confianca': r['confianca']})
        return out
    def historico(self):
        return [dict(r) for r in self.bd.db.execute('SELECT * FROM decisao_humana ORDER BY id')]
    def decidir(self, relacao_id, autor, cargo, justificativa, resultado):
        db = self.bd.db
        if not justificativa or not justificativa.strip(): raise ValueError('a justificativa é obrigatória')
        if resultado not in ('aprovada', 'rejeitada'): raise ValueError('resultado inválido')
        r = db.execute('SELECT * FROM relacao WHERE id=?', (relacao_id,)).fetchone()
        if not r or r['estado'] != 'proposta': raise ValueError('só se decide sobre relação em estado proposta')
        ult = db.execute('SELECT hash_decisao FROM decisao_humana ORDER BY id DESC LIMIT 1').fetchone()
        ant = ult[0] if ult else ''; agora = datetime.datetime(2026, 10, 22, 12, 0, 0).isoformat() if os.environ.get('OLB_RELOGIO_FIXO') else datetime.datetime.now().isoformat(timespec='seconds')
        h = _hash_decisao(autor, cargo, agora, justificativa, resultado, ant)
        db.execute('INSERT INTO decisao_humana(relacao_id,autor,cargo,data_hora,justificativa,resultado,hash_anterior,hash_decisao) VALUES (?,?,?,?,?,?,?,?)', (relacao_id, autor, cargo, agora, justificativa, resultado, ant, h))
        if resultado == 'aprovada': db.execute("UPDATE relacao SET estado='canonica' WHERE id=?", (relacao_id,))
        db.commit(); self.reconstruir(); self.regras.materializar('decisão humana registrada'); return {'hash': h, 'anterior': ant}
    def verificar_cadeia(self):
        ant = ''; n = 0
        for d in self.bd.db.execute('SELECT * FROM decisao_humana ORDER BY id'):
            h = _hash_decisao(d['autor'], d['cargo'], d['data_hora'], d['justificativa'], d['resultado'], ant)
            if d['hash_anterior'] != ant or d['hash_decisao'] != h: return {'integra': False, 'rompida_em': d['id']}
            ant = h; n += 1
        return {'integra': True, 'elos': n}
    # ---------------------------------------------------------------- painel dos três bancos
    def painel(self):
        db = self.bd.db; c = lambda t: db.execute('SELECT COUNT(*) FROM ' + t).fetchone()[0]
        nv = c('versao'); nvet = c('vetor'); nvg = len(list(self.g.subjects(bc.RDF.type, OLB.Versao)))
        nr = c('relacao'); nrg = len(list(self.g.subjects(bc.RDF.type, OLB.RelacaoNormativa)))
        hashes = sum(1 for v in db.execute('SELECT texto,hash_texto FROM versao') if ing.sha384(v['texto']) == v['hash_texto'])
        val, origem_regras = self.regras.validacao()
        ok = val['conforma']; ach = [(a['regra'], 'Warning', a['foco']) for a in val['avisos']] + [('?', 'Violation', '?')] * val['violacoes']
        verif = [
            {'teste': 'versões: relacional = grafo = vetor', 'esperado': nv, 'obtido': '%d / %d / %d' % (nv, nvg, nvet), 'ok': nv == nvg == nvet},
            {'teste': 'relações: relacional = grafo', 'esperado': nr, 'obtido': '%d / %d' % (nr, nrg), 'ok': nr == nrg},
            {'teste': 'hash do texto confere em todas as versões', 'esperado': nv, 'obtido': hashes, 'ok': hashes == nv},
            {'teste': 'SHACL: nenhuma violação (avisos são esperados)', 'esperado': 0, 'obtido': sum(1 for a in ach if a[1] == 'Violation'), 'ok': ok},
            {'teste': 'cadeia de hashes das decisões humanas', 'esperado': 'íntegra', 'obtido': 'íntegra' if self.verificar_cadeia()['integra'] else 'rompida', 'ok': self.verificar_cadeia()['integra']}]
        return {'relacional': {'normas': c('norma'), 'dispositivos': c('dispositivo'), 'versoes': nv, 'relacoes': nr, 'decisoes_judiciais': c('decisao_judicial'), 'decisoes_humanas': c('decisao_humana')},
                'grafo': {'triplas': len(self.g), 'versoes': nvg, 'relacoes': nrg, 'avisos_shacl': [{'regra': a[0], 'foco': a[2]} for a in ach if a[1] == 'Warning']},
                'vetor': {'vetores': nvet, 'dimensao': bc.DIM, 'modelo': bc.MODELO}, 'regras': dict(self.regras.resumo(), origem_da_validacao=origem_regras), 'verificacoes': verif, 'log': [dict(r) for r in db.execute('SELECT * FROM ingest_log')]}

def _hash_decisao(autor, cargo, data_hora, justificativa, resultado, anterior):
    """Mesma fórmula da regra R71 do livro: SHA-384 de autor|cargo|data|justificativa|resultado (IRI)|hash anterior (vazio na primeira)."""
    return ing.sha384('|'.join([autor, cargo, data_hora, justificativa, str(bc.OLBV[resultado]), anterior]))

def _romano(n):
    t = [(10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]; s = ''
    for v, r in t:
        while n >= v: s += r; n -= v
    return s
def _norm(t): return ' '.join(t.replace('“', '"').replace('”', '"').strip().strip('"').split())
def _entre_aspas(t):
    out = []; i = 0
    abre = {'“': '”', '"': '"'}
    while i < len(t):
        if t[i] in abre:
            f = t.find(abre[t[i]], i + 1)
            if f > 0: out.append(t[i + 1:f]); i = f
        i += 1
    return out
def _normas_citadas(t):
    out = []
    for nome in ('Lei', 'Decreto'):
        i = 0
        while True:
            i = t.find(nome + ' nº ', i)
            if i < 0: break
            j = i + len(nome + ' nº '); k = j
            while k < len(t) and (t[k].isdigit() or t[k] == '.'): k += 1
            num = t[j:k].rstrip('.')
            if num: out.append((nome, num))
            i = k
    return out
