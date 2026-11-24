# PDF evidence strategy

Get Zotero uses the least invasive source that can answer the reading question. Zotero remains the default text provider; the original local PDF is a targeted verification source, not the default full-document ingestion path.

## Attachment coverage

默认枚举并读取选定文献的所有直接附件，正文、SI、图片和表格分别标明来源。先按附件标签初步判断角色，再核对标题页或索引开头；不得仅返回列表中的第一个 PDF。每个附件分别执行以下读取顺序，报告不可读附件和索引缺页。只有 SI 时明确正文缺失；不自动下载外部链接或修改附件。

## Routing order

按选定项目 `.research/knowledge/pdf-evidence-strategy.md` 读取对应方法及来源；缺资料时依据实际 artifact 和当前阅读问题选择工具，不自动补库。

## Original PDF handling

- Resolve only the attachment belonging to the selected parent item. Do not scan Zotero storage or unrelated directories.
- Keep the PDF read-only and do not copy it into the project.
- Write extracted text, JSON, and screenshots only to a temporary directory unless the user explicitly requests another destination.
- Parse only the pages needed for the reading question whenever their page range is known.
- Do not expose the local attachment path in the research note or normal user-facing output.

## LiteParse modes

按选定项目 `.research/knowledge/pdf-evidence-strategy.md` 读取对应方法及来源；缺资料时依据实际 artifact 和当前阅读问题选择工具，不自动补库。

## Evidence labels

Use one or more of these `source_coverage` values in the note:

- `zotero-notes-highlights`
- `zotero-indexed-fulltext`
- `local-pdf-text-layer`
- `local-pdf-visual-check`
- `local-pdf-ocr`
- `metadata-abstract-only`

Record the page and evidence mode for any conclusion that depends on PDF-only verification. OCR-derived values, formulas, and symbols require visual confirmation before they are treated as decisive evidence.
