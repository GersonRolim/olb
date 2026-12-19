# Roteador de modelos da OLB v2.3.0 (em desenvolvimento) · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Caso sintético. Testes do roteador: sem rede externa e sem modelo. Servidores de teste locais fazem o papel do modelo local e da nuvem.
import os, sys, itertools, json
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from roteador.roteador import Roteador, carregar_politica
from roteador.classificador import classificar, contem_chave, contem_cpf
from roteador.executor import Executor, ParadaPorCota
from roteador.servidor_falso import ServidorFalso
from roteador.adaptadores import criar, AdaptadorOllama, AdaptadorGemini
from roteador.mascarador import mascarar, restaurar
from roteador.cache import CacheExato, CacheSimilaridade
from roteador.registro import RegistroEncadeado, verificar_cadeia, ler_arquivo
import tempfile
falhas = []
def t(nome, cond):
    print(('ok    ' if cond else 'FALHA ') + nome); (None if cond else falhas.append(nome))
CPF_OK, CPF_RUIM = '529.982.247-25', '529.982.247-24'
CHAVE_TESTE = 'AQ.' + 'x' * 50
# Passo 1: classe do dado
t('C1 CPF com dígitos verificadores corretos torna o dado pessoal', classificar('contribuinte %s consultou' % CPF_OK, 'publico')[0] == 'pessoal')
t('C2 número de 11 dígitos sem dígitos verificadores corretos não é CPF', not contem_cpf('protocolo %s' % CPF_RUIM))
t('C3 e-mail torna o dado pessoal', classificar('fale com maria@exemplo.org', 'publico')[0] == 'pessoal')
t('C4 sem declaração, o padrão é restrito (falha fechada)', classificar('texto comum')[0] == 'restrito')
t('C5 a classe declarada mais restritiva prevalece sobre a detectada', classificar('texto comum', 'restrito')[0] == 'restrito' and classificar('texto comum', 'publico')[0] == 'publico')
t('C6 chave de API é reconhecida pelos prefixos AIza e AQ., e prefixo curto não é', contem_chave(CHAVE_TESTE) and contem_chave('AIza' + 'y' * 40) and not contem_chave('AQ.A') and not contem_chave('texto comum'))
# Cinco passos
R = Roteador(); d = R.decidir('o que é um dispositivo legal', 'geral', 'publico')
t('P1 os cinco passos aparecem em ordem no registro da decisão', [p['passo'] for p in d['passos']] == [1, 2, 3, 4, 5])
dx = R.decidir('x', 'extracao', 'publico')
t('P2 dado público em extração, tudo no ar: escolhe o modelo local e deixa a nuvem como reserva', dx['escolhido'] == 'slm-local' and dx['reserva'] == ['nuvem-gemini'])
t('P3 dado público em extração, modelo local fora do ar: escolhe a nuvem', R.decidir('x', 'extracao', 'publico', {'slm-local': False})['escolhido'] == 'nuvem-gemini')
t('P4 dado restrito, modelo local fora do ar: sem rota, nunca a nuvem', R.decidir('x', 'extracao', 'restrito', {'slm-local': False})['sem_rota'] and R.decidir('x', 'extracao', 'restrito', {'slm-local': False})['motivo_sem_rota'] == 'disponibilidade')
t('P5 tarefa médica vai só ao modelo de domínio local, mesmo com dado público', R.decidir('x', 'medico_sintetico', 'publico')['escolhido'] == 'dominio-medico-local' and R.decidir('x', 'medico_sintetico', 'publico')['reserva'] == [])
t('P6 a qualidade não medida aparece no registro, sem inventar número', R.decidir('x', 'medico_sintetico', 'publico')['passos'][2]['qualidade']['dominio-medico-local'] == 'nao_medida')
t('P7 a política proíbe fallback pago e não continua local após parada', R.p['fallback_pago'] == 'proibido' and R.p['continuar_local_apos_parada'] is False)
# Qualidade medida (bateria real de 19 dez 2026) e mínimo da tarefa geral
dg = R.decidir('x', 'geral', 'publico')
t('Q1 dado público em tarefa geral: o local (0,167) fica abaixo do mínimo de 0,8 e a nuvem (1,00) é escolhida', dg['escolhido'] == 'nuvem-gemini' and dg['reserva'] == [] and dg['passos'][2]['qualidade']['slm-local'] == 0.167)
dr = R.decidir('x', 'geral', 'restrito')
t('Q2 dado restrito em tarefa geral: SEM ROTA por qualidade, e a nuvem não é usada (soberania acima da qualidade)', dr['sem_rota'] and dr['motivo_sem_rota'] == 'qualidade' and dr['escolhido'] is None)
t('Q3 dado pessoal em extração: o local atende (qualidade 1,00)', R.decidir('contribuinte %s' % CPF_OK, 'extracao')['escolhido'] == 'slm-local')
t('Q4 todo número de qualidade da política traz data e tamanho da amostra', all(m['medicao']['data'] and all(k in m['medicao']['amostra'] for k in m['qualidade']) for m in R.p['modelos'] if m['qualidade']))
t('Q5 o mínimo da tarefa geral é 0,8 e a decisão registra data, justificativa e consequência', R.p['qualidade_minima']['geral'] == 0.8 and all(k in R.p['qualidade_minima_decisao'] for k in ('data', 'justificativa', 'consequencia')))
t('Q6 sem rota por custódia: dado pessoal em tarefa que só a nuvem faz não existe, e o motivo aparece quando a lista esvazia no passo 2', Roteador({**R.p, 'modelos': [m for m in R.p['modelos'] if m['onde'] == 'nuvem_contratada']}).decidir('x', 'geral', 'pessoal')['motivo_sem_rota'] == 'custodia')
# Propriedade: dado restrito ou pessoal nunca chega à nuvem contratada, em todas as combinações
def violacoes(roteador):
    ids = [m['id'] for m in roteador.p['modelos']]; v = 0; total = 0
    textos = ['consulta sem dado pessoal', 'contribuinte %s' % CPF_OK, 'maria@exemplo.org']
    for decl, txt, tarefa in itertools.product(['restrito', 'pessoal', None], textos, ['geral', 'extracao', 'resumo', 'medico_sintetico']):
        for estado in itertools.product([True, False], repeat=len(ids)):
            d = roteador.decidir(txt, tarefa, decl, dict(zip(ids, estado))); total += 1
            usados = ([d['escolhido']] if d['escolhido'] else []) + d['reserva']
            if any(roteador.modelos[u]['onde'] == 'nuvem_contratada' for u in usados): v += 1
    return v, total
