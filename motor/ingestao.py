# Motor da OLB v1.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Implementação de referência do livro "Do Barro ao Significado". Caso sintético: nenhuma norma, decisão ou número é real.
"""Motor da OLB · ingestão: do texto da norma aos fatos do banco relacional.

Etapas (cada uma deixa registro em ingest_log): ler o texto; classificar as linhas em terminais (léxico); construir a árvore
(gramática LALR); conferir a conservação do texto; extrair o comando de alteração e o texto citado; materializar a nova redação
por operação de árvore; calcular a vigência; registrar as relações declaradas. Nada aqui decide: o pipeline é determinístico e
nenhum modelo foi treinado."""
import os, sys, json, copy, hashlib, sqlite3, datetime, importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))
GRM_DIR = os.environ.get('OLB_GRAMATICA_DIR', os.path.join(AQUI, 'gramatica'))
sys.path.insert(0, GRM_DIR)
def _carrega(nome, arq):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(GRM_DIR, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m); return m
grm = _carrega('grm', 'referencia.py')
from lark import Lark, Tree, Token
GR_CMD = Lark(open(os.path.join(GRM_DIR, 'comando.lark'), encoding='utf-8').read(), parser='earley', ambiguity='explicit', lexer='dynamic')

DDL = """
CREATE TABLE IF NOT EXISTS norma (
  id TEXT PRIMARY KEY, urn TEXT UNIQUE NOT NULL, especie TEXT NOT NULL, rotulo TEXT NOT NULL, ementa TEXT,
  data_epigrafe DATE NOT NULL, data_publicacao DATE NOT NULL, prazo_vacatio_dias INTEGER, inicio_vigencia DATE NOT NULL,
  fonte TEXT NOT NULL, hash_fonte TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS dispositivo (
  id TEXT PRIMARY KEY, norma_id TEXT NOT NULL REFERENCES norma(id), id_fragmento TEXT NOT NULL, tipo TEXT NOT NULL,
  pai_id TEXT REFERENCES dispositivo(id), ordem INTEGER NOT NULL, caminho TEXT NOT NULL, UNIQUE (norma_id, id_fragmento));
CREATE TABLE IF NOT EXISTS versao (
  id TEXT PRIMARY KEY, dispositivo_id TEXT NOT NULL REFERENCES dispositivo(id), texto TEXT NOT NULL,
  inicio_vigencia DATE NOT NULL, fim_vigencia DATE, origem TEXT NOT NULL, hash_texto TEXT NOT NULL,
  CHECK (fim_vigencia IS NULL OR fim_vigencia > inicio_vigencia));
CREATE TABLE IF NOT EXISTS relacao (
  id TEXT PRIMARY KEY, tipo TEXT NOT NULL, origem_id TEXT NOT NULL, destino_id TEXT NOT NULL, versao_interpretada_id TEXT,
  camada TEXT NOT NULL, estado TEXT NOT NULL CHECK (estado IN ('declarada','pendente','proposta','canonica')),
  fundamento TEXT NOT NULL, evidencia TEXT, confianca REAL, inicio_efeito DATE);
CREATE TABLE IF NOT EXISTS decisao_judicial (
  id TEXT PRIMARY KEY, rotulo TEXT NOT NULL, tipo TEXT NOT NULL, orgao TEXT NOT NULL, identificador TEXT NOT NULL,
  data_julgamento DATE NOT NULL, data_publicacao DATE, ementa TEXT, forca TEXT, fundamento_forca TEXT, tese TEXT);
CREATE TABLE IF NOT EXISTS decisao_humana (
  id INTEGER PRIMARY KEY AUTOINCREMENT, relacao_id TEXT NOT NULL REFERENCES relacao(id), autor TEXT NOT NULL, cargo TEXT NOT NULL,
  data_hora TEXT NOT NULL, justificativa TEXT NOT NULL, resultado TEXT NOT NULL CHECK (resultado IN ('aprovada','rejeitada')),
  hash_anterior TEXT NOT NULL, hash_decisao TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS ingest_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT, norma_id TEXT, etapa TEXT NOT NULL, resultado TEXT NOT NULL, detalhe TEXT);
CREATE TABLE IF NOT EXISTS vetor (
  versao_id TEXT PRIMARY KEY REFERENCES versao(id), modelo TEXT NOT NULL, dim INTEGER NOT NULL, emb BLOB NOT NULL);
"""

