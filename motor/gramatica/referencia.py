# Gramática da OLB v0.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Uso sujeito ao arquivo LICENSE. Trechos publicados no livro "Ontologia da Legislação Brasileira" como exemplo.
"""Gramática da OLB · léxico, parser e materialização de referência (OLB v0.1).
Sem expressão regular: cada rótulo é lido por um padrão montado com combinadores (leitura.py).
A estrutura é decidida pela gramática (LALR), e a materialização é operação sobre árvore."""
import unicodedata, json, os
DIR = os.path.dirname(os.path.abspath(__file__))
import importlib.util as _iu
_sp = _iu.spec_from_file_location('grm_leitura', os.path.join(DIR, 'leitura.py'))
L = _iu.module_from_spec(_sp); _sp.loader.exec_module(L)
from lark import Lark, Token, Tree
from lark.lexer import Lexer

AGRUP_NIVEL = {'PARTE':1,'LIVRO':2,'TÍTULO':3,'TITULO':3,'SUBTÍTULO':4,'SUBTITULO':4,'CAPÍTULO':5,'CAPITULO':5,'SEÇÃO':6,'SECAO':6,'SUBSEÇÃO':7,'SUBSECAO':7}
ABRE = L.ASPAS_ABRE

def desvios_do_rotulo(tipo, m, linha):
    d = []
    if tipo == 'ART' and L.casar(L.ART_ORDINAL_COM_PONTO, linha): d.append('ordinal com ponto (grafia anterior às reformas)')
    if tipo in ('ART','PAR') and m.grupo('sep') == '-' : d.append('traço depois do rótulo (técnica anterior à LC 95)')
    if tipo == 'PAR' and m.grupo('u') and m.grupo('u').startswith('§'): d.append('"§ único" no lugar de "Parágrafo único"')
    if tipo == 'ART' and L.casar(L.ART_SUFIXO_O, linha): d.append('sufixo "-O": ordinal ou letra? decisão humana')
    return d

class Linha:
    def __init__(self, n, texto): self.n, self.texto = n, texto

def classificar(linhas, contexto_inicial=True):
    """Léxico: transforma linhas em tokens. Única camada de reconhecimento de rótulos. Agrupa o bloco citado em um token."""
    toks, i, ant = [], 0, None
    while i < len(linhas):
        n, s = linhas[i].n, linhas[i].texto.strip()
        if not s: i += 1; continue
        if s[0] in ABRE:                                     # estado de citação explícito
            bloco = [linhas[i]]
            while not L.procurar(L.FECHA_CITACAO, linhas[i].texto.strip()) and i+1 < len(linhas):
                i += 1; bloco.append(linhas[i])
            toks.append(('CITACAO', bloco, [])); ant = 'CITACAO'; i += 1; continue
        tipo, desv = 'TEXTO', []
        if s.startswith('art.') or s.startswith('arts.'): tipo = 'TEXTO'   # minúscula no início = remissão (continuação)
        else:
            for t, padrao in L.TOKENS:
                m = L.casar(padrao, s)
                if m: tipo = t; desv = desvios_do_rotulo(t, m, s); break
        if tipo == 'TEXTO' and ant == 'AGRUP' and s == s.upper() and any(c.isalpha() for c in s): tipo = 'NOME_AGRUP'
        if tipo == 'EPIGRAFE' and toks: tipo = 'TEXTO'       # epígrafe só na primeira linha
        toks.append((tipo, linhas[i], desv)); ant = tipo; i += 1
    return toks

class LexerDeLinhas(Lexer):
    def __init__(self, conf): pass
    def lex(self, data):
        for k, (tipo, val, desv) in enumerate(data):
            if not isinstance(val, list): val.desvios = desv
            yield Token(tipo, val)

GR_EST = Lark(open(os.path.join(DIR,'estrutura.lark'),encoding='utf-8').read(), parser='lalr', lexer=LexerDeLinhas, start='start')
GR_FRG = Lark(open(os.path.join(DIR,'fragmento.lark'),encoding='utf-8').read(), parser='lalr', lexer=LexerDeLinhas, start='start')

PREF = {'artigo':'art','paragrafo':'par','inciso':'inc','alinea':'ali','alinea_direta':'ali','item':'ite'}
def rotulo(tok):
    s = tok.value.texto.strip(); m = L.casar(L.ROTULO[tok.type], s)
    if not m: return '?'
    if tok.type == 'PAR' and m.grupo('unico'): return '1u'
    return m.grupo('rot').lower().replace(' ','')
def texto_sem_rotulo(tok):
    s = tok.value.texto.strip()
    m = L.casar(L.ANTES_DO_TEXTO, s)
    return s[m.fim:] if m else s

