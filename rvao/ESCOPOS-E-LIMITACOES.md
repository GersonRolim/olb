# Escopos de validação e limitações inferenciais (OLB 2.2.0)

Este documento diz, sem ambiguidade, o que cada validação cobre e o que ela não prova.

## 1. Escopos de validação

- **Sintaxe RDF/Turtle.** Todos os arquivos `.ttl` de `docs/` são lidos pelo RDFLib. Cobertura: sintaxe, e nada mais.
- **Perfil OWL 2 DL (ROBOT `validate-profile`).** Vale para `docs/olb-dl.ttl` e seu fechamento de importações (`vocab.ttl` e `olb-externos.ttl`). Não vale para a ontologia canônica `olb.ttl`, que tem 15 axiomas de imagem para `xsd:date`, nem para as ABoxes, que têm literais `xsd:date`.
- **Satisfatibilidade e consistência (HermiT, via ROBOT `reason`).** Cobre as ontologias efetivamente carregadas: a projeção, o vocabulário, os externos e a ABox de hierarquia infralegal. Não cobre as demais ABoxes (caso, comunidades, decisões judiciais, marcos históricos, linhagem constitucional, produção da norma). Cada uma tem validação SHACL própria.
- **SHACL (pySHACL).** As 93 regras sobre o grafo do caso sintético e sobre a ABox infralegal, mais os testes negativos. É aqui que as datas jurídicas são validadas.
- **SPARQL.** Conferências da ABox infralegal e teste de aciclicidade da precedência.
- **Conferência jurídica.** Feita por pessoas, em fonte primária. Nenhuma validação computacional a substitui.

## 2. O que nenhuma validação acima prova

- Que as regras formalizadas sejam as regras certas. A divergência entre "podem observar" e "observarão" (AUD-07) passou por sintaxe, SHACL, SPARQL e HermiT, e só foi achada na conferência com o Diário Oficial.
- Que `olb:condicaoDeAplicacao` seja executável. É texto (`xsd:string`), e nenhuma regra infere aplicabilidade a partir dele.
- Que toda a OLB esteja em OWL 2 DL.

## 3. Limitações inferenciais

- **`xsd:date` e o HermiT.** O mapa de tipos de dados da OWL 2 não inclui `xsd:date`. No HermiT embutido no ROBOT 1.9.11, uma propriedade funcional com dois valores `xsd:date` distintos não gera inconsistência, ao contrário do que ocorre com `xsd:integer` e `xsd:dateTime`. Consequência: o raciocinador não detecta duas datas diferentes em uma propriedade funcional, e a unicidade das datas é garantida pelo SHACL (por exemplo, a regra R91).
- **Dependência da ferramenta.** Um registro interno de out. 2026 relata que um HermiT executado fora do ROBOT recusou `xsd:date` com `UnsupportedDatatypeException`. O ROBOT 1.9.11 e o Protégé 5.6.9 não recusaram. O tratamento muda com a ferramenta e a versão. Por isso a projeção OWL 2 DL, que não depende dele, é o artefato indicado para raciocinadores.
- **Axiomas excluídos da projeção.** Os 15 `DataPropertyRange(... xsd:date)` listados em `docs/olb-dl-transformacoes.md`. Quanto às inferências, a dependência inferencial não foi demonstrada de forma geral. A projeção tem escopo próprio e não deve ser lida como logicamente equivalente à canônica. Nos cenários examinados, o HermiT não apresentou inconsistência nem classe nomeada insatisfatível.
- **Entidades externas.** Declarar `skos:closeMatch` como propriedade de objeto não importa a simetria nem a hierarquia que o SKOS lhe atribui. Quem quiser a semântica integral do SKOS deve importá-lo por sua conta e validar o fechamento resultante. Rascunhos da especificação descrevem o esquema do SKOS como OWL Full. Esta revisão não testou a importação do esquema oficial, e por isso não afirma que ela inviabilize o perfil OWL 2 DL.
- **`xsd:gYear`.** Seis literais no vocabulário, na propriedade de anotação `olb:inicioRegimeBrasil`. Como anotação, o perfil os admite. Se a propriedade virar propriedade de dados, o `xsd:gYear` também estará fora do mapa de tipos de dados da OWL 2.
- **Precedência normativa.** `olb:precedeNormativamente` é assimétrica e irreflexiva, sem transitividade, para permanecer propriedade simples. Isso não impede ciclos indiretos. O teste `tools/testar_aciclicidade.py` os detecta, mas não é uma regra SHACL.
- **Resultado de um teste isolado.** O sucesso de um cenário não comprova suporte integral à semântica do tipo de dado.
