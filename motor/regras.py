# Motor da OLB v1.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Motor de regras da OLB: execução antecipada (offline) e consulta online.

Duas formas de executar as regras, com o mesmo resultado:
  antecipada (offline): roda fora do fluxo da consulta, quando o conhecimento muda (carga, decisão humana, nova versão dos
      artefatos). Valida o grafo contra as regras SHACL, calcula a linha do tempo de vigência de cada dispositivo, os alertas
      da regra R82 (decisão que interpretou redação superada), a cadeia de hashes (R71) e a conferência dos hashes de texto.
      O resultado fica materializado, com a impressão digital das entradas.
  online: responde à consulta lendo a materialização. Se a impressão digital das entradas mudou, a materialização está
      desatualizada: o motor não responde com ela, recalcula na hora e avisa a origem da resposta.

Regra de projeto: o que depende só do conhecimento é antecipado. O que depende da data ou da pergunta da consulta é decidido
online, comparando a data com datas já materializadas. Nenhuma regra é executada sem registro, e o resultado de uma regra
nunca autoriza ação: conhecer não é autorizar. Sem expressão regular."""
import os, json, time, hashlib, datetime
from rdflib import Graph, Namespace, RDF

AQUI = os.path.dirname(os.path.abspath(__file__))
SH = Namespace('http://www.w3.org/ns/shacl#')
VERSAO_REGRAS = '1.1.0'
ARQUIVO = os.environ.get('OLB_MATERIALIZADO', os.path.join(AQUI, 'materializado', 'regras.json'))


def numero_da_regra(mensagem):
    """'R82. A decisão...' -> 'R82'. Sem expressão regular: a regra começa por R, dois dígitos e ponto."""
    m = str(mensagem)
    if len(m) >= 4 and m[0] == 'R' and m[1:3].isdigit() and m[3] == '.':
        return m[:3]
    return None


def _severidade(sh, no):
    """Severidade declarada no nó da mensagem ou, se faltar, na forma que o contém."""
    v = sh.value(no, SH.severity)
    if v is None:
        for pai in sh.subjects(None, no):
            v = sh.value(pai, SH.severity)
            if v is None:
                for avo in sh.subjects(None, pai):
                    v = sh.value(avo, SH.severity) or v
            if v is not None:
                break
    return str(v).split('#')[-1] if v is not None else 'Violation'


def validar_por_regra(g, pasta_artefatos):
    """Valida o grafo contra shapes.ttl e agrupa o resultado por regra (R01 a R89)."""
    from pyshacl import validate
    sh = Graph().parse(os.path.join(pasta_artefatos, 'shapes.ttl'))
    tb = Graph().parse(os.path.join(pasta_artefatos, 'olb.ttl'))
    cat = Graph().parse(os.path.join(pasta_artefatos, 'vocab.ttl'))
    _, rg, _ = validate(g + tb + cat, shacl_graph=sh, inference='none', advanced=True)
    declaradas = {}
    for no, _, msg in sh.triples((None, SH.message, None)):
        n = numero_da_regra(msg)
        if n and n not in declaradas:
            declaradas[n] = _severidade(sh, no)
    achados = {}
    for r in rg.subjects(RDF.type, SH.ValidationResult):
        n = numero_da_regra(rg.value(r, SH.resultMessage) or '') or str(rg.value(r, SH.sourceShape)).split('#')[-1]
        achados.setdefault(n, []).append({'severidade': str(rg.value(r, SH.resultSeverity)).split('#')[-1],
                                          'foco': str(rg.value(r, SH.focusNode)).split('#')[-1]})
    por_regra = {}
    for n in sorted(declaradas):
        lista = achados.get(n, [])
        por_regra[n] = {'severidade': declaradas[n], 'resultado': (lista[0]['severidade'] if lista else 'ok'), 'focos': [a['foco'] for a in lista]}
    violacoes = sum(1 for l in achados.values() for a in l if a['severidade'] == 'Violation')
    avisos = [{'regra': n, 'foco': a['foco']} for n, l in sorted(achados.items()) for a in l if a['severidade'] == 'Warning']
    fora = {n: l for n, l in achados.items() if n not in declaradas}
    return {'regras_declaradas': len(declaradas), 'por_regra': por_regra, 'violacoes': violacoes, 'avisos': avisos,
            'fora_da_numeracao': fora, 'conforma': violacoes == 0, 'triplas': len(g)}


class MotorDeRegras:
    def __init__(self, motor, arquivo=None, persistir=True):
        self.m = motor
        self.arquivo = arquivo or ARQUIVO
        self.persistir = persistir
        self.mat = None
        self.eventos = []

    # ------------------------------------------------------------ impressão digital das entradas
    def impressao_digital(self):
        bc = self.m.bc
        h = hashlib.sha256()
        for n in bc.ARTEFATOS:
            h.update(hashlib.sha256(open(os.path.join(bc.TEC, n), 'rb').read()).digest())
        h.update(VERSAO_REGRAS.encode())
        db = self.m.bd.db
        for t in ('norma', 'dispositivo', 'versao', 'relacao', 'decisao_judicial', 'decisao_humana'):
            for r in db.execute('SELECT * FROM %s ORDER BY 1' % t):
                h.update(json.dumps(tuple(r), ensure_ascii=False, default=str).encode('utf-8'))
        return h.hexdigest()

    # ------------------------------------------------------------ execução antecipada
    def materializar(self, motivo='carga'):
        t0 = time.perf_counter()
        bc, ing = self.m.bc, self.m.ing
        db = self.m.bd.db
        val = validar_por_regra(self.m.g, bc.TEC)
        t_val = time.perf_counter() - t0
        linha = {}
        for v in db.execute('SELECT id, dispositivo_id, inicio_vigencia, fim_vigencia FROM versao ORDER BY dispositivo_id, inicio_vigencia'):
            linha.setdefault(v['dispositivo_id'], []).append({'versao': v['id'], 'inicio': v['inicio_vigencia'], 'fim': v['fim_vigencia']})
        r82 = []
        for r in db.execute("SELECT * FROM relacao WHERE tipo IN ('interpreta','aplica') AND versao_interpretada_id IS NOT NULL ORDER BY id"):
            vi = db.execute('SELECT * FROM versao WHERE id=?', (r['versao_interpretada_id'],)).fetchone()
            r82.append({'relacao': r['id'], 'decisao': r['origem_id'], 'dispositivo': r['destino_id'], 'versao_interpretada': vi['id'],
                        'superada_a_partir_de': vi['fim_vigencia']})
        propostas = [r['id'] for r in db.execute("SELECT id FROM relacao WHERE estado='proposta' ORDER BY id")]
        hashes = sum(1 for v in db.execute('SELECT texto, hash_texto FROM versao') if ing.sha384(v['texto']) == v['hash_texto'])
        total = db.execute('SELECT COUNT(*) FROM versao').fetchone()[0]
        self.mat = {'versao_regras': VERSAO_REGRAS, 'motivo': motivo, 'gerado_em': datetime.datetime.now().isoformat(timespec='seconds'),
                    'impressao_digital': self.impressao_digital(), 'validacao': val, 'linha_do_tempo': linha, 'r82': r82,
                    'propostas_abertas': propostas, 'hashes_texto': {'conferem': hashes, 'total': total}, 'cadeia': self.m.verificar_cadeia(),
                    'custo_ms': {'validacao_shacl': round(t_val * 1000, 1), 'total': round((time.perf_counter() - t0) * 1000, 1)}}
        self.eventos.append({'execucao': 'antecipada', 'motivo': motivo, 'ms': self.mat['custo_ms']['total']})
        if self.persistir:
            os.makedirs(os.path.dirname(self.arquivo), exist_ok=True)
            json.dump(self.mat, open(self.arquivo, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        return self.mat

    def carregar(self):
        """Lê a materialização do disco, se existir e se as entradas não mudaram. Devolve True quando aproveitou."""
        if not os.path.exists(self.arquivo):
            return False
        try:
            mat = json.load(open(self.arquivo, encoding='utf-8'))
        except ValueError:
            return False
        if mat.get('impressao_digital') != self.impressao_digital():
            return False
        self.mat = mat
        self.eventos.append({'execucao': 'antecipada', 'motivo': 'reaproveitada do disco', 'ms': 0})
        return True

    def atualizada(self):
        return self.mat is not None and self.mat['impressao_digital'] == self.impressao_digital()

    # ------------------------------------------------------------ consulta online
    def _garantir(self):
        """Devolve a origem da resposta. Se a materialização está desatualizada, recalcula antes de responder e avisa."""
        if self.atualizada():
            return 'antecipada'
        self.materializar(motivo='materialização desatualizada, recalculada na consulta')
        return 'online (materialização desatualizada, recalculada agora)'

    def vigente(self, dispositivo_id, data):
        origem = self._garantir()
        for v in self.mat['linha_do_tempo'].get(dispositivo_id, []):
            if v['inicio'] <= data and (v['fim'] is None or v['fim'] > data):
                return v['versao'], origem
        return None, origem

    def r82(self, relacao_id, data):
        """A decisão interpretou uma redação que já estava superada na data? Compara a data com a data materializada."""
        self._garantir()
        for a in self.mat['r82']:
            if a['relacao'] == relacao_id:
                return a['superada_a_partir_de'] is not None and a['superada_a_partir_de'] <= data
        return False

    def alertas(self, data):
        origem = self._garantir()
        return [a for a in self.mat['r82'] if a['superada_a_partir_de'] is not None and a['superada_a_partir_de'] <= data], origem

    def validacao(self):
        origem = self._garantir()
        return self.mat['validacao'], origem

    def resumo(self):
        """Para o painel: origem, custo de cada modo e número de regras."""
        t0 = time.perf_counter()
        atual = self.atualizada()
        t_online = (time.perf_counter() - t0) * 1000
        m = self.mat or {}
        return {'atualizada': atual, 'gerado_em': m.get('gerado_em'), 'motivo': m.get('motivo'), 'impressao_digital': (m.get('impressao_digital') or '')[:16],
                'regras_declaradas': m.get('validacao', {}).get('regras_declaradas'), 'violacoes': m.get('validacao', {}).get('violacoes'),
                'custo_execucao_antecipada_ms': m.get('custo_ms', {}).get('total'), 'custo_conferir_atualidade_ms': round(t_online, 2),
                'eventos': self.eventos[-10:]}
