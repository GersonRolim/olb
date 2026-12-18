# RVAO: Relatório de Validação e Auditoria Ontológica

## Ontologia da Legislação Brasileira (OLB), versão 2.1.1, atualizado em 17 de dezembro de 2026

O RVAO é o entregável que registra, para cada release da OLB, o que foi validado, como, com quais ferramentas e com quais limites. A partir da 2.2.0 ele é obrigatório e funciona como porta de qualidade da release.

Este documento atualiza o relatório da auditoria independente da v2.1.1 com a revisão técnica que o examinou. O relatório original está preservado, sem alteração, em `rvao/evidencias/relatorio-original-auditoria-OLB-v2.1.1_17-12-2026.md`.

## 1. Identificação da versão auditada

- Versão: 2.1.1, publicada em 17 dez. 2026. Commit de publicação: `5d556ab` (árvore Git idêntica à de `2c03ad4`).
- DOI da versão: 10.5281/zenodo.25343556. DOI de conceito: 10.5281/zenodo.24085121.
- Repositório: GersonRolim/olb. IRIs: `https://w3id.org/olb`, `/vocab`, `/hi`, `/ht`.
- Regra de preservação: a v2.1.1 permanece como registro científico, com suas limitações documentadas. Nada nela é alterado.

## 2. Método e ferramentas

- Auditoria independente (Gerson Rolim, macOS): Protégé 5.6.9, HermiT 1.4.3.456, ROBOT 1.9.11, OWL API 4.5.29, RDFLib 7.6.0, pySHACL 0.40.2, Java Temurin 11.0.25.
- Revisão técnica (Claude, Linux): ROBOT 1.9.11 (SHA-256 do `robot.jar`: `53cd275c8e4c0dad1fc2c1c34174876795cd7d6b6926e1444adcbb0cb3c7ab26`, o mesmo da auditoria), OpenJDK 21.0.13, RDFLib 7.6.0, pySHACL 0.40.2.
- Seis dimensões independentes: integridade, sintaxe, conformidade com perfil formal, consistência lógica, fidelidade semântica e correção jurídica. Nenhuma foi usada como prova das outras.

## 3. Matriz de resultados

- Integridade criptográfica do ZIP: aprovada (relatório original).
- Correspondência GitHub e Zenodo: aprovada. Árvores Git idênticas, 82 de 82 arquivos com conteúdo idêntico.
- Manifesto SHA-256: 16 de 16. Cobre só os arquivos de `docs/`, não os 82 da distribuição.
- Identificadores persistentes: 6 de 6 resolvem. A negociação de conteúdo de `/vocab` requer melhoria (AUD-04).
- Sintaxe Turtle: 15 de 15 na auditoria. A revisão confirmou 17 de 17 na árvore 2.2.0.
- SHACL e SPARQL: aprovados. 93 regras, 82 violações e 11 avisos, 100 testes negativos e 13 conferências da hierarquia.
- Satisfatibilidade pelo HermiT: aprovada no escopo carregado (ver AUD-10).
- Processamento da ontologia integrada pelo HermiT: bem-sucedido (ver AUD-11).
- Preservação das 77 triplas da ABox infralegal: 77 de 77 na integração feita pela OWL API.
- **Conformidade OWL 2 DL da canônica com o vocabulário: reprovada, 639 ocorrências.** A revisão reproduziu o número exato (443 anotações, 158 asserções de classe, 23 imagens de propriedade de objeto e 15 imagens de `xsd:date`).
- Conformidade OWL 2 DL do artefato integrado: reprovada, 21 ocorrências, todas de literais `xsd:date` da ABox.
- Fidelidade das declarações SKOS: requer correção (AUD-02).
- **Correção jurídica: divergência encontrada no art. 50 (AUD-07).**

## 4. Achados

### AUD-01. Entidades externas sem declaração
- Evidência: 443 usos de anotação e 181 de classe (158 asserções mais 23 imagens) sem declaração.
- Corrigido na 2.2.0: `olb-externos.ttl`, importado por `vocab.ttl`.

