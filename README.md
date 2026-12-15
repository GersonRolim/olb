# olb

Artefatos da Ontologia da Legislação Brasileira (OLB). Identificadores persistentes: https://w3id.org/olb

- `docs/` é o que o GitHub Pages publica (Settings, Pages, branch `main`, pasta `/docs`). A demonstração do motor fica em `docs/demo/`.
- `motor/` é o motor público de busca e o motor de regras (execução antecipada e consulta online), sob Apache 2.0. Ver `motor/README.md`.
- `lexjson/` (v2.0.0) traz os conversores entre o LexJson e o XML do LexML, nos dois sentidos, em Python e JavaScript, e a camada semântica da OLB sobre o LexJson. Ver `lexjson/README.md`.
- `SHA256SUMS.txt` traz a soma SHA-256 dos arquivos de `docs/`, gerada por `tools/gerar_somas.py`.
- Licença, em duas frases: cite os autores e diga se houve modificação. Os dados reais são fatos sobre atos oficiais, e não exigem nada.
- Em detalhe: CC BY 4.0 para o que os autores escreveram (`olb.ttl`, `vocab.ttl`, `shapes.ttl`, `caso`, `grafo-projetado`, `comunidades`, `decisoes-judiciais`, `testes-negativos`, `ht`, `correspondencia-lexml-olb`, `lexjson-exemplo` e os exemplos sintéticos de `lexjson/exemplos/`), CC0 1.0 para os fatos sobre atos oficiais (`cf`, `mh`, `pr`, `hi`) e Apache 2.0 para o código. Ver `LICENSE.md` e `NOTICE`.
- Contato: Gerson Rolim.

## Versão 2.0.0 (15 de dezembro de 2026)

A 2.0.0 marca uma nova frente do pacote, a camada semântica da OLB sobre o LexJson. Nada do que existia na 1.1.0 deixou de funcionar.

O que entrou, sem alterar a ontologia, o catálogo nem as 89 regras (`olb.ttl`, `vocab.ttl` e `shapes.ttl` são os mesmos da 1.1.0, com as mesmas somas SHA-256):

- Conversores entre o LexJson e o XML do LexML (esquema 4.1.0), nos dois sentidos, em Python (`lexjson/conversor.py`) e JavaScript (`lexjson/lexjson.js`), com a mesma saída byte a byte. Sem expressão regular.
- Camada semântica da OLB sobre o LexJson (`lexjson/camada_semantica.py`): a relação entre normas, com tipo, estado e evidência, que o LexJson não registra. Só entra no grafo o que o arquivo sustenta.
- Exemplo sintético (`docs/lexjson-exemplo.ttl`), gerado pela camada a partir da Lei nº 99.002 sintética. Conforma às 89 regras.
- Correspondência entre os eventos do ciclo de vida do LexML e o catálogo da OLB, em SKOS (`docs/correspondencia-lexml-olb.ttl`).
- Aba LexJson na demonstração no navegador, só com o documento sintético.

O LexJson é o formato em JSON da Secretaria Especial para Assuntos Jurídicos (SAJ), da Casa Civil da Presidência da República. O mérito do formato é da SAJ. Os conversores são da obra, escritos a partir dos exemplos consultados, e não são oficiais. Nenhum arquivo da SAJ acompanha o pacote.

Testes: `python3 lexjson/testar.py` (acrescente `--xsd caminho/lexml-br-rigido.xsd` para validar no esquema oficial do LexML, que não acompanha o pacote), `python3 motor/testar.py`, `python3 motor/testar_demo.py` e `python3 motor/validar.py`.

## Como citar

Rolim, Gerson; Rolim, Sueli. *OLB, Ontologia da Legislação Brasileira: artefatos do livro Do Barro ao Significado*. Zenodo, 2026. DOI de conceito, que cobre todas as versões e leva sempre à mais recente: [10.5281/zenodo.24085121](https://doi.org/10.5281/zenodo.24085121).

Cada versão publicada por Release no GitHub recebe também um DOI de versão no Zenodo. Os identificadores `https://w3id.org/olb` continuam sendo os nomes dos conceitos nos arquivos.