v, total = violacoes(R)
t('PR1 propriedade: dado restrito ou pessoal nunca vai à nuvem contratada (%d combinações)' % total, v == 0)
class RoteadorQuebrado(Roteador):
    def passo_custodia(self, classe, candidatos): return candidatos
vq, _ = violacoes(RoteadorQuebrado())
t('PR2 controle positivo: um roteador sem o passo de custódia viola a propriedade e o teste acusa (%d violações)' % vq, vq > 0)
publico_ok = all(Roteador().decidir('x', tarefa, 'publico')['escolhido'] for tarefa in ['geral', 'extracao', 'resumo', 'medico_sintetico'])
t('PR3 a restrição não bloqueia o dado público: toda tarefa pública encontra rota com tudo no ar', publico_ok)
# Servidores de teste: fim a fim
os.environ['GEMINI_API_KEY'] = 'chave-de-teste-nao-real'
with ServidorFalso('local') as loc, ServidorFalso('nuvem') as nuv:
    urls = {'slm-local': loc.url, 'dominio-medico-local': loc.url, 'nuvem-gemini': nuv.url}
    E = Executor(urls=urls)
    r = E.executar('o que é um dispositivo legal', 'extracao', 'publico')
    t('E1 dado público é atendido pelo modelo local e a nuvem não recebe nada', r['modelo_usado'] == 'slm-local' and len(loc.recebidos) == 1 and len(nuv.recebidos) == 0)
    t('E2 o uso de tokens e a latência são registrados', r['uso']['total_tokens'] > 0 and r['latencia_ms'] >= 0)
    loc.modo = 'fora'; r = E.executar('consulta pública', 'extracao', 'publico')
    t('E3 modelo local fora do ar, dado público: a reserva na nuvem atende', r['modelo_usado'] == 'nuvem-gemini' and len(nuv.recebidos) == 1 and r['tentativas'][0]['resultado'] == 'falha')
    antes = len(nuv.recebidos); r = E.executar('contribuinte %s' % CPF_OK, 'extracao', 'publico')
    t('E4 modelo local fora do ar, dado pessoal: nenhuma resposta e a nuvem não recebe nada', r['resposta'] is None and len(nuv.recebidos) == antes)
    vazou = [x for x in nuv.recebidos if CPF_OK in json.dumps(x['corpo'])]
    t('E5 nenhum pedido recebido pela nuvem contém o CPF', not vazou)
    loc.modo = 'ok'; loc.recebidos.clear(); nuv.recebidos.clear(); nuv.modo = 'cota'; loc.modo = 'fora'
    try: E.executar('consulta pública', 'geral', 'publico'); parou = False
    except ParadaPorCota: parou = True
    t('E6 cota esgotada (429): a execução PARA, com um único pedido à nuvem e sem repetir em laço', parou and len(nuv.recebidos) == 1)
    t('E7 depois da parada, a política não migra para opção paga nem outro provedor', E.eventos[-1]['resultado'] == 'parada' and E.r.p['fallback_pago'] == 'proibido')
    nuv.modo = 'ok'; nuv.recebidos.clear(); loc.modo = 'fora'; os.environ.pop('GEMINI_API_KEY')
    r = E.executar('consulta pública', 'geral', 'publico')
    t('E8 sem chave no ambiente, a nuvem é pulada, não é chamada e o registro diz chave ausente', r['resposta'] is None and len(nuv.recebidos) == 0 and any(x['resultado'] == 'chave_ausente' for x in r['tentativas']))
    os.environ['GEMINI_API_KEY'] = 'chave-de-teste-nao-real'
    try: E.executar('minha chave é ' + CHAVE_TESTE, 'geral', 'publico'); recusou = False
    except ValueError: recusou = True
    t('E9 texto que contém chave de API é recusado antes de qualquer chamada', recusou and len(nuv.recebidos) == 0)
    # Teto local preventivo
    relogio = [1000.0]; loc.modo = 'fora'; nuv.recebidos.clear()
    E2 = Executor(urls=urls, agora=lambda: relogio[0])
    for _ in range(12): E2.executar('consulta pública', 'geral', 'publico')
    try: E2.executar('consulta pública', 'geral', 'publico'); parou = False
    except ParadaPorCota as e: parou = 'teto local' in e.motivo
    t('E10 o teto local de 12 requisições por minuto para antes da 13ª, sem novo pedido à nuvem', parou and len(nuv.recebidos) == 12)

