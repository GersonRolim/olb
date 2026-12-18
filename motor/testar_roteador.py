# Roteador de modelos da OLB v2.3.0 (em desenvolvimento) · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Caso sintético. Testes do roteador: sem rede externa e sem modelo. Servidores de teste locais fazem o papel do modelo local e da nuvem.
import os, sys, itertools, json
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from roteador.roteador import Roteador, carregar_politica
from roteador.classificador import classificar, contem_chave, contem_cpf
from roteador.executor import Executor, ParadaPorCota
from roteador.servidor_falso import ServidorFalso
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
t('P2 dado público, tudo no ar: escolhe o modelo local e deixa a nuvem como reserva', d['escolhido'] == 'slm-local' and d['reserva'] == ['nuvem-gemini'])
t('P3 dado público, modelo local fora do ar: escolhe a nuvem', R.decidir('x', 'geral', 'publico', {'slm-local': False})['escolhido'] == 'nuvem-gemini')
t('P4 dado restrito, modelo local fora do ar: sem rota, nunca a nuvem', R.decidir('x', 'geral', 'restrito', {'slm-local': False})['sem_rota'])
t('P5 tarefa médica vai só ao modelo de domínio local, mesmo com dado público', R.decidir('x', 'medico_sintetico', 'publico')['escolhido'] == 'dominio-medico-local' and R.decidir('x', 'medico_sintetico', 'publico')['reserva'] == [])
t('P6 a qualidade não medida aparece no registro, sem inventar número', R.decidir('x', 'geral', 'publico')['passos'][2]['qualidade']['slm-local'] == 'nao_medida')
t('P7 a política proíbe fallback pago e não continua local após parada', R.p['fallback_pago'] == 'proibido' and R.p['continuar_local_apos_parada'] is False)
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
    r = E.executar('o que é um dispositivo legal', 'geral', 'publico')
    t('E1 dado público é atendido pelo modelo local e a nuvem não recebe nada', r['modelo_usado'] == 'slm-local' and len(loc.recebidos) == 1 and len(nuv.recebidos) == 0)
    t('E2 o uso de tokens e a latência são registrados', r['uso']['total_tokens'] > 0 and r['latencia_ms'] >= 0)
    loc.modo = 'fora'; r = E.executar('consulta pública', 'geral', 'publico')
    t('E3 modelo local fora do ar, dado público: a reserva na nuvem atende', r['modelo_usado'] == 'nuvem-gemini' and len(nuv.recebidos) == 1 and r['tentativas'][0]['resultado'] == 'falha')
    antes = len(nuv.recebidos); r = E.executar('contribuinte %s' % CPF_OK, 'geral', 'publico')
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
# Política e fontes
pol = open(os.path.join(AQUI, 'roteador', 'politica.json'), encoding='utf-8').read()
t('S1 a política versionada não contém chave de API', not contem_chave(pol) and 'AIza' not in pol.replace('AIza"', ''))
fontes = [os.path.join(AQUI, 'roteador', f) for f in os.listdir(os.path.join(AQUI, 'roteador')) if f.endswith('.py')] + [os.path.abspath(__file__)]
R_ = 'r' + 'e'  # montado em partes para o teste não casar consigo mesmo
chaves = ('import ' + R_ + '\n', 'import ' + R_ + ',', ', ' + R_ + ',', ' import ' + R_ + ' ') + tuple(R_ + '.' + f + '(' for f in ('match', 'sub', 'findall', 'compile', 'search'))
usa_re = [os.path.basename(f) for f in fontes if any(k in open(f, encoding='utf-8').read() for k in chaves)]
t('S2 nenhum código do roteador usa expressão regular', not usa_re)
print('\n%d falhas' % len(falhas)); sys.exit(1 if falhas else 0)