ROM = {'i':1,'v':5,'x':10,'l':50,'c':100,'d':500,'m':1000}
def romano(r):
    t = 0
    for i, ch in enumerate(r):
        v = ROM[ch]; t += -v if i+1 < len(r) and ROM[r[i+1]] > v else v
    return t
def normalizar_rotulo(tipo, rot):
    base, _, suf = rot.partition('-')
    suf = ('-' + suf.upper()) if suf else ''
    if tipo == 'inciso' and (base != '' and all(c in 'ivxlcdm' for c in base)): return str(romano(base)) + suf
    if tipo in ('alinea', 'alinea_direta') and (len(base) == 1 and 'a' <= base <= 'z'): return str(ord(base) - 96) + suf
    return base + suf

def no(tree, pai_id='', ctx=None):
    """Árvore da gramática -> nó com identificador de fragmento no padrão do perfil rígido (art5, art5_par1, ...)."""
    tipo = tree.data
    head = tree.children[0]
    rot = rotulo(head)
    seg = PREF[tipo] + normalizar_rotulo(tipo, rot)
    nid = (pai_id + '_' + seg) if pai_id else seg
    n = {'id': nid, 'tipo': str(tipo), 'rotulo': head.value.texto.strip().split(' ')[0] if tipo!='paragrafo' else head.value.texto.strip()[:18],
         'texto': [texto_sem_rotulo(head)], 'linhas': [head.value.n], 'filhos': [], 'desvios': list(getattr(head.value,'desvios',[])), 'citacoes': [], 'omissis_depois': False}
    if tipo == 'alinea_direta': n['desvios'].append('alínea direto no artigo, sem inciso (desvio da LC 95)')
    caput_id = nid + '_cpt' if tipo == 'artigo' else nid
    for ch in tree.children[1:]:
        if isinstance(ch, Tree) and ch.data == 'linha':
            t = ch.children[0]
            if t.type == 'TEXTO': n['texto'].append(t.value.texto.strip()); n['linhas'].append(t.value.n)
            elif t.type == 'OMISSIS': n['omissis_depois'] = True; n['linhas'].append(t.value.n)
            elif t.type == 'CITACAO': n['citacoes'].append(t.value); n['linhas'] += [l.n for l in t.value]
        elif isinstance(ch, Tree):
            base = caput_id if (tipo == 'artigo' and ch.data in ('inciso','alinea_direta')) else nid
            n['filhos'].append(no(ch, base))
    return n

def parse_norma(texto):
    linhas = [Linha(i+1, l) for i, l in enumerate(texto.split('\n'))]
    toks = classificar(linhas)
    arv = GR_EST.parse(toks)
    norma = {'preambulo': [], 'corpo': [], 'fecho': [], 'tokens': toks}
    for parte in arv.children:
        if parte.data == 'preambulo':
            norma['preambulo'] = [c.value.texto.strip() for c in parte.scan_values(lambda v: isinstance(v, Token))]
        elif parte.data == 'fecho':
            norma['fecho'] = [c.value.texto.strip() for c in parte.scan_values(lambda v: isinstance(v, Token))]
        elif parte.data == 'corpo':
            for el in parte.children:
                if el.data == 'agrupador':
                    norma['corpo'].append({'id': 'agrup', 'tipo': 'agrupador', 'nivel': AGRUP_NIVEL.get(L.primeira_palavra(el.children[0].value.texto.strip().upper())),
                        'texto': [c.value.texto.strip() for c in el.children], 'filhos': [], 'desvios': [], 'citacoes': [], 'linhas': [c.value.n for c in el.children]})
                else: norma['corpo'].append(no(el))
    return norma

def sem_fecho(texto):
    """Tira do fim da linha a aspa de fechamento e o (NR), se houver."""
    achou = L.procurar(L.FECHA_CITACAO, texto)
    return texto[:achou[0]] if achou else texto

def parse_fragmento(bloco):
    """Texto citado: retira as aspas externas e o (NR), e lê com a gramática do fragmento."""
    ls = [Linha(l.n, l.texto) for l in bloco]
    ls[0] = Linha(ls[0].n, ls[0].texto.strip()[1:])
    ls[-1] = Linha(ls[-1].n, sem_fecho(ls[-1].texto.strip()))
    toks = classificar(ls)
    arv = GR_FRG.parse(toks)
    lead = [t for t in arv.children if isinstance(t, Token)]
    els = [no(e.children[0]) for e in arv.children if isinstance(e, Tree)]
    return {'omissis_inicial': bool(lead), 'elementos': els}

def percorrer(n):
    yield n
    for f in n['filhos']: yield from percorrer(f)
