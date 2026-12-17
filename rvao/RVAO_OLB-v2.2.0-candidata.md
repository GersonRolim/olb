# RVAO: Relatório de Validação e Auditoria Ontológica

## Ontologia da Legislação Brasileira (OLB), versão candidata 2.2.0, 17 de dezembro de 2026

Estado: preparada só em ambiente local, sem commit, sem publicação e sem alteração de identificadores persistentes. Aguarda aprovação explícita dos autores.

## 1. Resumo executivo das correções

- **AUD-07, jurídico.** Parágrafo único do art. 50 da Resolução CNSP 496/2026 corrigido de faculdade para observância obrigatória condicionada. Única tripla de conteúdo alterada.
- **AUD-01 e AUD-02, entidades externas.** Módulo `olb-externos.ttl` com as declarações de SKOS e Dublin Core Terms, importado por `vocab.ttl`. Sem axiomas adicionais.
- **AUD-03, datas.** Projeção `olb-dl.ttl`, gerada por script, sem os 15 axiomas de imagem para `xsd:date`. A canônica preserva `xsd:date`.
- **AUD-09, catálogo.** `catalog-v001.xml` incluído no pacote.
- **AUD-05, aciclicidade.** Teste de ciclos diretos e indiretos.
- **AUD-08, AUD-10, AUD-11.** Limitações documentadas e testadas: `xsd:gYear`, escopo da satisfatibilidade e comportamento do HermiT perante `xsd:date`.
- **Não alterado.** Classes, propriedades e as 93 regras SHACL. Nenhum axioma de `olb.ttl` foi removido ou acrescentado. O fechamento de importações do vocabulário muda (ver seção 3).

## 2. Arquivos modificados e adicionados (em relação à 2.1.1)

Modificados, conteúdo:
- `docs/hierarquia-infralegal.ttl`: um `rdfs:comment` e comentários de cabeçalho (AUD-07).
- `docs/vocab.ttl`: `owl:imports` de `olb-externos`, versão 1.1.1 do catálogo.
- `tools/montar_aba_ciclo.py` e `docs/demo/ciclo.json`: nota da aba "Ciclo de vida do ato" (AUD-07).

Modificados, só rótulo de versão (2.1.1 para 2.2.0): `docs/olb.ttl`, `docs/shapes.ttl`, `docs/grafo-projetado.ttl`, `CITATION.cff`, `README.md` (seção nova), `motor/*`, `docs/demo/*`, `tools/*`, `SHA256SUMS.txt` (20 arquivos).

Adicionados:
- `docs/olb-externos.ttl`, `docs/olb-dl.ttl`, `docs/olb-dl-transformacoes.md`, `docs/catalog-v001.xml`.
- `tools/gerar_projecao_dl.py`, `validar_perfil_dl.py`, `testar_raciocinio.py`, `testar_aciclicidade.py`, `testar_pacote.py`, `comparar_versoes.py`, `rodar_todos_os_testes.py`, `diferencas-autorizadas.json`, `testes-hermit/` (6 cenários).
- `CHANGELOG.md`.
- `rvao/` (este relatório, o RVAO da 2.1.1, escopos e limitações, diferenças semânticas, evidências).

## 3. Comparação semântica (estrutural) 2.1.1 para 2.2.0

Relatório completo: `rvao/diferencas-semanticas_2.1.1_para_2.2.0.md`, gerado por `tools/comparar_versoes.py` com grafos canonizados (isomorfismo). Alcance: comparação estrutural dos grafos RDF, com identificação e justificativa das diferenças de conteúdo. Não prova equivalência lógica, equivalência jurídica nem preservação de todas as inferências. O comparador examina a união dos arquivos das duas versões, exige o valor anterior e o posterior de cada alteração e o SHA-256 de cada arquivo novo, e é testado por `tools/testar_comparador.py`.

- 17 arquivos Turtle comparados. 5.409 triplas preservadas nos arquivos existentes.
- 13 diferenças (cada tripla adicionada ou removida conta uma, e cada arquivo novo conta uma, qualquer que seja o tamanho), as 13 justificadas e rastreáveis em `tools/diferencas-autorizadas.json`. Nenhuma sem justificativa.
- Preservadas 100% das triplas não afetadas: as 76 de 77 da ABox infralegal (a 77ª é o comentário corrigido), as 1.006 triplas preservadas de `olb.ttl`, as 892 de `shapes.ttl`, e todas as demais ABoxes sem diferença.
- Diferenças por natureza: 1 valor jurídico alterado (comentário da CNSP 496), 4 valores de versão ou data alterados, 1 importação adicionada (`vocab` para `externos`), 2 arquivos novos (`olb-externos.ttl`, `olb-dl.ttl`).
- Impacto sobre inferências: nenhum axioma de `olb.ttl` foi alterado, removido ou acrescentado. A importação nova, em `vocab.ttl`, faz a OWL API ler quatro propriedades do SKOS como propriedades de objeto e de dados, e não mais como anotações. Como nenhum domínio, imagem ou outro axioma incide sobre elas, não se espera inferência nova. Nos cenários examinados, o HermiT não apresentou inconsistência nem classe nomeada insatisfatível. Não foi demonstrada equivalência inferencial geral entre os fechamentos das duas versões.

