# olb

Artefatos da Ontologia da Legislação Brasileira (OLB). Identificadores persistentes: https://w3id.org/olb

- `docs/` é o que o GitHub Pages publica (Settings, Pages, branch `main`, pasta `/docs`). A demonstração do motor fica em `docs/demo/`.
- `motor/` é o motor público de busca e o motor de regras (execução antecipada e consulta online), sob Apache 2.0. Ver `motor/README.md`.
- `lexjson/` (v2.0.0) traz os conversores entre o LexJson e o XML do LexML, nos dois sentidos, em Python e JavaScript, e a camada semântica da OLB sobre o LexJson. Ver `lexjson/README.md`.
- `SHA256SUMS.txt` traz a soma SHA-256 dos arquivos de `docs/`, gerada por `tools/gerar_somas.py`.
- Licença, em duas frases: cite os autores e diga se houve modificação. Os dados reais são fatos sobre atos oficiais, e não exigem nada.
- Em detalhe: CC BY 4.0 para o que os autores escreveram (`olb.ttl`, `vocab.ttl`, `shapes.ttl`, `caso`, `grafo-projetado`, `comunidades`, `decisoes-judiciais`, `testes-negativos`, `ht`, `correspondencia-lexml-olb`, `lexjson-exemplo` e os exemplos sintéticos de `lexjson/exemplos/`), CC0 1.0 para os fatos sobre atos oficiais (`cf`, `mh`, `pr`, `hi`) e Apache 2.0 para o código. Ver `LICENSE.md` e `NOTICE`.
- Contato: Gerson Rolim.

## Versão 2.3.1 (candidata local, 21 de dezembro de 2026)

Corretiva. Sem mudança no modelo. Acrescenta testes negativos isolados para as 93 regras (`tools/testar_negativos.py`), catálogo executável de perguntas de competência (`docs/perguntas-de-competencia.json`), cabeçalhos SPDX completos, `requirements.lock` e manifesto integral. Detalhes e limites no `CHANGELOG.md`. Instalação reproduzível: `pip install -r requirements.lock`.

## Versão 2.3.0 (19 de dezembro de 2026)

Acrescenta o roteador de modelos de referência, que decide para qual modelo de inteligência artificial um pedido pode ir. A ontologia, o catálogo e as 93 regras SHACL não mudam.

- `motor/roteador/`: classe do dado (público, restrito ou pessoal), custódia e exigências legais, qualidade medida, custo e latência, disponibilidade e reserva, nessa ordem. Os dois primeiros passos são restrição. Sem expressão regular, só biblioteca padrão do Python.
- Política em `motor/roteador/politica.json`: falha fechada (sem declaração, o dado é restrito), sem fallback pago, parada em erro 429 sem repetir e sem trocar de provedor. Traz as qualidades medidas na bateria real de 19 dez 2026, com data e tamanho da amostra, e o mínimo da tarefa geral (0,8), com sua justificativa e consequência.
- Adaptadores para Ollama (local) e Gemini (nuvem, faixa gratuita), máscara de CPF e e-mail, cache exato e cache por similaridade (experimental, só dado público, limiar ainda não validado), ambos com contexto de reutilização (modelo, versão da política e versão das fontes) e registro encadeado por hash. Para dado restrito ou pessoal, o registro guarda só o hash e o tamanho do texto. Para dado público, guarda também os primeiros 80 caracteres.
- Aba "Roteador" na interface do motor e na demonstração. No navegador ela só simula a decisão. A execução real exige servidor, modelos e `OLB_ROTEADOR_REAL=1`.
- `motor/bateria_real.py` e os resultados da bateria real em `docs/bateria-real-2026-12-19/`, com o relatório e seus limites. A amostra é pequena e o critério de qualidade é simples.

Como rodar o roteador:

```
python3 motor/testar_roteador.py
python3 motor/testar_demo.py
python3 motor/bateria_real.py --saida bateria_saida
```

A chave do Gemini, se usada, fica só em variável de ambiente (`GEMINI_API_KEY`) e nunca em arquivo versionado. Só texto sintético ou público vai à nuvem.

## Versão 2.2.0 (17 de dezembro de 2026)

Versão corretiva, resultado da auditoria independente da 2.1.1. A 2.1.1 e seu DOI (10.5281/zenodo.25343556) permanecem intactos. Todos os achados estão no Relatório de Validação e Auditoria Ontológica (RVAO), pasta `rvao/`.

O que mudou:

