# Diferenças semânticas: 2c03ad4 para a árvore de trabalho

Revisão anterior: `2c03ad4`. Arquivos Turtle comparados: 17. Triplas preservadas (soma): 5409. Diferenças: 13, das quais **sem justificativa: 0**.

### caso.ttl

Triplas preservadas: 433. Removidas: 0. Adicionadas: 0.

Sem diferenças.

### comunidades.ttl

Triplas preservadas: 318. Removidas: 0. Adicionadas: 0.

Sem diferenças.

### correspondencia-lexml-olb.ttl

Triplas preservadas: 78. Removidas: 0. Adicionadas: 0.

Sem diferenças.

### decisoes-judiciais.ttl

Triplas preservadas: 82. Removidas: 0. Adicionadas: 0.

Sem diferenças.

### grafo-projetado.ttl

Triplas preservadas: 407. Removidas: 0. Adicionadas: 0.

Sem diferenças.

### hierarquia-infralegal.ttl

Triplas preservadas: 76. Removidas: 1. Adicionadas: 1.

- `-` hi#ResCNSP496_2026 rdfs:comment · Prazo de adaptação dos planos já registrados: até 04.01.2027, separado da aplicação obrigatória. Contratos ant · valor alterado. Justificativa: AUD-07: o art. 50, parágrafo único, da Resolução CNSP 496/2026 determina que os contratos anteriores OBSERVARÃO a resolução quando vinculados a planos adaptados (observância obrigatória condicionada). A v2.1.1 descrevia a situação como faculdade ("podem observar"), com base em comunicação da SUSEP. Texto corrigido conforme o Diário Oficial da União de 18.08.2026, Edição 155-B, Seção 1 Extra B, p. 9 (arquivo de 20 páginas do jornal). Impacto inferencial: Nenhum para o raciocinador nem para o SHACL (anotação em texto). Muda o significado jurídico lido por pessoas e por aplicações que exibem o comentário: de P(A|C) para O(A|C).
- `+` hi#ResCNSP496_2026 rdfs:comment · Prazo de adaptação dos planos já registrados: até 04.01.2027, separado da aplicação obrigatória. Os contratos  · valor alterado. Justificativa: AUD-07: o art. 50, parágrafo único, da Resolução CNSP 496/2026 determina que os contratos anteriores OBSERVARÃO a resolução quando vinculados a planos adaptados (observância obrigatória condicionada). A v2.1.1 descrevia a situação como faculdade ("podem observar"), com base em comunicação da SUSEP. Texto corrigido conforme o Diário Oficial da União de 18.08.2026, Edição 155-B, Seção 1 Extra B, p. 9 (arquivo de 20 páginas do jornal). Impacto inferencial: Nenhum para o raciocinador nem para o SHACL (anotação em texto). Muda o significado jurídico lido por pessoas e por aplicações que exibem o comentário: de P(A|C) para O(A|C).

### lexjson-exemplo.ttl

Triplas preservadas: 34. Removidas: 0. Adicionadas: 0.

Sem diferenças.

### linhagem-constitucional.ttl

Triplas preservadas: 112. Removidas: 0. Adicionadas: 0.

Sem diferenças.

### marcos-historicos.ttl

Triplas preservadas: 227. Removidas: 0. Adicionadas: 0.

Sem diferenças.

### olb-dl.ttl

Arquivo novo (994 triplas). Justificativa: AUD-03 (alternativa D): projeção OWL 2 DL gerada por tools/gerar_projecao_dl.py a partir de olb.ttl. Única transformação: remoção de 15 axiomas rdfs:range para xsd:date. IRI própria https://w3id.org/olb/dl. Impacto inferencial: Dependência inferencial não demonstrada de forma geral: a projeção tem escopo próprio. Nos testes documentados, dois valores xsd:date distintos em propriedade funcional não produziram inconsistência no HermiT (cenário 2 do RVAO). A verificação de que os valores são datas continua no SHACL da canônica.

### olb-externos.ttl