# Adaptadores
pm = {m['id']: m for m in R.p['modelos']}
co = criar(pm['slm-local'], 'http://x/v1').corpo_chat('oi'); cg = criar(pm['nuvem-gemini'], 'http://x/v1', 'k').corpo_chat('oi')
t('A1 o adaptador Ollama pede resposta sem fluxo e com raciocínio desligado', isinstance(criar(pm['slm-local']), AdaptadorOllama) and co['stream'] is False and co['reasoning_effort'] == 'none')
t('A2 o adaptador Gemini manda só o pedido de chat padrão', isinstance(criar(pm['nuvem-gemini']), AdaptadorGemini) and 'stream' not in cg and 'reasoning_effort' not in cg)
with ServidorFalso('emb') as emb:
    vs = criar(pm['slm-local'], emb.url).embeddings(['um texto', 'outro texto', 'um texto'])
    t('A3 embeddings locais devolvem um vetor por texto, na ordem', len(vs) == 3 and vs[0] == vs[2] and vs[0] != vs[1])
    try: criar(pm['nuvem-gemini'], emb.url, 'k').embeddings(['x']); recusou = False
    except NotImplementedError: recusou = True
    t('A4 embeddings na nuvem são recusados pela política', recusou and not [x for x in emb.recebidos if x['caminho'].endswith('/embeddings') and x['autorizacao']])