- Correção jurídica (AUD-07). Na ABox de hierarquia infralegal, o parágrafo único do art. 50 da Resolução CNSP nº 496/2026 estava descrito como faculdade, seguindo o resumo da comunicação da SUSEP. O Diário Oficial da União determina que os contratos emitidos ou renovados antes de 05.01.2027 observem a resolução quando vinculados a planos adaptados. A única tripla alterada é o `rdfs:comment` da Resolução.
- Entidades externas (AUD-01 e AUD-02). Novo módulo `docs/olb-externos.ttl`, importado por `docs/vocab.ttl`. Declara, com o tipo previsto pelo SKOS e pelo Dublin Core Terms, as entidades que a OLB usa. Declarar não equivale a importar a semântica desses vocabulários, e nenhum axioma do SKOS é reproduzido. Os mapeamentos LexML mantêm os mesmos termos e valores.
- Projeção OWL 2 DL (AUD-03). Novo módulo `docs/olb-dl.ttl`, com IRI própria (`https://w3id.org/olb/dl`), gerado por `tools/gerar_projecao_dl.py` e não mantido à mão. A única transformação é a remoção dos 15 axiomas de imagem para `xsd:date`, que a OWL 2 não admite. O significado das datas civis permanece na ontologia canônica. O manifesto das transformações e suas consequências inferenciais está em `docs/olb-dl-transformacoes.md`.
- Catálogo XML (AUD-09). `docs/catalog-v001.xml` resolve localmente as IRIs dos módulos, sem acesso à rede.
- Aciclicidade da precedência (AUD-05). Teste com caminho SPARQL, aplicado às ABoxes e a casos sintéticos. Não é uma regra nova: as 93 regras SHACL não mudaram.
- Porta de qualidade. O RVAO passa a ser entregável obrigatório de cada release, e `tools/rodar_todos_os_testes.py` executa toda a bateria.

Escopo da conformidade OWL 2 DL: vale para a projeção `olb-dl.ttl` e seu fechamento de importações. Não vale para todos os módulos da OLB, porque as ABoxes usam `xsd:date`. Nelas, a validade vem de RDF, SHACL e SPARQL. Nos testes documentados, o HermiT não produziu inconsistência para uma propriedade funcional com duas datas `xsd:date` diferentes, e por isso a unicidade das datas é garantida pelo SHACL (regra R91). Detalhes em `rvao/ESCOPOS-E-LIMITACOES.md`.

Como validar. Requisitos: Python 3.10 ou superior com as bibliotecas de `requirements.txt` (inclui `lxml`, usada pelo conversor LexJson), Node 18 ou superior (testes de paridade do navegador), e o ROBOT 1.9.11 (`robot.jar`) com Java 11 ou superior (testado com Java 21):

```
pip install -r requirements.txt
export OLB_ROBOT=/caminho/para/robot.jar
python3 tools/rodar_todos_os_testes.py
```

O ROBOT é usado só nas etapas do perfil OWL 2 DL e do raciocinador. As demais etapas rodam por scripts e bibliotecas Python.

Para o Protégé, abra `docs/olb-dl.ttl` com o catálogo `docs/catalog-v001.xml` para resolver as importações localmente.

## Versão 2.1.1 (17 de dezembro de 2026)

A 2.1.1 separa, na ontologia e na ABox de exemplo, a decisão e a aplicação da epígrafe, da publicação e da vigência (Capítulo 15, seção 15.4 do livro). Nada do que existia na 2.0.0 deixou de funcionar. `shapes.ttl` passa de 89 para 93 regras (R91 a R94, com R57 ainda reservada), e os avisos passam de nove para onze e o catálogo (`vocab.ttl`) é o mesmo.

A versão 2.1.1 corrige a severidade efetiva das regras R36, R37, R63, R68, R74 e R75. Embora documentadas como avisos, suas formas não declaravam essa severidade, e a validação as reportava como violações. Agora produzem avisos. Aplicações que usam a severidade dos resultados devem considerar essa mudança.

O que entrou:

