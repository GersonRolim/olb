# Gramática da OLB v0.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Uso sujeito ao arquivo LICENSE. Trechos publicados no livro "Ontologia da Legislação Brasileira" como exemplo.
"""Gramática da OLB · leitura de rótulos sem expressão regular (OLB v0.1).

Cada padrão é montado a partir de poucos combinadores: sequência, alternativa, opcional, corrida de caracteres,
grupo nomeado e fronteira de palavra. Um padrão é uma função (texto, posição, grupos) que devolve, em ordem de
prioridade, as posições possíveis depois de ler (guloso do maior para o menor, alternativa da esquerda primeiro).
Os grupos guardam o intervalo lido. As classes de caracteres seguem o Python para texto Unicode:
espaço é str.isspace, dígito é str.isdecimal, letra ou número é str.isalnum."""

def _casa_vazia(): return {}

def lit(t):
    def p(s, i, g):
        if s.startswith(t, i): yield i + len(t), g
    return p

def um_de(chars):
    def p(s, i, g):
        if i < len(s) and s[i] in chars: yield i + 1, g
    return p

def um(pred):
    def p(s, i, g):
        if i < len(s) and pred(s[i]): yield i + 1, g
    return p

def corrida(pred, minimo=0, maximo=None):
    """Repetição gulosa de UM caractere que satisfaz pred; devolve do maior para o menor número de repetições."""
    def p(s, i, g):
        n = 0
        while i + n < len(s) and pred(s[i + n]) and (maximo is None or n < maximo): n += 1
        while n >= minimo:
            yield i + n, g
            n -= 1
    return p

def seq(*ps):
    def p(s, i, g):
        def rec(k, i, g):
            if k == len(ps): yield i, g; return
            for j, g2 in ps[k](s, i, g): yield from rec(k + 1, j, g2)
        yield from rec(0, i, g)
    return p

def ou(*ps):
    def p(s, i, g):
        for q in ps: yield from q(s, i, g)
    return p

def opc(q):
    def p(s, i, g):
        yield from q(s, i, g)
        yield i, g
    return p

def grupo(nome, q):
    def p(s, i, g):
        for j, g2 in q(s, i, g): yield j, {**g2, nome: (i, j)}
    return p

def eh_espaco(c): return c.isspace()
def eh_digito(c): return c.isdecimal()
def eh_palavra(c): return c.isalnum() or c == '_'
def eh_maiuscula_az(c): return 'A' <= c <= 'Z'
def eh_minuscula_az(c): return 'a' <= c <= 'z'
def eh_romana(c): return c in 'IVXLCDM'
def fora_de_linha(c): return c != '\n'

def borda(s, i, g):
    antes = i > 0 and eh_palavra(s[i - 1])
    depois = i < len(s) and eh_palavra(s[i])
    if antes != depois: yield i, g

def fim_de_linha(s, i, g):
    if i == len(s) or (i == len(s) - 1 and s[i] == '\n'): yield i, g

class Casa:
    def __init__(self, texto, fim, grupos): self.texto, self.fim, self._g = texto, fim, grupos
    def grupo(self, nome):
        r = self._g.get(nome)
        return None if r is None else self.texto[r[0]:r[1]]
    def todos(self): return {k: self.texto[a:b] for k, (a, b) in self._g.items()}

def casar(padrao, texto, de=0):
    """Lê o padrão ANCORADO na posição de; devolve Casa ou None."""
    for j, g in padrao(texto, de, _casa_vazia()): return Casa(texto, j, g)
    return None

def procurar(padrao, texto):
    """Primeira posição, da esquerda para a direita, em que o padrão casa; devolve (inicio, Casa) ou None."""
    for i in range(len(texto) + 1):
        c = casar(padrao, texto, i)
        if c: return i, c
    return None

ESP = corrida(eh_espaco)
ESP1 = corrida(eh_espaco, 1)
DIGITOS = corrida(eh_digito, 1)
ORD = opc(ou(seq(ESP, um_de('ºo°')), seq(lit('.'), ESP, lit('°')), seq(lit('.'), lit('°'))))
SUF = opc(seq(lit('-'), corrida(eh_maiuscula_az, 1, 2)))
SEP = seq(ESP, opc(grupo('sep', um_de('-–—.'))), ESP)
UNICO = seq(um_de('úu'), lit('nico'))
PARAGRAFO_UNICO = seq(lit('Par'), um_de('áa'), lit('grafo'), ESP1, UNICO)
PARAGRAFO_UNICO_SINAL = seq(lit('§'), ESP, UNICO)
ROMANO = corrida(eh_romana, 1)
AGRUPADORES = ou(lit('PARTE'), lit('LIVRO'), seq(lit('T'), um_de('ÍI'), lit('TULO')), seq(lit('SUBT'), um_de('ÍI'), lit('TULO')),
                 seq(lit('CAP'), um_de('ÍI'), lit('TULO')), seq(lit('SE'), um_de('ÇC'), um_de('ÃA'), lit('O')),
                 seq(lit('SUBSE'), um_de('ÇC'), um_de('ÃA'), lit('O')))

