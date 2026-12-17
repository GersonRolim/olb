# Projeção OWL 2 DL da OLB: transformações e consequências inferenciais

Documento GERADO por `tools/gerar_projecao_dl.py`. Não edite à mão.

- Ontologia de origem: `https://w3id.org/olb` (arquivo `docs/olb.ttl`), versão 2.2.0, SHA-256 `6b7d032f17418e3d9a1e9a5202da8c7329bf1780987ac2ae3db84a8ad89669a3`.
- Projeção: `https://w3id.org/olb/dl` (arquivo `docs/olb-dl.ttl`), versão 2.2.0.
- Importações da projeção: `https://w3id.org/olb/vocab` e `https://w3id.org/olb/externos`.

## Transformação T1: remoção de axiomas de imagem para tipos fora do mapa de tipos de dados da OWL 2

Motivo: o perfil OWL 2 DL só admite os tipos de dados do mapa definido na especificação (OWL 2 Syntax, seção 4, mapa de tipos de dados; o item 4.7 trata dos instantes temporais e não inclui `xsd:date`). O `xsd:date` não consta dele.

Axiomas excluídos (15):

- `DataPropertyRange(olb:dataCompilacao xsd:date)`
- `DataPropertyRange(olb:dataDeliberacao xsd:date)`
- `DataPropertyRange(olb:dataEpigrafe xsd:date)`
- `DataPropertyRange(olb:dataJulgamento xsd:date)`
- `DataPropertyRange(olb:dataPublicacao xsd:date)`
- `DataPropertyRange(olb:dataPublicacaoDecisao xsd:date)`
- `DataPropertyRange(olb:dataRaiz xsd:date)`
- `DataPropertyRange(olb:dataRetificacao xsd:date)`
- `DataPropertyRange(olb:dataTransito xsd:date)`
- `DataPropertyRange(olb:fimEfeito xsd:date)`
- `DataPropertyRange(olb:fimVigencia xsd:date)`
- `DataPropertyRange(olb:geradaEm xsd:date)`
- `DataPropertyRange(olb:inicioAplicacaoObrigatoria xsd:date)`
- `DataPropertyRange(olb:inicioEfeito xsd:date)`
- `DataPropertyRange(olb:inicioVigencia xsd:date)`

Axiomas transformados: nenhum. Axiomas acrescentados: nenhum, além do cabeçalho da ontologia (IRI, versão, importações, origem).

## Consequências inferenciais

- Dependência inferencial não demonstrada de forma geral: a projeção tem escopo próprio e não é apresentada como logicamente equivalente à canônica. Um axioma de imagem para um tipo de dado só permitiria concluir que o valor é do tipo declarado.
- A projeção deixa de declarar que os valores dessas 15 propriedades são datas. Essa verificação continua nas regras SHACL da canônica (`sh:datatype xsd:date`).
- Comportamento observado no HermiT 1.4.x via ROBOT 1.9.11: uma propriedade funcional com dois valores `xsd:date` distintos não gera inconsistência. A unicidade da data (por exemplo, R91) é garantida pelo SHACL, e não pelo raciocinador. Detalhes no RVAO.

## O que a conformidade da projeção NÃO afirma

- Não afirma que todos os módulos da OLB estejam em OWL 2 DL. As ABoxes usam literais `xsd:date` e ficam fora do escopo, validadas por RDF, SHACL e SPARQL.
- Não afirma suporte do raciocinador à semântica de `xsd:date`.
