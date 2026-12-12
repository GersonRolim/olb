# Gramática da OLB v0.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Uso sujeito ao arquivo LICENSE. Trechos publicados no livro "Ontologia da Legislação Brasileira" como exemplo.
"""Gramática da OLB · testes da gramática de referência (OLB v0.1): árvores, invariante de conservação do texto,
materialização por operação de árvore com recorte literal e leitura das frases de comando."""
import sys, json, os, importlib.util
DIR = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('grm', os.path.join(DIR, 'referencia.py'))
grm = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(grm)
from lark import Lark, Tree, Token

GR_CMD = Lark(open(os.path.join(DIR,'comando.lark'),encoding='utf-8').read(), parser='earley', ambiguity='explicit', lexer='dynamic')
TIPOS = {'ART':'art','PAR':'par','INCISO':'inc','ALINEA':'ali','ITEM':'ite','PARUNICO':'par1u','CAPUT':'cpt','ANEXO':'anx'}

def num(rot):
    r = rot.strip().lower().replace(' ','')
    if r[:1].isdecimal(): r = r.replace('º', '').replace('o', '').replace('°', '')
    return r

def expandir(rots_tree):
    vals = [num(t.value) for t in rots_tree.scan_values(lambda v: isinstance(v, Token) and v.type in ('NUM','ROMANO','LETRA','UNICO'))]
    faixa = any(isinstance(v, Token) and v.type == 'A_FAIXA' for v in rots_tree.scan_values(lambda v: True))
    if faixa and len(vals) == 2 and vals[0].isdigit() and vals[1].isdigit():
        return [str(i) for i in range(int(vals[0]), int(vals[1]) + 1)]
    return vals

def norma_de(t):
    toks = [v for v in t.scan_values(lambda v: isinstance(v, Token))]
    esp = next((v.value for v in toks if v.type == 'ESPECIE'), None)
    numero = next((v.value for v in toks if v.type in ('NUMERO','LETRA_MAI')), None)
    ano = next((v.value for v in toks if v.type == 'ANO'), None)
    return {'especie': esp, 'numero': numero, 'ano': ano}

def ler_alvo(alvo):
    ref = next(alvo.find_data('referencia'))
    caminho, norma = [], None
    for ch in ref.children:
        if isinstance(ch, Tree) and ch.data == 'disp':
            tp = next((v for v in ch.scan_values(lambda v: isinstance(v, Token) and v.type in TIPOS)), None)
            rts = next(ch.find_data('rotulos'), None)
            if tp is not None and tp.type == 'PARUNICO': caminho.append({'tipo': 'par', 'rotulos': ['1u']})
            else: caminho.append({'tipo': TIPOS[tp.type] if tp else '?', 'rotulos': expandir(rts) if rts else []})
        elif isinstance(ch, Tree) and ch.data == 'norma': norma = norma_de(ch)
    return {'caminho': list(reversed(caminho)), 'norma': norma}

def ler_comando(frase):
    try: arv = GR_CMD.parse(frase)
    except Exception as e: return {'status': 'não reconhecido', 'erro': type(e).__name__}
    if list(arv.find_data('_ambig')):
        return {'status': 'ambíguo', 'leituras': len(next(arv.find_data('_ambig')).children)}
    cmd = arv.children[0] if arv.data == 'comando' else arv
    if cmd.data == 'revogacao_generica': return {'status': 'reconhecido', 'verbo': 'revogação genérica', 'alvos': [], 'nota': 'sem destino: nenhuma relação declarada nasce dela (R53)'}
    alvos_t = next(cmd.find_data('alvos'))
    norma_lista = None
    if alvos_t.children and isinstance(alvos_t.children[-1], Tree) and alvos_t.children[-1].data == 'norma': norma_lista = norma_de(alvos_t.children[-1])
    alvos = [ler_alvo(a) for a in alvos_t.find_data('alvo')]
    if norma_lista:
        for a in alvos: a['norma'] = a['norma'] or norma_lista
    qual = list(cmd.find_data('qualificador'))
    return {'status': 'reconhecido', 'verbo': {'alteracao':'dá nova redação','acrescimo':'acrescenta','revogacao':'revoga'}[cmd.data],
            'alvos': alvos, 'qualificador': ' '.join(str(v).strip() for v in qual[0].scan_values(lambda v: isinstance(v, Token))) if qual else None}

# ---------------------------------------------------------------- materialização por operação de árvore
def achar(nos, nid):
    for n in nos:
        for x in grm.percorrer(n):
            if x['id'] == nid: return x
    return None
