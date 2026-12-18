# Executor: roteia, aplica o teto local, chama o modelo escolhido e, em falha comum, passa à reserva (sempre dentro dos passos 1 e 2).
# Cota esgotada (429) ou teto local atingido: PARA. Não repete em laço, não troca de provedor, não usa perfil pago.
import json, os, time, urllib.request, urllib.error
from .roteador import Roteador
from .classificador import contem_chave
class ParadaPorCota(Exception):
    def __init__(self, modelo, motivo): super().__init__('parada por cota em %s: %s' % (modelo, motivo)); self.modelo, self.motivo = modelo, motivo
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
def chamar_chat(base_url, modelo, texto, chave=None, tempo=60):
    corpo = json.dumps({'model': modelo, 'messages': [{'role': 'user', 'content': texto}]}).encode('utf-8')
    cab = {'Content-Type': 'application/json'}
    if chave: cab['Authorization'] = 'Bearer ' + chave
    req = urllib.request.Request(base_url.rstrip('/') + '/chat/completions', data=corpo, headers=cab, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=tempo) as r: return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        if e.code == 429: raise ParadaPorCota('', 'resposta 429 (RESOURCE_EXHAUSTED)')
        raise ConnectionError('HTTP %d' % e.code)
    except (urllib.error.URLError, OSError) as e: raise ConnectionError(str(e))
class Executor:
    def __init__(self, roteador=None, urls=None, agora=time.time):
        self.r = roteador or Roteador(); self.urls = urls or {}; self.agora = agora; self.eventos = []
        self.tetos = {m['id']: Teto(m.get('teto_local'), agora) for m in self.r.p['modelos'] if m.get('teto_local')}
    def executar(self, texto, tarefa='geral', classe_declarada=None, saude=None):
        if contem_chave(texto): raise ValueError('o texto contém uma chave de API e não será enviado a nenhum modelo')
        d = self.r.decidir(texto, tarefa, classe_declarada, saude); tentativas = []
        if d['sem_rota']: self.eventos.append({'decisao': d, 'resultado': 'sem_rota'}); return {'decisao': d, 'resposta': None, 'erro': 'sem rota permitida', 'tentativas': tentativas}
        for mid in [d['escolhido']] + d['reserva']:
            m = self.r.modelos[mid]; chave = None
            if m.get('chave_env'):
                chave = os.environ.get(m['chave_env'])
                if not chave: tentativas.append({'modelo': mid, 'resultado': 'chave_ausente'}); continue
            teto = self.tetos.get(mid)
            try:
                if teto: teto.verificar()
                t0 = time.perf_counter()
                j = chamar_chat(self.urls.get(mid, m['base_url']), m['modelo'], texto, chave)
                ms = round((time.perf_counter() - t0) * 1000, 2); uso = j.get('usage', {})
                if teto: teto.registrar(uso.get('total_tokens', 0))
                tentativas.append({'modelo': mid, 'resultado': 'ok'})
                r = {'decisao': d, 'modelo_usado': mid, 'resposta': j['choices'][0]['message']['content'], 'uso': uso, 'latencia_ms': ms, 'tentativas': tentativas}
                self.eventos.append({'decisao': d, 'resultado': 'ok', 'modelo': mid, 'uso': uso, 'latencia_ms': ms}); return r
            except ParadaPorCota as e:
                tentativas.append({'modelo': mid, 'resultado': 'parada_por_cota', 'motivo': e.motivo}); self.eventos.append({'decisao': d, 'resultado': 'parada', 'modelo': mid, 'motivo': e.motivo})
                raise ParadaPorCota(mid, e.motivo)
            except ConnectionError as e: tentativas.append({'modelo': mid, 'resultado': 'falha', 'erro': str(e)})
        self.eventos.append({'decisao': d, 'resultado': 'sem_modelo_disponivel'})
        return {'decisao': d, 'resposta': None, 'erro': 'nenhum modelo permitido respondeu', 'tentativas': tentativas}
