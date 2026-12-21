# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Caches do roteador. O cache exato é o padrão. O cache por similaridade é experimental e só vale para dado público.
# Nenhum cache guarda dado pessoal. Sem expressão regular.
import hashlib, math
def normalizar(texto): return ' '.join(texto.split())
def chave_exata(tarefa, classe, texto, contexto=''):
    # contexto: condições de reutilização (modelo escolhido, versão da política, versão das fontes). Mudou o contexto, não há acerto.
    return hashlib.sha256(('%s|%s|%s|%s' % (tarefa, classe, contexto, normalizar(texto))).encode('utf-8')).hexdigest()
class CacheExato:
    def __init__(self): self.itens = {}; self.acertos = 0; self.faltas = 0
    def buscar(self, tarefa, classe, texto, contexto=''):
        if classe == 'pessoal': return None
        r = self.itens.get(chave_exata(tarefa, classe, texto, contexto))
        if r is None: self.faltas += 1
        else: self.acertos += 1
        return r
    def guardar(self, tarefa, classe, texto, resposta, contexto=''):
        if classe == 'pessoal': return False
        self.itens[chave_exata(tarefa, classe, texto, contexto)] = resposta; return True
def vetor_simples(texto, dim=64):
    """Vetor determinístico por trigramas de caracteres. Serve para a prova do mecanismo, não para qualidade semântica."""
    t = ' ' + normalizar(texto).lower() + ' '; v = [0.0] * dim
    for i in range(len(t) - 2):
        h = int(hashlib.sha256(t[i:i + 3].encode('utf-8')).hexdigest()[:8], 16); v[h % dim] += 1.0
    return v
def cosseno(a, b):
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return 0.0 if na == 0 or nb == 0 else sum(x * y for x, y in zip(a, b)) / (na * nb)
class CacheSimilaridade:
    """EXPERIMENTAL. Só dado público. O limiar é parâmetro e precisa ser medido na bateria real antes de qualquer uso."""
    def __init__(self, limiar=0.92, vetorizar=vetor_simples): self.limiar, self.vetorizar, self.itens, self.acertos = limiar, vetorizar, [], 0
    def buscar(self, tarefa, classe, texto, contexto=''):
        if classe != 'publico': return None
        v = self.vetorizar(texto); melhor, nota = None, 0.0
        for t, ctx, vv, resp in self.itens:
            if t != tarefa or ctx != contexto: continue
            c = cosseno(v, vv)
            if c > nota: melhor, nota = resp, c
        if melhor is not None and nota >= self.limiar: self.acertos += 1; return melhor
        return None
    def guardar(self, tarefa, classe, texto, resposta, contexto=''):
        if classe != 'publico': return False
        self.itens.append((tarefa, contexto, self.vetorizar(texto), resposta)); return True
