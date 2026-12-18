# Passo 1 do roteador: classe do dado (publico, restrito ou pessoal). Sem expressão regular: varredura por caracteres.
ORDEM = {'publico': 0, 'restrito': 1, 'pessoal': 2}
def _cpf_valido(d):
    if len(d) != 11 or d == d[0] * 11: return False
    for n in (9, 10):
        s = sum(int(d[i]) * (n + 1 - i) for i in range(n)); dv = (s * 10) % 11 % 10
        if dv != int(d[n]): return False
    return True
def _candidatos_numericos(texto):
    atual = []
    for c in texto + ' ':
        if c.isdigit() or (c in '.-' and atual): atual.append(c)
        else:
            if atual:
                yield ''.join(x for x in atual if x.isdigit())
            atual = []
def contem_cpf(texto): return any(_cpf_valido(d) for d in _candidatos_numericos(texto))
def contem_email(texto):
    for tok in texto.split():
        tok = tok.strip('.,;:()<>[]"\'')
        if tok.count('@') == 1:
            a, b = tok.split('@')
            if a and '.' in b and not b.startswith('.') and not b.endswith('.'): return True
    return False
def contem_chave(texto):
    # Reconhece os prefixos conhecidos de chave do Gemini ("AIza" e "AQ."), por comprimento mínimo, sem regex.
    for tok in texto.split():
        tok = tok.strip('.,;:()<>[]"\'=')
        if len(tok) >= 30 and (tok.startswith('AIza') or tok.startswith('AQ.')): return True
    return False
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
