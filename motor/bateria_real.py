# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
# Bateria real do roteador da OLB 2.3.0. Roda no Mac do Gerson, com Ollama local e, se houver chave no ambiente, a nuvem do Gemini.
# Só texto SINTÉTICO ou PÚBLICO. A chave vem só da variável de ambiente GEMINI_API_KEY e nunca é gravada. Sem expressão regular.
# Uso: python3 motor/bateria_real.py --saida bateria_saida [--nuvem] [--repeticoes 3]
import os, sys, json, time, argparse, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from roteador.roteador import carregar_politica
from roteador.adaptadores import criar, ParadaPorCota
from roteador.executor import Teto, Executor
from roteador.roteador import Roteador
from roteador.cache import CacheExato
from roteador.registro import RegistroEncadeado
import copy
from roteador.cache import vetor_simples, cosseno
TEXTO = ('A Lei nº 15.040, de 2024, define normas de seguro privado. O art. 50 trata dos contratos. '
         'A Resolução CNSP nº 496, de 2026, foi publicada em 18 de agosto de 2026 e passa a ser aplicada em 5 de janeiro de 2027.')
# (tarefa, pedido, palavras que a resposta correta deve conter). Medida simples e verificável: conter todas as palavras esperadas.
ITENS = [
    ('geral', 'Em uma frase, o que é um dispositivo legal em uma lei? Responda em português.', ['artigo']),
    ('geral', 'Responda só com o nome do órgão: qual órgão edita as diretrizes da política de seguros privados no Brasil? Escolha entre CNSP e SUSEP.', ['CNSP']),
    ('extracao', 'Texto: ' + TEXTO + '\nExtraia a data de publicação da Resolução CNSP nº 496. Responda só com a data.', ['2026']),
    ('extracao', 'Texto: ' + TEXTO + '\nQual é a data de aplicação da Resolução? Responda só com a data.', ['2027']),
    ('resumo', 'Resuma em até 20 palavras: ' + TEXTO, ['496']),
]
MEDICO = [('medico_sintetico', 'Texto sintético, caso inventado para teste: paciente fictício com febre de 38,5 graus há dois dias. Liste duas perguntas que um profissional faria.', ['?'])]
def passa(resposta, esperadas): return resposta is not None and all(e.lower() in resposta.lower() for e in esperadas)
def mediana(v): v = sorted(v); n = len(v); return None if not n else (v[n // 2] if n % 2 else round((v[n // 2 - 1] + v[n // 2]) / 2, 2))
def get_modelos(base_url):
    with urllib.request.urlopen(base_url.rstrip('/') + '/models', timeout=10) as r: return [m['id'] for m in json.loads(r.read().decode('utf-8')).get('data', [])]
def medir(ad, itens, repeticoes, teto=None):
    linhas = []
    for tarefa, pedido, esperadas in itens:
        for k in range(repeticoes):
            try:
                if teto: teto.verificar()
                t0 = time.perf_counter(); j = ad.chat(pedido); ms = round((time.perf_counter() - t0) * 1000, 1)
                if teto: teto.registrar(j['uso'].get('total_tokens', 0))
                linhas.append({'tarefa': tarefa, 'tentativa': k + 1, 'ms': ms, 'tokens': j['uso'].get('total_tokens'), 'passou': passa(j['texto'], esperadas), 'resposta_inicio': j['texto'][:120]})
            except ParadaPorCota as e:
                linhas.append({'tarefa': tarefa, 'tentativa': k + 1, 'parada': e.motivo}); return linhas, True
            except ConnectionError as e: linhas.append({'tarefa': tarefa, 'tentativa': k + 1, 'erro': str(e)})
    return linhas, False
def resumo(linhas):
    por = {}
    for l in linhas: por.setdefault(l['tarefa'], []).append(l)
    saida = {}
    for tarefa, ls in por.items():
        ok = [l for l in ls if 'ms' in l]
        saida[tarefa] = {'execucoes': len(ls), 'respondidas': len(ok), 'qualidade': round(sum(1 for l in ok if l['passou']) / len(ok), 3) if ok else None,
                         'latencia_mediana_ms': mediana([l['ms'] for l in ok]), 'tokens_medios': round(sum(l['tokens'] or 0 for l in ok) / len(ok), 1) if ok else None}
    return saida
def principal(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('--saida', default='bateria_saida'); ap.add_argument('--nuvem', action='store_true')
    ap.add_argument('--repeticoes', type=int, default=3); ap.add_argument('--url-local'); ap.add_argument('--url-nuvem'); ap.add_argument('--roteador', action='store_true', help='etapa 6: o roteador de ponta a ponta com os modelos reais'); ap.add_argument('--minimo-geral', type=float, default=0.8, help='parâmetro de TESTE da etapa 6, não é decisão de política'); a = ap.parse_args(argv)
    pol = carregar_politica(); m = {x['id']: x for x in pol['modelos']}; os.makedirs(a.saida, exist_ok=True)
    teto_nuvem = None
    rel = {'inicio_unix': time.time(), 'politica': pol['versao_politica'], 'etapas': {}}
    base_local = a.url_local or m['slm-local']['base_url']
    print('Etapa 1: modelos locais disponíveis no Ollama')
    try: ids = get_modelos(base_local)
    except Exception as e: print('FALHA: Ollama não respondeu em %s (%s). Abra o Ollama e tente de novo.' % (base_local, e)); return 2
    precisa = {'slm-local': m['slm-local']['modelo'], 'dominio-medico-local': m['dominio-medico-local']['modelo'], 'embeddings': pol['embeddings']['modelo']}
    rel['etapas']['modelos'] = {k: (v in ids) for k, v in precisa.items()}
    for k, v in rel['etapas']['modelos'].items(): print('  %-22s %s' % (k, 'presente' if v else 'AUSENTE (ollama pull %s)' % precisa[k]))
    if rel['etapas']['modelos']['slm-local']:
        print('Etapa 2: modelo local, tarefas gerais, extração e resumo (%d repetições)' % a.repeticoes)
        l, _ = medir(criar(m['slm-local'], base_local), ITENS, a.repeticoes); rel['etapas']['local'] = {'resumo': resumo(l), 'linhas': l}
        for l_ in l:
            if 'ms' in l_ and not l_['passou']: print('  não passou (%s): %s' % (l_['tarefa'], l_['resposta_inicio'][:100].replace('\n', ' ')))
        for e_ in sorted({x.get('erro') for x in l if x.get('erro')}): print('  ERRO local: %s' % e_)
        for t_, r_ in rel['etapas']['local']['resumo'].items(): print('  %-9s qualidade %s, mediana %s ms' % (t_, r_['qualidade'], r_['latencia_mediana_ms']))
    if rel['etapas']['modelos']['dominio-medico-local']:
        print('Etapa 3: MedGemma local, SOMENTE texto sintético')
        l, _ = medir(criar(m['dominio-medico-local'], base_local), MEDICO, a.repeticoes); rel['etapas']['medico'] = {'resumo': resumo(l), 'linhas': l}
        for t_, r_ in rel['etapas']['medico']['resumo'].items(): print('  %-17s respondidas %s/%s, mediana %s ms' % (t_, r_['respondidas'], r_['execucoes'], r_['latencia_mediana_ms']))
    if rel['etapas']['modelos']['embeddings']:
        print('Etapa 4: embeddings locais')
        ad = criar(m['slm-local'], base_local); textos = ['O que é um dispositivo legal?', 'Defina dispositivo legal.', 'Receita de bolo de cenoura com cobertura de chocolate.']
        t0 = time.perf_counter(); vs = ad.embeddings(textos, pol['embeddings']['modelo']); ms = round((time.perf_counter() - t0) * 1000, 1)
        sim, dif = round(cosseno(vs[0], vs[1]), 3), round(cosseno(vs[0], vs[2]), 3)
        rel['etapas']['embeddings'] = {'dimensao': len(vs[0]), 'ms_tres_textos': ms, 'cosseno_perguntas_parecidas': sim, 'cosseno_assuntos_diferentes': dif,
                                       'cosseno_trigramas_parecidas': round(cosseno(vetor_simples(textos[0]), vetor_simples(textos[1])), 3)}
        print('  dimensão %d, parecidas %s, diferentes %s' % (len(vs[0]), sim, dif))
    if a.nuvem:
        chave = os.environ.get(m['nuvem-gemini']['chave_env'])
        if not chave: print('Etapa 5: pulada, a variável %s não está definida neste Terminal.' % m['nuvem-gemini']['chave_env'])
        else:
            print('Etapa 5: Gemini na faixa gratuita, texto público, com teto local (parada em 429, sem repetir)')
            teto = Teto(m['nuvem-gemini']['teto_local']); teto_nuvem = teto; l, parou = medir(criar(m['nuvem-gemini'], a.url_nuvem, chave), ITENS, max(1, a.repeticoes - 1), teto)
            rel['etapas']['nuvem'] = {'resumo': resumo(l), 'linhas': l, 'parou_por_cota': parou, 'pedidos': len(l)}
            for t_, r_ in rel['etapas']['nuvem']['resumo'].items(): print('  %-9s qualidade %s, mediana %s ms' % (t_, r_['qualidade'], r_['latencia_mediana_ms']))
            for e_ in sorted({l.get('erro') for l in l if l.get('erro')}): print('  ERRO da nuvem: %s' % e_)
            if parou: print('  PAROU por cota. Nada foi repetido nem trocado de provedor.')
    if a.roteador and 'local' in rel['etapas']:
        print('Etapa 6: roteador de ponta a ponta, com modelos reais (política de teste com as qualidades medidas nesta rodada)')
        pol6 = copy.deepcopy(pol); pol6['qualidade_minima']['geral'] = 0.0; medidas = {'slm-local': rel['etapas']['local']['resumo']}
        if 'nuvem' in rel['etapas']: medidas['nuvem-gemini'] = rel['etapas']['nuvem']['resumo']
        for mod in pol6['modelos']:
            for tarefa, r_ in medidas.get(mod['id'], {}).items():
                if r_['qualidade'] is not None: mod['qualidade'][tarefa] = r_['qualidade']
        urls = {'slm-local': base_local, 'dominio-medico-local': base_local}
        if a.url_nuvem: urls['nuvem-gemini'] = a.url_nuvem
        reg = RegistroEncadeado(os.path.join(a.saida, 'registro_roteador.jsonl')); casos = {}
        E = Executor(Roteador(pol6), urls=urls, cache=CacheExato(), registro=reg, mascarar_envio=True)
        if teto_nuvem is not None: E.tetos['nuvem-gemini'] = teto_nuvem  # mesmo contador da etapa 5: o teto local vale para a bateria inteira
        def caso(nome, texto, tarefa, classe):
            try: r = E.executar(texto, tarefa, classe); casos[nome] = {'classe': r['decisao']['classe'], 'escolhido': r['decisao']['escolhido'], 'reserva': r['decisao']['reserva'], 'modelo_usado': r.get('modelo_usado'), 'do_cache': r.get('do_cache', False), 'respondeu': r['resposta'] is not None}
            except ParadaPorCota as e: casos[nome] = {'parada': e.motivo}
            except ValueError as e: casos[nome] = {'recusado': str(e)}
            print('  %-34s %s' % (nome, casos[nome]))
        caso('publico_geral (sem minimo)', 'Em uma frase, o que é um dispositivo legal em uma lei?', 'geral', 'publico')
        caso('publico_geral repetido (cache)', 'Em uma frase, o que é um dispositivo legal em uma lei?', 'geral', 'publico')
        caso('restrito_geral (nunca nuvem)', 'Texto interno de teste, sem dado pessoal: resuma em uma frase o conceito de vigência.', 'resumo', 'restrito')
        caso('pessoal_com_CPF_ficticio', 'Contribuinte de teste, CPF 529.982.247-25, consultou o processo. Resuma em uma frase.', 'resumo', 'pessoal')
        # Sem rota: com o mínimo da tarefa geral, dado restrito e dado pessoal não podem ir a nenhum modelo
        pol_sr = copy.deepcopy(pol6); pol_sr['qualidade_minima']['geral'] = a.minimo_geral; E_sr = Executor(Roteador(pol_sr), urls=urls, registro=reg, mascarar_envio=True)
        for nome_, txt_, cl_ in (('restrito_geral (minimo, sem rota)', 'Texto interno de teste, sem dado pessoal: o que é vigência?', 'restrito'),
                                 ('pessoal_geral (minimo, sem rota)', 'Contribuinte de teste, CPF 529.982.247-25, perguntou o que é vigência.', 'pessoal')):
            r_ = E_sr.executar(txt_, 'geral', cl_)
            casos[nome_] = {'classe': r_['decisao']['classe'], 'sem_rota': r_['decisao']['sem_rota'], 'motivo': r_['decisao'].get('motivo_sem_rota'), 'pedidos_enviados': len(r_.get('tentativas', []))}
            print('  %-34s %s' % (nome_, casos[nome_]))
        if 'nuvem' in rel['etapas']:
            pol6['qualidade_minima']['geral'] = a.minimo_geral; E.r = Roteador(pol6); E.cache = None
            time.sleep(61)  # afasta a chamada dos pedidos da etapa 5, para reduzir o risco de 429 no limite por minuto do provedor
            caso('publico_geral (minimo %.1f)' % a.minimo_geral, 'Responda só com o nome do órgão: qual órgão edita as diretrizes da política de seguros privados no Brasil? Escolha entre CNSP e SUSEP.', 'geral', 'publico')
        rel['etapas']['roteador'] = {'minimo_geral_de_teste': a.minimo_geral, 'casos': casos, 'cadeia_integra': reg.verificar()[0], 'eventos': len(reg.itens)}
        print('  registro encadeado: %d eventos, cadeia %s' % (len(reg.itens), 'íntegra' if reg.verificar()[0] else 'QUEBRADA'))
    rel['fim_unix'] = time.time(); caminho = os.path.join(a.saida, 'bateria_real_%d.json' % int(rel['fim_unix']))
    texto = json.dumps(rel, ensure_ascii=False, indent=1)
    if chave_vazou(texto): print('ABORTADO: o relatório continha algo parecido com chave. Nada foi gravado.'); return 3
    open(caminho, 'w', encoding='utf-8').write(texto); print('\nRelatório gravado em %s (sem chaves, só métricas e início das respostas).' % caminho); return 0
def chave_vazou(texto):
    from roteador.classificador import contem_chave
    return contem_chave(texto)
if __name__ == '__main__': sys.exit(principal())
