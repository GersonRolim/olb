# Gramática da OLB · Gramática de referência da técnica legislativa brasileira

Versão 0.1.0 · Gerson Rolim e Sueli Rolim · 2026

A Gramática da OLB descreve, em gramáticas formais, como uma norma brasileira se organiza e como uma norma altera outra. Ela parte da Lei Complementar nº 95/1998, que fixa a técnica de elaboração das leis, e foi escrita como artefato de referência do livro *Do Barro ao Significado*.

> **Leitura em uma frase.** O léxico só reconhece rótulos ("Art. 5º", "§ 2º", "III"), com combinadores legíveis e sem expressão regular; quem decide a estrutura é a gramática, e quando uma frase admite duas leituras, a gramática devolve as duas, para decisão humana.

## O que há aqui

| Arquivo | O que é |
|---|---|
| `estrutura.lark` | Corpo da norma: preâmbulo, agrupadores, artigo, parágrafo, inciso, alínea, item e fecho. LALR(1), sem conflitos. |
| `fragmento.lark` | Texto citado de um comando de alteração, que pode começar em qualquer nível e conter linha pontilhada (omissis). LALR(1); 24 conflitos resolvidos por aninhamento ao nó aberto, a eliminar na v0.2. |
| `comando.lark` | Frase de comando e remissão ("O art. 5º da Lei nº ... passa a vigorar com ..."). Earley com ambiguidade explícita. |
| `leitura.py` | Leitura dos rótulos ("Art. 5º", "§ 2º", "III -") com combinadores próprios: sequência, alternativa, opcional, corrida de caracteres, grupo e fronteira de palavra. Sem expressão regular. |
| `referencia.py` | Implementação de referência: léxico por linha, parser e materialização por operação de árvore. |
| `testar.py` | Testes: árvores, conservação do texto, materialização literal e leitura das frases de comando. |
| `resultado.json` | Resultado completo dos testes, em JSON. |
| `corpus_*.txt` | Corpus de teste: duas leis sintéticas (alterada e alteradora), uma lei sintética com técnica anterior à LC 95/1998 e a Lei nº 3.353/1888 (Lei Áurea). |

## Como rodar

```bash
python -m pip install -r requirements.txt
python testar.py
```

Requer Python 3.10 ou superior e [Lark](https://github.com/lark-parser/lark) 1.3 (licença MIT). O teste regrava `resultado.json` e deve produzir um arquivo idêntico ao versionado.

## Invariantes

1. **Conservação do texto.** Toda linha de entrada pertence a exatamente um nó; nada se perde, nada se inventa.
2. **Literal por folha.** O texto de cada dispositivo é recortado da fonte, sem normalização.
3. **Idempotência.** Aplicar duas vezes a mesma alteração dá o mesmo resultado que aplicar uma.
4. **Ambiguidade nunca resolvida em silêncio.** Mais de uma leitura vira o status `ambíguo`.
5. **Nada se apaga por omissão.** A linha pontilhada preserva os dispositivos do alvo naquela posição.
6. **Nenhuma expressão regular no código.** Os rótulos são lidos por combinadores (`leitura.py`). Os terminais da gramática de comando usam só literais, faixas e repetições da notação do Lark, que o próprio Lark compila por dentro.

## Resultados da v0.1

| Verificação | Resultado |
|---|---|
| Gramática do corpo sem conflito LALR(1) | 0 conflitos |
| Conservação do texto | 4 de 4 normas |
| Frases de comando | 10 de 11 reconhecidas, 1 ambígua de propósito, 0 não reconhecidas |
| Materialização por operação de árvore, com recorte literal | sim |

## Limites conhecidos

- **Cobertura de frases reais ainda baixa.** Em 8.394 frases reais de normas federais publicadas, a gramática de comando reconheceu 120 e marcou 1 como ambígua. Ampliar essa cobertura é o principal objetivo da v0.2.
- **Formatação de portal.** Frases copiadas de portais, com "Art . 95." ou espaço antes da vírgula, não são reconhecidas como estão; precisam de uma normalização prévia, que a v0.1 não inclui e que, na v0.2, será uma etapa declarada, com registro de cada desvio.
- O corpus é pequeno e ilustrativo. A v0.1 não cobre o enquadramento completo de normas reais publicadas em portais (cabeçalho institucional, ementa, anotações editoriais, anexos).
- A gramática do fragmento ainda tem conflitos resolvidos por regra de precedência.
- Na gramática de comando, as palavras curtas "do", "de", "o", "a" e "e" precisam terminar por espaço. Uma delas colada direto ao "§" ("do§ 1º") não é reconhecida. Textos publicados trazem o espaço.
- As referências a artigos da LC 95/1998 nos comentários estão marcadas "a conferir".
- Os números das leis sintéticas (99.001 em diante) e das frases de comando são ilustrativos.

## Próximos passos (v0.2)

Eliminar os conflitos do fragmento; ampliar a cobertura de frases reais de comando; normalização declarada da formatação de portal; distinguir no comando pendente a causa "leitura ambígua" (a frase admite mais de um sentido) da causa "alvo ambíguo" (mais de uma norma candidata ao resolver); gramáticas da epígrafe e das anotações editoriais; ampliar o corpus.

## Licença

Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0), a mesma do restante do código deste repositório. O texto completo está em `../../LICENSE.md` e o aviso a reproduzir na redistribuição está em `../../NOTICE`.

- Os textos de normas usados como dados de teste, como a Lei nº 3.353/1888, são atos oficiais e não são cobertos pela licença.
- Os textos do livro *Do Barro ao Significado* não estão cobertos por esta licença.
