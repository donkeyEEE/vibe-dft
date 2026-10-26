---
category: "工具知识"
summary: "OCR 语言、离线字库和 Office/图像格式转换经验"
tags: ["OCR", "Tesseract", "LibreOffice", "ImageMagick"]
dependencies: []
---

## Built-in OCR (Tesseract)

- **Default:** OCR enabled on parse.
- **Engine:** Tesseract bundled with the library (zero extra setup for typical English PDFs).
- **Disable** when PDFs have selectable text: `--no-ocr` or `ocr_enabled=False`.

```bash
lit parse document.pdf
lit parse document.pdf --ocr-language fra
lit parse document.pdf --no-ocr
```

```python
parser = LiteParse(ocr_enabled=True, ocr_language="eng", num_workers=4)
```

### Language codes

Use **Tesseract** codes (not ISO alone): `eng`, `fra`, `deu`, `spa`, `chi_sim`, etc. Map HTTP OCR `language=en` separately (see below).

### Offline / air-gapped environments

Pre-download `.traineddata` files, then either:

```bash
export TESSDATA_PREFIX=/path/to/tessdata
lit parse document.pdf --ocr-language eng
```

or:

```bash
lit parse document.pdf --tessdata-path /path/to/tessdata
```

---


## Supported input formats

### PDF (native)

`.pdf` — no conversion step.

### Office documents (LibreOffice)

Requires LibreOffice installed and on PATH.

| Type | Extensions |
|------|------------|
| Word | `.doc`, `.docx`, `.docm`, `.odt`, `.rtf`, `.pages` |
| PowerPoint | `.ppt`, `.pptx`, `.pptm`, `.odp`, `.key` |
| Spreadsheets | `.xls`, `.xlsx`, `.xlsm`, `.ods`, `.csv`, `.tsv`, `.numbers` |

**Install LibreOffice:**

```bash
# macOS
brew install --cask libreoffice

# Ubuntu/Debian
sudo apt-get install libreoffice

# Windows (Chocolatey)
choco install libreoffice-fresh
```

On Windows, add LibreOffice `program` directory to PATH (often `C:\Program Files\LibreOffice\program`).

### Images (ImageMagick)

Requires ImageMagick.

| Formats |
|---------|
| `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tiff`, `.webp`, `.svg` |

**Install ImageMagick:**

```bash
# macOS
brew install imagemagick

# Ubuntu/Debian
sudo apt-get install imagemagick

# Windows
choco install imagemagick.app
```

---


## Conversion pipeline

```text
Office / image → (LibreOffice or ImageMagick) → PDF → PDFium extract → optional OCR → grid projection → text + JSON
```

If conversion fails, install the missing tool and retry. Plain-text-only paths cannot be screenshot-rendered.

## 资料来源

[plugins/paper-project/skills/liteparse/references/ocr_and_formats.md](https://github.com/donkeyEEE/vibe-dft/blob/8c2982c6584951df0834e689484064e675ca9758/plugins/paper-project/skills/liteparse/references/ocr_and_formats.md)
