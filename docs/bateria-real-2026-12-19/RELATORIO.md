# Relatório da bateria real do roteador de modelos

OLB 2.3.0 (em desenvolvimento) · 19 de dezembro de 2026 · Autores: Gerson Rolim e Sueli Rolim · Executada por Gerson Rolim no próprio computador. Licença Apache 2.0.

## 1. O que se quis saber

Se o roteador, que decide em cinco passos para qual modelo um pedido pode ir, funciona de ponta a ponta com modelos reais, e que números de qualidade e latência a política pode registrar sem inventar nada. Nenhuma conclusão sobre a qualidade geral dos modelos é pretendida.

## 2. Ambiente e cuidados

- Modelos locais, via Ollama: Gemma 4 E4B (`gemma4:e4b-it-q4_K_M`), MedGemma 2 E4B (`medgemma2:e4b-q4_K_M`) e Qwen3 Embedding 0.6B (`qwen3-embedding:0.6b`).
- Nuvem: Gemini 3.5 Flash Lite, faixa gratuita do AI Studio, com teto local de 12 requisições por minuto, 400 por dia e 200 mil tokens por minuto. A chave ficou só em variável de ambiente, nunca em arquivo. Em erro 429 a execução para, sem repetir, sem trocar de provedor e sem perfil pago.
- Só texto sintético ou público foi enviado a qualquer modelo. O CPF usado na etapa 6 é fictício e foi mascarado antes do envio. O MedGemma recebeu apenas um caso médico sintético.
- Os arquivos de resultado e o registro foram conferidos e não contêm chave de API nem o CPF fictício. Os textos de teste com chave falsa (letras repetidas) ficam só nos testes.

## 3. Método

Cinco pedidos fixos: duas perguntas gerais, duas extrações de data de um texto curto e um resumo. A qualidade de cada resposta é a presença de todas as palavras esperadas, critério simples e verificável. Cada pedido foi repetido (3 vezes no modelo local, 2 na nuvem). A latência é a mediana, em milissegundos. A etapa 6 monta uma política de teste com as qualidades medidas na própria rodada e exercita o executor real.

## 4. Resultados da rodada completa (`bateria_real_completa.json`)

| Tarefa | Local: qualidade | Local: latência | Nuvem: qualidade | Nuvem: latência |
|---|---|---|---|---|
| Geral | 0,50 (n=6) | 226 ms | 1,00 (n=4) | 759 ms |
| Extração | 1,00 (n=6) | 110 ms | 1,00 (n=4) | 683 ms |
| Resumo | 1,00 (n=3) | 530 ms | 1,00 (n=2) | 758 ms |

- MedGemma local, caso sintético: 3 respostas em 3, mediana de 3,0 s. Qualidade médica não medida.
- Embeddings locais: dimensão 1024, cosseno 0,893 entre perguntas parecidas e 0,221 entre assuntos diferentes, em três textos.
- A primeira chamada ao modelo local leva cerca de 3,5 s, por carregar o modelo. As seguintes são estáveis.

Rodadas anteriores do mesmo dia (arquivo `rodada_anterior_sem_etapa6.json` e as execuções de diagnóstico): a qualidade local na tarefa geral variou entre 0,33 e 0,50. A variação vem do critério da primeira pergunta, que exige a palavra "artigo" e falha em uma definição correta que não a use. A latência da nuvem variou, com o resumo em 4,07 s em uma rodada e 0,76 s em outra. Uma primeira tentativa com a nuvem falhou por certificado do Python do computador (instalação de `certifi`), sem relação com a chave, o modelo ou a cota.

## 5. O que a bateria mostrou

- A pergunta "qual órgão edita as diretrizes da política de seguros privados" foi respondida "SUSEP" pelo modelo local em todas as tentativas. A resposta correta é CNSP (Decreto-Lei nº 73/1966, art. 32, I). O Gemini respondeu CNSP em todas. É o achado mais firme da bateria, e vale para esse modelo, essa pergunta e essa amostra.
- Etapa 6, com modelos reais: dado público atendido pelo modelo local, repetição atendida pelo cache exato sem novo pedido, dado restrito e dado pessoal só no modelo local, CPF fictício mascarado antes do envio, e, com mínimo de teste 0,8 na tarefa geral, o dado público passou à nuvem. A cadeia de 5 eventos do registro fecha.

## 6. Decisão registrada na política

Mínimo de 0,8 para a tarefa geral, proposto por Claude e aceito por Gerson Rolim em 19 de dezembro de 2026: exige acerto em pelo menos 4 de cada 5 respostas. Consequência assumida: dado restrito ou pessoal em tarefa geral fica sem rota por qualidade, e a nuvem não é usada. O roteador falha fechado e não degrada a soberania por qualidade. A decisão e a consequência estão em `motor/roteador/politica.json`.

## 7. Verificações do código

- 52 verificações em `motor/testar_roteador.py`, com 0 falhas, incluindo propriedade (dado restrito ou pessoal nunca chega à nuvem contratada, em todas as combinações) e controle positivo (um roteador sem o passo de custódia viola a propriedade e o teste acusa).
- Paridade entre a decisão em Python e em JavaScript (aba Roteador): 1650 decisões, 0 falhas. Controle positivo: três alterações propositais na porta em JavaScript (limite do mínimo, dígito verificador do CPF, ordem do preço desconhecido) são detectadas.
- Nenhum código do roteador usa expressão regular. Um teste varre os arquivos.

## 8. Limites

- Amostra pequena: 5 pedidos, uma rodada por configuração, no mesmo dia e no mesmo computador.
- O critério de qualidade é a presença de palavras e não julga o sentido da resposta.
- A latência da nuvem depende da hora e da faixa gratuita. A do modelo local depende do computador.
- Nada aqui mede qualidade médica, custo em dinheiro ou desempenho com carga.
- Os resultados mostram que o mecanismo funciona e que a qualidade varia por tarefa. Não permitem concluir qual modelo é melhor em geral.

## 9. Como reproduzir

```
pip install -r requirements.txt
python3 motor/testar_roteador.py
python3 motor/bateria_real.py --saida bateria_saida                      # só modelos locais
export GEMINI_API_KEY="..."                                              # digitada no Terminal, nunca em arquivo
python3 motor/bateria_real.py --saida bateria_saida --nuvem --roteador   # inclui a nuvem e o roteador de ponta a ponta
```

## 10. Rodada do commit debe5b8 (fonte das qualidades da política)

Depois das correções do roteador, a bateria foi repetida no commit `debe5b8`, com o ambiente registrado. Os resultados estão em `docs/bateria-real-2026-12-19-debe5b8/`. Mudanças em relação às seções anteriores: a taxa local na tarefa geral foi 0,167, a nuvem teve 1,00 nas três tarefas, e os dois casos sem rota foram executados com modelos reais, com 0 pedidos enviados. As qualidades registradas na política vêm dessa rodada.
