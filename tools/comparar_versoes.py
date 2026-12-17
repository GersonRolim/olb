# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Comparação semântica RDF entre uma versão anterior (revisão do Git) e a árvore de trabalho, arquivo Turtle a arquivo Turtle.
Compara grafos por isomorfismo (nós em branco canonizados), classifica cada diferença (tripla adicionada, removida, valor alterado,
declaração, axioma) e exige que TODA diferença esteja coberta por uma entrada de tools/diferencas-autorizadas.json (justificativa, autorização, impacto inferencial).
Os valores autorizados são termos RDF completos (forma N3: natureza, valor, tipo de dado e idioma).
Critério de aceite: 100% das triplas não afetadas preservadas e 100% das diferenças justificadas e rastreáveis. Saída em Markdown. Sem expressão regular.
Uso: python3 tools/comparar_versoes.py REVISAO_ANTERIOR [--md ARQUIVO.md]"""
import hashlib, json, os, subprocess, sys
from rdflib import Graph, URIRef, RDF, RDFS, OWL
from rdflib.compare import to_isomorphic, graph_diff
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, 'docs')
rev = sys.argv[1]
md = sys.argv[sys.argv.index('--md') + 1] if '--md' in sys.argv else None
reg = json.load(open(os.path.join(RAIZ, 'tools', 'diferencas-autorizadas.json'), encoding='utf-8'))
def git(*a):
    return subprocess.run(['git', '-C', RAIZ] + list(a), capture_output=True)
def falha(msg):
    print('ERRO DE EXECUCAO: ' + msg); sys.exit(2)
if git('rev-parse', '--verify', '--quiet', rev + '^{commit}').returncode:
    falha('revisão anterior inexistente ou ilegível no Git: %s' % rev)
_ls = git('ls-tree', '--name-only', rev, 'docs/')
if _ls.returncode: falha('não foi possível listar docs/ na revisão %s' % rev)
ANTIGOS = sorted(os.path.basename(x) for x in _ls.stdout.decode('utf-8').split('\n') if x.endswith('.ttl'))
def antigo(n):
    if n not in ANTIGOS: return None
    r = git('show', '%s:docs/%s' % (rev, n))
    if r.returncode: falha('arquivo existe na revisão mas não pôde ser lido: %s' % n)
    return r.stdout
def grafo(dados):
    g = Graph(); g.parse(data=dados, format='turtle'); return g
AXIOMAS = {RDFS.subClassOf, RDFS.subPropertyOf, RDFS.domain, RDFS.range, OWL.equivalentClass, OWL.disjointWith, OWL.inverseOf, OWL.imports, OWL.unionOf, OWL.intersectionOf, OWL.onProperty, OWL.someValuesFrom, OWL.allValuesFrom}
def tipo(t, par):
    s, p, o = t
    if par == 'valor-alterado': return 'valor alterado'
    if p == RDF.type and isinstance(o, URIRef) and str(o).startswith(str(OWL)): return 'declaração'
    if p in AXIOMAS: return 'axioma'
    return 'tripla'
def cur(x): return str(x).replace('https://w3id.org/olb/', '').replace('http://www.w3.org/2002/07/owl#', 'owl:').replace('http://www.w3.org/2000/01/rdf-schema#', 'rdfs:')[:110]
def coberta(arq, t, nat, sinal=''):
    for e in reg['entradas']:
        if e['arquivo'] != arq or e['natureza'] != nat: continue
        if e.get('sujeito', '*') not in ('*', str(t[0])) or e.get('predicado', '*') not in ('*', str(t[1])): continue
        if nat == 'valor alterado':
            esperado = e.get('valor_anterior') if sinal == '-' else e.get('valor_posterior')
            if esperado is None or t[2].n3() != esperado: continue
        else:
            if e.get('objeto_igual') is None or t[2].n3() != e['objeto_igual']: continue
        return e
    return None
L = ['# Diferenças semânticas: %s para a árvore de trabalho' % rev, '']
nao = 0; total = 0; preservadas = 0; usadas = set()
NOVOS = sorted(n for n in os.listdir(D) if n.endswith('.ttl'))
arquivos = sorted(set(NOVOS) | set(ANTIGOS))
secoes = []
for n in arquivos:
    ant = antigo(n)
    if n not in NOVOS:
        e = [x for x in reg['entradas'] if x['arquivo'] == n and x['natureza'] == 'arquivo removido']
        secoes.append('### %s\n\nArquivo REMOVIDO da árvore de trabalho. %s\n' % (n, ('Justificativa: ' + e[0]['justificativa']) if e else '**REMOÇÃO SEM JUSTIFICATIVA REGISTRADA.**'))
        total += 1
        if e: usadas.add(id(e[0]))
        else: nao += 1
        continue
    bruto = open(os.path.join(D, n), 'rb').read(); novo = grafo(bruto)
    if ant is None:
        e = [x for x in reg['entradas'] if x['arquivo'] == n and x['natureza'] == 'arquivo novo']
        if e and e[0].get('sha256') != hashlib.sha256(bruto).hexdigest(): e = []
        secoes.append('### %s\n\nArquivo novo (%d triplas). %s\n' % (n, len(novo), ('Justificativa: ' + e[0]['justificativa'] + ' Impacto inferencial: ' + e[0]['impacto']) if e else '**SEM JUSTIFICATIVA REGISTRADA, OU SHA-256 DIFERENTE DO APROVADO.**'))
        total += 1
        if e: usadas.add(id(e[0]))
        else: nao += 1
        continue
    a = grafo(ant); ia, ib = to_isomorphic(a), to_isomorphic(novo)
    comum, so_a, so_b = graph_diff(ia, ib)
    preservadas += len(comum)
    pares = {(s, p) for s, p, o in so_a} & {(s, p) for s, p, o in so_b}
    linhas = []
    for nat, g, sinal in (('removida', so_a, '-'), ('adicionada', so_b, '+')):
        for t in sorted(g):
            par = 'valor-alterado' if (t[0], t[1]) in pares else ''
            natur = nat if not par else 'valor alterado'
            e = coberta(n, t, natur, sinal); total += 1
            if e: usadas.add(id(e))
            else: nao += 1
            linhas.append('- `%s` %s %s · %s · %s' % (sinal, cur(t[0]), cur(t[1]), cur(t[2]), ('%s. Justificativa: %s Impacto inferencial: %s' % (tipo(t, par), e['justificativa'], e['impacto'])) if e else '**SEM JUSTIFICATIVA REGISTRADA**'))
    if linhas or True:
        secoes.append('### %s\n\nTriplas preservadas: %d. Removidas: %d. Adicionadas: %d.\n\n%s\n' % (n, len(comum), len(so_a), len(so_b), '\n'.join(linhas) if linhas else 'Sem diferenças.'))
L.append('Revisão anterior: `%s`. Arquivos Turtle comparados: %d. Triplas preservadas (soma): %d. Diferenças: %d, das quais **sem justificativa: %d**.' % (rev, len(arquivos), preservadas, total, nao))
L.append('')
L += secoes
inuteis = [e for e in reg['entradas'] if id(e) not in usadas]
if inuteis: L += ['', '**Entradas do registro sem diferença correspondente: %d** (remova ou corrija).' % len(inuteis)] + ['- %s %s %s' % (e['arquivo'], e['natureza'], e.get('sujeito', '*')) for e in inuteis]
texto = '\n'.join(L) + '\n'
if md: open(md, 'w', encoding='utf-8', newline='\n').write(texto)
print(texto if not md else 'relatório gravado em %s' % md)
print('RESULTADO: %d diferenças, %d sem justificativa, %d entradas sem uso' % (total, nao, len(inuteis)))
sys.exit(1 if (nao or inuteis) else 0)
