# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Registro encadeado por hash: cada evento guarda o hash do anterior. Alterar ou apagar um evento quebra a cadeia.
# O registro guarda o hash e o tamanho do texto. Para dado público, o executor acrescenta um trecho de até 80 caracteres. Sem expressão regular.
# Se o arquivo já existe, a cadeia continua a partir do último evento gravado, depois de verificada. Cadeia quebrada no arquivo: erro, nada é anexado.
import hashlib, json
ZERO = '0' * 64
def _hash(anterior, evento): return hashlib.sha256((anterior + json.dumps(evento, sort_keys=True, ensure_ascii=False)).encode('utf-8')).hexdigest()
class RegistroEncadeado:
    def __init__(self, caminho=None):
        self.itens = []; self.caminho = caminho
        if caminho:
            try: existentes = ler_arquivo(caminho)
            except FileNotFoundError: existentes = []
            ok, onde = verificar_cadeia(existentes)
            if not ok: raise ValueError('registro %s com cadeia quebrada no evento %s: nada será anexado' % (caminho, onde))
            self.itens = existentes
    def anexar(self, evento):
        anterior = self.itens[-1]['hash'] if self.itens else ZERO
        item = {'seq': len(self.itens) + 1, 'anterior': anterior, 'evento': evento, 'hash': _hash(anterior, evento)}
        self.itens.append(item)
        if self.caminho:
            with open(self.caminho, 'a', encoding='utf-8') as f: f.write(json.dumps(item, sort_keys=True, ensure_ascii=False) + '\n')
        return item
    def verificar(self): return verificar_cadeia(self.itens)
def verificar_cadeia(itens):
    anterior = ZERO
    for i, it in enumerate(itens, 1):
        if it.get('seq') != i or it.get('anterior') != anterior or it.get('hash') != _hash(anterior, it.get('evento')): return False, i
        anterior = it['hash']
    return True, None
def ler_arquivo(caminho):
    with open(caminho, encoding='utf-8') as f: return [json.loads(l) for l in f if l.strip()]
def sha256_texto(texto): return hashlib.sha256(texto.encode('utf-8')).hexdigest()
