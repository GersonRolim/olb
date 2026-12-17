# RELATÓRIO FINAL DE AUDITORIA TÉCNICO-CIENTÍFICA

## Ontologia da Legislação Brasileira (OLB) v2.1.1

**Data:** 17 de dezembro de 2026  
**Responsável:** Gerson Rolim  
**Projeto editorial:** Do Barro ao Significado: Ontologia da legislação brasileira para a era da inteligência artificial  
**Destinatário:** Claude, responsável pela revisão técnica e editorial do projeto  
**Status:** Diagnóstico técnico concluído no escopo auditado, com não conformidades identificadas e pendência de conferência jurídica.

---

## 1. Sumário executivo

Foi realizada uma auditoria técnico-científica da OLB v2.1.1, abrangendo a integridade dos artefatos publicados, a correspondência entre os repositórios, a resolução dos identificadores persistentes, a validade sintática RDF/Turtle, as restrições SHACL, os testes SPARQL, a conformidade com o perfil OWL 2 DL, a satisfatibilidade das classes e o processamento lógico da ontologia pelo HermiT.

A auditoria também verificou a preservação das informações da ABox infralegal durante a integração com a TBox e o vocabulário.

Os resultados demonstram que:

- Os artefatos publicados apresentam integridade criptográfica.
- Os conteúdos dos arquivos comparados entre GitHub e Zenodo são idênticos.
- Os arquivos Turtle auditados são sintaticamente válidos.
- Os testes funcionais SPARQL e SHACL executados foram aprovados.
- Não foram identificadas classes nomeadas insatisfatíveis na TBox integrada ao vocabulário pelo HermiT.
- O HermiT processou a ontologia integrada com a ABox infralegal sem erros reportados.
- As 77 triplas originais da ABox infralegal foram integralmente preservadas durante a integração.
- A versão publicada não está em conformidade formal com o perfil OWL 2 DL.
- Foram identificadas questões relacionadas às declarações de entidades externas, à interpretação de propriedades SKOS, ao datatype xsd:date e à negociação de conteúdo do vocabulário.

**Parecer conclusivo:** a OLB v2.1.1 apresenta resultados positivos de integridade, validade sintática, validação funcional e processamento lógico no escopo auditado. Entretanto, não pode ser declarada formalmente conforme ao perfil OWL 2 DL.

Não foi identificada evidência que justifique o redesenho do modelo conceitual da ontologia. Os achados indicam a necessidade de avaliar ajustes na formalização, na interoperabilidade semântica e na distribuição dos artefatos.

Recomenda-se preservar a versão 2.1.1 publicada e preparar uma versão corretiva, preferencialmente v2.1.2, desde que as alterações não impliquem incompatibilidades que exijam outra classificação de versionamento.

---

## 2. Identificação da versão auditada

| Elemento | Identificação |
|---|---|
| Ontologia | Ontologia da Legislação Brasileira |
| Sigla | OLB |
| Versão | 2.1.1 |
| Data de publicação | 17/12/2026 |
| DOI da versão | 10.5281/zenodo.25343556 |
| DOI conceitual | 10.5281/zenodo.24085121 |
| Repositório | GersonRolim/olb |
| Commit de publicação informado | 5d556ab |
| IRI da ontologia | https://w3id.org/olb |
| IRI do vocabulário | https://w3id.org/olb/vocab |
| IRI da ABox infralegal | https://w3id.org/olb/hi |
| IRI dos testes infralegais | https://w3id.org/olb/ht |

DOI específico:

https://doi.org/10.5281/zenodo.25343556

DOI conceitual:

https://doi.org/10.5281/zenodo.24085121

A versão publicada deve permanecer preservada como registro científico e histórico, independentemente das correções posteriores.

---

## 3. Ambiente e metodologia de auditoria

### 3.1. Ferramentas utilizadas

| Ferramenta | Versão |
|---|---|
| Protégé | 5.6.9 |
| HermiT no Protégé | 1.4.3.456 |
| ROBOT | 1.9.11 |
| OWL API do Protégé | 4.5.29 |
| RDFLib | 7.6.0 |
| pySHACL | 0.40.2 |
| OWL-RL | 7.6.2 |
| Java | OpenJDK Temurin 11.0.25+9 |
| Plataforma | macOS, Apple Silicon |

A versão específica do HermiT incorporado ao ROBOT deverá ser registrada separadamente caso seja necessária a reprodução estrita do ambiente.

### 3.2. Princípios metodológicos

A auditoria distinguiu seis dimensões independentes:

1. Integridade dos artefatos.
2. Validade sintática.
3. Conformidade com perfis formais.
4. Consistência lógica e satisfatibilidade.
5. Fidelidade semântica ao domínio.
6. Correção jurídica do conhecimento representado.

Nenhuma dessas dimensões foi utilizada isoladamente como evidência suficiente das demais.

Os testes foram executados sobre os artefatos publicados e sobre cópias locais destinadas exclusivamente à auditoria.

Não foram realizadas correções deliberadas nos arquivos ontológicos originais antes da execução dos testes.

---

## 4. Integridade e correspondência dos artefatos

### 4.1. Integridade dos arquivos ZIP

Foram comparados o arquivo ZIP local e o arquivo ZIP publicado no Zenodo.

