# Histórico de versões da OLB

O formato segue a ordem cronológica inversa. Cada versão tem DOI próprio no Zenodo (DOI de conceito: 10.5281/zenodo.24085121).

## 2.2.0 (17 de dezembro de 2026, candidata, ainda não publicada)

Corretiva, decorrente da auditoria independente da 2.1.1 (RVAO, pasta `rvao/`). Numeração 2.2.0 decidida pelos autores: funcionalidade nova retrocompatível (três módulos, catálogo, porta de qualidade) e mudança no fechamento de importações.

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
