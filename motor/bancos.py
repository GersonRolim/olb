# Motor da OLB v1.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Caso sintético. Banco de grafo (RDF, vocabulário OLB) e banco de vetores (embeddings por versão de dispositivo).
"""Os dois bancos derivados do relacional. O relacional é a fonte da verdade; o grafo e o vetor são projeções reconstruíveis."""
import os, math, struct, unicodedata
import numpy as np
from rdflib import Graph, Namespace, Literal, RDF, URIRef
from rdflib.namespace import XSD

AQUI = os.path.dirname(os.path.abspath(__file__))
TEC = os.environ.get('OLB_ARTEFATOS_DIR', os.path.join(os.path.dirname(AQUI), 'docs'))
SOMAS = os.environ.get('OLB_SOMAS', os.path.join(os.path.dirname(AQUI), 'SHA256SUMS.txt'))
OLB = Namespace('https://w3id.org/olb#'); OLBV = Namespace('https://w3id.org/olb/vocab#')
EX = Namespace('https://w3id.org/olb/caso#'); DJ = Namespace('https://w3id.org/olb/decisoes#')
CLASSE = {'artigo': OLB.Artigo, 'paragrafo': OLB.Paragrafo, 'inciso': OLB.Inciso, 'alinea': OLB.Alinea, 'item': OLB.Item}
VOC = {'altera': 'altera', 'regulamenta': 'regulamenta', 'referencia': 'referencia', 'conflita_com': 'conflita_com',
       'interpreta': 'interpreta', 'supera': 'supera', 'distingue': 'distingue', 'aplica': 'aplica'}
CAMADA = {'declarada': OLBV.camadaDeclarada, 'inferida_regra': OLBV.camadaInferidaRegra, 'inferida_ia': OLBV.camadaInferidaIA}
ESTADO = {'declarada': OLBV.declarada, 'proposta': OLBV.proposta, 'pendente': OLBV.pendente, 'canonica': OLBV.canonica}

def uri_disp(i): return EX[i.replace(':', '_')]
def uri_ver(i): return EX['v_' + i.replace(':', '_').replace('@', '_')]
def uri_nome(i): return EX[i.replace(':', '_')]

ARTEFATOS = ('olb.ttl', 'vocab.ttl', 'shapes.ttl')
def verificar_artefatos():
    """Os três arquivos da OLB (https://doi.org/10.5281/zenodo.24085121) são usados exatamente como publicados.
    A soma SHA-256 de cada um deve coincidir com a de SHA256SUMS.txt, gerada na publicação (tools/gerar_somas.py).
    Se um arquivo foi editado depois, o motor para."""
    import hashlib
    soma = {}
    for l in open(SOMAS, encoding='utf-8').read().splitlines():
        if l.strip():
            h, n = l.split(None, 1); soma[os.path.basename(n.strip().lstrip('*'))] = h
    for n in ARTEFATOS:
        h = hashlib.sha256(open(os.path.join(TEC, n), 'rb').read()).hexdigest()
        if soma.get(n) != h: raise RuntimeError('o arquivo %s difere do publicado (SHA-256 %s)' % (n, h))