Arquivo novo (23 triplas). Justificativa: AUD-01 e AUD-02: declara 2 classes, 3 propriedades de objeto, 1 de dados e 9 de anotação, sem axiomas adicionais. Impacto inferencial: Ver a entrada de vocab.ttl/owl:imports. Nenhum axioma do SKOS é reproduzido.

### olb.ttl

Triplas preservadas: 1006. Removidas: 1. Adicionadas: 1.

- `-` https://w3id.org/olb owl:versionInfo · 2.1.1 · valor alterado. Justificativa: Versão da OLB: 2.1.1 para 2.2.0 (numeração decidida pelos autores, 17 dez. 2026: funcionalidade nova retrocompatível e mudança no fechamento de importações). Impacto inferencial: Nenhum.
- `+` https://w3id.org/olb owl:versionInfo · 2.2.0 · valor alterado. Justificativa: Versão da OLB: 2.1.1 para 2.2.0 (numeração decidida pelos autores, 17 dez. 2026: funcionalidade nova retrocompatível e mudança no fechamento de importações). Impacto inferencial: Nenhum.

### producao-da-norma.ttl

Triplas preservadas: 54. Removidas: 0. Adicionadas: 0.

Sem diferenças.

### shapes.ttl

Triplas preservadas: 892. Removidas: 1. Adicionadas: 1.

- `-` shapes owl:versionInfo · 2.1.1 · valor alterado. Justificativa: Versão da OLB: 2.1.1 para 2.2.0. Nenhuma regra SHACL alterada. Impacto inferencial: Nenhum.
- `+` shapes owl:versionInfo · 2.2.0 · valor alterado. Justificativa: Versão da OLB: 2.1.1 para 2.2.0. Nenhuma regra SHACL alterada. Impacto inferencial: Nenhum.

### testes-hierarquia-infralegal.ttl

Triplas preservadas: 92. Removidas: 0. Adicionadas: 0.

Sem diferenças.

### testes-negativos.ttl

Triplas preservadas: 892. Removidas: 0. Adicionadas: 0.

Sem diferenças.

### vocab.ttl

Triplas preservadas: 706. Removidas: 2. Adicionadas: 3.

- `-` vocab http://purl.org/dc/terms/modified · 2026-12-11 · valor alterado. Justificativa: Data de modificação do catálogo: 2026-12-11 para 2026-12-17, pela importação acrescentada. Impacto inferencial: Nenhum.
- `-` vocab owl:versionInfo · 1.1.0 · valor alterado. Justificativa: O catálogo passa de 1.1.0 para 1.1.1 por importar o módulo de declarações externas (AUD-01). Nenhum termo do catálogo foi alterado. Impacto inferencial: Nenhum.
- `+` vocab http://purl.org/dc/terms/modified · 2026-12-17 · valor alterado. Justificativa: Data de modificação do catálogo: 2026-12-11 para 2026-12-17, pela importação acrescentada. Impacto inferencial: Nenhum.
- `+` vocab owl:imports · externos · axioma. Justificativa: AUD-01 e AUD-02: o catálogo importa o módulo olb-externos.ttl, que declara com o tipo oficial as entidades do SKOS e do Dublin Core Terms que ele usa. O perfil OWL 2 DL exige a declaração no fechamento de importações de cada módulo. Impacto inferencial: As triplas skos:inScheme, skos:closeMatch e skos:relatedMatch deixam de ser lidas pela OWL API como anotações e passam a asserções de propriedade de objeto, e skos:notation a asserção de propriedade de dados. Como não há domínio, imagem nem outro axioma sobre elas, não se espera inferência nova. Nos cenários examinados, o HermiT não apresentou inconsistência nem classe nomeada insatisfatível. Não foi demonstrada equivalência inferencial geral entre os fechamentos das duas versões. Os mapeamentos LexML (skos:closeMatch e skos:relatedMatch, 27 triplas) mantêm os mesmos termos e valores.
- `+` vocab owl:versionInfo · 1.1.1 · valor alterado. Justificativa: O catálogo passa de 1.1.0 para 1.1.1 por importar o módulo de declarações externas (AUD-01). Nenhum termo do catálogo foi alterado. Impacto inferencial: Nenhum.

