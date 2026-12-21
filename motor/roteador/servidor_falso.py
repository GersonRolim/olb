# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Servidor de teste compatível com a API de chat da OpenAI (usada por Ollama, vLLM, LiteLLM e Gemini). Só biblioteca padrão.
# Serve para provar o roteador sem rede e sem modelo. Cada instância guarda os pedidos que recebeu.
import json, threading, hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
class ServidorFalso:
    def __init__(self, nome, modo='ok'):
        self.nome, self.modo, self.recebidos = nome, modo, []
        dono = self
        class H(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def _enviar(self, codigo, corpo):
                b = json.dumps(corpo).encode('utf-8'); self.send_response(codigo)
                self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
            def do_GET(self):
                self._enviar(200, {'object': 'list', 'data': [{'id': 'modelo-falso'}]})
            def do_POST(self):
                n = int(self.headers.get('Content-Length', '0')); corpo = json.loads(self.rfile.read(n) or b'{}')
                dono.recebidos.append({'caminho': self.path, 'corpo': corpo, 'autorizacao': bool(self.headers.get('Authorization'))})
                if dono.modo == 'fora': return self._enviar(503, {'error': {'status': 'UNAVAILABLE', 'message': 'fora do ar (teste)'}})
                if dono.modo == 'cota': return self._enviar(429, {'error': {'status': 'RESOURCE_EXHAUSTED', 'message': 'cota esgotada (teste)'}})
                if self.path.endswith('/embeddings'):
                    ent = corpo.get('input'); ent = [ent] if isinstance(ent, str) else list(ent or [])
                    vetores = [{'embedding': [b / 255.0 for b in hashlib.sha256(x.encode('utf-8')).digest()[:16]]} for x in ent]
                    return self._enviar(200, {'data': vetores, 'usage': {'prompt_tokens': len(ent), 'total_tokens': len(ent)}})
                texto = ' '.join(m.get('content', '') for m in corpo.get('messages', []))
                ent = len(texto.split()); resp = '[%s] resposta de teste a: %s' % (dono.nome, texto[:40]); sai = len(resp.split())
                self._enviar(200, {'choices': [{'message': {'role': 'assistant', 'content': resp}}], 'usage': {'prompt_tokens': ent, 'completion_tokens': sai, 'total_tokens': ent + sai}})
        self.http = ThreadingHTTPServer(('127.0.0.1', 0), H); self.porta = self.http.server_address[1]
        self.fio = threading.Thread(target=self.http.serve_forever, daemon=True)
    @property
    def url(self): return 'http://127.0.0.1:%d/v1' % self.porta
    def __enter__(self): self.fio.start(); return self
    def __exit__(self, *a): self.http.shutdown(); self.http.server_close()