# Léxico por linha: (terminal, padrão). A ordem é a prioridade.
TOKENS = [
    ('OMISSIS', seq(corrida(lambda c: c in '.…' or c.isspace(), 5), fim_de_linha)),
    ('AGRUP', seq(grupo('t', AGRUPADORES), ESP1, grupo('r', ou(ROMANO, seq(um_de('ÚU'), lit('NIC'), um_de('OA')))), borda)),
    ('ART', seq(lit('Art.'), ESP, grupo('r', DIGITOS), ORD, SUF, SEP)),
    ('PAR', seq(ou(seq(lit('§'), ESP, grupo('r', DIGITOS), ORD, SUF), grupo('u', ou(PARAGRAFO_UNICO, PARAGRAFO_UNICO_SINAL))), SEP)),
    ('INC', seq(grupo('r', ROMANO), SUF, ESP, um_de('-–—'), ESP1)),
    ('ALI', seq(grupo('r', um(eh_minuscula_az)), SUF, lit(')'), ESP1)),
    ('ITEM', seq(grupo('r', DIGITOS), SUF, lit('.'), ESP1)),
    ('FECHO', seq(ou(seq(lit('Bras'), um_de('íi'), lit('lia')), lit('Rio de Janeiro'), seq(lit('Dada no Pal'), um_de('áa'), lit('cio'))), borda,
                  corrida(fora_de_linha), um(eh_digito), um(eh_digito), um(eh_digito), um(eh_digito))),
    ('PREAMBULO', ou(seq(lit('O PRESIDENTE DA REP'), um_de('ÚU'), lit('BLICA')), seq(lit('A PRESIDENTA DA REP'), um_de('ÚU'), lit('BLICA')),
                     lit('O CONGRESSO NACIONAL'), lit('A Princeza Imperial Regente'), lit('As Mesas'))),
    ('EPIGRAFE', seq(ou(lit('LEI COMPLEMENTAR'), lit('LEI'), lit('DECRETO-LEI'), lit('DECRETO'), seq(lit('MEDIDA PROVIS'), um_de('ÓO'), lit('RIA')),
                        lit('EMENDA CONSTITUCIONAL'), lit('ATO INSTITUCIONAL')), ESP1, lit('N'), um_de('ºo°.'))),
]

# Aspas de fechamento do texto citado, com (NR) opcional, até o fim da linha.
ASPAS_ABRE = '"“‘\''
FECHA_CITACAO = seq(um_de('"”’\''), ESP, opc(lit('(NR)')), ESP, fim_de_linha)

# Rótulo no começo da linha, com os grupos que o identificam (usado por rotulo()).
ROTULO = {
    'ART': seq(lit('Art.'), ESP, grupo('rot', seq(DIGITOS, SUF))),
    'PAR': seq(ou(seq(lit('§'), ESP, grupo('rot', seq(DIGITOS, SUF))), grupo('unico', ou(PARAGRAFO_UNICO, PARAGRAFO_UNICO_SINAL)))),
    'INC': grupo('rot', seq(ROMANO, SUF)),
    'ALI': seq(grupo('rot', seq(um(eh_minuscula_az), SUF)), lit(')')),
    'ITEM': seq(grupo('rot', seq(DIGITOS, SUF)), lit('.')),
}

# Tudo o que precede o texto do dispositivo: o rótulo, o separador e os espaços.
ANTES_DO_TEXTO = seq(ou(
    seq(lit('Art.'), ESP, DIGITOS, ORD, SUF),
    seq(lit('§'), ESP, DIGITOS, ORD, SUF),
    PARAGRAFO_UNICO,
    PARAGRAFO_UNICO_SINAL,
    seq(ROMANO, SUF, ESP, um_de('-–—')),
    seq(um(eh_minuscula_az), SUF, lit(')')),
    seq(DIGITOS, SUF, lit('.')),
), ESP, opc(um_de('-–—.')), ESP)

ART_ORDINAL_COM_PONTO = seq(lit('Art.'), ESP, DIGITOS, lit('.'), ESP, lit('°'))
ART_SUFIXO_O = seq(lit('Art.'), ESP, DIGITOS, lit('-O'), borda)

def primeira_palavra(texto):
    """Do começo até o primeiro espaço (equivale a ler os caracteres que não são espaço)."""
    n = 0
    while n < len(texto) and not texto[n].isspace(): n += 1
    return texto[:n] if n else None
