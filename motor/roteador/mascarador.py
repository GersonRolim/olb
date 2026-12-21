# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Mascaramento de dados pessoais: troca CPF e e-mail por marcadores e restaura depois. Sem expressão regular.
# A chave de API nunca entra no mapa de restauração: é removida e não volta.
from .classificador import trechos_cpf, trechos_email, trechos_chave
def _unir(trechos):
    saida = []
    for a, b, tipo in sorted(trechos):
        if saida and a < saida[-1][1]:
            pa, pb, pt = saida[-1]; saida[-1] = (pa, max(pb, b), pt)
        else: saida.append((a, b, tipo))
    return saida
def mascarar(texto):
    """Devolve (texto mascarado, mapa marcador -> original). O mapa fica só com quem chamou."""
    achados = [(a, b, 'CPF') for a, b in trechos_cpf(texto)] + [(a, b, 'EMAIL') for a, b in trechos_email(texto)] + [(a, b, 'CHAVE') for a, b in trechos_chave(texto)]
    saida, mapa, pos, cont = [], {}, 0, {}
    for a, b, tipo in _unir(achados):
        saida.append(texto[pos:a])
        if tipo == 'CHAVE': saida.append('[CHAVE_REMOVIDA]')
        else:
            cont[tipo] = cont.get(tipo, 0) + 1; marcador = '[%s_%d]' % (tipo, cont[tipo]); mapa[marcador] = texto[a:b]; saida.append(marcador)
        pos = b
    saida.append(texto[pos:])
    return ''.join(saida), mapa
def restaurar(texto, mapa):
    for marcador, original in mapa.items(): texto = texto.replace(marcador, original)
    return texto
