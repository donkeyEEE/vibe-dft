---
category: "工具知识"
summary: "根据文字层、页内位置与图表证据选择 PDF 读取方式"
tags: ["PDF", "OCR", "证据", "LiteParse"]
dependencies: []
---

## Routing order

1. Read Zotero highlights and child notes relevant to the question.
2. Read Zotero indexed full text when those notes are insufficient.
3. Check `indexedPages` against `totalPages` and inspect whether the relevant passage, formula, table, or caption is intelligible.
4. Access the original local PDF only when the indexed text is missing, corrupt, out of reading order, or lacks the spatial or visual evidence required by the question.
5. If no usable full text can be obtained, fall back to metadata and the original abstract without extrapolating body-text claims.


## LiteParse modes

For a born-digital PDF with a usable text layer:

```bash
lit parse <pdf> --format json --no-ocr --target-pages "<pages>" -o /tmp/get-zotero-pdf.json
lit screenshot <pdf> --target-pages "<pages>" --dpi 150 -o /tmp/get-zotero-pages
```

Use structured JSON for bounding boxes and reading-order diagnosis. Use screenshots when the claim depends on a figure, dense table, equation layout, or other visual relation. Do not prefer layout-projected plain text over a complete, readable Zotero index for ordinary body-text reading.

For a scanned PDF or a missing, corrupt, or unusable text layer:

```bash
lit parse <pdf> --ocr-language eng --target-pages "<pages>" -o /tmp/get-zotero-ocr.txt
```

OCR is a fallback. It should not be enabled merely to reprocess a healthy text layer because it is slower and can degrade formulas, subscripts, symbols, and scientific notation. Increase DPI or use another OCR language only when the source requires it.

## 资料来源

[plugins/paper-project/skills/get-zotero/references/pdf-evidence-strategy.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/paper-project/skills/get-zotero/references/pdf-evidence-strategy.md)