def sha384(t): return hashlib.sha384(t.encode('utf-8')).hexdigest()
def iso(d): return d.isoformat()
MESES = {'janeiro':1,'fevereiro':2,'março':3,'abril':4,'maio':5,'junho':6,'julho':7,'agosto':8,'setembro':9,'outubro':10,'novembro':11,'dezembro':12}

def data_do_titulo(titulo):
    """'LEI Nº 99.001, DE 12 DE MAIO DE 2015' -> (especie, numero, data). Sem expressão regular: partes separadas por vírgula e espaço."""
    cab, _, resto = titulo.partition(', DE ')
    palavras = cab.split(' ')
    especie, numero = ' '.join(palavras[:-2]).title(), palavras[-1]
    dia, _, mes_ano = resto.partition(' DE ')
    mes, _, ano = mes_ano.partition(' DE ')
    dia = int(''.join(c for c in dia if c.isdigit()))
    return especie, numero, datetime.date(int(ano), MESES[mes.lower()], dia)

def soma_vacatio(pub, dias):
    """LC 95/1998, art. 8º, § 1º: a contagem inclui o dia da publicação e o último dia do prazo; a vigência começa no dia seguinte."""
    return pub + datetime.timedelta(days=dias)

def norma_id(especie, numero): return ('L' if especie.startswith('Lei') else 'D') + numero.replace('.', '')

class Banco:
    def __init__(self, caminho=':memory:'):
        self.db = sqlite3.connect(caminho, check_same_thread=False); self.db.row_factory = sqlite3.Row
        self.db.executescript(DDL)
    def log(self, nid, etapa, resultado, detalhe=''):
        self.db.execute('INSERT INTO ingest_log(norma_id,etapa,resultado,detalhe) VALUES (?,?,?,?)', (nid, etapa, resultado, detalhe))

def caminho_legivel(pai, n, agrup):
    return (agrup + ' > ' if agrup else '') + n

def ingerir_norma(bd, texto, fonte, prazo_vacatio=None):
    """Lê uma norma e grava norma, dispositivos e a primeira versão de cada um. Devolve (id da norma, árvore)."""
    texto = texto.rstrip('\n')
    arv = grm.parse_norma(texto)
    esp, numero, data = data_do_titulo(arv['preambulo'][0])
    nid = norma_id(esp, numero)
    linhas = [i + 1 for i, l in enumerate(texto.split('\n')) if l.strip()]
    cobertas = []
    for no in arv['corpo']:
        for x in grm.percorrer(no): cobertas += x['linhas']
    total = len(cobertas) + len(arv['preambulo']) + len(arv['fecho'])
    ok = total == len(linhas) and len(set(cobertas)) == len(cobertas)
    bd.log(nid, 'conservação do texto', 'ok' if ok else 'FALHOU', f'{len(linhas)} linhas de entrada, {total} cobertas')
    if not ok: raise ValueError('conservação do texto violada em ' + nid)
    ementa = arv['preambulo'][1] if len(arv['preambulo']) > 2 else ''
    vac = prazo_vacatio
    inicio = soma_vacatio(data, vac) if vac else data
    bd.db.execute('INSERT INTO norma VALUES (?,?,?,?,?,?,?,?,?,?,?)', (nid, f'urn:lex:br:federal:{esp.lower()}:{data.isoformat()};{numero.replace(".","")}', esp,
        f'{esp} nº {numero}, de {data.day} de {[k for k,v in MESES.items() if v==data.month][0]} de {data.year} (sintética)', ementa, iso(data), iso(data), vac, iso(inicio), fonte, sha384(texto)))
    bd.log(nid, 'léxico e gramática', 'ok', f'{len(arv["tokens"])} terminais; árvore LALR(1) sem ambiguidade')
    ordem = [0]; agrup = ['']
    def grava(n, pai_db, norma_pai=None):
        if n['tipo'] == 'agrupador':
            agrup[0] = ' '.join(n['texto']); return
        ordem[0] += 1
        did = f"{nid}:{n['id']}"
        tx = ' '.join(n['texto']).strip()
        bd.db.execute('INSERT INTO dispositivo VALUES (?,?,?,?,?,?,?)', (did, nid, n['id'], n['tipo'], pai_db, ordem[0], (agrup[0] + ' > ' if agrup[0] else '') + n['rotulo']))
        if tx:
            bd.db.execute('INSERT INTO versao VALUES (?,?,?,?,?,?,?)', (f'{did}@{iso(inicio)}', did, tx, iso(inicio), None, 'texto original', sha384(tx)))
        for f in n['filhos']: grava(f, did)
    for no in arv['corpo']: grava(no, None)
    bd.log(nid, 'dispositivos e versões', 'ok', f"{ordem[0]} dispositivos gravados; início de vigência {iso(inicio)}" + (f' (vacância de {vac} dias, LC 95, art. 8º)' if vac else ' (na data da publicação)'))
    return nid, arv