### AUD-02. Propriedades SKOS lidas como anotação
- Evidência: `skos:inScheme`, `skos:closeMatch`, `skos:relatedMatch` e `skos:notation` interpretadas como anotações pela OWL API.
- Observação da revisão: nenhum axioma da OLB depende delas, então a perda de inferência era potencial.
- Corrigido na 2.2.0: declaradas com a natureza prevista pelo SKOS, sem axiomas adicionais.

### AUD-03. `xsd:date` fora do mapa de tipos de dados da OWL 2
- Evidência: 15 imagens na TBox e 21 literais na ABox infralegal.
- Tratamento na 2.2.0 (alternativa D): a canônica preserva `xsd:date`. A projeção `olb-dl.ttl`, gerada por script, omite os 15 axiomas de imagem. As ABoxes ficam fora do escopo DL.
- Alternativas rejeitadas: `xsd:dateTime` com horário zero (inventa um horário que a norma não traz) e texto com validação SHACL (perde a tipagem e exigiria expressão regular).

### AUD-04. Negociação de conteúdo de `/vocab`
- Evidência: devolve Turtle só quando o cabeçalho Accept pede Turtle explicitamente.
- Tratamento na 2.2.0: o catálogo XML resolve localmente. A correção do redirecionamento depende do repositório do w3id e não faz parte deste pacote.

### AUD-05. Aciclicidade da precedência normativa
- Tratamento na 2.2.0: teste com caminho SPARQL (`tools/testar_aciclicidade.py`), com casos sintéticos de ciclo direto, indireto e laço. Não é regra nova. A regra R95 fica como proposta.

### AUD-06. Metadados de cabeçalho na integração
- Dois literais `dcterms:created` e `dcterms:modified` do vocabulário não foram preservados no artefato derivado. Limitação do empacotamento, documentada.

### AUD-07. Divergência de modalidade deôntica no art. 50 da Resolução CNSP 496/2026

- Prioridade: crítica, por afetar o significado jurídico representado.
- Fonte primária: Diário Oficial da União, Seção 1, Edição Extra nº 155-B, 18 de agosto de 2026, p. 9 (página 9 de 20 do jornal). PDF da página conferido, SHA-256 `7ea187c244cf118c6fa54a5d40f04a187b55d6bbf826de8d76838de1608f367f`. O PDF da edição citado no cabeçalho da ABox tem SHA-256 `6dd6bbded4d5da37bd0893677d82d0c4facb2d98591f5b0eecde18a5173aa0f7`.
- URL oficial: o rodapé do PDF indica a página do jornal no Imprensa Nacional (`https://pesquisa.in.gov.br/imprensa/jsp/visualiza/index.jsp`, parâmetros `jornal=601`, `pagina=9`, data 18/08/2026). O endereço completo e a abertura dele precisam ser confirmados no navegador, porque o in.gov.br não é acessível do ambiente desta revisão.
- Transcrição literal:
  - "Art. 50. As disposições desta Resolução aplicam-se obrigatoriamente aos contratos de seguros de danos formados ou renovados a partir de 5 de janeiro de 2027."
  - "Parágrafo único. Os contratos de seguros de danos emitidos ou renovados antes da data prevista no caput observarão os termos desta Resolução quando vinculados a planos de seguros de danos adaptados à presente norma, nos termos dos arts. 46 e 47."
