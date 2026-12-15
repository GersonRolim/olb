# LexJson e LexML, nos dois sentidos, e a camada semântica da OLB

Versão 2.0.0 da OLB, 15 de dezembro de 2026. Código sob Apache 2.0. Exemplos sintéticos sob CC BY 4.0.

O **LexJson** é o formato em JSON (JavaScript Object Notation) da Secretaria Especial para Assuntos Jurídicos (SAJ), da Casa Civil da Presidência da República. O mérito do formato é da SAJ. Nos exemplos consultados, ele mantém a URN e a hierarquia de dispositivos do LexML e leva para dentro do arquivo a conferência com regras de legística.

Os conversores e a camada desta pasta são da obra, escritos a partir dos exemplos consultados (esquema 1.0 do LexJson), e não são oficiais. Nenhum arquivo da SAJ acompanha o pacote: o exemplo é sintético.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `conversor.py` | Ida (LexJson para o XML do LexML, esquema 4.1.0, perfil rígido) e volta (XML do LexML para o LexJson). |
| `camada_semantica.py` | Do LexJson aos fatos do grafo da OLB: comando de alteração e relação, com estado e evidência. |
| `lexjson.js` | Os dois, em JavaScript, com a mesma saída byte a byte. Roda no navegador e no Node. Usado pela aba LexJson da demonstração. |
| `testar.py` | Testes sobre o exemplo sintético. |
| `exemplos/lei-99002-sintetica.lexjson.json` | LexJson sintético da Lei nº 99.002, a mesma do caso das outras abas da demonstração. |
| `exemplos/catalogo-sintetico.json` | Catálogo sintético: nome da página da norma no portal, para a URN. |

Nenhum arquivo usa expressão regular (o teste 6 confere).

## Uso

```
python3 conversor.py ida   entrada.lexjson.json saida.xml            # com metadado proprietário (padrão)
python3 conversor.py ida   entrada.lexjson.json saida.xml --sem-proprietario
python3 conversor.py volta entrada.xml saida.lexjson.json
python3 camada_semantica.py entrada.lexjson.json catalogo.json saida.ttl
python3 testar.py [--xsd caminho/lexml-br-rigido.xsd]
```

O esquema do LexML não acompanha o pacote (licença GPL-2.0, repositório `lexml/lexml-xml-schemas`, versão 4.1.0). Para o teste 7, informe o caminho do esquema. O xmllint precisa estar instalado.

## O que vai para onde

| No LexJson | No XML do LexML |
|---|---|
| Estrutura, rótulos, texto, remissões, negrito, itálico e sobrescrito | Elementos padrão (Artigo, Caput, Paragrafo, Inciso, Alinea, Item, Pena, agrupadores, Rotulo, p, Remissao, b, i, sup) |
| Aspas e nota de alteração | Atributos abreAspas, fechaAspas e notaAlteracao |
| Situação do dispositivo (revogado, superado) | Atributo situacao |
| Agrupador sem nome padrão | AgrupamentoHierarquico, com o atributo nome |
| Ciclo de vida (criação) | CicloDeVida, Evento, Criacao |
| Notas | Notas, Nota |
| Partes inicial e final | ParteInicial, ParteFinal |
| Tabela dentro de dispositivo | Texto, linha por linha: o perfil rígido não admite tabela dentro de dispositivo |
| Bloco de conversão (avisos e conferência de legística), idioma, anexos embutidos, demais campos de identificação | Sem vaga padrão. Com o modo proprietário, vão para o MetadadoProprietario (fonte `urn:olb:lexjson`) |

Com o modo proprietário, a volta reconstrói o LexJson original campo por campo. Sem ele, volta o que o LexML guarda, e o relatório da ida lista o que ficou de fora.

## O que o conversor não faz

O conversor não inventa informação. A URN da norma alterada não está no bloco de alteração do LexJson. Nos exemplos consultados, a remissão que antecede o bloco aponta para a página da norma no Portal da Legislação, e não para uma URN. Por isso a ida não preenche o atributo `xml:base` da `Alteracao`.

A URN de destino é derivada na camada semântica, com um catálogo, e entra no grafo como fato com estado e evidência:

- Norma alterada resolvida: comando de alteração e relação "altera", declarada pelo texto. Os dois ficam pendentes, porque o LexJson da norma alteradora não traz o texto anterior do alvo. As datas de publicação e de vigência também não constam do arquivo, e ficam como pendência de data (regras R30 e R49). Nenhuma data é estimada.
- Remissão sem correspondência no catálogo (citação incompleta) ou identificador sem o artigo (alvo não resolvido): fica fora do grafo, com a causa no resumo. Sem alvo, nada é fabricado (regra R39).

O grafo gerado a partir do exemplo está em `docs/lexjson-exemplo.ttl` e conforma às 89 regras de `docs/shapes.ttl` (teste 8).

## Resultados nos exemplos consultados

Além do exemplo sintético, os conversores foram testados em uma amostra de 250 arquivos do LexJson (sorteados com semente 7 entre 1.776 arquivos de exemplo, dos quais 249 têm articulação). Esses arquivos não acompanham o pacote. Resultados:

- Ida e volta com o modo proprietário: 249 de 249 documentos voltam idênticos ao original.
- XML válido no esquema rígido do LexML 4.1.0: 147 de 249. As falhas vêm de identificadores do LexJson que o padrão do LexML não admite (como o sufixo de desambiguação "-v2") e da forma de exportar a alínea e o dispositivo citado isolado.
- Python e JavaScript: mesmo XML, byte a byte, nos 249 documentos e nos dois modos.