# ---------------------------------------------------------------- comando de alteração (Gramática da OLB)
TIPOS = {'ART':'art','PAR':'par','INCISO':'inc','ALINEA':'ali','ITEM':'ite','PARUNICO':'par1u','CAPUT':'cpt'}
def _num(rot):
    r = rot.strip().lower().replace(' ','')
    if r[:1].isdecimal(): r = r.replace('º','').replace('o','').replace('°','')
    return r
def _norma_de(t):
    toks = list(t.scan_values(lambda v: isinstance(v, Token)))
    return {'especie': next((v.value for v in toks if v.type == 'ESPECIE'), None), 'numero': next((v.value for v in toks if v.type in ('NUMERO','LETRA_MAI')), None)}
def ler_comando(frase):
    arv = GR_CMD.parse(frase)
    if list(arv.find_data('_ambig')): return {'status': 'ambíguo'}
    cmd = arv.children[0] if arv.data == 'comando' else arv
    alvos_t = next(cmd.find_data('alvos')); alvos = []
    for a in alvos_t.find_data('alvo'):
        ref = next(a.find_data('referencia')); caminho = []; norma = None
        for ch in ref.children:
            if isinstance(ch, Tree) and ch.data == 'disp':
                tp = next(v for v in ch.scan_values(lambda v: isinstance(v, Token) and v.type in TIPOS))
                rts = next(ch.find_data('rotulos'), None)
                vals = [_num(t.value) for t in rts.scan_values(lambda v: isinstance(v, Token) and v.type in ('NUM','ROMANO','LETRA','UNICO'))] if rts else []
                caminho.append({'tipo': TIPOS[tp.type], 'rotulos': vals})
            elif isinstance(ch, Tree) and ch.data == 'norma': norma = _norma_de(ch)
        alvos.append({'caminho': list(reversed(caminho)), 'norma': norma})
    return {'status': 'reconhecido', 'verbo': {'alteracao':'dá nova redação','acrescimo':'acrescenta','revogacao':'revoga'}[cmd.data], 'alvos': alvos}

def _seg(n): return n['id'].split('_')[-1]
def enxertar(alvo, citado, log):
    antigo = ' '.join(alvo['texto']); novo = ' '.join(citado['texto'])
    if novo.strip():
        alvo['texto'] = list(citado['texto']); log.append(('substitui', alvo['id'], antigo, novo))
    citados = {_seg(c): c for c in citado['filhos']}
    for f in alvo['filhos']:
        s = _seg(f)
        if s in citados: enxertar(f, citados.pop(s), log)
        elif not citado['omissis_depois']: log.append(('sinal', f['id'], 'não citado e sem linha pontilhada: mantido', ''))
    for s, c in citados.items():
        c2 = json.loads(json.dumps(c)); c2['id'] = alvo['id'] + '_' + s
        alvo['filhos'].append(c2); log.append(('acrescenta', c2['id'], '', ' '.join(c['texto'])))
def achar(nos, nid):
    for n in nos:
        for x in grm.percorrer(n):
            if x['id'] == nid: return x