def construir_grafo(bd):
    """Projeta o relacional em RDF. Cada linha de relacao vira uma RelacaoNormativa reificada (origem, destino, tipo, camada, estado)."""
    g = Graph()
    for p, n in (('olb', OLB), ('olbv', OLBV), ('ex', EX), ('dj', DJ)): g.bind(p, n)
    for n in bd.db.execute('SELECT * FROM norma'):
        u = uri_nome(n['id'])
        g.add((u, RDF.type, OLB.Decreto if n['especie'].startswith('Decreto') else OLB.LeiOrdinaria))
        for p, v in (('urn', n['urn']), ('rotulo', n['rotulo']), ('ementa', n['ementa'])):
            if v: g.add((u, OLB[p], Literal(v)))
        for p, v in (('dataEpigrafe', n['data_epigrafe']), ('dataPublicacao', n['data_publicacao']), ('inicioVigencia', n['inicio_vigencia'])):
            g.add((u, OLB[p], Literal(v, datatype=XSD.date)))
        if n['prazo_vacatio_dias']: g.add((u, OLB.prazoVacatioDias, Literal(n['prazo_vacatio_dias'])))
    # Modelo do livro: o artigo tem um Caput próprio (id_cpt); o texto do caput é a versão do artigo; incisos do artigo pendem do caput.
    g.add((EX.TribunalF, RDF.type, OLB.OrgaoColegiado)); g.add((EX.TribunalF, OLB.rotulo, Literal('Tribunal F (sintético)')))
    for d in bd.db.execute('SELECT * FROM dispositivo'):
        u = uri_disp(d['id']); g.add((u, RDF.type, CLASSE[d['tipo']])); g.add((u, OLB.rotulo, Literal(d['id'].split(':')[-1])))
        g.add((u, OLB.idFragmento, Literal(d['id'].split(':')[-1])))
        if d['tipo'] == 'artigo':
            g.add((u, OLB.temPaiImediato, uri_nome(d['norma_id']))); g.add((u, OLB.parteDe, uri_nome(d['norma_id'])))
            c = uri_disp(d['id'] + '_cpt'); g.add((c, RDF.type, OLB.Caput)); g.add((c, OLB.idFragmento, Literal(d['id'].split(':')[-1] + '_cpt')))
            g.add((c, OLB.temPaiImediato, u)); g.add((c, OLB.parteDe, u))
        else:
            pai = d['pai_id']; pt = bd.db.execute('SELECT tipo FROM dispositivo WHERE id=?', (pai,)).fetchone()['tipo']
            alvo = uri_disp(pai + '_cpt') if (pt == 'artigo' and d['tipo'] == 'inciso') else uri_disp(pai)
            g.add((u, OLB.temPaiImediato, alvo)); g.add((u, OLB.parteDe, alvo))
    def dono(did):
        t = bd.db.execute('SELECT tipo FROM dispositivo WHERE id=?', (did,)).fetchone()
        return uri_disp(did + '_cpt') if t and t['tipo'] == 'artigo' else uri_disp(did)
    for v in bd.db.execute('SELECT * FROM versao'):
        u = uri_ver(v['id']); g.add((u, RDF.type, OLB.Versao)); g.add((u, OLB.versaoDe, dono(v['dispositivo_id'])))
        g.add((dono(v['dispositivo_id']), OLB.temVersao, u))
        g.add((u, OLB.inicioVigencia, Literal(v['inicio_vigencia'], datatype=XSD.date)))
        if v['fim_vigencia']: g.add((u, OLB.fimVigencia, Literal(v['fim_vigencia'], datatype=XSD.date)))
        g.add((u, OLB.textoLiteral, Literal(v['texto']))); g.add((u, OLB.hashTexto, Literal(v['hash_texto'])))
    for j in bd.db.execute('SELECT * FROM decisao_judicial'):
        u = DJ[j['id']]; g.add((u, RDF.type, OLB.DecisaoJudicial)); g.add((u, OLB.rotulo, Literal(j['rotulo'])))
        g.add((u, OLB.identificadorDecisao, Literal(j['identificador']))); g.add((u, OLB.orgaoJulgador, EX.TribunalF))
        g.add((u, OLB.tipoDecisaoJudicial, OLBV.decisaoMonocratica if 'monocr' in j['tipo'] else OLBV.acordao))
        g.add((u, OLB.forcaDoPrecedente, OLBV.observanciaObrigatoria if j['forca'] and 'obrig' in j['forca'] else OLBV.persuasivo))
        if j['tese']: g.add((u, OLB.temTese, EX['Tese_' + j['id']])); g.add((EX['Tese_' + j['id']], RDF.type, OLB.Tese)); g.add((EX['Tese_' + j['id']], OLB.textoDaTese, Literal(j['tese'])))
        if j['fundamento_forca']: g.add((u, OLB.fundamentoDaForca, Literal(j['fundamento_forca'])))
        g.add((u, OLB.dataJulgamento, Literal(j['data_julgamento'], datatype=XSD.date)))
        if j['ementa']: g.add((u, OLB.ementaDecisao, Literal(j['ementa'])))
    nj = {r['id'] for r in bd.db.execute('SELECT id FROM decisao_judicial')}
    def no(i):
        return DJ[i] if i in nj else (dono(i) if bd.db.execute('SELECT 1 FROM dispositivo WHERE id=?', (i,)).fetchone() else uri_nome(i.split('#')[0]))
    for r in bd.db.execute('SELECT * FROM relacao'):
        u = EX['R_' + r['id'].replace(':', '_').replace('>', '_').replace('#', '_').replace('@', '_')]
        g.add((u, RDF.type, OLB.RelacaoNormativa)); g.add((u, OLB.origem, no(r['origem_id']))); g.add((u, OLB.destino, no(r['destino_id'])))
        g.add((u, OLB.tipoRelacao, OLBV[VOC[r['tipo']]])); g.add((u, OLB.camadaOrigem, CAMADA[r['camada']])); g.add((u, OLB.estado, ESTADO[r['estado']]))
        g.add((u, OLB.fundamentoLegal, Literal(r['fundamento'])))
        if r['evidencia']: g.add((u, OLB.evidencia, Literal(r['evidencia'])))
        if r['confianca'] is not None: g.add((u, OLB.confianca, Literal(str(r['confianca']), datatype=XSD.decimal)))
        if r['tipo'] == 'conflita_com': g.add((u, OLB.criterio, OLBV.criterioHierarquico))
        if r['inicio_efeito']: g.add((u, OLB.inicioEfeito, Literal(r['inicio_efeito'], datatype=XSD.date)))
        if r['versao_interpretada_id']: g.add((u, OLB.versaoInterpretada, uri_ver(r['versao_interpretada_id'])))
    ant = None
    for h in bd.db.execute('SELECT * FROM decisao_humana ORDER BY id'):
        d = EX['Dec_H%d' % h['id']]; g.add((d, RDF.type, OLB.Decisao)); g.add((d, OLB.autor, Literal(h['autor']))); g.add((d, OLB.cargo, Literal(h['cargo'])))
        g.add((d, OLB.dataDecisao, Literal(h['data_hora'], datatype=XSD.dateTime))); g.add((d, OLB.resultado, OLBV[h['resultado']]))
        g.add((d, OLB.justificativa, Literal(h['justificativa']))); g.add((d, OLB.hashDecisao, Literal(h['hash_decisao'])))
        if ant is not None: g.add((d, OLB.decisaoAnterior, ant))
        if h['hash_anterior']: g.add((d, OLB.hashAnterior, Literal(h['hash_anterior'])))
        ant = d
        rid = h['relacao_id']; g.add((EX['R_' + rid.replace(':', '_').replace('>', '_').replace('#', '_').replace('@', '_')], OLB.decididaPor, d))
    return g