def seg(n): return n['id'].split('_')[-1]
def enxertar(alvo, citado, log):
    """Substitui o texto do alvo pelo texto citado (literal) e funde os filhos: o que o citado traz substitui ou
    entra; o que ele não traz permanece, e se não houver linha pontilhada isso é sinalizado, nunca apagado."""
    antigo = ' '.join(alvo['texto']); novo = ' '.join(citado['texto'])
    if novo.strip():
        alvo['texto'] = list(citado['texto']); log.append(('substitui', alvo['id'], antigo, novo))
    citados = {seg(c): c for c in citado['filhos']}
    for f in alvo['filhos']:
        s = seg(f)
        if s in citados: enxertar(f, citados.pop(s), log)
        elif not citado['omissis_depois']: log.append(('sinal', f['id'], 'não citado e sem linha pontilhada: mantido, para revisão', ''))
    for s, c in citados.items():
        c2 = json.loads(json.dumps(c)); c2['id'] = alvo['id'] + '_' + s
        alvo['filhos'].append(c2); log.append(('acrescenta', c2['id'], '', ' '.join(c['texto'])))

# ---------------------------------------------------------------- execução
R = {'normas': {}, 'comandos': [], 'materializacao': [], 'invariantes': []}
for nome in ['lei-99001','lei-99002','lei-3353-1888','acervo-antigo-sintetico']:
    txt = open(os.path.join(DIR, f'corpus_{nome}.txt'), encoding='utf-8').read().rstrip('\n')
    n = grm.parse_norma(txt)
    linhas_in = [i+1 for i, l in enumerate(txt.split('\n')) if l.strip()]
    cobertas = []
    for no in n['corpo']:
        for x in grm.percorrer(no): cobertas += x['linhas']
    pre = len(n['preambulo']); fec = len(n['fecho'])
    total = len(cobertas) + pre + fec
    R['invariantes'].append((nome, len(linhas_in), total, total == len(linhas_in) and len(set(cobertas)) == len(cobertas)))
    nos = []
    for no in n['corpo']:
        for x in grm.percorrer(no): nos.append((x['id'], x['tipo'], ' '.join(x['texto'])[:70], x['desvios'], len(x['citacoes'])))
    R['normas'][nome] = {'arvore': nos, 'obj': n}

# comando + fragmento da Lei 99.002
alt = R['normas']['lei-99002']['obj']
art1 = alt['corpo'][0]
frase = art1['texto'][0]
cmd = ler_comando(frase)
frag = grm.parse_fragmento(art1['citacoes'][0])
alvo_norma = R['normas']['lei-99001']['obj']
import copy; alvo_copia = copy.deepcopy(alvo_norma)
log = []
rot = cmd['alvos'][0]['caminho'][-1]
alvo_id = 'art' + rot['rotulos'][0]
alvo_no = achar(alvo_copia['corpo'], alvo_id)
for el in frag['elementos']:
    if seg(el) == seg(alvo_no): enxertar(alvo_no, el, log)
R['materializacao'] = {'frase': frase, 'comando': cmd, 'fragmento': [(x['id'], ' '.join(x['texto']), x['omissis_depois']) for e in frag['elementos'] for x in grm.percorrer(e)], 'operacoes': log,
    'literal': all(op[3] == ' '.join(c['texto']) for op in log if op[0] == 'substitui' for e in frag['elementos'] for c in grm.percorrer(e) if c['id'].split('_')[-1] == op[1].split('_')[-1])}

FRASES = [
 'O art. 5º da Lei nº 99.001, de 12 de maio de 2015, passa a vigorar com a seguinte redação:',
 'A Lei nº 99.001, de 12 de maio de 2015, passa a vigorar com as seguintes alterações:',
 'O art. 3º da Lei nº 99.004, de 29 de janeiro de 2019, passa a vigorar acrescido do seguinte § 4º:',
 'Ficam revogados os incisos II e IV do § 1º do art. 7º da Lei nº 99.005, de 10 de janeiro de 2020.',
 'Fica revogado o parágrafo único do art. 12 do Decreto nº 99.006, de 1º de novembro de 2021.',
 'Os arts. 4º a 7º da Lei Complementar nº 99.007, de 26 de fevereiro de 2022, passam a vigorar com a seguinte redação:',
 'O inciso III do caput do art. 2º da Lei nº 99.008, de 1º de abril de 2023, passa a vigorar com a seguinte redação:',
 'A alínea b do inciso I do art. 9º passa a vigorar com a seguinte redação:',
 'O art. 4º do Decreto nº 99.009, de 2024, na parte em que altera os seguintes dispositivos do Anexo I, passa a vigorar com a seguinte redação:',
 'Revogam-se as disposições em contrario.',
 'Ficam revogados o inciso I do § 2º e o art. 5º da Lei nº 99.010, de 2025.',
]
for f in FRASES: R['comandos'].append((f, ler_comando(f)))

json.dump({'comandos': R['comandos'], 'materializacao': R['materializacao'], 'invariantes': R['invariantes'],
           'arvores': {k: v['arvore'] for k, v in R['normas'].items()}}, open(os.path.join(DIR,'resultado.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print('INVARIANTES', R['invariantes'])
for k, v in R['normas'].items():
    print('\n==', k); [print('  ', a) for a in v['arvore']]
print('\nMATERIALIZAÇÃO'); print(json.dumps(R['materializacao'], ensure_ascii=False, indent=1)[:2500])
print('\nCOMANDOS')
for f, c in R['comandos']: print('-', f[:70], '=>', json.dumps(c, ensure_ascii=False)[:300])
