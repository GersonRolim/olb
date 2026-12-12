# olb

Artefatos da Ontologia da Legislação Brasileira (OLB). Identificadores persistentes: https://w3id.org/olb

- `docs/` é o que o GitHub Pages publica (Settings, Pages, branch `main`, pasta `/docs`). A demonstração do motor fica em `docs/demo/`.
- `motor/` é o motor público de busca e o motor de regras (execução antecipada e consulta online), sob Apache 2.0. Ver `motor/README.md`.
- `SHA256SUMS.txt` traz a soma SHA-256 dos arquivos de `docs/`, gerada por `tools/gerar_somas.py`.
- Licença, em duas frases: cite os autores e diga se houve modificação. Os dados reais são fatos sobre atos oficiais, e não exigem nada.
- Em detalhe: CC BY 4.0 para o que os autores escreveram (`olb.ttl`, `vocab.ttl`, `shapes.ttl`, `caso`, `grafo-projetado`, `comunidades`, `decisoes-judiciais`, `testes-negativos`, `ht`), CC0 1.0 para os fatos sobre atos oficiais (`cf`, `mh`, `pr`, `hi`) e Apache 2.0 para o código. Ver `LICENSE.md` e `NOTICE`.
- Contato: Gerson Rolim.

## Como citar

Rolim, Gerson; Rolim, Sueli. *OLB, Ontologia da Legislação Brasileira: artefatos do livro Do Barro ao Significado*. Zenodo, 2026. DOI de conceito, que cobre todas as versões e leva sempre à mais recente: [10.5281/zenodo.24085121](https://doi.org/10.5281/zenodo.24085121).

Cada versão publicada por Release no GitHub recebe também um DOI de versão no Zenodo. Os identificadores `https://w3id.org/olb` continuam sendo os nomes dos conceitos nos arquivos.
