# Histórico de versões da OLB

O formato segue a ordem cronológica inversa. Cada versão tem DOI próprio no Zenodo (DOI de conceito: 10.5281/zenodo.24085121).

## 2.3.1 (23 de dezembro de 2026)

Corretiva, decorrente da auditoria retrospectiva das versões 2.2.0 e 2.3.0. Candidata montada em 21 de dezembro de 2026 e publicada em 23 de dezembro de 2026 por decisão dos autores. Sem alteração de classes, propriedades, regras SHACL, catálogo ou ABox.

- Acrescentado: `tools/testar_negativos.py`, que executa os 101 blocos de teste negativo isolados e confere, em cada um, a regra anunciada, o nó em foco e a severidade efetiva em `shapes.ttl`. As 93 regras têm ao menos um bloco (inclui R88, nos testes HT1 a HT4). Fixtures de seção entram em todo bloco da seção, e nenhum bloco depende de outro. Passa a fazer parte da porta de qualidade.
- Acrescentado: `docs/perguntas-de-competencia.json` e `tools/testar_perguntas_competencia.py`: catálogo com 20 perguntas executáveis em SPARQL, com resultado esperado, e as nove perguntas de competência das conferências de hierarquia infralegal. Valores esperados congelados da ABox sintética, como regressão e cobertura de domínio, não como oráculo independente.
- Corrigido: o gate tratava as duas etapas de manifesto do mesmo modo e só verificava `SHA256SUMS.txt` (pasta `docs/`). Cada etapa agora roda o seu verificador (`tools/gerar_somas.py --conferir` e `tools/gerar_manifesto_integral.py --conferir`). Acrescentado `tools/testar_gate_integridade.py`, teste de regressão com seis casos, entre eles alteração de `README.md`, arquivo novo e arquivo removido fora de `docs/`.
- Acrescentado: `docs/testes-negativos-esperados.json`, com regra, IRI completo do nó em foco e severidade esperados para cada bloco negativo, gerados uma vez do comportamento observado, conferidos por leitura contra o catálogo da demonstração e não derivados de `shapes.ttl` durante o teste (origem descrita no próprio arquivo). O relatório registra esperado e encontrado.
- Acrescentado: cabeçalho SPDX (Apache-2.0) nos nove arquivos Python que não tinham (`motor/bateria_real.py` e oito em `motor/roteador/`).
- Acrescentado: `requirements.lock` com as versões exatas usadas na auditoria, e `tools/gerar_manifesto_integral.py` (`MANIFESTO-INTEGRAL.txt`, sem circularidade, exclui arquivos gerados pelos testes).
- Alterado: a etapa 10 do gate passa a ser descrita como conformidade da ABox às 93 regras, e os testes negativos são etapa própria.
- Alterado: `tools/diferencas-autorizadas.json` (comparação 2.3.1 contra 2.3.0: só versão, data de modificação e resumo da projeção).
- Alterado: só a versão (owl:versionInfo 2.3.1) em `olb.ttl`, `shapes.ttl` e `olb-externos.ttl`, a data de modificação de `olb.ttl` e a projeção `olb-dl.ttl`, regerada.
- Limites: não repetido em macOS. Bateria real com modelo local e nuvem não reexecutada. Fontes normativas dos exemplos reais não conferidas por esta versão. DOI da versão atribuído pelo Zenodo após a publicação: 10.5281/zenodo.25601827. O controle de publicação com assinatura e lista de versões publicadas é externo ao repositório. Publicada por decisão dos autores com pendências registradas no último relatório de validação e auditoria: critérios de aceitação da conferência documental (achado I2), verificação dos identificadores persistentes e DOI, ativação do processo de publicação e relatórios retrospectivos. A publicação não encerra essas pendências.

## 2.3.0 (19 de dezembro de 2026)

Acrescenta o roteador de modelos de referência. Funcionalidade nova retrocompatível. DOI da versão: 10.5281/zenodo.25432766.

