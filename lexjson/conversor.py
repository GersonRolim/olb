# OLB v2.0.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Conversores entre o LexJson e o XML do LexML, nos dois sentidos. Sem expressão regular.

O LexJson é o formato em JSON da Secretaria Especial para Assuntos Jurídicos (SAJ), da Casa Civil da
Presidência da República. O mérito do formato é da SAJ. Estes conversores são da obra, escritos a partir
dos exemplos consultados (esquema 1.0), e não são oficiais.

ida:   LexJson -> XML do LexML (esquema 4.1.0, perfil rígido)
volta: XML do LexML -> LexJson

O que o XML do LexML tem vaga padrão para guardar vai para a vaga padrão: estrutura, rótulos, texto,
remissões, negrito, itálico e sobrescrito, aspas e nota de alteração, situação do dispositivo, ciclo de vida,
notas, partes inicial e final. O que o LexML não tem onde guardar (por exemplo, o bloco de conversão com a
conferência de legística, o idioma, os anexos embutidos, os demais campos de identificação e a tabela dentro
de dispositivo, que o perfil rígido não admite) vai para o MetadadoProprietario, na fonte
urn:olb:lexjson, quando o modo proprietário está ligado (padrão). Com ele, a volta reconstrói o LexJson
original campo por campo. Sem ele, a volta reconstrói só o que o LexML guarda, e o relatório diz o que faltou.

O conversor não inventa informação. A URN da norma alterada não está no bloco de alteração do LexJson
(nos exemplos consultados, a remissão aponta para a página da norma no Portal da Legislação). Por isso a
ida não preenche o atributo xml:base da Alteracao. A URN de destino é derivada na camada semântica
(camada_semantica.py), como fato com estado e evidência.

Uso:
  python3 conversor.py ida   entrada.json saida.xml [--sem-proprietario]
  python3 conversor.py volta entrada.xml  saida.json