| Elemento | Resultado |
|---|---|
| MD5 do ZIP local | f118aa4e6581384ded7b89d510de4cb7 |
| MD5 do ZIP do Zenodo | 61f7989bd892e40493a61ec54bc327a6 |
| Tamanho do ZIP do Zenodo | 279.053 bytes |
| Entradas no ZIP do Zenodo | 93 |
| Arquivos efetivos comparados | 82 |
| Arquivos com conteúdo divergente | 0 |

Embora os contêineres ZIP apresentem hashes distintos, a comparação individual dos 82 arquivos, desconsiderando a diferença no diretório raiz, demonstrou identidade de conteúdo byte a byte.

A diferença entre os hashes dos contêineres não caracteriza divergência entre os conteúdos internos comparados.

### 4.2. Manifesto SHA-256

Foi executado:

```bash
shasum -a 256 -c SHA256SUMS.txt
```

Resultado:

**16 arquivos verificados. 16 aprovados. Nenhuma divergência.**

Arquivos cobertos pelo manifesto:

- docs/caso.ttl
- docs/comunidades.ttl
- docs/correspondencia-lexml-olb.ttl
- docs/decisoes-judiciais.ttl
- docs/grafo-projetado.ttl
- docs/hierarquia-infralegal.ttl
- docs/index.html
- docs/lexjson-exemplo.ttl
- docs/linhagem-constitucional.ttl
- docs/marcos-historicos.ttl
- docs/olb.ttl
- docs/producao-da-norma.ttl
- docs/shapes.ttl
- docs/testes-hierarquia-infralegal.ttl
- docs/testes-negativos.ttl
- docs/vocab.ttl

O manifesto cobre 16 arquivos, não a totalidade dos 82 arquivos da distribuição. A comparação individual dos conteúdos dos ZIPs constitui evidência complementar.

### 4.3. Parecer

**APROVADO no escopo verificado.**

---

## 5. Identificadores persistentes e publicação

Foram verificadas seis URLs relacionadas aos identificadores persistentes, aos artefatos publicados e aos DOIs.

| Verificação | Resultado |
|---|---|
| Resolução de /hi | HTTP 200 |
| Resolução de /ht | HTTP 200 |
| Acesso direto à ABox infralegal | HTTP 200 |
| Acesso direto aos testes infralegais | HTTP 200 |
| Resolução do DOI da versão | HTTP 200 |
| Resolução do DOI conceitual | HTTP 200 |

Os identificadores /hi e /ht resolveram para os respectivos arquivos Turtle hospedados no GitHub Pages.

O tipo de conteúdo final observado foi:

```text
text/turtle; charset=utf-8
```

Os dois DOIs resolveram para o registro correspondente à versão 2.1.1 no momento da auditoria.

### 5.1. Negociação de conteúdo do vocabulário

O comportamento observado para https://w3id.org/olb/vocab foi:

