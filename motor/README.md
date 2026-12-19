# Motor da OLB

Implementação de referência do livro *Do Barro ao Significado*: um motor público de busca e um motor de regras, sobre o caso sintético. Informação, não parecer. Licença Apache 2.0. Versão 2.1.1, de 17 de dezembro de 2026.

O vetor encontra, o grafo filtra e liga, o relacional prova. Nenhum modelo foi treinado: o pipeline é determinístico. Nenhuma norma, decisão, número ou data do caso é real.

## Como rodar

```bash
pip install -r requirements.txt
python3 testar.py             # 24 testes, incluindo os do motor de regras
python3 validar.py            # validação SHACL regra a regra (93 regras)
python3 api.py                # http://127.0.0.1:5055
```

Variáveis: `OLB_ARTEFATOS_DIR` (padrão `../docs`), `OLB_GRAMATICA_DIR` (padrão `./gramatica`), `OLB_MATERIALIZADO` (padrão `./materializado/regras.json`) e `PORTA` (padrão 5055).

O motor usa `olb.ttl`, `vocab.ttl` e `shapes.ttl` exatamente como publicados. Ao iniciar, confere o SHA-256 de cada um contra `../SHA256SUMS.txt` e recusa rodar se algum diferir. A soma é gerada na publicação por `../tools/gerar_somas.py`.

## Arquivos

| Arquivo | Papel |
|---|---|
| `ingestao.py` | Texto da norma, gramática, banco relacional (SQLite). |
| `bancos.py` | Projeção em grafo RDF (vocabulário da OLB) e índice vetorial por versão. |
| `regras.py` | Motor de regras: execução antecipada (offline) e consulta online. |
| `motor.py` | Busca de seis saltos, citador, precedentes, fila de revisão com cadeia de hashes e painel. |
| `api.py` | API HTTP (Flask) e servidor da interface. |
| `static/index.html` | Interface em JavaScript puro, sete abas (a sétima, Roteador, é da v2.3.0). |
| `adaptador.js` | As rotas da API em JavaScript, para a demonstração sem servidor. |
| `roteador/`, `testar_roteador.py`, `bateria_real.py` | Roteador de modelos (v2.3.0, em desenvolvimento), seus testes e a bateria real. Só biblioteca padrão. |
| `exportar_demo.py` | Gera `../docs/demo/` e `../docs/grafo-projetado.ttl`. |
| `testar.py`, `validar.py`, `testar_demo.py`, `testes/` | Testes, validação SHACL e paridade entre o JavaScript e o Python. |
| `gramatica/` | A gramática de referência usada na ingestão. |
| `dados/` | Corpus e decisões do caso sintético. |

## Motor de regras: execução antecipada e consulta online

As regras rodam de duas formas, com o mesmo resultado.

- **Antecipada (offline).** Roda fora do fluxo da consulta, quando o conhecimento muda: carga inicial, decisão humana registrada, nova versão dos artefatos. Valida o grafo contra as 93 regras SHACL, calcula a linha do tempo de vigência de cada dispositivo, os alertas da regra R82, a cadeia de hashes (R71) e a conferência dos hashes de texto. O resultado fica materializado em `materializado/regras.json`, com a impressão digital das entradas.
- **Online.** Responde à consulta lendo a materialização. O que depende da data ou da pergunta é decidido na consulta, comparando a data com datas já materializadas. Se a impressão digital das entradas mudou, a materialização está desatualizada: o motor não responde com ela, recalcula na hora e informa a origem da resposta.

Conhecer não é autorizar: o resultado de uma regra nunca executa ação. O motor localiza, liga e confere. A interpretação e a decisão são de pessoa habilitada.

## Demonstração no navegador

`../docs/demo/` roda inteira no navegador, sem servidor, sobre o caso já calculado. Em um clone local, sirva a pasta `docs` e abra `/demo/` (por exemplo, `python3 -m http.server --directory docs`). Com o GitHub Pages ativo: https://gersonrolim.github.io/olb/demo/

Limites declarados: o navegador não executa o SHACL, então as regras vêm da execução antecipada, materializada no pacote. A decisão da fila é uma simulação em memória, sem gravar nada. O embedder é determinístico (n-gramas com hash, 512 dimensões): mostra o mecanismo, não a qualidade.

`python3 exportar_demo.py` regenera os dados da demonstração. `python3 testar_demo.py` (requer Node 18 ou superior) confere que o JavaScript responde como o Python em 29 chamadas, incluindo os hashes da cadeia de decisões.

## Limites declarados

- O embedder é de referência. Em produção, troca-se por um modelo de embeddings, sem mudar o contrato (texto para vetor unitário).
- SQLite no lugar de PostgreSQL. O rdflib guarda o grafo em memória, no lugar de um triplestore.
- A cadeia de hashes usa SHA-384, sem chave nem assinatura.
- As relações inferidas por IA nascem como proposta e só se tornam canônicas por decisão humana registrada.