# Mascaramento
mt, mapa = mascarar('contribuinte %s, e-mail maria@exemplo.org, chave %s' % (CPF_OK, CHAVE_TESTE))
t('M1 CPF e e-mail viram marcadores e a chave é removida', CPF_OK not in mt and 'maria@exemplo.org' not in mt and CHAVE_TESTE not in mt and '[CPF_1]' in mt and '[EMAIL_1]' in mt and '[CHAVE_REMOVIDA]' in mt)
t('M2 restaurar devolve CPF e e-mail ao texto original', restaurar('o [CPF_1] e o [EMAIL_1]', mapa) == 'o %s e o maria@exemplo.org' % CPF_OK)
t('M3 a chave nunca entra no mapa de restauração', all(CHAVE_TESTE not in v for v in mapa.values()) and '[CHAVE_REMOVIDA]' not in mapa)
t('M4 texto sem dado pessoal passa idêntico e com mapa vazio', mascarar('texto comum') == ('texto comum', {}))
with ServidorFalso('mask') as ms:
    Em = Executor(urls={'slm-local': ms.url}, mascarar_envio=True)
    r = Em.executar('contribuinte %s consultou' % CPF_OK, 'extracao', 'pessoal')
    t('M5 com mascaramento, o modelo local recebe o marcador e não o CPF, e a classe segue pessoal', r['decisao']['classe'] == 'pessoal' and CPF_OK not in json.dumps(ms.recebidos[0]['corpo']) and '[CPF_1]' in json.dumps(ms.recebidos[0]['corpo']))
# Caches
with ServidorFalso('cx') as cx:
    Ec = Executor(urls={'slm-local': cx.url}, cache=CacheExato())
    Ec.executar('o que  é um   dispositivo legal', 'extracao', 'publico'); r2 = Ec.executar('o que é um dispositivo legal', 'extracao', 'publico')
    t('K1 cache exato: o mesmo texto, com espaços normalizados, não chama o modelo de novo', r2.get('do_cache') is True and len(cx.recebidos) == 1)
    Ec.executar('contribuinte %s' % CPF_OK, 'extracao', 'pessoal'); Ec.executar('contribuinte %s' % CPF_OK, 'extracao', 'pessoal')
    t('K2 dado pessoal nunca é guardado em cache', len(cx.recebidos) == 3 and len(Ec.cache.itens) == 1)
    Es = Executor(urls={'slm-local': cx.url}, cache=CacheSimilaridade(limiar=0.9)); cx.recebidos.clear()
    Es.executar('qual é a definição de dispositivo legal no livro', 'extracao', 'publico'); rs = Es.executar('qual é a definição de dispositivo legal no livro?', 'extracao', 'publico')
    t('K3 cache por similaridade (experimental): pergunta quase igual e pública acerta o cache', rs.get('do_cache') is True and len(cx.recebidos) == 1)
    Es.executar('qual é a definição de dispositivo legal no livro', 'extracao', 'restrito'); Es.executar('qual é a definição de dispositivo legal no livro?', 'extracao', 'restrito')
    t('K4 cache por similaridade não vale para dado restrito', len(cx.recebidos) == 3)
# Registro encadeado
with ServidorFalso('lg') as lg:
    arq = os.path.join(tempfile.mkdtemp(), 'registro.jsonl'); reg = RegistroEncadeado(arq)
    El = Executor(urls={'slm-local': lg.url}, registro=reg)
    El.executar('consulta pública sobre dispositivo', 'extracao', 'publico'); El.executar('contribuinte %s' % CPF_OK, 'extracao', 'pessoal'); El.executar('consulta restrita interna', 'extracao', 'restrito')
    t('L1 a cadeia de hash do registro é íntegra', reg.verificar() == (True, None) and len(reg.itens) == 3)
    adulterado = json.loads(json.dumps(reg.itens)); adulterado[1]['evento']['classe'] = 'publico'
    t('L2 alterar um evento quebra a cadeia no evento alterado', verificar_cadeia(adulterado) == (False, 2))
    t('L3 apagar um evento do meio quebra a cadeia', verificar_cadeia([reg.itens[0], reg.itens[2]])[0] is False)
    bruto = open(arq, encoding='utf-8').read()
    t('L4 o registro em arquivo não contém CPF nem o texto restrito, só hash e tamanho', CPF_OK not in bruto and 'consulta restrita interna' not in bruto and 'texto_sha256' in bruto)
    t('L5 o trecho do texto aparece só na classe pública e o arquivo relido fecha a cadeia', 'consulta pública sobre dispositivo' in bruto and verificar_cadeia(ler_arquivo(arq)) == (True, None))