| Cabeçalho Accept | Resultado |
|---|---|
| text/turtle | Arquivo Turtle |
| text/html | Página HTML |
| application/rdf+xml | Página HTML |
| application/ld+json | Página HTML |
| application/owl+xml | Página HTML |
| */* | Página HTML |

O arquivo Turtle obtido diretamente do GitHub Pages apresentou identidade criptográfica com o arquivo local publicado no Zenodo.

SHA-256:

```text
28c5ab5198fa354992b63729fdec3713965cf88518c009bf50c37fe26ed28eb4
```

A negociação de conteúdo funcionou para solicitações explícitas de Turtle, mas apresentou uma limitação de interoperabilidade para clientes que utilizam outros cabeçalhos Accept.

Essa limitação constitui uma hipótese plausível para a dificuldade inicial de resolução da importação pelo Protégé. O cabeçalho HTTP efetivamente enviado pelo Protégé não foi capturado, portanto a relação causal não está definitivamente comprovada.

A importação local foi resolvida mediante a criação de um catálogo XML OASIS, sem alteração dos arquivos ontológicos originais.

### 5.2. Parecer

**APROVADO quanto à resolução dos identificadores testados, com ressalva de interoperabilidade na negociação de conteúdo do vocabulário.**

---

## 6. Validade sintática RDF/Turtle

Foram processados 15 arquivos Turtle com RDFLib.

| Indicador | Resultado |
|---|---:|
| Arquivos processados | 15 |
| Arquivos sintaticamente válidos | 15 |
| Erros de parsing | 0 |
| Total agregado de triplas processadas | 5.414 |

Não foram identificados erros sintáticos nos arquivos auditados.

### Parecer

**APROVADO.**

A validade RDF/Turtle não implica automaticamente conformidade com OWL 2 DL.

---

## 7. Validação funcional SPARQL e SHACL

### 7.1. Testes SPARQL

Foram executados testes sobre os casos sintéticos e sobre a ABox infralegal real.

Os quatro cenários sintéticos relacionados à regra R88 apresentaram os resultados esperados.

Os testes relacionados às regras R36 e R63 também apresentaram os resultados esperados.

Foram executadas dez verificações SPARQL sobre a ABox real, todas aprovadas.

### 7.2. Regra R88

A regra R88 verifica situações nas quais:

- Existe conflito normativo declarado.
- As normas apresentam o mesmo nível hierárquico.
- Existe precedência normativa entre os respectivos emissores.
- Não está explicitado o critério hierárquico correspondente.

A regra possui severidade Warning.

A precedência entre emissores é consultada por meio de caminhos SPARQL, utilizando o operador de caminho de comprimento positivo.

A propriedade olb:precedeNormativamente é declarada assimétrica e irreflexiva, sem declaração de transitividade.

Essa decisão preserva sua condição de propriedade simples para as restrições relevantes de OWL 2 DL.

**Ressalva:** assimetria e irreflexividade não garantem, isoladamente, a ausência de ciclos indiretos com três ou mais elementos.

Recomenda-se avaliar a inclusão de um teste explícito de aciclicidade por SHACL/SPARQL.

### 7.3. Validação SHACL

A ABox infralegal foi validada perante o conjunto de 93 regras SHACL.

| Severidade | Quantidade |
|---|---:|
| Violation | 82 |
| Warning | 11 |
| Total | 93 |

A ABox real apresentou conformidade no teste executado.

Os casos negativos associados às regras R91, R92, R93 e R94 produziram os resultados esperados, respeitando suas respectivas severidades.

### 7.4. Auditoria automatizada da ABox

Foi executado um conjunto de 13 verificações automatizadas.

Resultado:

**13 verificações aprovadas. Zero falhas.**

O conjunto contemplou:

- Datas normativas.
- Ordenação entre deliberação, epígrafe e publicação.
- Distinção entre vigência e aplicação obrigatória.
- Revogações.
- Limites temporais inclusivos e exclusivos.
- Identificação de emissores e publicadores.
- Conformidade SHACL.
- Comportamento dos casos negativos.

Esses resultados comprovam a correspondência com as expectativas codificadas nos testes. Não substituem a conferência jurídica em fonte primária.

### Parecer

**APROVADO no escopo funcional testado.**

---

## 8. Auditoria lógica no Protégé

### 8.1. Carregamento da TBox

A TBox foi aberta no Protégé 5.6.9.

A importação do vocabulário foi inicialmente afetada por dificuldades de resolução remota.

Foi criado um catálogo local para associar as IRIs da ontologia e do vocabulário aos arquivos originais da distribuição auditada.

Após a resolução local da importação, foram observados:

| Indicador | TBox isolada | TBox + vocabulário |
|---|---:|---:|
| Axiomas | 824 | 1.524 |
| Axiomas lógicos | 346 | 504 |
| Declarações | 169 | 177 |
| Classes | 45 | 46 |
| Propriedades de objeto | 64 | 64 |
| Propriedades de dados | 57 | 57 |
| Indivíduos | 0 | 158 |
| Propriedades de anotação | 11 | 26 |

Os números correspondem às métricas apresentadas pelo Protégé durante a auditoria.

### 8.2. Satisfatibilidade das classes

Foi utilizado o HermiT 1.4.3.456.

Após a classificação da ontologia, foi executada uma DL Query para owl:Nothing.

Resultado:

- Classes equivalentes a owl:Nothing: apenas owl:Nothing.
- Subclasses adicionais de owl:Nothing: nenhuma.
- Reasoner ativo.

Não foram identificadas classes nomeadas insatisfatíveis no conjunto efetivamente processado.

### Parecer

**RESULTADO POSITIVO DE SATISFATIBILIDADE NO ESCOPO PROCESSADO.**

O resultado não constitui certificação de conformidade formal com OWL 2 DL.

---

## 9. Validação formal OWL 2 DL

A validação foi executada utilizando ROBOT 1.9.11 e o perfil DL da OWL API.

### 9.1. TBox original com vocabulário importado

Comando executado:

```bash
"$OLB_JAVA" -jar "$OLB_ROBOT" validate-profile \
  --input "$OLB_DOCS/olb.ttl" \
  --catalog "$OLB_DOCS/catalog-v001.xml" \
  --profile DL \
  --output "$OLB_AUDIT/01-OWL2DL-TBox-vocab.txt"
```

Código de saída: 1.

Resultado:

| Categoria | Ocorrências |
|---|---:|
| Uso de propriedades de anotação não declaradas | 443 |
| Uso de classes não declaradas | 181 |
| Uso de datatype não declarado | 15 |
| Total | 639 |

As 639 ocorrências concentram-se em 14 entidades distintas.

### 9.2. Propriedades de anotação não declaradas

| Entidade | Ocorrências |
|---|---:|
| skos:prefLabel | 158 |
| skos:inScheme | 129 |
| skos:definition | 80 |
| skos:closeMatch | 25 |
| skos:notation | 20 |
| skos:note | 19 |
| skos:relatedMatch | 2 |
| dcterms:creator | 4 |
| dcterms:created | 2 |
| dcterms:modified | 2 |
| dcterms:license | 2 |
| Total | 443 |

### 9.3. Classes não declaradas

| Entidade | Ocorrências |
|---|---:|
| skos:Concept | 154 |
| skos:ConceptScheme | 27 |
| Total | 181 |

### 9.4. Datatype não declarado

As 15 ocorrências referem-se a xsd:date, utilizado como range das seguintes propriedades:

- olb:dataCompilacao
- olb:dataTransito
- olb:dataPublicacaoDecisao
- olb:dataRetificacao
- olb:dataRaiz
- olb:dataJulgamento
- olb:inicioAplicacaoObrigatoria
- olb:fimEfeito
- olb:geradaEm
- olb:dataDeliberacao
- olb:dataEpigrafe
- olb:dataPublicacao
- olb:fimVigencia
- olb:inicioEfeito
- olb:inicioVigencia

### Parecer

**REPROVADO quanto à conformidade formal com OWL 2 DL.**

As 639 ocorrências não correspondem a 639 erros conceituais independentes. São ocorrências repetidas de um conjunto restrito de problemas de formalização.

---

## 10. Integração da TBox, do vocabulário e da ABox infralegal

Foi criado um artefato temporário exclusivamente destinado à auditoria.

Comando executado:

```bash
"$OLB_JAVA" -jar "$OLB_ROBOT" merge \
  --input "$OLB_DOCS/olb.ttl" \
  --input "$OLB_DOCS/vocab.ttl" \
  --input "$OLB_DOCS/hierarquia-infralegal.ttl" \
  --catalog "$OLB_DOCS/catalog-v001.xml" \
  --output "$OLB_AUDIT/02-OLB-integrada.owl"
```

Resultado:

- Código de saída: 0.
- Artefato gerado: 02-OLB-integrada.owl.
- Tamanho aproximado: 201 KB.

### 10.1. Validação do perfil OWL 2 DL integrado

A ontologia integrada foi submetida novamente ao ROBOT validate-profile.

Resultado:

| Categoria | Original | Integrada |
|---|---:|---:|
| Propriedades de anotação não declaradas | 443 | 0 |
| Classes não declaradas | 181 | 0 |
| Datatypes não declarados | 15 | 0 |
| Violações associadas ao uso de datatype definido em literais | 0 | 21 |
| Total | 639 | 21 |

A redução quantitativa foi de 96,71%.

Entretanto, essa redução não representa uma correção efetiva dos arquivos originais.

A OWL API introduziu automaticamente declarações durante o processo de integração e serialização.

### 10.2. Violações remanescentes

Todas as 21 violações remanescentes estão associadas a literais xsd:date.

| Propriedade | Ocorrências |
|---|---:|
| olb:dataPublicacao | 4 |
| olb:dataEpigrafe | 4 |
| olb:dataDeliberacao | 4 |
| olb:inicioVigencia | 4 |
| olb:fimVigencia | 2 |
| olb:inicioEfeito | 2 |
| olb:inicioAplicacaoObrigatoria | 1 |
| Total | 21 |

### Parecer

**INTEGRAÇÃO EXECUTADA COM SUCESSO.**

**CONFORMIDADE OWL 2 DL DO ARTEFATO INTEGRADO: REPROVADA.**

---

## 11. Fidelidade semântica das declarações SKOS

Foi realizada uma comparação direta entre as declarações existentes nos arquivos RDF originais e aquelas introduzidas no artefato integrado.

| Entidade | Original | Integrada | Natureza esperada |
|---|---|---|---|
| skos:Concept | Ausente | Class | Class |
| skos:ConceptScheme | Ausente | Class | Class |
| skos:prefLabel | Ausente | AnnotationProperty | AnnotationProperty |
| skos:definition | Ausente | AnnotationProperty | AnnotationProperty |
| skos:note | Ausente | AnnotationProperty | AnnotationProperty |
| skos:inScheme | Ausente | AnnotationProperty | ObjectProperty |
| skos:closeMatch | Ausente | AnnotationProperty | ObjectProperty |
| skos:relatedMatch | Ausente | AnnotationProperty | ObjectProperty |
| skos:notation | Ausente | AnnotationProperty | DatatypeProperty |
| xsd:date | Ausente | Datatype | Fora do mapa padrão de datatypes OWL 2 |

Foram identificadas quatro propriedades SKOS interpretadas automaticamente como propriedades de anotação, em desacordo com sua natureza na formalização OWL do SKOS:

- skos:inScheme
- skos:closeMatch
- skos:relatedMatch
- skos:notation

Essa interpretação pode limitar as inferências disponíveis sobre as relações representadas.

A correção não deve consistir simplesmente em reproduzir as declarações geradas automaticamente pela OWL API.

Deve-se avaliar a formalização oficial do SKOS, os domínios, os ranges, as relações entre propriedades e os efeitos sobre os mapeamentos existentes, particularmente aqueles relacionados ao LexML.

Também deverá ser avaliada a eventual utilização de IRIs simultaneamente como classes e indivíduos, distinguindo o punning permitido em OWL 2 DL de construções incompatíveis.

### Parecer

**NÃO CONFORMIDADE DE FORMALIZAÇÃO E INTEROPERABILIDADE SEMÂNTICA IDENTIFICADA.**

Não foi demonstrada corrupção dos grafos RDF originais.

---

## 12. Representação da temporalidade jurídica

A auditoria identificou xsd:date como o principal ponto remanescente de incompatibilidade com o perfil OWL 2 DL após a integração.

O datatype xsd:date é apropriado para representar datas civis em RDF, mas não integra o mapa padrão de datatypes exigido por OWL 2.

Sua utilização em RDF e SHACL não deve ser confundida com suporte obrigatório pelos reasoners OWL 2 DL.

### 12.1. Princípio arquitetural

Uma data jurídica não deve ser convertida indiscriminadamente em um instante temporal apenas para satisfazer um validador.

Por exemplo:

```text
2027-01-05
```

não representa necessariamente a mesma informação jurídica que:

```text
2027-01-05T00:00:00Z
```

A segunda representação introduz horário e referência temporal que podem não estar expressos na norma.

### 12.2. Recomendação

Preservar xsd:date na representação canônica da temporalidade jurídica até que uma alternativa seja formalmente avaliada.

Considerar, entre outras possibilidades, uma arquitetura que distinga:

- Núcleo ontológico formal compatível com OWL 2 DL.
- Camada de vocabulários e mapeamentos semânticos.
- Camada RDF de representação temporal.
- Camada SHACL de validação.
- Camada SPARQL de consultas e regras temporais.
- Eventual projeção lógica para processamento por reasoners.

Essa arquitetura é uma proposta a avaliar, não uma decisão já implementada.

A projeção, caso adotada, deverá apresentar regras explícitas de transformação, rastreabilidade, preservação do significado e limitações inferenciais.

---

## 13. Preservação das informações durante a integração

### 13.1. Literais temporais

Foi realizada uma comparação direta dos literais xsd:date antes e depois da integração.

| Indicador | Resultado |
|---|---:|
| Literais temporais originais | 25 |
| Literais temporais preservados | 23 |
| Literais ausentes | 2 |
| Literais adicionados | 0 |

Os dois literais ausentes pertencem aos metadados do vocabulário:

| Propriedade | Valor |
|---|---|
| dcterms:created | 2026-10-02 |
| dcterms:modified | 2026-12-11 |

Ambos estão associados à IRI https://w3id.org/olb/vocab.

Nenhum literal temporal jurídico da ABox infralegal foi perdido.

A ausência dos dois metadados é compatível com o tratamento das anotações dos cabeçalhos das ontologias durante a integração. Essa ausência deve permanecer documentada.

### 13.2. Preservação integral das triplas da ABox infralegal

Foi executada uma comparação por igualdade direta entre as triplas da ABox original e as triplas da ontologia integrada.

Resultado:

```text
Triplas totais da ABox: 77
Triplas sem blank nodes: 77
Triplas com blank nodes: 0
Triplas preservadas: 77
Triplas ausentes: 0
```

**Taxa de preservação das triplas originais da ABox infralegal: 100%.**

A ausência de blank nodes tornou desnecessária uma comparação adicional por isomorfismo para esse grafo.

O resultado comprova que todas as triplas originais da ABox estão presentes no artefato integrado.

Não comprova, isoladamente, a equivalência semântica integral entre as ontologias nem a ausência de novas interpretações introduzidas pelas declarações automáticas.

### Parecer

**APROVADO quanto à preservação integral das triplas originais da ABox infralegal.**

---

## 14. Processamento lógico da ontologia integrada pelo HermiT

Foi executado:

```bash
"$OLB_JAVA" -jar "$OLB_ROBOT" reason \
  --input "$OLB_AUDIT/02-OLB-integrada.owl" \
  --reasoner HermiT \
  --output "$OLB_AUDIT/04-OLB-HermiT.owl" \
  > "$OLB_AUDIT/04-HermiT.log" 2>&1
```

Resultado:

| Indicador | Resultado |
|---|---|
| Código de saída | 0 |
| Erros registrados no log | Nenhum |
| Artefato gerado | 04-OLB-HermiT.owl |
| Tamanho aproximado | 200 KB |

Não foram fornecidos parâmetros explícitos na linha de comando para ignorar datatypes incompatíveis.

Entretanto, a configuração interna efetivamente utilizada pelo ROBOT e pelo HermiT quanto a datatypes não suportados não foi inspecionada.

### Parecer

**PROCESSAMENTO LÓGICO CONCLUÍDO COM SUCESSO.**

O resultado constitui evidência positiva de consistência no escopo efetivamente processado pelo reasoner.

Não autoriza afirmar:

- Que a OLB v2.1.1 está em conformidade com OWL 2 DL.
- Que todos os datatypes foram interpretados com sua semântica pretendida.
- Que todas as inferências temporais juridicamente relevantes foram realizadas.
- Que a totalidade dos módulos da distribuição foi submetida conjuntamente ao HermiT.
- Que existe uma prova formal irrestrita de consistência da ontologia publicada.

---

## 15. Registro consolidado dos achados

### AUD-01. Ausência de declarações explícitas de entidades externas

**Prioridade proposta:** alta.

**Evidência:** 443 ocorrências relacionadas a propriedades de anotação e 181 ocorrências relacionadas a classes não declaradas.

**Impacto:** dependência da interpretação automática das ferramentas e ausência de conformidade formal com OWL 2 DL.

**Recomendação:** avaliar a declaração explícita ou importação controlada das entidades externas, respeitando suas especificações e semântica.

**Critério de aceite:** eliminação das violações por entidades não declaradas no artefato destinado à conformidade OWL 2 DL.

### AUD-02. Interpretação inadequada de propriedades SKOS

**Prioridade proposta:** alta.

**Evidência:** skos:inScheme, skos:closeMatch, skos:relatedMatch e skos:notation foram interpretadas automaticamente como AnnotationProperty.

**Impacto:** potencial perda de capacidade inferencial e divergência em relação à formalização oficial do SKOS.

**Recomendação:** revisar a tipagem dessas propriedades, os mapeamentos existentes e as consequências lógicas da correção.

**Critério de aceite:** preservação da natureza semântica pretendida, ausência de incompatibilidades introduzidas e aprovação dos testes de regressão.

### AUD-03. Incompatibilidade de xsd:date com OWL 2 DL

**Prioridade proposta:** alta.

**Evidência:** 15 ocorrências no artefato original e 21 violações associadas aos literais no artefato integrado.

**Impacto:** impossibilidade de declarar conformidade integral com o perfil OWL 2 DL e potencial limitação de interoperabilidade entre reasoners.

**Recomendação:** preservar a representação jurídica das datas e avaliar alternativas formais ou uma projeção lógica específica.

**Critério de aceite:** conformidade formal do artefato declarado como OWL 2 DL, sem perda ou alteração injustificada do significado das datas jurídicas.

### AUD-04. Negociação de conteúdo do vocabulário

**Prioridade proposta:** média.

**Evidência:** o identificador /vocab entrega Turtle quando solicitado explicitamente, mas retorna HTML para outros cabeçalhos Accept testados.

**Impacto:** potencial dificuldade de importação automática por ferramentas semânticas.

**Recomendação:** revisar a configuração do identificador persistente e disponibilizar um mecanismo de resolução interoperável, incluindo documentação e catálogo local quando apropriado.

**Critério de aceite:** importação reproduzível do vocabulário pelas ferramentas suportadas e negociação de conteúdo documentada.

### AUD-05. Aciclicidade da precedência normativa

**Classificação:** melhoria preventiva.

**Prioridade proposta:** média.

**Evidência:** assimetria e irreflexividade não são suficientes para impedir todos os ciclos indiretos.

**Impacto:** possibilidade teórica de representação de cadeias circulares de precedência.

**Recomendação:** avaliar uma restrição SHACL/SPARQL específica para detecção de ciclos.

**Critério de aceite:** aprovação de cadeias acíclicas e detecção de ciclos diretos e indiretos nos casos sintéticos.

Não foi demonstrada a existência de ciclos reais na ABox auditada.

### AUD-06. Preservação de metadados durante a integração

**Classificação:** limitação metodológica e de empacotamento.

**Prioridade proposta:** baixa.

**Evidência:** dois literais de metadados do vocabulário não foram preservados no artefato integrado.

**Impacto:** perda de metadados de proveniência no artefato derivado.

**Recomendação:** documentar a natureza derivada do artefato integrado e avaliar a preservação explícita da proveniência quando esse artefato for distribuído.

**Critério de aceite:** rastreabilidade inequívoca entre o artefato integrado e seus módulos de origem.

---

## 16. Pendência de auditoria jurídica

A auditoria técnica não substitui a validação jurídica do conteúdo da ABox.

Permanece pendente a conferência literal, em fonte primária, do art. 50 e de seu parágrafo único da Resolução CNSP nº 496/2026.

A questão central consiste em determinar se a norma estabelece uma faculdade ou uma obrigação condicionada para os contratos anteriores vinculados a planos adaptados.

Deverão ser confrontados:

1. O texto oficial publicado no Diário Oficial da União.
2. A representação em hierarquia-infralegal.ttl.
3. A propriedade olb:condicaoDeAplicacao.
4. Os comentários associados às instâncias.
5. A Tabela 15.1 do livro.
6. A redação da seção 15.4.
7. A nota 224.

Deve ser preservada a distinção entre:

- Data de deliberação.
- Data de epígrafe.
- Data de publicação.
- Início de vigência.
- Início de aplicação obrigatória.
- Condições de aplicação.
- Revogação.
- Eventual aplicação a relações jurídicas anteriores.

A propriedade olb:condicaoDeAplicacao utiliza atualmente xsd:string.

Consequentemente, a condição jurídica encontra-se registrada como informação textual. Não deve ser apresentada como regra executável de aplicabilidade sem que exista uma formalização adicional capaz de produzir essa inferência.

A eventual divergência entre o texto normativo e sua representação deverá ser corrigida na próxima versão, caso confirmada.

**Status: pendência jurídica não encerrada.**

---

## 17. Matriz final de resultados

| Dimensão | Resultado |
|---|---|
| Integridade criptográfica do ZIP | Aprovada |
| Identidade dos conteúdos comparados | 82/82 |
| Manifesto SHA-256 | 16/16 |
| Validade RDF/Turtle | 15/15 |
| Identificadores persistentes testados | 6/6 |
| Negociação de conteúdo de /hi e /ht | Aprovada |
| Testes SPARQL executados | Aprovados |
| Validação SHACL | Aprovada |
| Auditoria automatizada da ABox | 13/13 |
| Testes negativos executados | Aprovados |
| Satisfatibilidade da TBox e do vocabulário | Resultado positivo |
| Processamento lógico da ontologia integrada | Bem-sucedido |
| Preservação das datas jurídicas | Aprovada |
| Preservação das triplas da ABox | 77/77 |
| Perfil OWL 2 DL original | Reprovado: 639 ocorrências |
| Perfil OWL 2 DL integrado | Reprovado: 21 ocorrências |
| Formalização das propriedades SKOS | Requer revisão |
| Negociação de conteúdo do vocabulário | Requer melhoria |
| Aciclicidade da precedência normativa | Melhoria preventiva |
| Preservação de metadados na integração | Ressalva documentada |
| Conferência jurídica do art. 50 | Pendente |

---

## 18. Artefatos de evidência

Os artefatos produzidos durante a auditoria estão armazenados localmente em:

```text
~/Downloads/OLB-v2.1.1-auditoria/
```

| Artefato | Finalidade |
|---|---|
| 01-OWL2DL-TBox-vocab.txt | Relatório de conformidade da TBox e do vocabulário |
| 02-OLB-integrada.owl | Ontologia integrada para auditoria |
| 03-OWL2DL-integrada.txt | Relatório de conformidade da ontologia integrada |
| 04-OLB-HermiT.owl | Artefato resultante do processamento lógico |
| 04-HermiT.log | Registro da execução do HermiT |

Também deverão ser preservados:

- Resultados da verificação SHA-256.
- Resultados da comparação dos arquivos ZIP.
- Resultados dos testes SPARQL e SHACL.
- Resultados dos testes HTTP e de negociação de conteúdo.
- Resultados da comparação das declarações SKOS.
- Resultados da comparação dos literais temporais.
- Resultados da comparação das 77 triplas da ABox.
- Capturas de tela da classificação e da DL Query no Protégé.
- Catálogo XML utilizado para resolução local das importações.
- Identificação e versões das ferramentas utilizadas.

Recomenda-se gerar um manifesto SHA-256 específico para o conjunto de evidências da auditoria.

Os artefatos derivados não devem substituir os arquivos originais publicados no Zenodo.

---

## 19. Recomendações para a próxima versão

### 19.1. Preservação da versão 2.1.1

Não modificar retroativamente a versão publicada.

Não substituir o ZIP associado ao DOI específico.

Não alterar silenciosamente o conteúdo dos artefatos históricos.

Não utilizar a integração temporária como substituta da distribuição oficial.

### 19.2. Planejamento da versão corretiva

A próxima versão deverá ser precedida de uma análise de impacto contemplando:

1. Declarações explícitas das entidades externas.
2. Formalização das propriedades SKOS.
3. Representação da temporalidade jurídica.
4. Estratégia de conformidade OWL 2 DL.
5. Negociação de conteúdo.
6. Detecção de ciclos de precedência normativa.
7. Preservação de metadados e proveniência.
8. Resultado da conferência jurídica do art. 50.
9. Compatibilidade com os módulos existentes.
10. Impactos sobre a documentação e o livro.

A versão 2.1.2 é uma proposta inicial. Caso as correções alterem contratos semânticos públicos ou introduzam incompatibilidades relevantes, deverá ser reavaliada a numeração da versão.

### 19.3. Critérios de aceite

A próxima versão deverá atender aos seguintes critérios:

- Nenhuma perda de informação jurídica.
- Nenhuma alteração semântica não documentada.
- Aprovação dos testes SPARQL existentes.
- Aprovação das 93 regras SHACL existentes ou de sua evolução documentada.
- Aprovação dos testes negativos.
- Preservação da distinção entre vigência e aplicação obrigatória.
- Preservação das datas civis.
- Tipagem adequada das entidades externas.
- Ausência de classes nomeadas insatisfatíveis no escopo lógico declarado.
- Processamento reproduzível pelo reasoner.
- Zero violações no artefato explicitamente declarado como conforme a OWL 2 DL.
- Identificação clara dos módulos eventualmente externos ao perfil OWL 2 DL.
- Conferência jurídica em fonte primária.
- Atualização da documentação.
- Atualização do manifesto criptográfico.
- Registro das alterações no CHANGELOG.
- Publicação versionada e rastreável.

Não será considerado aceitável eliminar violações mediante a supressão de informações jurídicas ou a transformação indiscriminada de relações semânticas em anotações.

---

## 20. Impactos sobre o livro Do Barro ao Significado

A auditoria reforça uma distinção científica fundamental:

**Uma ontologia pode ser sintaticamente válida, satisfazer restrições de negócio e não apresentar inconsistências detectadas por um reasoner, sem necessariamente estar em conformidade com um perfil lógico específico.**

O livro deverá preservar essa distinção.

A seção 15.4 não deverá afirmar conformidade integral com OWL 2 DL para a OLB v2.1.1.

Deverão ser revisadas as afirmações relacionadas a:

- Consistência lógica.
- Capacidade inferencial.
- Validação semântica.
- Conformidade OWL 2 DL.
- Temporalidade jurídica.
- Aplicabilidade normativa.
- Representação de condições jurídicas.
- Limitações dos reasoners.
- Complementaridade entre OWL, RDF, SKOS, SHACL e SPARQL.

A nota 227 deverá preservar a identificação inequívoca da versão efetivamente citada e auditada.

Caso o livro passe a utilizar uma versão posterior, a atualização do DOI deverá ser acompanhada de uma revisão de todas as afirmações dependentes da versão anterior.

As figuras 15.1 e 15.2 deverão ser confrontadas com a arquitetura efetivamente aprovada.

Não se recomenda introduzir uma projeção lógica nas figuras como se ela já estivesse implementada.

### Decisão editorial proposta

Manter o fechamento da seção 15.4 e a autorização do Build 3 condicionados à conclusão da conferência jurídica e à decisão sobre o tratamento editorial dos achados técnicos.

A publicação de uma versão corretiva não é necessariamente condição indispensável para citar a v2.1.1, desde que suas limitações sejam descritas com precisão e que o conteúdo jurídico citado esteja correto.

---

## 21. Solicitação de revisão e encaminhamento ao Claude

Com base neste relatório, solicito que o Claude realize uma revisão crítica independente dos achados e das recomendações, sem iniciar alterações no repositório ou nos artefatos editoriais.

A revisão deverá contemplar:

### Etapa 1. Validação independente do diagnóstico

- Conferir a correspondência entre os resultados relatados e os artefatos originais.
- Confirmar a classificação das violações OWL 2 DL.
- Verificar se as declarações automáticas introduzidas pela OWL API foram corretamente interpretadas.
- Avaliar a configuração efetiva do HermiT incorporado ao ROBOT, particularmente quanto ao tratamento de datatypes não suportados.
- Identificar eventuais limitações adicionais da metodologia.
- Não tratar a execução bem-sucedida do reasoner como certificação de conformidade formal.

### Etapa 2. Revisão arquitetural

Apresentar alternativas tecnicamente fundamentadas para:

- Formalização das entidades SKOS e Dublin Core.
- Importação controlada de vocabulários externos.
- Representação canônica de datas jurídicas.
- Conformidade OWL 2 DL.
- Eventual separação entre núcleo lógico e representação RDF temporal.
- Preservação dos mapeamentos LexML.
- Compatibilidade entre os módulos.
- Interoperabilidade com ferramentas semânticas.

Para cada alternativa, apresentar benefícios, limitações, impactos, riscos e compatibilidade com a arquitetura existente.

Não assumir previamente que a criação de uma projeção lógica é a única solução possível.

### Etapa 3. Conferência jurídica

Conferir o texto oficial do art. 50 e de seu parágrafo único da Resolução CNSP nº 496/2026.

Identificar eventual divergência entre o dispositivo, a ABox, a Tabela 15.1 e as notas da seção 15.4.

Caso a fonte primária não esteja acessível, registrar explicitamente a pendência, sem completar a lacuna por inferência.

### Etapa 4. Plano corretivo

Elaborar um plano de correção contendo:

- Identificação do achado.
- Arquivos afetados.
- Alteração proposta.
- Fundamentação técnica ou jurídica.
- Impacto semântico.
- Impacto sobre compatibilidade.
- Testes de regressão necessários.
- Critérios de aceite.
- Impacto editorial.
- Recomendação de versionamento.

### Etapa 5. Revisão editorial

Identificar precisamente as passagens do livro que exigem alteração.

Apresentar a redação original e a redação proposta, acompanhadas de justificativa.

Preservar a voz autoral, a terminologia e as distinções conceituais estabelecidas no livro.

### Etapa 6. Porta de aprovação

Antes de qualquer alteração, apresentar:

1. Parecer independente sobre este relatório.
2. Divergências eventualmente identificadas.
3. Alternativas arquiteturais.
4. Recomendação fundamentada.
5. Plano de correção.
6. Plano de testes.
7. Impactos editoriais.
8. Recomendação de versionamento.

Aguardar aprovação explícita dos autores.

**Não realizar commits, publicações no Zenodo, alterações nos identificadores persistentes, modificações nos arquivos originais ou execução do Build 3 sem autorização.**

---

## 22. Parecer final

A auditoria técnico-científica da OLB v2.1.1 está concluída em seu escopo diagnóstico.

A integridade dos artefatos, a validade sintática, os testes funcionais executados e a preservação integral das triplas da ABox infralegal foram demonstradas.

O processamento lógico pelo HermiT foi concluído sem erros reportados, e não foram identificadas classes nomeadas insatisfatíveis na TBox integrada ao vocabulário.

Entretanto, a conformidade formal com OWL 2 DL não foi demonstrada. Ao contrário, foram identificadas e quantificadas violações específicas desse perfil.

Também foram identificadas questões de formalização das propriedades SKOS e de interoperabilidade na resolução do vocabulário.

Esses resultados não invalidam automaticamente o modelo conceitual, os grafos RDF, os testes funcionais ou a publicação científica da OLB v2.1.1.

Exigem, contudo, transparência sobre suas limitações e uma decisão arquitetural fundamentada para a próxima versão.

A conferência jurídica do art. 50 permanece pendente e impede o encerramento irrestrito da auditoria técnico-jurídica.

**Classificação final:**

- Integridade e validade sintática: aprovadas.
- Validação funcional: aprovada no escopo testado.
- Preservação da ABox infralegal: aprovada integralmente.
- Processamento lógico: bem-sucedido, com ressalvas de escopo.
- Conformidade OWL 2 DL: reprovada.
- Interoperabilidade semântica: requer revisão.
- Correção jurídica integral: pendente de conferência.
- Publicação histórica da v2.1.1: preservar.
- Próxima versão: planejar e submeter à aprovação.
- Fechamento editorial: condicionado às decisões pendentes.

O princípio orientador da evolução da OLB deverá permanecer inequívoco:

**Não devemos alterar o significado para satisfazer o validador. Devemos encontrar uma representação formal que preserve o significado.**

---

**Fim do relatório.**