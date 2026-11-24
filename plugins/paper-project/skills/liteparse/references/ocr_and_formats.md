# OCR and Supported Input Formats

## Built-in OCR (Tesseract)

方法与实际范例请读取项目 `.research/knowledge/liteparse-references-ocr_and_formats.md` 的相关正文和来源。

## HTTP OCR servers (optional)

For higher accuracy or GPU-backed OCR, run a server implementing the LiteParse OCR API and point LiteParse at it:

```bash
lit parse document.pdf --ocr-server-url http://localhost:8080/ocr
```

```python
parser = LiteParse(ocr_server_url="http://localhost:8080/ocr")
```

### API contract (summary)

- **POST** `{base_url}/ocr` (typically `http://host:8080/ocr`)
- **Content-Type:** `multipart/form-data`
- **Fields:** `file` (image bytes, required), `language` (optional, ISO 639-1, default `en`)
- **Response JSON:**

```json
{
  "results": [
    {
      "text": "recognized text",
      "bbox": [x1, y1, x2, y2],
      "confidence": 0.95
    }
  ]
}
```

- Origin top-left; bbox axis-aligned in pixels.
- Full spec: https://github.com/run-llama/liteparse/blob/main/OCR_API_SPEC.md

### Reference server implementations (upstream repo)

- `ocr/easyocr/` — EasyOCR wrapper
- `ocr/paddleocr/` — PaddleOCR wrapper

You only need a server if you choose HTTP OCR; Tesseract is sufficient for many workflows.

---

## Supported input formats

方法与实际范例请读取项目 `.research/knowledge/liteparse-references-ocr_and_formats.md` 的相关正文和来源。

## Conversion pipeline

方法与实际范例请读取项目 `.research/knowledge/liteparse-references-ocr_and_formats.md` 的相关正文和来源。