"""
import json
import sys
from lxml import etree

NS = 'http://www.lexml.gov.br/1.0'
XL = 'http://www.w3.org/1999/xlink'
NS_PROP = 'urn:olb:lexjson'
FONTE_PROP = 'urn:olb:lexjson'

HIER = {'part': 'Parte', 'book': 'Livro', 'title': 'Titulo', 'subtitle': 'Subtitulo', 'chapter': 'Capitulo',
        'section': 'Secao', 'subsection': 'Subsecao'}
DISP = {'paragraph': 'Paragrafo', 'inciso': 'Inciso', 'alinea': 'Alinea', 'item': 'Item', 'penalty': 'Pena'}
INLINE_IDA = {'strong': 'b', 'emphasis': 'i', 'superscript': 'sup'}
SITUACOES = ('revogado', 'superado', 'suspenso', 'vetado', 'omissis')

HIER_VOLTA = {v: k for k, v in HIER.items()}
DISP_VOLTA = {v: k for k, v in DISP.items()}
INLINE_VOLTA = {v: k for k, v in INLINE_IDA.items()}


def _q(tag):
    return '{%s}%s' % (NS, tag)


def _local(e):
    return etree.QName(e).localname


def _sub(pai, tag, **attrs):
    e = etree.SubElement(pai, _q(tag))
    for k, v in attrs.items():
        e.set(k, v)
    return e


# ====================================================================== volta: XML -> LexJson (blocos)
def _inline_do_xml(p):
    itens = []
    if p.text:
        itens.append({'kind': 'text', 'text': p.text})
    for c in p:
        t = _local(c)
        if t == 'Remissao':
            itens.append({'kind': 'reference', 'text': c.text or '', 'href': c.get('{%s}href' % XL)})
        elif t in INLINE_VOLTA:
            itens.append({'kind': INLINE_VOLTA[t], 'text': c.text or ''})
        elif t == 'br':
            itens.append({'kind': 'text', 'text': '\n'})
        if c.tail:
            itens.append({'kind': 'text', 'text': c.tail})
    juntos = []
    for i in itens:
        if juntos and i['kind'] == 'text' and juntos[-1]['kind'] == 'text':
            juntos[-1] = {'kind': 'text', 'text': juntos[-1]['text'] + i['text']}
        else:
            juntos.append(i)
    return juntos


def bloco_do_xml(p):
    """Bloco de texto do LexJson reconstruído a partir de um elemento p do LexML."""
    itens = _inline_do_xml(p)
    texto = ''.join(i['text'] for i in itens)
    if all(i['kind'] == 'text' for i in itens):
        return {'text': texto}
    return {'text': texto, 'inline': itens}


# ====================================================================== ida: LexJson -> XML
class _Contexto:
    def __init__(self, proprietario):
        self.proprietario = proprietario
        self.extra = {'labels': {}, 'blocksRaw': {}, 'hostSynthetic': [], 'alterationBlocks': {}}
        self.relatorio = {'tabelas_em_dispositivo': 0, 'blocos_guardados_no_proprietario': 0,
                          'alteracoes_sem_urn_de_destino': 0, 'nao_mapeados': {}}

    def nao_mapeado(self, chave):
        r = self.relatorio['nao_mapeados']
        r[chave] = r.get(chave, 0) + 1


def _inline_para_xml(cx, p, itens):
    ultimo = None
    for it in itens:
        k = it.get('kind')
        if k == 'text':
            if ultimo is None:
                p.text = (p.text or '') + it.get('text', '')
            else:
                ultimo.tail = (ultimo.tail or '') + it.get('text', '')
        elif k == 'reference':
            ultimo = _sub(p, 'Remissao')
            ultimo.set('{%s}href' % XL, it.get('href') or '')
            ultimo.text = it.get('text', '')
        elif k in INLINE_IDA:
            ultimo = _sub(p, INLINE_IDA[k])
            ultimo.text = it.get('text', '')
        else:
            cx.nao_mapeado('inline:' + str(k))


def _texto_celula(c):
    if c.get('inline'):
        return ''.join(i.get('text', '') for i in c['inline'])
    return c.get('text', '')


def _tabela_como_texto(p, b):
    """O perfil rígido não admite tabela dentro de dispositivo. A tabela vai como texto, uma linha por linha."""
    linhas = []
    if b.get('caption'):
        linhas.append(b['caption'].get('text', ''))
    for r in (b.get('head') or []) + (b.get('body') or []):
        linhas.append(' | '.join(_texto_celula(c) for c in r.get('cells') or []))
    for i, linha in enumerate(linhas):
        if i == 0:
            p.text = linha
        else:
            br = _sub(p, 'br')
            br.tail = linha


def _bloco_para_xml(cx, pai, b, chave):
    p = _sub(pai, 'p')
    if b.get('kind') == 'table':
        cx.relatorio['tabelas_em_dispositivo'] += 1
        _tabela_como_texto(p, b)
    elif b.get('inline'):
        _inline_para_xml(cx, p, b['inline'])
    else:
        p.text = b.get('text', '')
    if cx.proprietario and bloco_do_xml(p) != b:
        cx.extra['blocksRaw'][chave] = b
        cx.relatorio['blocos_guardados_no_proprietario'] += 1


def _blocos(cx, e, n):
    for i, b in enumerate(n.get('blocks') or []):
        _bloco_para_xml(cx, e, b, '%s#%d' % (n['id'], i))


def _atributos(e, n):
    q = n.get('quote')
    if q:
        if q.get('opens'):
            e.set('abreAspas', 's')
        if q.get('closes'):
            e.set('fechaAspas', 's')
        if q.get('amendmentNote'):
            e.set('notaAlteracao', q['amendmentNote'])
    if n.get('status') in SITUACOES:
        e.set('situacao', n['status'])


def _no(cx, pai, n):
    k = n['kind']
    if k in HIER or k == 'group':
        if k == 'group':
            e = _sub(pai, 'AgrupamentoHierarquico', id=n['id'], nome=n.get('kindName') or '')
        else:
            e = _sub(pai, HIER[k], id=n['id'])
        _atributos(e, n)
        if n.get('label'):
            _sub(e, 'Rotulo').text = n['label']
        if n.get('name'):
            _sub(e, 'NomeAgrupador').text = n['name']
        _blocos(cx, e, n)
        for c in n.get('children') or []:
            _no(cx, e, c)
    elif k == 'article':
        e = _sub(pai, 'Artigo', id=n['id'])
        _atributos(e, n)
        _sub(e, 'Rotulo').text = n.get('label') or ''
        for c in n.get('children') or []:
            _no(cx, e, c)
    elif k == 'caput':
        e = _sub(pai, 'Caput', id=n['id'])
        _atributos(e, n)
        _blocos(cx, e, n)
        if n.get('label'):
            cx.extra['labels'][n['id']] = n['label']
        for c in n.get('children') or []:
            _no(cx, e, c)
    elif k in DISP:
        e = _sub(pai, DISP[k], id=n['id'])
        _atributos(e, n)
        if n.get('label'):
            if k != 'penalty':
                _sub(e, 'Rotulo').text = n['label']
            else:
                cx.extra['labels'][n['id']] = n['label']
        _blocos(cx, e, n)
        for c in n.get('children') or []:
            _no(cx, e, c)
    elif k == 'alteration':
        cx.relatorio['alteracoes_sem_urn_de_destino'] += 1
        ps = pai.findall(_q('p'))
        if ps:
            hospedeiro = ps[-1]
        else:
            hospedeiro = _sub(pai, 'p')
            cx.extra['hostSynthetic'].append(pai.get('id'))
        e = _sub(hospedeiro, 'Alteracao', id=n['id'])
        if n.get('label'):
            cx.extra['labels'][n['id']] = n['label']
        if n.get('blocks'):
            cx.extra['alterationBlocks'][n['id']] = n['blocks']
        for c in n.get('children') or []:
            _no(cx, e, c)
    elif k == 'omissis':
        _sub(pai, 'Omissis', id=n['id'])
        if n.get('label') and n['label'] != '...':
            cx.extra['labels'][n['id']] = n['label']
    else:
        cx.nao_mapeado('no:' + str(k))


def lexjson_para_lexml(doc, proprietario=True):
    """Converte um documento LexJson (dict) em XML do LexML. Devolve (bytes do XML, relatório)."""
    cx = _Contexto(proprietario)
    d = doc['document']
    md = d['metadata']
    nm = d['norm']
    raiz = etree.Element(_q('LexML'), nsmap={None: NS, 'xlink': XL})
    meta = _sub(raiz, 'Metadado')
    _sub(meta, 'Identificacao', URN=md['identification']['urn'])
    ciclo = md.get('lifeCycle') or []
    if ciclo:
        cv = _sub(meta, 'CicloDeVida')
        for i, ev in enumerate(ciclo, 1):
            e = _sub(cv, 'Evento', id=ev.get('id') or 'evento%d' % i, data=ev.get('date', ''))
            if ev.get('kind') == 'creation':
                _sub(e, 'Criacao')
            else:
                cx.nao_mapeado('evento:' + str(ev.get('kind')))
    notas = md.get('notes') or []
    if notas:
        ns = _sub(meta, 'Notas')
        for i, t in enumerate(notas, 1):
            _sub(_sub(ns, 'Nota', id='nota%d' % i), 'p').text = t
    norma = _sub(raiz, 'Norma')
    ip = nm.get('initialPart') or {}
    pi = _sub(norma, 'ParteInicial')
    if ip.get('epigraph'):
        _sub(pi, 'Epigrafe', id='epigrafe').text = ip['epigraph']['text']
    if ip.get('summary'):
        _sub(pi, 'Ementa', id='ementa').text = ip['summary']['text']
    if ip.get('preamble'):
        _sub(_sub(pi, 'Preambulo', id='preambulo'), 'p').text = ip['preamble']['text']
    art = _sub(norma, 'Articulacao')
    for c in (nm.get('articulation') or {}).get('children') or []:
        _no(cx, art, c)
    fp = nm.get('finalPart') or {}
    if fp:
        pf = _sub(norma, 'ParteFinal')
        if fp.get('locationDate'):
            _sub(_sub(pf, 'LocalDataFecho'), 'p').text = fp['locationDate']['text']
        for s in fp.get('signatures') or []:
            _sub(_sub(pf, 'AssinaturaTexto'), 'p').text = s
    if proprietario:
        extra = dict(cx.extra)
        extra['schemaVersion'] = doc.get('schemaVersion')
        extra['identification'] = md['identification']
        for k in ('annexes', 'historicalArticulation', 'language'):
            if k in nm:
                extra[k] = nm[k]
        if 'conversion' in doc:
            extra['conversion'] = doc['conversion']
        if 'notes' in md:
            extra['notesRaw'] = md['notes']
        mp = etree.SubElement(meta, _q('MetadadoProprietario'))
        mp.set('fonte', FONTE_PROP)
        x = etree.SubElement(mp, '{%s}LexJson' % NS_PROP, nsmap={'lj': NS_PROP})
        x.text = json.dumps(extra, ensure_ascii=False, sort_keys=True)
    else:
        for k, rotulo in (('annexes', 'anexos embutidos'), ('historicalArticulation', 'articulação histórica'),
                          ('language', 'idioma')):
            if nm.get(k):
                cx.nao_mapeado('sem vaga no LexML: ' + rotulo)
        if doc.get('conversion'):
            cx.nao_mapeado('sem vaga no LexML: bloco de conversão (avisos e legística)')
    return etree.tostring(raiz, encoding='utf-8', xml_declaration=True), cx.relatorio


# ====================================================================== volta: XML -> LexJson (estrutura)
def _so_hospeda(p):
    return not (p.text or '') and len(p) > 0 and all(_local(a) == 'Alteracao' and not (a.tail or '') for a in p)


def _conteudo(e, n, extra):
    blocos = []
    filhos = []
    guardados = extra.get('blocksRaw', {})
    hospedeiros = set(extra.get('hostSynthetic', []))
    usa_regra = 'hostSynthetic' not in extra
    ps = [c for c in e if _local(c) == 'p']
    for c in e:
        t = _local(c)
        if t == 'p':
            sintetico = _so_hospeda(c) if usa_regra else (c is ps[-1] and n['id'] in hospedeiros)
            if not sintetico:
                chave = '%s#%d' % (n['id'], len(blocos))
                blocos.append(guardados[chave] if chave in guardados else bloco_do_xml(c))
            for a in c:
                if _local(a) == 'Alteracao':
                    filhos.append(_no_do_xml(a, extra))
        elif t in ('Rotulo', 'NomeAgrupador'):
            pass
        else:
            r = _no_do_xml(c, extra)
            if r:
                filhos.append(r)
    if blocos:
        n['blocks'] = blocos
    if filhos:
        n['children'] = filhos


def _no_do_xml(e, extra):
    t = _local(e)
    i = e.get('id')
    rotulos = extra.get('labels', {})
    rot = e.find(_q('Rotulo'))
    nome = e.find(_q('NomeAgrupador'))
    if t in HIER_VOLTA or t == 'AgrupamentoHierarquico':
        n = {'kind': HIER_VOLTA.get(t, 'group'), 'id': i, 'label': rot.text if rot is not None else ''}
        if t == 'AgrupamentoHierarquico':
            n['kindName'] = e.get('nome')
        if nome is not None:
            n['name'] = nome.text
    elif t == 'Artigo':
        n = {'kind': 'article', 'id': i, 'label': rot.text if rot is not None else ''}
    elif t == 'Caput':
        n = {'kind': 'caput', 'id': i, 'label': rotulos.get(i, '')}
    elif t in DISP_VOLTA:
        n = {'kind': DISP_VOLTA[t], 'id': i, 'label': rot.text if rot is not None else rotulos.get(i, '')}
    elif t == 'Alteracao':
        n = {'kind': 'alteration', 'id': i, 'label': rotulos.get(i, '')}
    elif t == 'Omissis':
        return {'kind': 'omissis', 'id': i, 'label': rotulos.get(i, '...')}
    else:
        return None
    q = {}
    if e.get('abreAspas') == 's':
        q['opens'] = True
    if e.get('fechaAspas') == 's':
        q['closes'] = True
    if e.get('notaAlteracao'):
        q['amendmentNote'] = e.get('notaAlteracao')
    if q:
        n['quote'] = q
    if e.get('situacao'):
        n['status'] = e.get('situacao')
    _conteudo(e, n, extra)
    if t == 'Alteracao' and i in extra.get('alterationBlocks', {}):
        n['blocks'] = extra['alterationBlocks'][i]
    return n


def _partes_da_urn(urn):
    p = urn.split(':')
    r = {'urn': urn}
    if len(p) >= 6:
        r['authority'] = p[3]
        r['species'] = p[4]
        dn = ':'.join(p[5:]).split(';', 1)
        r['date'] = dn[0]
        r['year'] = dn[0].split('-')[0]
        if len(dn) > 1:
            r['number'] = dn[1]
    return r


def lexml_para_lexjson(xml_bytes):
    """Converte XML do LexML em LexJson (dict)."""
    raiz = etree.fromstring(xml_bytes)
    meta = raiz.find(_q('Metadado'))
    norma = raiz.find(_q('Norma'))
    extra = {}
    mp = meta.find(_q('MetadadoProprietario'))
    if mp is not None and mp.get('fonte') == FONTE_PROP and len(mp) and mp[0].text:
        extra = json.loads(mp[0].text)
    urn = meta.find(_q('Identificacao')).get('URN')
    md = {'identification': extra.get('identification') or _partes_da_urn(urn)}
    cv = meta.find(_q('CicloDeVida'))
    if cv is not None:
        md['lifeCycle'] = [{'id': ev.get('id'), 'date': ev.get('data'),
                            'kind': 'creation' if ev.find(_q('Criacao')) is not None else 'outro'} for ev in cv]
    nt = meta.find(_q('Notas'))
    if 'notesRaw' in extra:
        md['notes'] = extra['notesRaw']
    elif nt is not None:
        md['notes'] = [''.join(n.itertext()) for n in nt]
    nm = {}
    pi = norma.find(_q('ParteInicial'))
    ip = {}
    if pi is not None:
        for tag, chave in (('Epigrafe', 'epigraph'), ('Ementa', 'summary'), ('Preambulo', 'preamble')):
            x = pi.find(_q(tag))
            if x is not None:
                ip[chave] = {'text': ''.join(x.itertext())}
    nm['initialPart'] = ip
    art = norma.find(_q('Articulacao'))
    if art is not None:
        nm['articulation'] = {'children': [c for c in (_no_do_xml(x, extra) for x in art) if c]}
    pf = norma.find(_q('ParteFinal'))
    if pf is not None:
        fp = {}
        ld = pf.find(_q('LocalDataFecho'))
        if ld is not None:
            fp['locationDate'] = {'text': ''.join(ld.itertext())}
        ass = [''.join(a.itertext()) for a in pf.findall(_q('AssinaturaTexto'))]
        if ass:
            fp['signatures'] = ass
        nm['finalPart'] = fp
    for k in ('annexes', 'historicalArticulation', 'language'):
        if k in extra:
            nm[k] = extra[k]
    saida = {'schemaVersion': extra.get('schemaVersion', '1.0'), 'document': {'metadata': md, 'norm': nm}}
    if 'conversion' in extra:
        saida['conversion'] = extra['conversion']
    return saida


def _principal(args):
    if len(args) < 3 or args[0] not in ('ida', 'volta'):
        print(__doc__)
        return 2
    if args[0] == 'ida':
        doc = json.load(open(args[1], encoding='utf-8'))
        xml, rel = lexjson_para_lexml(doc, proprietario='--sem-proprietario' not in args)
        open(args[2], 'wb').write(xml)
        print(json.dumps(rel, ensure_ascii=False, indent=1))
    else:
        doc = lexml_para_lexjson(open(args[1], 'rb').read())
        json.dump(doc, open(args[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(_principal(sys.argv[1:]))