# Política e fontes
pol = open(os.path.join(AQUI, 'roteador', 'politica.json'), encoding='utf-8').read()
t('S1 a política versionada não contém chave de API', not contem_chave(pol) and 'AIza' not in pol.replace('AIza"', ''))
fontes = [os.path.join(AQUI, 'roteador', f) for f in os.listdir(os.path.join(AQUI, 'roteador')) if f.endswith('.py')] + [os.path.abspath(__file__)]
# Qualidade não medida com mínimo exigido: falha fechada
import copy as _cp
Pq = _cp.deepcopy(carregar_politica()); Pq['qualidade_minima']['medico_sintetico'] = 0.5
dq = Roteador(Pq).decidir('caso sintético', 'medico_sintetico', 'publico')
t('Q7 com mínimo maior que zero, modelo sem medida não passa e o pedido fica sem rota por qualidade', dq['sem_rota'] and dq['motivo_sem_rota'] == 'qualidade')
t('Q8 com mínimo zero, modelo sem medida segue e o registro diz não medida', Roteador().decidir('caso sintético', 'medico_sintetico', 'publico')['escolhido'] == 'dominio-medico-local')
# Sem rota: nenhum servidor recebe pedido
with ServidorFalso('local') as loc2, ServidorFalso('nuvem') as nuv2:
    E9 = Executor(urls={'slm-local': loc2.url, 'dominio-medico-local': loc2.url, 'nuvem-gemini': nuv2.url})
    r1 = E9.executar('texto interno de teste', 'geral', 'restrito')
    r2 = E9.executar('Contribuinte de teste, CPF 529.982.247-25, consultou o processo.', 'geral', 'pessoal')
    t('Q9 dado restrito e dado pessoal em tarefa geral ficam sem rota e nenhum servidor, local ou nuvem, recebe pedido', r1['decisao']['sem_rota'] and r2['decisao']['sem_rota'] and not loc2.recebidos and not nuv2.recebidos)
# Cache exato com contexto de reutilização
from roteador.cache import CacheExato as _CE, CacheSimilaridade as _CS
ce = _CE(); ce.guardar('geral', 'publico', 'qual órgão?', 'CNSP', 'slm-local|p1|fontes-2026-12')
t('K10 cache exato: mesmo pedido e mesmo contexto reutiliza a resposta', ce.buscar('geral', 'publico', 'qual órgão?', 'slm-local|p1|fontes-2026-12') == 'CNSP')
t('K11 cache exato: mudou a versão das fontes, a resposta não é reutilizada', ce.buscar('geral', 'publico', 'qual órgão?', 'slm-local|p1|fontes-2027-01') is None)
t('K12 cache exato: mudou o modelo escolhido, a resposta não é reutilizada', ce.buscar('geral', 'publico', 'qual órgão?', 'nuvem-gemini|p1|fontes-2026-12') is None)
cs = _CS(limiar=0.5); cs.guardar('geral', 'publico', 'qual órgão edita?', 'CNSP', 'a')
t('K13 cache por similaridade respeita o contexto', cs.buscar('geral', 'publico', 'qual órgão edita?', 'b') is None and cs.buscar('geral', 'publico', 'qual órgão edita?', 'a') == 'CNSP')
# Registro em arquivo: a cadeia continua entre execuções e recusa arquivo adulterado
import tempfile as _tf, json as _js
from roteador.registro import RegistroEncadeado as _RE, ler_arquivo as _la, verificar_cadeia as _vc
_d = _tf.mkdtemp(); _p = os.path.join(_d, 'r.jsonl')
_a = _RE(_p); _a.anexar({'n': 1}); _a.anexar({'n': 2}); _b = _RE(_p); _b.anexar({'n': 3})
t('R10 registro em arquivo: segunda execução continua a mesma cadeia', len(_la(_p)) == 3 and _vc(_la(_p))[0])
_l = open(_p, encoding='utf-8').read().split('\n'); _x = _js.loads(_l[1]); _x['evento']['n'] = 9; _l[1] = _js.dumps(_x); open(_p, 'w', encoding='utf-8').write('\n'.join(_l))
try: _RE(_p); _recusou = False
except ValueError: _recusou = True
t('R11 registro em arquivo adulterado é recusado e nada é anexado', _recusou)
R_ = 'r' + 'e'  # montado em partes para o teste não casar consigo mesmo
chaves = ('import ' + R_ + '\n', 'import ' + R_ + ',', ', ' + R_ + ',', ' import ' + R_ + ' ') + tuple(R_ + '.' + f + '(' for f in ('match', 'sub', 'findall', 'compile', 'search'))
usa_re = [os.path.basename(f) for f in fontes if any(k in open(f, encoding='utf-8').read() for k in chaves)]
t('S2 nenhum código do roteador usa expressão regular', not usa_re)
print('\n%d falhas' % len(falhas)); sys.exit(1 if falhas else 0)
