# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Executor: roteia, aplica o teto local, chama o modelo escolhido por adaptador e, em falha comum, passa à reserva (sempre dentro dos passos 1 e 2).
# Cota esgotada (429) ou teto local atingido: PARA. Não repete em laço, não troca de provedor, não usa perfil pago.
# Opcionais: cache (exato ou por similaridade), mascaramento antes do envio e registro encadeado por hash. Sem expressão regular.
import os, time
from .roteador import Roteador
from .classificador import contem_chave
from .adaptadores import ParadaPorCota, criar
from .mascarador import mascarar, restaurar
from .registro import sha256_texto
class Teto:
    """Contador preventivo por modelo de nuvem. Para antes de a cota real estourar."""
    def __init__(self, limites, agora=time.time): self.lim, self.agora, self.reg = limites or {}, agora, []
    def verificar(self, tokens_previstos=0):
        if not self.lim: return
        t = self.agora(); ult_min = [r for r in self.reg if t - r[0] < 60]; dia = [r for r in self.reg if int(t // 86400) == int(r[0] // 86400)]
        if len(ult_min) + 1 > self.lim.get('requisicoes_por_minuto', 10 ** 9): raise ParadaPorCota('', 'teto local de requisições por minuto')
        if len(dia) + 1 > self.lim.get('requisicoes_por_dia', 10 ** 9): raise ParadaPorCota('', 'teto local de requisições por dia')
        if sum(r[1] for r in ult_min) + tokens_previstos > self.lim.get('tokens_por_minuto', 10 ** 9): raise ParadaPorCota('', 'teto local de tokens por minuto')
    def registrar(self, tokens): self.reg.append((self.agora(), tokens))
class Executor:
    def __init__(self, roteador=None, urls=None, agora=time.time, cache=None, registro=None, mascarar_envio=False, versao_fontes=''):
        self.versao_fontes = versao_fontes  # versão das fontes consultadas (por exemplo, do pacote ou do acervo normativo); entra no contexto do cache
        self.r = roteador or Roteador(); self.urls = urls or {}; self.agora = agora; self.eventos = []
        self.cache, self.registro, self.mascarar_envio = cache, registro, mascarar_envio
        self.tetos = {m['id']: Teto(m.get('teto_local'), agora) for m in self.r.p['modelos'] if m.get('teto_local')}
    def _contexto_cache(self, d):
        # Condições de reutilização: modelo escolhido, versão da política e versão das fontes. Permissões por usuário não são modeladas nesta versão.
        return '%s|%s|%s' % (d['escolhido'], self.r.p.get('versao_politica', ''), self.versao_fontes)
    def _evento(self, texto, d, resultado, **extra):
        # Só hash e tamanho do texto. O trecho do texto aparece apenas quando a classe é pública.
        e = {'texto_sha256': sha256_texto(texto), 'caracteres': len(texto), 'classe': d['classe'], 'tarefa': d['tarefa'],
             'escolhido': d['escolhido'], 'reserva': d['reserva'], 'resultado': resultado}
        if d['classe'] == 'publico': e['trecho'] = texto[:80]
        e.update(extra); self.eventos.append(e)
        if self.registro: self.registro.anexar(e)
    def executar(self, texto, tarefa='geral', classe_declarada=None, saude=None):
        if contem_chave(texto): raise ValueError('o texto contém uma chave de API e não será enviado a nenhum modelo')
        d = self.r.decidir(texto, tarefa, classe_declarada, saude); tentativas = []
        if d['sem_rota']:
            self._evento(texto, d, 'sem_rota'); return {'decisao': d, 'resposta': None, 'erro': 'sem rota permitida', 'tentativas': tentativas}
        if self.cache:
            achado = self.cache.buscar(tarefa, d['classe'], texto, self._contexto_cache(d))
            if achado is not None:
                self._evento(texto, d, 'cache'); return {'decisao': d, 'modelo_usado': 'cache', 'resposta': achado, 'uso': {}, 'latencia_ms': 0.0, 'tentativas': tentativas, 'do_cache': True}
        enviado, mapa = (mascarar(texto) if self.mascarar_envio else (texto, {}))
        for mid in [d['escolhido']] + d['reserva']:
            m = self.r.modelos[mid]; chave = None
            if m.get('chave_env'):
                chave = os.environ.get(m['chave_env'])
                if not chave: tentativas.append({'modelo': mid, 'resultado': 'chave_ausente'}); continue
            teto = self.tetos.get(mid)
            try:
                if teto: teto.verificar()
                ad = criar(m, self.urls.get(mid), chave)
                t0 = time.perf_counter(); j = ad.chat(enviado)
                ms = round((time.perf_counter() - t0) * 1000, 2); uso = j['uso']
                if teto: teto.registrar(uso.get('total_tokens', 0))
                tentativas.append({'modelo': mid, 'resultado': 'ok'})
                resposta = restaurar(j['texto'], mapa) if mapa else j['texto']
                if self.cache: self.cache.guardar(tarefa, d['classe'], texto, resposta, self._contexto_cache(d))
                self._evento(texto, d, 'ok', modelo=mid, uso=uso, latencia_ms=ms, mascarado=bool(mapa))
                return {'decisao': d, 'modelo_usado': mid, 'resposta': resposta, 'uso': uso, 'latencia_ms': ms, 'tentativas': tentativas}
            except ParadaPorCota as e:
                tentativas.append({'modelo': mid, 'resultado': 'parada_por_cota', 'motivo': e.motivo}); self._evento(texto, d, 'parada', modelo=mid, motivo=e.motivo)
                raise ParadaPorCota(mid, e.motivo)
            except ConnectionError as e: tentativas.append({'modelo': mid, 'resultado': 'falha', 'erro': str(e)})
        self._evento(texto, d, 'sem_modelo_disponivel')
        return {'decisao': d, 'resposta': None, 'erro': 'nenhum modelo permitido respondeu', 'tentativas': tentativas}