def validar_grafo(g):
    """SHACL com o conjunto de formas do livro. Devolve (conforma, [(regra, severidade, foco)])."""
    from pyshacl import validate
    verificar_artefatos()
    sh = Graph().parse(os.path.join(TEC, 'shapes.ttl'))
    tb = Graph().parse(os.path.join(TEC, 'olb.ttl')); cat = Graph().parse(os.path.join(TEC, 'vocab.ttl'))
    ok, rg, _ = validate(g + tb + cat, shacl_graph=sh, inference='none', advanced=True)
    SH = Namespace('http://www.w3.org/ns/shacl#'); ach = []
    for r in rg.subjects(RDF.type, SH.ValidationResult):
        ach.append((str(rg.value(r, SH.sourceShape)).split('#')[-1], str(rg.value(r, SH.resultSeverity)).split('#')[-1], str(rg.value(r, SH.focusNode)).split('#')[-1]))
    return (not any(a[1] == 'Violation' for a in ach)), ach

# ------------------------------------------------------------------ vetor
DIM = 512
MODELO = 'hash-ngram-512-v1'
def dobra(t):
    """Minúsculas e sem acentos, para que 'validade' e 'Validade' coincidam."""
    t = unicodedata.normalize('NFD', t.lower())
    return ''.join(c for c in t if unicodedata.category(c) != 'Mn')

def _h(s):
    h = 2166136261
    for c in s.encode('utf-8'): h = ((h ^ c) * 16777619) & 0xffffffff
    return h

def embutir(texto):
    """Embedder de referência, determinístico: n-gramas de 3 e 4 caracteres e palavras inteiras, espalhados por hash em 512 dimensões
    (sinal pelo bit alto), normalizado. Não aprende nada; serve para mostrar o mecanismo. Em produção troca-se por um modelo de embeddings
    treinado, sem mudar o restante: o contrato é texto -> vetor unitário."""
    t = ' ' + dobra(texto) + ' '; v = np.zeros(DIM, dtype=np.float32)
    def soma(tok, peso):
        h = _h(tok); v[h % DIM] += peso * (1 if (h >> 16) & 1 else -1)
    for n, w in ((3, 1.0), (4, 1.0)):
        for i in range(len(t) - n + 1): soma(t[i:i + n], w)
    for p in t.split(): soma('#' + p, 2.0)
    nn = float(np.linalg.norm(v)); return v / nn if nn else v

def contexto_versao(bd, vid):
    """Texto que será embutido: o caminho (agrupamento e pais) + o texto da versão. Contexto do caput evita o inciso solto."""
    v = bd.db.execute('SELECT v.*, d.pai_id, d.id did FROM versao v JOIN dispositivo d ON d.id=v.dispositivo_id WHERE v.id=?', (vid,)).fetchone()
    partes = []; pai = v['pai_id']
    while pai:
        pv = bd.db.execute('SELECT texto, d.pai_id FROM dispositivo d JOIN versao v ON v.dispositivo_id=d.id WHERE d.id=? AND v.inicio_vigencia<=? ORDER BY v.inicio_vigencia DESC LIMIT 1', (pai, v['inicio_vigencia'])).fetchone()
        if not pv: break
        partes.insert(0, pv['texto']); pai = pv['pai_id']
    return ' '.join(partes + [v['texto']])

def indexar_vetores(bd):
    bd.db.execute('DELETE FROM vetor'); n = 0
    for v in bd.db.execute('SELECT id FROM versao').fetchall():
        e = embutir(contexto_versao(bd, v['id'])); bd.db.execute('INSERT INTO vetor VALUES (?,?,?,?)', (v['id'], MODELO, DIM, e.tobytes())); n += 1
    bd.db.commit(); return n

def carregar_matriz(bd):
    ids, mats = [], []
    for r in bd.db.execute('SELECT versao_id, emb FROM vetor'): ids.append(r['versao_id']); mats.append(np.frombuffer(r['emb'], dtype=np.float32))
    return ids, (np.vstack(mats) if mats else np.zeros((0, DIM), dtype=np.float32))

def vizinhos(bd, consulta, k=5):
    ids, M = carregar_matriz(bd); q = embutir(consulta); s = M @ q; o = np.argsort(-s)[:k]
    return [(ids[i], float(s[i])) for i in o]
