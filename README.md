# olb

Artefatos da Ontologia da Legislação Brasileira (OLB). Identificadores persistentes: https://w3id.org/olb

- `docs/` é o que o GitHub Pages publica (Settings, Pages, branch `main`, pasta `/docs`). A demonstração do motor fica em `docs/demo/`.
- `motor/` é o motor público de busca e o motor de regras (execução antecipada e consulta online), sob Apache 2.0. Ver `motor/README.md`.
- `lexjson/` (v2.0.0) traz os conversores entre o LexJson e o XML do LexML, nos dois sentidos, em Python e JavaScript, e a camada semântica da OLB sobre o LexJson. Ver `lexjson/README.md`.
- `SHA256SUMS.txt` traz a soma SHA-256 dos arquivos de `docs/`, gerada por `tools/gerar_somas.py`.
- Licença, em duas frases: cite os autores e diga se houve modificação. Os dados reais são fatos sobre atos oficiais, e não exigem nada.
- Em detalhe: CC BY 4.0 para o que os autores escreveram (`olb.ttl`, `vocab.ttl`, `shapes.ttl`, `caso`, `grafo-projetado`, `comunidades`, `decisoes-judiciais`, `testes-negativos`, `ht`, `correspondencia-lexml-olb`, `lexjson-exemplo` e os exemplos sintéticos de `lexjson/exemplos/`), CC0 1.0 para os fatos sobre atos oficiais (`cf`, `mh`, `pr`, `hi`) e Apache 2.0 para o código. Ver `LICENSE.md` e `NOTICE`.
- Contato: Gerson Rolim.

## Versão 2.1.0 (17 de dezembro de 2026)

A 2.1.0 separa, na ontologia e na ABox de exemplo, a decisão e a aplicação da epígrafe, da publicação e da vigência (Capítulo 15, seção 15.4 do livro). Nada do que existia na 2.0.0 deixou de funcionar. `shapes.ttl` passa de 89 para 93 regras (R91 a R94, com R57 ainda reservada), e os avisos passam de nove para onze e o catálogo (`vocab.ttl`) é o mesmo.

A versão 2.1.0 corrige a severidade efetiva das regras R36, R37, R63, R68, R74 e R75. Embora documentadas como avisos, suas formas não declaravam essa severidade, e a validação as reportava como violações. Agora produzem avisos. Aplicações que usam a severidade dos resultados devem considerar essa mudança.

O que entrou:

- Três propriedades em `olb.ttl`: `olb:dataDeliberacao` (data da deliberação do órgão emissor sobre o ato normativo, distinta de `olb:dataDecisao`, que registra a decisão de uma pessoa ou agente no Capítulo 23), `olb:inicioAplicacaoObrigatoria` (data a partir da qual a norma se aplica obrigatoriamente, quando a própria norma a separa da vigência) e `olb:condicaoDeAplicacao` (as situações às quais se refere a data de aplicação obrigatória. A ausência de marco separado é registrada em `rdfs:comment`).
- Em `docs/hierarquia-infralegal.ttl`: a decisão, a aplicação obrigatória da Resolução CNSP nº 496/2026 (05.01.2027, para contratos formados ou renovados) e as duas revogações reais, `olbv:revoga`, da Resolução CNSP nº 407/2021 pela nº 496 e da Resolução SUSEP nº 67/2025 pela nº 81, com os dois atos revogados. A Resolução SUSEP nº 81/2026 não traz data de aplicação separada: a ABox não preenche `olb:inicioAplicacaoObrigatoria` nem `olb:condicaoDeAplicacao` e registra a ausência em nota (`rdfs:comment`).
- Quatro regras: R91 (a deliberação é uma data única) e R92 (a aplicação obrigatória é uma data única e vem com a condição de aplicação, um texto com ao menos uma letra), que são violações, e R93 (deliberação posterior à epígrafe) e R94 (aplicação anterior à vigência), que são avisos, porque pedem conferência da fonte e a norma pode ter efeito retroativo. Testes negativos T92 a T99 em `docs/testes-negativos.ttl`.
- Demonstração no navegador (`docs/demo`) com cinco abas novas (doze no total, com as sete anteriores), montadas na exportação a partir dos arquivos do pacote: Ciclo de vida do ato (datas, condição de aplicação, revogações e fontes), Dados inválidos (valor original, valor alterado, regra e motivo), Consultas (seis perguntas em SPARQL com os resultados reais), Catálogo de regras (as 93 regras com os testes negativos executados) e Órgãos emissores e suas relações (autoria e publicação, vinculação administrativa, precedência normativa e nível da espécie).
- `tools/testar_hierarquia_infralegal.py`: doze conferências por consultas SPARQL (exige a biblioteca pyshacl e encerra com erro se ela faltar) que recuperam essas informações e conferem a conformidade com as 93 regras.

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

Testes: `python3 lexjson/testar.py` (acrescente `--xsd caminho/lexml-br-rigido.xsd` para validar no esquema oficial do LexML, que não acompanha o pacote), `python3 motor/testar.py`, `python3 motor/testar_demo.py` e `python3 motor/validar.py` e, desde a 2.1.0, `python3 tools/testar_hierarquia_infralegal.py`.

## Como citar

Rolim, Gerson; Rolim, Sueli. *OLB, Ontologia da Legislação Brasileira: artefatos do livro Do Barro ao Significado*. Zenodo, 2026. DOI de conceito, que cobre todas as versões e leva sempre à mais recente: [10.5281/zenodo.24085121](https://doi.org/10.5281/zenodo.24085121).

Cada versão publicada por Release no GitHub recebe também um DOI de versão no Zenodo. Os identificadores `https://w3id.org/olb` continuam sendo os nomes dos conceitos nos arquivos.