- Representação anterior (v2.1.1, `hierarquia-infralegal.ttl`, `rdfs:comment` de `hi:ResCNSP496_2026`): "Prazo de adaptação dos planos já registrados: até 04.01.2027, separado da aplicação obrigatória. Contratos anteriores a 05.01.2027 podem observar a Resolução quando vinculados a planos adaptados (comunicação da SUSEP)."
- Representação corrigida (v2.2.0): "Prazo de adaptação dos planos já registrados: até 04.01.2027, separado da aplicação obrigatória. Os contratos emitidos ou renovados antes de 05.01.2027 observam a Resolução quando vinculados a planos adaptados (art. 50, parágrafo único)."
- Modalidade: de faculdade, P(A|C), para obrigação condicionada, O(A|C). A condição C é o vínculo do contrato a plano adaptado nos termos dos arts. 46 e 47. A representação continua textual: `olb:condicaoDeAplicacao` é `xsd:string` e nenhuma regra infere aplicabilidade.
- Origem do erro: a comunicação da SUSEP resume o ponto em termos facultativos. A conferência no texto da resolução prevaleceu.
- Por que passou nos testes: os testes verificam estrutura e datas, não o sentido jurídico de um comentário em texto.
- Impacto no livro: nota 224, Tabela 15.1 e texto da seção 15.4, corrigidos na revisão editorial e aguardando aprovação.

### AUD-08. Seis literais `xsd:gYear`
- Evidência: seis literais na propriedade `olb:inicioRegimeBrasil` do vocabulário (regimes ortográficos de 1907, 1931, 1943, 1945, 1971 e 2009).
- O `xsd:gYear` também está fora do mapa de tipos de dados da OWL 2. O ROBOT não acusou porque a propriedade é de anotação.
- Limitação: se `olb:inicioRegimeBrasil` for convertida em propriedade de dados, o perfil OWL 2 DL será violado. Status: documentado, sem mudança na 2.2.0.

### AUD-09. Catálogo XML ausente do pacote publicado
- Evidência: a auditoria precisou criar `catalog-v001.xml` para resolver as importações localmente. A 2.1.1 não o incluía.
- Corrigido na 2.2.0: `docs/catalog-v001.xml`, com teste de resolução (`tools/testar_pacote.py`).

### AUD-10. Delimitação do teste de satisfatibilidade no Protégé
- O teste foi feito sobre a TBox com o vocabulário (46 classes, 158 indivíduos). A consulta DL por `owl:Nothing` foi executada antes da integração com a ABox.
- Complemento da revisão: fusão da projeção com vocabulário, externos e ABox infralegal e raciocínio no HermiT, sem inconsistência e sem classe insatisfatível. Um controle negativo (classe insatisfatível construída) confirma que a verificação discrimina.
- Continua fora do escopo: as ABoxes de caso, comunidades, decisões, marcos, linhagem e produção da norma.

### AUD-11. Tratamento de tipos de dados pelo HermiT
- A execução sem erro não provava que o HermiT interpreta as datas.
- Cinco cenários isolados (ROBOT 1.9.11, HermiT embutido): inteiros distintos em propriedade funcional, inconsistente (controle positivo). `xsd:date` distintos em propriedade funcional, **consistente**, ou seja, o HermiT não distingue as datas. Datas iguais em propriedade funcional, consistente. Datas distintas em propriedade não funcional, consistente. `xsd:dateTime` distintos em propriedade funcional, inconsistente (controle adicional).
- Conclusão: nada na OLB depende do raciocinador para a unicidade de datas. Ela vem do SHACL. O mecanismo exato (literal ignorado ou tratado como opaco) não foi inspecionado.
- Divergência com um registro interno anterior (revisão de resistência, out. 2026): na ocasião, um HermiT executado fora do ROBOT recusou o arquivo com `UnsupportedDatatypeException` por causa de `xsd:date`. O ROBOT 1.9.11 e o Protégé 5.6.9 não recusaram. Portanto o tratamento de `xsd:date` depende da ferramenta e da versão, e nenhum resultado aqui vale para outro raciocinador. Não reproduzido nesta revisão.

## 5. Pendências deste relatório

- Confirmar a URL do Diário Oficial no navegador (AUD-07).
- Repetir a validação do perfil e do raciocinador no macOS da auditoria.
- Redirecionamento do w3id para `/vocab`, `/externos` e `/dl` (fora do pacote).