- Acrescentado: `motor/roteador/` (classe do dado, cinco passos ordenados, adaptadores Ollama e Gemini, máscara, caches exato e por similaridade, registro encadeado por hash, política versionada, porta em JavaScript `roteador.js`).
- Acrescentado: qualidades medidas na política, com data e amostra, e mínimo de 0,8 para a tarefa geral. Efeito: dado restrito ou pessoal em tarefa geral fica sem rota por qualidade, e a nuvem não é usada.
- Acrescentado: aba "Roteador" (`motor/static/index.html`, `docs/demo/`), rotas `/api/roteador/*` em `motor/api.py`, `tools/montar_aba_roteador.py` e o teste de paridade `motor/testes/paridade_roteador.js` (1650 decisões, com variantes de política para o limite do mínimo e a ordem de custo).
- Acrescentado: `docs/bateria-real-2026-12-19-debe5b8/`, rodada completa no commit `debe5b8`, com nuvem, os dois casos sem rota (0 pedidos enviados) e o ambiente registrado. As qualidades da política passam a vir dessa rodada.
- Corrigido: o registro em arquivo continua a mesma cadeia entre execuções e recusa arquivo adulterado (testes R10 e R11). Antes, cada execução abria uma cadeia nova no mesmo arquivo.
- Corrigido: o cache exato e o cache por similaridade só reutilizam uma resposta com o mesmo contexto (modelo escolhido, versão da política e versão das fontes). Testes K10 a K13. Permissões por usuário não são modeladas nesta versão.
- Corrigido: com mínimo de qualidade maior que zero, modelo sem medida não passa mais pelo passo 3 (falha fechada). Testes Q7 a Q9 e variante de paridade `sem_medida_com_minimo`, com controle positivo.
- Acrescentado: na etapa 6 da bateria, dois casos sem rota (dado restrito e dado pessoal em tarefa geral, com o mínimo), com a contagem de pedidos enviados.
- Acrescentado: `motor/bateria_real.py` e `docs/bateria-real-2026-12-19/` (relatório, medições e registro encadeado).
- Acrescentado: etapa "roteador de modelos" em `tools/rodar_todos_os_testes.py`, e `requirements.txt` na raiz.
- Corrigido (documentação): o README informava Java 11 ou superior sem dizer a versão testada (Java 21) e não listava as dependências Python (inclui `lxml`).
- Alterado: só a versão (owl:versionInfo 2.3.0) em `olb.ttl`, `shapes.ttl` e `olb-externos.ttl`, a data de modificação de `olb.ttl` e a projeção `olb-dl.ttl`, regerada. Comparação contra a v2.2.0 em `rvao/diferencas-semanticas_2.2.0_para_2.3.0.md`: 14 diferenças, todas justificadas em `tools/diferencas-autorizadas.json`.
- Inalterado: classes, propriedades, as 93 regras SHACL, o catálogo (1.1.1) e as ABox.
- Limites: a amostra da bateria é pequena (3 repetições no modelo local, 2 na nuvem, uma rodada por configuração, texto sintético ou público) e o critério de qualidade é a presença de palavras esperadas. A qualidade do modelo médico não foi medida.

## 2.2.0 (18 de dezembro de 2026)

Corretiva, decorrente da auditoria independente da 2.1.1 (RVAO, pasta `rvao/`). Numeração 2.2.0 decidida pelos autores: funcionalidade nova retrocompatível (três módulos, catálogo, porta de qualidade) e mudança no fechamento de importações.

DOI da versão: 10.5281/zenodo.25395137.

- Corrigido (AUD-07): descrição do parágrafo único do art. 50 da Resolução CNSP 496/2026 na ABox de hierarquia infralegal e na aba "Ciclo de vida do ato" da demonstração. De faculdade para observância obrigatória condicionada.
- Acrescentado: `docs/olb-externos.ttl` (declarações das entidades SKOS e Dublin Core Terms), importado por `docs/vocab.ttl` (versão 1.1.1 do catálogo).
- Acrescentado: `docs/olb-dl.ttl` e `docs/olb-dl-transformacoes.md` (projeção OWL 2 DL gerada por `tools/gerar_projecao_dl.py`).
- Acrescentado: `docs/catalog-v001.xml` (catálogo OASIS XML para resolução local).
- Acrescentado: `tools/validar_perfil_dl.py`, `tools/testar_raciocinio.py`, `tools/testar_aciclicidade.py`, `tools/testar_pacote.py`, `tools/comparar_versoes.py`, `tools/rodar_todos_os_testes.py`.
- Acrescentado: pasta `rvao/` (relatórios de validação e auditoria ontológica, escopos, limitações, diferenças semânticas e evidências).
- Inalterado: classes, propriedades e as 93 regras SHACL. Nenhum axioma removido da ontologia canônica.

## 2.1.1 (17 de dezembro de 2026)

- Três propriedades novas: `olb:dataDeliberacao`, `olb:inicioAplicacaoObrigatoria` e `olb:condicaoDeAplicacao`.
- Regras R91 a R94. Total de 93 regras (R01 a R94, com R57 reservada) e 11 avisos.
- Severidade efetiva de R36, R37, R63, R68, R74 e R75 corrigida para aviso.
- ABox de hierarquia infralegal com quatro Resoluções reais e ABox de testes da regra R88.
- DOI da versão: 10.5281/zenodo.25343556.

## 2.0.0 (15 de dezembro de 2026)

- 89 regras SHACL e 9 avisos. DOI da versão: 10.5281/zenodo.25234608.
