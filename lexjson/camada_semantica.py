# OLB v2.0.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Camada semântica da OLB sobre o LexJson: do arquivo aos fatos do grafo, com estado e evidência. Sem expressão regular.

O LexJson guarda a estrutura e o texto da norma e a conferência de legística. Não registra a relação entre
normas com tipo, estado, grau de confiança e decisão humana, nem a URN da norma alterada dentro do bloco de
alteração. Esta camada acrescenta isso, sem alterar o LexJson:

1. Norma alterada. Vem da remissão que antecede o bloco de alteração. Nos exemplos consultados, a remissão
   aponta para a página da norma no Portal da Legislação, e não para uma URN. Um catálogo (nome da página ->
   URN) converte o endereço. Sem correspondência no catálogo, o alvo fica não resolvido.
2. Dispositivo alterado. Vem do identificador dos dispositivos dentro do bloco de alteração. Quando o
   identificador não inclui o artigo (por exemplo, so "par3"), a citação está incompleta.
3. Resultado. Norma alterada resolvida gera o comando de alteração e a relação "altera", declarada pelo texto.
   Os dois ficam pendentes, porque o LexJson da norma alteradora não traz o texto anterior do alvo (causa:
   texto anterior ausente). A remissão e a conferência do documento entram como evidência. Remissão sem
   correspondência no catálogo, ou identificador sem o artigo, fica fora do grafo, com a causa no resumo:
   sem alvo, nada é fabricado (regra R39).
4. Datas. O LexJson registra só a criação. A data de publicação e o início de vigência ficam como pendência
   de data (regra R49), e nenhuma data é estimada.

Uso:
  python3 camada_semantica.py entrada.lexjson.json catalogo.json saida.ttl
