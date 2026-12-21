# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Roteador de referência: cinco passos ordenados. Soberania (passos 1 e 2) é restrição. Custo (passo 4) é otimização.
import json, os
from .classificador import classificar
AQUI = os.path.dirname(os.path.abspath(__file__))
def carregar_politica(caminho=None):
    return json.load(open(caminho or os.path.join(AQUI, 'politica.json'), encoding='utf-8'))
class Roteador:
    def __init__(self, politica=None):
        self.p = politica or carregar_politica(); self.modelos = {m['id']: m for m in self.p['modelos']}
    # Passo 2: custódia e exigências legais. Nunca é relaxado por custo, qualidade ou disponibilidade.
    def passo_custodia(self, classe, candidatos):
        permitidos = self.p['regras_de_custodia'][classe]
        return [m for m in candidatos if m['onde'] in permitidos]
    # Passo 3: qualidade medida. Com mínimo maior que zero, modelo sem medida não passa (falha fechada).
    # Sem exigência (mínimo zero), o modelo sem medida segue e o registro diz que não foi medido.
    def passo_qualidade(self, tarefa, candidatos):
        minimo = self.p['qualidade_minima'].get(tarefa, 0.0); saida = []; notas = {}
        for m in candidatos:
            q = m.get('qualidade', {}).get(tarefa)
            notas[m['id']] = q if q is not None else 'nao_medida'
            if (q is None and minimo <= 0) or (q is not None and q >= minimo): saida.append(m)
        return saida, notas
    # Passo 4: custo e latência. Local não tem cobrança por token. Preço da nuvem vem de tabela datada, ou fica desconhecido.
    def _chave_custo(self, m):
        preco = 0.0 if m['onde'] == 'local' else m.get('preco_mil_tokens')
        return (1 if preco is None else 0, 0.0 if preco is None else preco, 0 if m['onde'] == 'local' else 1, m['id'])
    def passo_custo(self, candidatos): return sorted(candidatos, key=self._chave_custo)
    def decidir(self, texto, tarefa='geral', classe_declarada=None, saude=None):
        saude = saude or {}; passos = []
        classe, detectada = classificar(texto, classe_declarada, self.p.get('padrao_sem_declaracao', 'restrito'))
        todos = list(self.modelos.values())
        passos.append({'passo': 1, 'nome': 'classe do dado', 'classe': classe, 'detectado': detectada, 'declarada': classe_declarada})
        c2 = self.passo_custodia(classe, todos)
        passos.append({'passo': 2, 'nome': 'custódia e exigências legais', 'antes': [m['id'] for m in todos], 'depois': [m['id'] for m in c2]})
        c2t = [m for m in c2 if tarefa in m['tarefas']]
        c3, notas = self.passo_qualidade(tarefa, c2t)
        passos.append({'passo': 3, 'nome': 'qualidade medida', 'tarefa': tarefa, 'antes': [m['id'] for m in c2], 'aptos_para_tarefa': [m['id'] for m in c2t], 'depois': [m['id'] for m in c3], 'qualidade': notas})
        c4 = self.passo_custo(c3)
        passos.append({'passo': 4, 'nome': 'custo e latência', 'ordem': [m['id'] for m in c4]})
        c5 = [m for m in c4 if saude.get(m['id'], True)]
        passos.append({'passo': 5, 'nome': 'disponibilidade e reserva', 'fora_do_ar': [m['id'] for m in c4 if not saude.get(m['id'], True)], 'ordem_final': [m['id'] for m in c5]})
        # Quando não há rota, o motivo diz em que passo a lista esvaziou: custódia (nenhum modelo permitido faz a tarefa), qualidade ou disponibilidade.
        motivo = None if c5 else ('custodia' if not c2t else ('qualidade' if not c3 else 'disponibilidade'))
        return {'classe': classe, 'tarefa': tarefa, 'escolhido': c5[0]['id'] if c5 else None, 'reserva': [m['id'] for m in c5[1:]],
                'sem_rota': not c5, 'motivo_sem_rota': motivo, 'passos': passos}
