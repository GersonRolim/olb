# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Passo 1 do roteador: classe do dado (publico, restrito ou pessoal). Sem expressão regular: varredura por caracteres.
ORDEM = {'publico': 0, 'restrito': 1, 'pessoal': 2}
def _cpf_valido(d):
    if len(d) != 11 or d == d[0] * 11: return False
    for n in (9, 10):
        s = sum(int(d[i]) * (n + 1 - i) for i in range(n)); dv = (s * 10) % 11 % 10
        if dv != int(d[n]): return False
    return True
def _trechos_numericos(texto):
    atual = []; ini = 0
    for i, c in enumerate(texto + ' '):
        if c.isdigit() or (c in '.-' and atual):
            if not atual: ini = i
            atual.append(c)
        else:
            if atual:
                fim = i
                while atual and atual[-1] in '.-': atual.pop(); fim -= 1
                yield ''.join(x for x in atual if x.isdigit()), ini, fim
            atual = []
BORDAS = '.,;:()<>[]"\''
def _palavras(texto):
    i, n = 0, len(texto)
    while i < n:
        if texto[i].isspace(): i += 1; continue
        j = i
        while j < n and not texto[j].isspace(): j += 1
        yield i, j; i = j
def _aparar(texto, a, b, bordas):
    while a < b and texto[a] in bordas: a += 1
    while b > a and texto[b - 1] in bordas: b -= 1
    return a, b
def _email_valido(tok):
    if tok.count('@') != 1: return False
    x, y = tok.split('@')
    return bool(x) and '.' in y and not y.startswith('.') and not y.endswith('.')
def _chave_valida(tok): return len(tok) >= 30 and (tok.startswith('AIza') or tok.startswith('AQ.'))
def trechos_cpf(texto): return [(a, b) for d, a, b in _trechos_numericos(texto) if _cpf_valido(d)]
def trechos_email(texto):
    saida = []
    for i, j in _palavras(texto):
        a, b = _aparar(texto, i, j, BORDAS)
        if _email_valido(texto[a:b]): saida.append((a, b))
    return saida
def trechos_chave(texto):
    # Reconhece os prefixos conhecidos de chave do Gemini ("AIza" e "AQ."), por comprimento mínimo, sem regex. Vale também depois de um sinal de igual.
    saida = []
    for i, j in _palavras(texto):
        a, b = _aparar(texto, i, j, BORDAS + '=')
        k = texto.rfind('=', a, b)
        if k >= 0: a, b = _aparar(texto, k + 1, b, BORDAS + '=')
        if _chave_valida(texto[a:b]): saida.append((a, b))
    return saida
def contem_cpf(texto): return bool(trechos_cpf(texto))
def contem_email(texto): return bool(trechos_email(texto))
def contem_chave(texto): return bool(trechos_chave(texto))
def detectar(texto):
    achados = []
    if contem_cpf(texto): achados.append('cpf')
    if contem_email(texto): achados.append('email')
    return achados
def classificar(texto, declarada=None, padrao='restrito'):
    """A classe final é a mais restritiva entre a declarada e a detectada. Sem declaração, vale o padrão (falha fechada)."""
    base = declarada if declarada in ORDEM else padrao
    detectada = detectar(texto)
    classe = 'pessoal' if detectada else base
    if ORDEM[base] > ORDEM[classe]: classe = base
    return classe, detectada
