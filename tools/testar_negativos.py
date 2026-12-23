# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Executa, um a um, os blocos de teste negativo e confere, para cada bloco: (1) a regra anunciada dispara, (2) no nó em foco do próprio bloco,
(3) com a severidade efetiva da regra em shapes.ttl (e o comentário '(aviso)', quando existir, deve concordar com ela), e (4) as regras marcadas com 'sem Rxx' NÃO disparam.
Cada bloco é executado isolado, sem depender de outros blocos. Exige que as 93 regras de shapes.ttl tenham ao menos um bloco. Sem expressão regular.
Arquivos: docs/testes-negativos.ttl (T01...) e docs/testes-hierarquia-infralegal.ttl (HT1...), este com docs/hierarquia-infralegal.ttl como contexto.
Uso: python3 tools/testar_negativos.py [saida.json]"""
import json, os, sys
from rdflib import Graph, SH
from pyshacl import validate
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(RAIZ, 'docs')
ARQUIVOS = (('testes-negativos.ttl', 'T', []), ('testes-hierarquia-infralegal.ttl', 'HT', ['hierarquia-infralegal.ttl']))
sh = Graph().parse(os.path.join(D, 'shapes.ttl'))
ESP = json.load(open(os.path.join(D, "testes-negativos-esperados.json"), encoding="utf-8"))["casos"] if os.path.exists(os.path.join(D, "testes-negativos-esperados.json")) else {}
GERAR = '--gerar-esperados' in sys.argv
ctx = Graph()
for f in ('olb.ttl', 'vocab.ttl', 'olb-externos.ttl'): ctx.parse(os.path.join(D, f))
def severidade_efetiva():
    ef = {}
    for no, msg in sh.subject_objects(SH.message):
        rid = str(msg).split('.')[0].strip(); sv = sh.value(no, SH.severity)
        if sv is None:
            for pai in sh.subjects(None, no): sv = sh.value(pai, SH.severity) or sv
        ef[rid] = str(sv).rsplit('#', 1)[1] if sv is not None else 'Violation'
    return ef
SEV = severidade_efetiva()
def e_regra(t): return len(t) > 1 and t[0] == 'R' and t[1:].isdigit()
def id_bloco(l, pref):
    if not l.startswith('#'): return None
    partes = [p.strip() for p in l.lstrip('# ').split(' · ')]
    for i, p in enumerate(partes):
        q = p.split(' ')[-1]
        if q.startswith(pref) and q[len(pref):].isdigit() and i + 1 < len(partes):
            toks = partes[i + 1].replace('(', ' ').replace(')', ' ').replace(',', ' ').split()
            esp, proib, aviso, sem = [], [], '(aviso)' in ' · '.join(partes[i + 1:]), False
            for t in toks:
                if t == 'sem': sem = True
                elif e_regra(t): (proib if sem else esp).append(t)
            if esp or proib: return q, esp, proib, aviso
    return None
def disparos(ttl, extras):
    g = Graph().parse(data=ttl, format='turtle')
    for t in ctx: g.add(t)
    for e in extras:
        for t in Graph().parse(os.path.join(D, e)): g.add(t)
    _, rg, _ = validate(g, shacl_graph=sh, ont_graph=ctx, inference='none', advanced=True, allow_warnings=False, meta_shacl=False)
    out = []
    for r in rg.subjects(SH.resultMessage, None):
        n = str(rg.value(r, SH.resultMessage)).split('.')[0].strip()
        out.append((n, str(rg.value(r, SH.focusNode)), str(rg.value(r, SH.resultSeverity)).rsplit('#', 1)[1]))
    return out
res, cobertas, ESPERADOS_NOVOS = [], set(), {}
for arq, pref, extras in ARQUIVOS:
    linhas = open(os.path.join(D, arq), encoding='utf-8').read().splitlines()
    marcas = [(i, id_bloco(l, pref)) for i, l in enumerate(linhas) if id_bloco(l, pref)]
    base = '\n'.join(linhas[:marcas[0][0]])
    # Fixtures de seção: linhas após um cabeçalho '# ====' e antes do próximo marcador de bloco pertencem à seção, não ao bloco anterior.
    # Entram em todo bloco da mesma seção e das seções seguintes, nunca como parte do bloco que as precede.
    cab = [i for i, l in enumerate(linhas) if l.startswith('# ====')]
    fixtures = []
    for k, (i, (tid, esp, proib, aviso)) in enumerate(marcas):
        fim = marcas[k + 1][0] if k + 1 < len(marcas) else len(linhas)
        corte = [c for c in cab if i < c < fim]
        if corte: fim_bloco = corte[0]; fixtures.append('\n'.join(linhas[corte[0]:fim]))
        else: fim_bloco = fim
        bloco = linhas[i:fim_bloco]
        sujeitos = set()
        for l in bloco:
            if not l.startswith('#') and ':' in l.split(' ')[0] and ' ' in l: sujeitos.add(l.split(' ')[0].split(':', 1)[1])
        d = disparos(base + '\n' + '\n'.join(fixtures) + '\n' + '\n'.join(bloco), extras)
        falhas = []; achados = []
        for r in esp:
            sev = SEV.get(r, 'Violation')
            if aviso and sev != 'Warning': falhas.append('comentário diz aviso, mas %s é %s em shapes.ttl' % (r, sev))
            for n, f, s_ in d:
                if n == r and f.rsplit('#', 1)[1] in sujeitos: achados.append({'regra': n, 'no_em_foco': f, 'severidade': s_})
            if not any(x['regra'] == r for x in achados): falhas.append('%s não disparou em nó do bloco' % r)
            else: cobertas.add(r)
        if GERAR: ESPERADOS_NOVOS[tid] = [{'regra': x['regra'], 'no_em_foco': x['no_em_foco'], 'severidade': x['severidade']} for x in achados]
        else:
            decl = ESP.get(tid)
            if decl is None: falhas.append('bloco sem valores esperados explícitos em testes-negativos-esperados.json')
            else:
                chave = lambda l: sorted((x['regra'], x['no_em_foco'], x['severidade']) for x in l)
                if chave(decl) != chave(achados): falhas.append('esperado %s, encontrado %s' % (chave(decl), chave(achados)))
        for r in proib:
            if any(n == r for n, _, _ in d): falhas.append('%s disparou, mas era proibida neste bloco' % r)
        res.append({'arquivo': arq, 'bloco': tid, 'esperadas': esp, 'proibidas': proib, 'esperado_declarado': ESP.get(tid), 'encontrado': achados, 'ok': not falhas, 'falhas': falhas})
declaradas = set()
for parte in open(os.path.join(D, 'shapes.ttl'), encoding='utf-8').read().split('sh:message "')[1:]:
    t = parte.split('.')[0]
    if e_regra(t): declaradas.add(t)
sem_teste = sorted(declaradas - cobertas)
for r in res: print('%-5s %-5s esperadas=%s%s%s' % ('ok' if r['ok'] else 'FALHA', r['bloco'], ','.join(r['esperadas']), (' sem ' + ','.join(r['proibidas'])) if r['proibidas'] else '', '' if r['ok'] else ' · ' + '; '.join(r['falhas'])))
print('\n%d blocos, %d com falha. Regras declaradas: %d. Cobertas: %d. Sem teste negativo: %s' % (len(res), sum(1 for r in res if not r['ok']), len(declaradas), len(cobertas & declaradas), sem_teste or 'nenhuma'))
if GERAR:
    json.dump({'nota': 'Valores esperados gerados do comportamento observado (preencher a origem e a revisão antes de usar). O executor NÃO os deriva de shapes.ttl na verificação.', 'casos': ESPERADOS_NOVOS}, open(os.path.join(D, 'testes-negativos-esperados.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); sys.exit(0)
saida = [a for a in sys.argv[1:] if not a.startswith('--')]
if saida: json.dump(res, open(saida[0], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.exit(1 if (sem_teste or any(not r['ok'] for r in res)) else 0)