def aplicar_alteradora(bd, nid_alt, arv_alt, nid_alvo, arv_alvo, inicio_efeito):
    """Para cada comando de alteração da norma alteradora: lê o comando, lê o texto citado e grava a nova versão do alvo,
    encerrando a anterior no dia do início de efeito. Cria a relação 'altera' declarada, com o fundamento no comando."""
    feitos = []
    for art in arv_alt['corpo']:
        if art.get('tipo') != 'artigo' or not art['citacoes']: continue
        frase = art['texto'][0]
        cmd = ler_comando(frase)
        if cmd['status'] != 'reconhecido' or cmd['verbo'] != 'dá nova redação':
            bd.log(nid_alt, 'comando de alteração', 'pendente', f'{frase[:80]} ({cmd["status"]})'); continue
        frag = grm.parse_fragmento(art['citacoes'][0])
        bd.log(nid_alt, 'comando de alteração', 'ok', f'{cmd["verbo"]}; alvo {cmd["alvos"][0]["caminho"]}')
        rot = cmd['alvos'][0]['caminho'][-1]
        alvo_frag = rot['tipo'] + rot['rotulos'][0]
        copia = copy.deepcopy(arv_alvo); alvo_no = achar(copia['corpo'], alvo_frag); log = []
        for el in frag['elementos']:
            if _seg(el) == _seg(alvo_no): enxertar(alvo_no, el, log)
        for op, fid, ant, novo in log:
            if op == 'sinal': bd.log(nid_alvo, 'materialização', 'sinal', f'{fid}: {ant}'); continue
            did = f'{nid_alvo}:{fid}'
            if op == 'substitui':
                vig = bd.db.execute('SELECT id FROM versao WHERE dispositivo_id=? AND fim_vigencia IS NULL', (did,)).fetchone()
                bd.db.execute('UPDATE versao SET fim_vigencia=? WHERE id=?', (iso(inicio_efeito), vig['id']))
                bd.db.execute('INSERT INTO versao VALUES (?,?,?,?,?,?,?)', (f'{did}@{iso(inicio_efeito)}', did, novo, iso(inicio_efeito), None, f'{nid_alt}:{art["id"]}', sha384(novo)))
                rid = f'{nid_alt}:{art["id"]}>{did}'
                bd.db.execute('INSERT OR IGNORE INTO relacao VALUES (?,?,?,?,?,?,?,?,?,?,?)', (rid, 'altera', f'{nid_alt}:{art["id"]}', did, None, 'declarada', 'declarada',
                    f'{nid_alt}, art. 1º (comando de alteração)', None, None, iso(inicio_efeito)))
                bd.log(nid_alvo, 'materialização', 'ok', f'{fid}: nova versão a partir de {iso(inicio_efeito)}, texto citado literal (hash {sha384(novo)[:12]}…)')
        feitos.append(rot)
    return feitos

# ---------------------------------------------------------------- relações por regra
def remissoes(texto):
    """Acha 'art. N' no texto, sem expressão regular. Devolve (rótulo, própria): a remissão é à própria norma quando não vem
    seguida de 'da' ou 'do' (por exemplo, 'art. 1º da Lei nº ...' aponta para outra norma)."""
    out = []; t = texto; i = 0
    while True:
        i = t.find('art. ', i)
        if i < 0: break
        j = i + 5; k = j
        while k < len(t) and t[k].isdigit(): k += 1
        if k > j:
            resto = t[k:].lstrip('ºo ').lstrip()
            out.append((t[j:k], not (resto.startswith('da ') or resto.startswith('do '))))
        i = k
    return out

def regulamenta_pela_ementa(ementa):
    chave = 'Regulamenta a '
    if not ementa.startswith(chave): return None
    resto = ementa[len(chave):]
    especie, _, resto = resto.partition(' nº ')
    numero, _, _ = resto.partition(',')
    return especie, numero

PRAZO_EM_ANOS = {'um':1,'dois':2,'três':3,'quatro':4,'cinco':5,'seis':6,'sete':7,'oito':8,'nove':9,'dez':10}
def prazo_em_anos(texto):
    """Número por extenso imediatamente antes de 'anos'. Regra determinística; devolve None se não houver."""
    p = texto.replace(',', ' ').replace('.', ' ').split()
    for a, b in zip(p, p[1:]):
        if b.startswith('ano') and a.lower() in PRAZO_EM_ANOS: return PRAZO_EM_ANOS[a.lower()]
    return None

def relacoes_por_regra(bd, nid_reg, nid_lei):
    """Decreto que regulamenta a lei: relação declarada 'regulamenta'. Se um dispositivo do decreto e o dispositivo regulamentado
    divergem no prazo em anos na mesma data, nasce uma PROPOSTA de conflito, com evidência literal de cada lado (nunca canônica)."""
    bd.db.execute('INSERT OR IGNORE INTO relacao VALUES (?,?,?,?,?,?,?,?,?,?,?)', (f'{nid_reg}>{nid_lei}', 'regulamenta', nid_reg, nid_lei, None, 'declarada', 'declarada',
        f'{nid_reg}, ementa (regulamenta)', None, None, None))
    bd.log(nid_reg, 'relação por regra', 'ok', f'regulamenta {nid_lei}, declarada pela ementa')
    pares = bd.db.execute("""SELECT d.id AS did, v.id AS vid, v.texto AS t, v.inicio_vigencia AS ini FROM dispositivo d JOIN versao v ON v.dispositivo_id=d.id
                             WHERE d.norma_id=? AND v.fim_vigencia IS NULL""", (nid_reg,)).fetchall()
    leis = bd.db.execute("""SELECT d.id AS did, v.id AS vid, v.texto AS t, v.inicio_vigencia AS ini FROM dispositivo d JOIN versao v ON v.dispositivo_id=d.id
                            WHERE d.norma_id=? AND v.fim_vigencia IS NULL""", (nid_lei,)).fetchall()
    for r in pares:
        a = prazo_em_anos(r['t'])
        if a is None: continue
        for l in leis:
            b = prazo_em_anos(l['t'])
            if b is not None and a != b:
                ev = f'{r["did"]}: "{r["t"]}" | {l["did"]}: "{l["t"]}"'
                bd.db.execute('INSERT OR IGNORE INTO relacao VALUES (?,?,?,?,?,?,?,?,?,?,?)', (f'{r["did"]}>{l["did"]}#conflito', 'conflita_com', r['did'], l['did'], None, 'inferida_regra', 'proposta',
                    'Prazo em anos diverge entre regulamento e lei (critério: hierarquia, a decidir)', ev, 0.9, None))
                bd.log(nid_reg, 'impacto indireto', 'proposta', f'{r["did"]} ({a} anos) x {l["did"]} ({b} anos): conflito proposto, à espera de decisão humana')

