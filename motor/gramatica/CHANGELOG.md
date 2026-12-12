# Histórico de versões

## 1.1.0 (2026-12-12)

Incorporada ao repositório da OLB, dentro de `motor/gramatica/`, sob Apache 2.0. Arquivos renomeados sem prefixo (corpus sintético). Nenhuma mudança nas gramáticas nem na implementação de referência.

## 0.1.0 (2026-10-12)

Primeira versão.

- Gramática do corpo da norma (LALR(1), sem conflitos).
- Gramática do texto citado (LALR(1), 24 conflitos resolvidos por aninhamento).
- Gramática da frase de comando e da remissão (Earley, ambiguidade explícita).
- Implementação de referência, testes e relatório.
- Sem expressão regular no código: léxico por combinadores e terminais do Lark montados só com literais, faixas e repetições. Equivalência com a versão que usava regex verificada em 2.111.166 entradas de rótulo (corpus, sopa de fragmentos e varredura dos 65.536 caracteres do plano básico) e em frases de comando (as 11 do pacote, sintéticas e mutadas, e 8.394 frases reais de normas federais publicadas, que não acompanham o pacote, depois de normalizar o prefixo do artigo e os espaços antes da pontuação; dessas, 120 reconhecidas e 1 ambígua, sem nenhuma divergência), com a única diferença registrada nos limites conhecidos.
- Corpus: duas leis sintéticas, uma lei sintética anterior à LC 95/1998 e a Lei nº 3.353/1888.
