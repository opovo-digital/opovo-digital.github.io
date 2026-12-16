# O Povo – Edição Digital Acadêmica

Edição digital acadêmica do jornal *O Povo* (1838–1840), órgão oficial da República Rio-Grandense, a partir da edição fac-similar de 1930.

Projeto coordenado por Carla Menegat (IFSul – Câmpus Gravataí).

> **Estado:** em construção. Por enquanto o repositório contém o esboço de codificação do N.º 1 (Piratini, 1 de setembro de 1838).

## Estrutura

| Pasta | Conteúdo |
| --- | --- |
| `transcricoes/` | Transcrições conferidas com o volume, uma por número do jornal, com blocos `===== OPOVO_NNN =====` por página. |
| `ocr/alto/` | Segmentação e OCR das páginas (Kraken, ALTO), usadas para as coordenadas das linhas. |
| `textos/` | Um arquivo TEI por número do jornal (ou suplemento/boletim). |
| `standoff/` | Entidades em standoff, um arquivo por tipo, comum a todos os números: pessoas, lugares, organizações. |
| `odd/` | Personalização TEI do projeto (ODD). |
| `scripts/` | Geração do TEI e dos arquivos de entidades. |

## Convenções principais

- Imagens: `OPOVO_001` a `OPOVO_696` (TIFFs piramidais servidas via IIIF). As coordenadas das linhas no TEI referem-se ao nível de resolução cheia.
- Transcrição pela imagem, reproduzindo os caracteres impressos (inclusive os erros do jornal, registrados com `choice/sic/corr`). Quebra de palavra em fim de linha marcada com `¬` nas transcrições.
- O TEI registra também o aspecto da página impressa: páginas, colunas e linhas (`pb`, `cb`, `lb` com `facs`), cabeçalho corrido e paginação (`fw`), notas de rodapé (`note place="foot"`), filetes e tipografia (`@rendition`).
- Entidades: menções no texto com `@ref` prefixado (`pes:`, `lug:`, `org:`), que aponta para os arquivos de `standoff/`. O modelo de entidades é o mesmo da [Varela Digital](https://github.com/CarlaMenegat/VarelaDigital); entidades comuns usam o mesmo identificador e `@sameAs` para o URI da Varela.

## Gerar os arquivos

Requer Python 3 e `lxml`.

```
pip install lxml
python3 scripts/build_standoff.py      # standoff/
python3 scripts/gerar_tei.py           # textos/opovo_n001.xml
```

O ODD (`odd/opovo.odd.xml`) pode ser compilado em RELAX NG/Schematron com o Oxygen ou o Roma.