"""
import json
import sys

PREFIXOS = ('@prefix olb:  <https://w3id.org/olb#> .\n'
            '@prefix olbv: <https://w3id.org/olb/vocab#> .\n'
            '@prefix lj:   <https://w3id.org/olb/lexjson-exemplo#> .\n'
            '@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .\n')
CLASSE = {'article': 'olb:Artigo', 'caput': 'olb:Caput', 'paragraph': 'olb:Paragrafo', 'inciso': 'olb:Inciso',
          'alinea': 'olb:Alinea', 'item': 'olb:Item'}
ESPECIE = {'lei': 'olb:LeiOrdinaria', 'decreto': 'olb:Decreto'}


def _lit(t):
    return '"' + str(t).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'


def _pagina(href):
    """Nome do arquivo da página, sem âncora e sem caminho: '../2015/lei/l99001.htm#art5' -> 'l99001.htm'."""
    base = (href or '').split('#', 1)[0]
    return base.split('/')[-1]


def _sigla(urn):
    """Sigla local da norma a partir da URN: 'urn:lex:br:federal:lei:2015-05-12;99001' -> 'L99001'."""
    especie = urn.split(':')[4] if len(urn.split(':')) > 4 else 'norma'
    numero = urn.split(';')[-1]
    return {'lei': 'L', 'decreto': 'D'}.get(especie, 'N') + numero


def _remissoes(no):
    out = []
    for b in no.get('blocks') or []:
        for i in b.get('inline') or []:
            if i.get('kind') == 'reference' and i.get('href'):
                out.append(i)
    return out


def _folhas_alteradas(no, prefixo):
    """Dispositivos com texto dentro do bloco de alteração, com o identificador relativo à norma alterada."""
    out = []
    for c in no.get('children') or []:
        if c['kind'] == 'omissis':
            continue
        rel = c['id'][len(prefixo):] if c['id'].startswith(prefixo) else c['id']
        if c.get('blocks'):
            out.append((rel, c))
        out.extend(_folhas_alteradas(c, prefixo))
    return out


def _conferencia(doc):
    conv = doc.get('conversion') or {}
    ont = conv.get('ontology') or {}
    viol = len(ont.get('violations') or [])
    avisos = len(conv.get('warnings') or [])
    if ont.get('ok') and viol == 0:
        return 'conferência de legística do documento sem violações (%d aviso%s)' % (avisos, '' if avisos == 1 else 's')
    return 'conferência de legística do documento com %d violação(ões) e %d aviso(s)' % (viol, avisos)


def _texto_citado(alt):
    partes = []

    def anda(nos):
        for c in nos or []:
            if c['kind'] == 'omissis':
                partes.append('(...)')
            elif c['kind'] == 'article' and c.get('label'):
                partes.append(c['label'])
            elif c.get('blocks'):
                t = ' '.join(b.get('text', '') for b in c['blocks'])
                partes.append(((c.get('label') or '') + ' ' + t).strip())
            anda(c.get('children'))
    anda(alt.get('children'))
    return ' '.join(partes)


def gerar(doc, catalogo):
    """Devolve (texto Turtle, resumo). Só entra no grafo o que o LexJson sustenta. Nada é estimado."""
    ident = doc['document']['metadata']['identification']
    urn_origem = ident['urn']
    so = _sigla(urn_origem)
    criacao = [e.get('date') for e in doc['document']['metadata'].get('lifeCycle') or [] if e.get('kind') == 'creation']
    conferencia = _conferencia(doc)
    normas = {so: urn_origem}
    artigos = {}
    relacoes = []
    fora = []

    epigrafe = ((doc['document']['norm'].get('initialPart') or {}).get('epigraph') or {}).get('text') or so

    def percorre(nos, artigo):
        for n in nos or []:
            art = (n['id'], n.get('label') or n['id']) if n['kind'] == 'article' else artigo
            for alt in [c for c in n.get('children') or [] if c['kind'] == 'alteration']:
                rems = _remissoes(n)
                urns = []
                for r in rems:
                    u = catalogo.get(_pagina(r['href']))
                    if u and u not in urns:
                        urns.append(u)
                href_txt = '; '.join(r['href'] for r in rems) or 'nenhuma remissão'
                if len(urns) != 1:
                    fora.append({'bloco': alt['id'], 'causa': 'citação incompleta',
                                 'motivo': 'A remissão (%s) não tem correspondência única no catálogo, e a URN da norma alterada não pode ser derivada.' % href_txt})
                    continue
                sa = _sigla(urns[0])
                normas[sa] = urns[0]
                alvos = []
                for rel, folha in _folhas_alteradas(alt, alt['id'] + '_'):
                    if not rel.startswith('art'):
                        fora.append({'bloco': alt['id'], 'causa': 'alvo não resolvido',
                                     'motivo': 'O identificador %s não inclui o artigo da norma alterada.' % folha['id']})
                        continue
                    a_alvo = rel.split('_')[0]
                    if a_alvo not in alvos:
                        alvos.append(a_alvo)
                for a_alvo in alvos:
                    artigos[sa + '_' + a_alvo] = (a_alvo, sa)
                    artigos[so + '_' + art[0]] = (art[0], so)
                    relacoes.append({'origem': so + '_' + art[0], 'destino': sa + '_' + a_alvo, 'bloco': alt['id'],
                                     'href': href_txt, 'urn': urns[0], 'citado': _texto_citado(alt),
                                     'rotulo_origem': art[1]})
            percorre(n.get('children'), art)

    percorre((doc['document']['norm'].get('articulation') or {}).get('children'), None)

    L = [PREFIXOS]
    L.append('# Gerado por lexjson/camada_semantica.py a partir de um LexJson. Só entra no grafo o que o arquivo sustenta.')
    L.append('# Caso sintético: normas, números, datas e textos inventados. Licença: CC BY 4.0. https://creativecommons.org/licenses/by/4.0/\n')
    L.append('# ============================================================ NORMAS')
    for sigla, urn in sorted(normas.items()):
        especie = urn.split(':')[4]
        data = urn.split(':')[5].split(';')[0]
        if sigla == so:
            pend = ('O LexJson registra só a criação (%s). A data de publicação e o início de vigência não constam '
                    'do arquivo, e nenhuma data é estimada.' % (', '.join(criacao) or 'sem data'))
        else:
            pend = ('Norma conhecida só pela URN, obtida pelo catálogo. A data de publicação e o início de vigência '
                    'não constam do LexJson da norma alteradora, e nenhuma data é estimada.')
        L.append('lj:%s a %s ; olb:urn %s ;\n    olb:rotulo %s ;\n    olb:dataEpigrafe "%s"^^xsd:date ;\n    olb:pendenciaData %s .' % (
            sigla, ESPECIE.get(especie, 'olb:Norma'), _lit(urn),
            _lit(epigrafe + ' (lida do LexJson)' if sigla == so else 'Norma alterada, identificada pela URN ' + urn),
            data, _lit(pend)))
    L.append('\n# ============================================================ ARTIGOS (o texto fica no caput, que exigiria versão com data)')
    for iri, (frag, sigla) in sorted(artigos.items()):
        L.append('lj:%s a olb:Artigo ; olb:idFragmento %s ; olb:temPaiImediato lj:%s .' % (iri, _lit(frag), sigla))
    L.append('\n# ============================================================ COMANDOS E RELAÇÕES')
    for k, r in enumerate(relacoes, 1):
        L.append(
            'lj:C%d a olb:ComandoAlteracao ; olb:enunciadoEm lj:%s ; olb:alvo lj:%s ;\n'
            '    olb:verbo olbv:daNovaRedacao ; olb:estado olbv:cmdPendente ; olb:causaPendencia olbv:causaTextoAnteriorAusente ;\n'
            '    olb:textoCitado %s ;\n    olb:motivoPendencia %s .' % (
                k, r['origem'], r['destino'], _lit(r['citado']),
                _lit('O LexJson da norma alteradora traz o novo texto, mas não o texto anterior do alvo. Nenhuma versão é gerada até a carga do texto oficial.')))
        L.append(
            'lj:R%d a olb:RelacaoNormativa ; olb:origem lj:%s ; olb:destino lj:%s ;\n'
            '    olb:tipoRelacao olbv:altera ; olb:camadaOrigem olbv:camadaDeclarada ; olb:estado olbv:pendente ;\n'
            '    olb:derivadaDe lj:C%d ;\n    olb:pendenciaData %s ;\n    olb:fundamentoLegal %s ;\n    olb:evidencia %s .' % (
                k, r['origem'], r['destino'], k,
                _lit('O início de efeito depende da vigência da norma alteradora, que não consta do LexJson. Nenhuma data é estimada.'),
                _lit('Comando expresso na %s, %s (bloco %s do LexJson)' % (epigrafe, r['rotulo_origem'], r['bloco'])),
                _lit('LexJson: remissão %s, convertida pelo catálogo em %s; %s.' % (r['href'], r['urn'], conferencia))))
    if fora:
        L.append('\n# ============================================================ FORA DO GRAFO (sem alvo, nada é fabricado)')
        for f in fora:
            L.append('# bloco %s: %s. %s' % (f['bloco'], f['causa'], f['motivo']))
    resumo = {'relacoes_pendentes': len(relacoes), 'fora_do_grafo': fora, 'normas': sorted(normas), 'conferencia': conferencia}
    return '\n'.join(L) + '\n', resumo


if __name__ == '__main__':
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(2)
    d = json.load(open(sys.argv[1], encoding='utf-8'))
    c = json.load(open(sys.argv[2], encoding='utf-8'))
    ttl, resumo = gerar(d, c)
    open(sys.argv[3], 'w', encoding='utf-8').write(ttl)
    print(json.dumps(resumo, ensure_ascii=False, indent=1))
