# Bateria real do roteador, 19 dez 2026, commit debe5b8 (OLB 2.3.0)

Executada por Gerson Rolim no próprio Mac: MacBook Pro 14, Apple M5 Pro, 24 GB, macOS 27.2.1, zsh, Python 3.14.5, Ollama 0.40.24. Código no ramo `feature/v2.3.0`, commit `debe5b86489496a4592c710aa947bfb0c96b651b`. Gemini 3.5 Flash Lite na faixa gratuita do AI Studio, com a chave só em variável de ambiente, lida por `read -rs`. Só texto sintético ou público saiu do computador. A rodada anterior, no commit `6d2c313`, está preservada em `docs/bateria-real-2026-12-19/`.

Arquivos:
- `bateria_real_completa.json`: rodada com as seis etapas, incluindo a nuvem e o roteador de ponta a ponta.
- `rodada_sem_nuvem_1.json` e `rodada_sem_nuvem_2.json`: duas rodadas em que a chave não chegou à variável e a etapa 5 foi pulada. Preservadas como evidência dos casos sem rota.
- `registro_roteador.jsonl`: o arquivo como gravado no Mac. Contém três cadeias, uma por rodada, cada uma começando do zero (6, 6 e 7 eventos). As três fecham. O código da época abria uma cadeia nova a cada execução no mesmo arquivo. A partir desta versão, a cadeia continua entre execuções e um arquivo adulterado é recusado.

Resultado da rodada completa (taxa de aprovação pelo critério de palavras esperadas):

| Tarefa | Local, Gemma 4 E4B | Nuvem, Gemini 3.5 Flash Lite |
|---|---|---|
| Geral | 0,167 (6 respostas), mediana 256 ms | 1,00 (4 respostas), mediana 916 ms |
| Extração | 1,00 (6 respostas), mediana 114 ms | 1,00 (4 respostas), mediana 679 ms |
| Resumo | 1,00 (3 respostas), mediana 545 ms | 1,00 (2 respostas), mediana 895 ms |

Roteador de ponta a ponta, sete casos, todos com o resultado esperado:
- dado público atendido pelo modelo local, e a repetição pelo cache exato.
- dado restrito e dado pessoal só no modelo local, com o CPF de teste mascarado.
- com o mínimo de 0,8 na tarefa geral, dado restrito e dado pessoal sem rota por qualidade, com 0 pedidos enviados (também nas duas rodadas sem nuvem).
- com o mínimo de 0,8, dado público na tarefa geral enviado à nuvem.

Limites: amostra pequena, critério de palavras que pode reprovar respostas corretas e aprovar erradas, uma rodada completa. Na tarefa geral, a taxa local variou de 0,167 a 0,50 nas rodadas do dia. A pergunta sobre o CNSP foi respondida SUSEP pelo modelo local em todas as tentativas de todas as rodadas.