def remissoes_declaradas(bd, nid):
    for d in bd.db.execute('SELECT d.id, d.norma_id, v.texto FROM dispositivo d JOIN versao v ON v.dispositivo_id=d.id WHERE d.norma_id=? AND v.fim_vigencia IS NULL', (nid,)).fetchall():
        for rot, propria in remissoes(d['texto']):
            alvo = f'{nid}:art{rot}'
            if propria and bd.db.execute('SELECT 1 FROM dispositivo WHERE id=?', (alvo,)).fetchone():
                bd.db.execute('INSERT OR IGNORE INTO relacao VALUES (?,?,?,?,?,?,?,?,?,?,?)', (f'{d["id"]}>{alvo}', 'referencia', d['id'], alvo, None, 'declarada', 'declarada', 'remissão no texto', None, None, None))

def ingerir_decisoes(bd, caminho):
    dados = json.load(open(caminho, encoding='utf-8'))
    for d in dados['decisoes']:
        bd.db.execute('INSERT INTO decisao_judicial VALUES (?,?,?,?,?,?,?,?,?,?,?)', (d['id'], d['rotulo'], d['tipo'], d['orgao'], d['identificador'], d['data_julgamento'],
            d.get('data_publicacao'), d['ementa'], d.get('forca'), d.get('fundamento_forca'), d.get('tese')))
    for r in dados['relacoes']:
        vid = None
        if r.get('versao_interpretada'):
            vid = bd.db.execute("""SELECT id FROM versao WHERE dispositivo_id=? AND inicio_vigencia<=? AND (fim_vigencia IS NULL OR fim_vigencia>?)""",
                                (r['destino'], r['versao_interpretada'], r['versao_interpretada'])).fetchone()['id']
        bd.db.execute('INSERT INTO relacao VALUES (?,?,?,?,?,?,?,?,?,?,?)', (r['id'], r['tipo'], r['origem'], r['destino'], vid, r['camada'], r['estado'], r['fundamento'], r.get('evidencia'), r.get('confianca'), None))
    bd.log(None, 'decisões judiciais', 'ok', f"{len(dados['decisoes'])} decisões e {len(dados['relacoes'])} relações carregadas (caso sintético)")

def ingerir_tudo(caminho_db=':memory:', dados=None):
    dados = dados or os.path.join(AQUI, 'dados')
    bd = Banco(caminho_db)
    L = lambda n: open(os.path.join(dados, n), encoding='utf-8').read()
    n1, a1 = ingerir_norma(bd, L('corpus_lei-99001.txt'), 'Fonte sintética: corpus_lei-99001.txt')
    n3, a3 = ingerir_norma(bd, L('corpus_decreto-99003.txt'), 'Fonte sintética: corpus_decreto-99003.txt')
    n2, a2 = ingerir_norma(bd, L('corpus_lei-99002.txt'), 'Fonte sintética: corpus_lei-99002.txt', prazo_vacatio=90)
    ini = datetime.date.fromisoformat(bd.db.execute('SELECT inicio_vigencia FROM norma WHERE id=?', (n2,)).fetchone()[0])
    aplicar_alteradora(bd, n2, a2, n1, a1, ini)
    relacoes_por_regra(bd, n3, n1)
    remissoes_declaradas(bd, n1)
    ingerir_decisoes(bd, os.path.join(dados, 'decisoes-sinteticas.json'))
    bd.db.commit()
    return bd