- Três propriedades em `olb.ttl`: `olb:dataDeliberacao` (data da deliberação do órgão emissor sobre o ato normativo, distinta de `olb:dataDecisao`, que registra a decisão de uma pessoa ou agente no Capítulo 23), `olb:inicioAplicacaoObrigatoria` (data a partir da qual a norma se aplica obrigatoriamente, quando a própria norma a separa da vigência) e `olb:condicaoDeAplicacao` (as situações às quais se refere a data de aplicação obrigatória. A ausência de marco separado é registrada em `rdfs:comment`).
- Em `docs/hierarquia-infralegal.ttl`: a decisão, a aplicação obrigatória da Resolução CNSP nº 496/2026 (05.01.2027, para contratos formados ou renovados) e as duas revogações reais, `olbv:revoga`, da Resolução CNSP nº 407/2021 pela nº 496 e da Resolução SUSEP nº 67/2025 pela nº 81, com os dois atos revogados. A Resolução SUSEP nº 81/2026 não traz data de aplicação separada: a ABox não preenche `olb:inicioAplicacaoObrigatoria` nem `olb:condicaoDeAplicacao` e registra a ausência em nota (`rdfs:comment`).
- Quatro regras: R91 (a deliberação é uma data única) e R92 (a aplicação obrigatória é uma data única e vem com a condição de aplicação, um texto com ao menos uma letra), que são violações, e R93 (deliberação posterior à epígrafe) e R94 (aplicação anterior à vigência), que são avisos, porque pedem conferência da fonte e a norma pode ter efeito retroativo. Testes negativos T92 a T99 em `docs/testes-negativos.ttl`.
- Demonstração no navegador (`docs/demo`) com cinco abas novas (doze no total, com as sete anteriores), montadas na exportação a partir dos arquivos do pacote: Ciclo de vida do ato (datas, condição de aplicação, revogações e fontes), Dados inválidos (valor original, valor alterado, regra e motivo), Consultas (seis perguntas em SPARQL com os resultados reais), Catálogo de regras (as 93 regras com os testes negativos executados) e Órgãos emissores e suas relações (autoria e publicação, vinculação administrativa, precedência normativa e nível da espécie).
- `tools/testar_hierarquia_infralegal.py`: treze conferências por consultas SPARQL (exige a biblioteca pyshacl e encerra com erro se ela faltar) que recuperam essas informações e conferem a conformidade com as 93 regras.

Conferência dos atos revogados, com os limites de acesso de cada fonte:

- **Resolução CNSP nº 407/2021:** epígrafe (29.03.2021), deliberação (26.03.2021) e vigência (1º.04.2021) conferidas no documento oficial hospedado pela SUSEP. A publicação (31.03.2021, Seção 1, p. 162-163) consta do informativo do Conselho da Justiça Federal, fonte institucional. O fac-símile do DOU não foi lido diretamente.
- **Resolução SUSEP nº 67/2025:** deliberação (05.11.2025), epígrafe (06.11.2025) e vigência (08.11.2025) lidas na página 51 do DOU nº 213, de 07.11.2025, em reprodução do fac-símile hospedada por terceiro, e não no servidor da Imprensa Nacional. A publicação (07.11.2025, Seção 1, p. 51) está confirmada também no art. 17 da Resolução SUSEP nº 81/2026, em documento oficial da SUSEP.

## Versão 2.0.0 (15 de dezembro de 2026)

A 2.0.0 marca uma nova frente do pacote, a camada semântica da OLB sobre o LexJson. Nada do que existia na 1.1.0 deixou de funcionar.

O que entrou, sem alterar a ontologia, o catálogo nem as 89 regras (`olb.ttl`, `vocab.ttl` e `shapes.ttl` são os mesmos da 1.1.0, com as mesmas somas SHA-256):

- Conversores entre o LexJson e o XML do LexML (esquema 4.1.0), nos dois sentidos, em Python (`lexjson/conversor.py`) e JavaScript (`lexjson/lexjson.js`), com a mesma saída byte a byte. Sem expressão regular.
- Camada semântica da OLB sobre o LexJson (`lexjson/camada_semantica.py`): a relação entre normas, com tipo, estado e evidência, que o LexJson não registra. Só entra no grafo o que o arquivo sustenta.
- Exemplo sintético (`docs/lexjson-exemplo.ttl`), gerado pela camada a partir da Lei nº 99.002 sintética. Conforma às 89 regras.
- Correspondência entre os eventos do ciclo de vida do LexML e o catálogo da OLB, em SKOS (`docs/correspondencia-lexml-olb.ttl`).
- Aba LexJson na demonstração no navegador, só com o documento sintético.

O LexJson é o formato em JSON da Secretaria Especial para Assuntos Jurídicos (SAJ), da Casa Civil da Presidência da República. O mérito do formato é da SAJ. Os conversores são da obra, escritos a partir dos exemplos consultados, e não são oficiais. Nenhum arquivo da SAJ acompanha o pacote.

Testes: `python3 lexjson/testar.py` (acrescente `--xsd caminho/lexml-br-rigido.xsd` para validar no esquema oficial do LexML, que não acompanha o pacote), `python3 motor/testar.py`, `python3 motor/testar_demo.py` e `python3 motor/validar.py` e, desde a 2.1.1, `python3 tools/testar_hierarquia_infralegal.py`.

## Como citar

Rolim, Gerson; Rolim, Sueli. *OLB, Ontologia da Legislação Brasileira: artefatos do livro Do Barro ao Significado*. Zenodo, 2026. DOI de conceito, que cobre todas as versões e leva sempre à mais recente: [10.5281/zenodo.24085121](https://doi.org/10.5281/zenodo.24085121).

Cada versão publicada por Release no GitHub recebe também um DOI de versão no Zenodo. Os identificadores `https://w3id.org/olb` continuam sendo os nomes dos conceitos nos arquivos.
