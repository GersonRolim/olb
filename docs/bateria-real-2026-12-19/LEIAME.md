# Bateria real do roteador, 19 dez 2026 (OLB 2.3.0 em desenvolvimento)

Executada por Gerson Rolim no próprio Mac, com Ollama local e o Gemini 3.5 Flash Lite na faixa gratuita do AI Studio (chave só em variável de ambiente, nunca gravada). Só texto sintético ou público. Comando: `python3 motor/bateria_real.py --saida bateria_saida --nuvem --roteador`.

Arquivos:
- `bateria_real_completa.json`: rodada com as seis etapas, incluindo o roteador de ponta a ponta.
- `rodada_anterior_sem_etapa6.json`: rodada anterior, mesmas etapas 1 a 5, sem o roteador.
- `registro_roteador.jsonl`: registro encadeado por hash da etapa 6. A cadeia fecha. Não contém o CPF fictício nem o texto das classes restrita e pessoal, só hash e tamanho.

Resultado da rodada completa (qualidade = fração de respostas que contêm as palavras esperadas, critério simples):

| Tarefa | Local, Gemma 4 E4B | Nuvem, Gemini 3.5 Flash Lite |
|---|---|---|
| Geral | 0,50, mediana 226 ms | 1,00, mediana 759 ms |
| Extração | 1,00, mediana 110 ms | 1,00, mediana 683 ms |
| Resumo | 1,00, mediana 530 ms | 1,00, mediana 758 ms |

Outros resultados: MedGemma local respondeu 3 de 3 ao texto sintético, mediana 3,0 s, sem medida de qualidade médica. Embeddings locais de dimensão 1024, cosseno 0,893 entre perguntas parecidas e 0,221 entre assuntos diferentes (três textos).

Roteador de ponta a ponta: dado público atendido pelo local, repetição atendida pelo cache exato, dado restrito e dado pessoal só no local, CPF mascarado antes do envio, e, com mínimo de qualidade de teste de 0,8 para a tarefa geral, o dado público passou à nuvem.

Limites que a leitura exige:
- Amostra pequena: 3 repetições no local, 2 na nuvem, uma rodada por configuração, texto sintético ou público.
- A pergunta "qual órgão edita as diretrizes da política de seguros privados" o modelo local errou em todas as tentativas das quatro rodadas (resposta SUSEP, correta CNSP). O Gemini acertou todas.
- A variação da qualidade local na tarefa geral entre as rodadas (0,33 a 0,50) vem do critério de palavra esperada da primeira pergunta, que é fraco: uma definição correta pode não conter a palavra "artigo".
- A latência da nuvem variou entre rodadas (resumo: 4,07 s em uma, 0,76 s em outra). A do local é estável depois da primeira chamada, que carrega o modelo (cerca de 3,5 s).
- Na etapa 6, o mínimo de 0,8 é parâmetro de teste. A decisão de política (mínimo 0,8 na tarefa geral, aceita por Gerson Rolim em 19 dez 2026) está registrada em `motor/roteador/politica.json`, com data e consequência.
