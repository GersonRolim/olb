# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Adaptadores de provedor: cada um sabe montar o pedido do seu provedor e ler a resposta. Só biblioteca padrão, sem regex.
# Ollama (local) e Gemini (nuvem, faixa gratuita) falam a API de chat compatível com a da OpenAI.
import json, urllib.request, urllib.error
class ParadaPorCota(Exception):
    def __init__(self, modelo, motivo): super().__init__('parada por cota em %s: %s' % (modelo, motivo)); self.modelo, self.motivo = modelo, motivo
class Adaptador:
    provedor = ''
    def __init__(self, base_url, modelo, chave=None, tempo=60):
        self.base_url, self.modelo, self.chave, self.tempo = base_url.rstrip('/'), modelo, chave, tempo
    def _post(self, caminho, corpo):
        cab = {'Content-Type': 'application/json'}
        if self.chave: cab['Authorization'] = 'Bearer ' + self.chave
        req = urllib.request.Request(self.base_url + caminho, data=json.dumps(corpo).encode('utf-8'), headers=cab, method='POST')
        try:
            with urllib.request.urlopen(req, timeout=self.tempo) as r: return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if e.code == 429: raise ParadaPorCota('', 'resposta 429 (RESOURCE_EXHAUSTED)')
            raise ConnectionError('HTTP %d' % e.code)
        except (urllib.error.URLError, OSError) as e: raise ConnectionError(str(e))
    def corpo_chat(self, texto): return {'model': self.modelo, 'messages': [{'role': 'user', 'content': texto}]}
    def chat(self, texto):
        j = self._post('/chat/completions', self.corpo_chat(texto))
        return {'texto': j['choices'][0]['message']['content'], 'uso': j.get('usage', {})}
    def embeddings(self, textos, modelo=None): raise NotImplementedError('este provedor não gera embeddings na política da OLB')
class AdaptadorOllama(Adaptador):
    provedor = 'ollama'
    def corpo_chat(self, texto):
        c = Adaptador.corpo_chat(self, texto); c['stream'] = False; c['reasoning_effort'] = 'none'  # raciocínio desligado, para medir resposta direta
        return c
    def embeddings(self, textos, modelo=None):
        lista = [textos] if isinstance(textos, str) else list(textos)
        j = self._post('/embeddings', {'model': modelo or self.modelo, 'input': lista})
        return [x['embedding'] for x in j['data']]
class AdaptadorGemini(Adaptador):
    provedor = 'gemini'
    # Política: embeddings só locais. A nuvem recebe apenas texto público de chat.
def criar(modelo_politica, base_url=None, chave=None):
    cls = {'ollama': AdaptadorOllama, 'gemini': AdaptadorGemini}.get(modelo_politica['provedor'])
    if cls is None: raise ValueError('provedor desconhecido: %s' % modelo_politica['provedor'])
    return cls(base_url or modelo_politica['base_url'], modelo_politica['modelo'], chave)