## 4. Evidências reprodutíveis

Comando único: `OLB_ROBOT=robot.jar python3 tools/rodar_todos_os_testes.py 2c03ad4`. Saída arquivada em `rvao/evidencias/execucao-bateria-completa_2.2.0.txt`. Resultado: 12 etapas, 0 falhas. Dependências de Python: rdflib, pyshacl e lark.

Resultados por requisito:
- Perfil OWL 2 DL da projeção e do fechamento de suas importações: zero violações (`perfil-OWL2DL_projecao-olb-dl.txt`). Controle: a canônica tem exatamente 15 violações, todas `xsd:date` (`perfil-OWL2DL_canonica-com-externos.txt`). Reprodução das 639 da 2.1.1: `perfil-OWL2DL_canonica-sem-externos_reproducao-ROBOT-1.9.11.txt`.
- Sintaxe de todos os 17 arquivos Turtle: ok.
- 93 regras SHACL, 100 testes negativos, 13 conferências da hierarquia, catálogo de regras (82 violações e 11 avisos): ok.
- Testes do motor (todos), da demonstração (29 comparações) e do LexJson: ok.
- Aciclicidade, 8 casos (2 ABoxes e 6 sintéticos): ok.
- Classes insatisfatíveis após integrar a ABox infralegal: nenhuma, na projeção e na canônica, com controle negativo.
- Regressão do art. 50 e temporalidade jurídica: 12 conferências em `testar_pacote.py`, ok. As 38 datas civis das ABoxes continuam `xsd:date`.
- Resolução local das importações pelo catálogo: ok.
- Geração determinística da projeção: duas execuções e a do pacote idênticas byte a byte.
- Cenários do HermiT: ver `rvao/evidencias/resultados-raciocinador_2.2.0.txt`. Datas distintas em propriedade funcional não geram inconsistência.
- Ambiente: ROBOT 1.9.11 (SHA-256 `53cd275c…ab26`), OpenJDK 21.0.13, Linux. A repetição no macOS da auditoria (Java 11) está pendente.

## 5. Análise de compatibilidade e recomendação de versionamento

Para quem consome a OLB:
- **Consultas SPARQL e SHACL:** termos, estrutura das consultas e as 93 regras preservados. A consulta que recupera o comentário jurídico da Resolução CNSP 496/2026 passa a devolver o texto corrigido (art. 50, parágrafo único).
- **Ferramentas OWL (Protégé, ROBOT):** com a importação nova, o fechamento de `olb.ttl` passa a incluir `olb-externos`. Quem usa o catálogo XML resolve localmente. Quem carrega pela rede depende de o w3id redirecionar `https://w3id.org/olb/externos`, que hoje não existe. **É um bloqueio de publicação.**
- **Interpretação OWL de quatro propriedades do SKOS:** mudou de anotação para propriedade de objeto e de dados. É uma correção de interpretação. Não foi demonstrada equivalência inferencial geral: nos cenários examinados, o HermiT não apresentou inconsistência nem classe nomeada insatisfatível.
- **Projeção OWL 2 DL:** módulo novo, sem efeito em quem não o usa.
- **Conteúdo jurídico:** o comentário do art. 50 muda de sentido. É o que se pretende.

Numeração decidida pelos autores em 17 de dezembro de 2026: **2.2.0**, e não 2.1.2.
- Há funcionalidade nova e retrocompatível (três módulos, catálogo, porta de qualidade), que o versionamento semântico reserva à versão menor.
- A correção jurídica, isolada, seria 2.1.2.
- O rótulo 2.2.0 também sinaliza aos consumidores a mudança no fechamento de importações.
- Rótulos renomeados em uma passada e bateria completa executada de novo sobre o pacote 2.2.0.

## 6. Checklist de publicação (nada disso foi feito)

1. Numeração decidida (2.2.0), renomeação feita e bateria executada de novo. Falta a aprovação explícita do pacote pelos autores.
2. Repetir `tools/rodar_todos_os_testes.py` no macOS, com Java 11 e ROBOT 1.9.11.
3. Confirmar no navegador a URL do Diário Oficial (AUD-07).
4. Pedido ao repositório do w3id: redirecionamentos de `/olb/externos` e `/olb/dl`, e, se desejado, correção da negociação de conteúdo de `/olb/vocab` (AUD-04).
5. Commit no ramo `release/v2.2.0`, push e pull request. Aprovação explícita antes.
6. Tag, release no GitHub e arquivamento no Zenodo. Novo DOI da versão. Verificar os metadados de licença do registro (CC BY 4.0, CC0 1.0 e Apache 2.0 convivem no pacote).
7. Conferir os arquivos publicados (SHA-256, HTTP e tipo de conteúdo dos seis identificadores, DOI).
8. Só então, atualizar o livro: seção 15.4, Tabela 15.1, nota 224, nota 227 e as Figuras 15.1 e 15.2. Build 3 suspenso até lá.

## 7. Pendências conhecidas

- URL do Diário Oficial a confirmar (AUD-07).
- Repetição no macOS.
- Os cenários do HermiT não inspecionam o mecanismo interno de tratamento de `xsd:date`.
- Dados herdados da v2.0.0 com a marca "a conferir" (linhagem constitucional, marcos históricos, fundamentos do CPC) seguem para rodada própria.
