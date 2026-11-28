---
name: docling
description: "Use Docling to convert documents to DoclingDocument for AI."
license: MIT
compatibility: Requires Python 3.10+
metadata:
  author: docling-project
  version: "1.0"
  upstream: https://github.com/docling-project/docling
allowed-tools: Bash(docling:*) Bash(docling-tools:*) Bash(python3:*) Bash(python:*) Bash(uvx:*) Bash(uv:*) Bash(pip:*)
---

# Docling

Docling converts documents — PDF, DOCX, PPTX, XLSX, HTML, Markdown, AsciiDoc,
CSV, images, audio, and XML — into a single unified representation, the
**`DoclingDocument`**, which you can export as **Markdown** (human-readable) or
**JSON** (structured, lossless). Reach for Docling whenever you need to
understand the content of a file you cannot read directly, especially PDFs
(including scanned ones, via OCR or a vision-language model).

## The fastest thing that works: the CLI

If you just need to read a document's content, run the CLI. It is installed with
the `docling` package and accepts a local path **or** a URL:

```bash
docling report.pdf --to md --output /tmp/        # → /tmp/report.md
docling https://example.com/paper.pdf --to json --output /tmp/
```

Output files are named after the input (`report.pdf` → `report.md`). Default
output directory is the current directory. This handles the majority of
"what's in this file" requests. See **references/cli.md** for pipelines
(standard vs VLM), OCR engines, tables, scanned PDFs, passwords, and every flag.

## Choosing how to use Docling

| You need to… | Use | Reference |
|---|---|---|
| Read / convert a file once, from the shell | **CLI** (`docling …`) | references/cli.md |
| Convert programmatically, tune the pipeline, batch, ASR, export images/tables | **Python SDK** (`DocumentConverter` + `PipelineOptions`) | references/python-sdk.md |
| Pull specific typed fields out of a document (not the whole doc) | **DocumentExtractor** (structured extraction, beta) | references/extraction.md |
| Chunk documents for retrieval / feed a RAG index | **Chunking + framework loaders** | references/rag.md |
| Offload conversion to a remote service — low latency, scalable, no local ML deps or GPU | **Service Client** (self-hosted or managed docling-serve) | references/service-client.md |
| Install only the dependencies you actually use | **docling-slim** extras | references/slim-packaging.md |

Rules of thumb:

- **Local, one-off, no code** → CLI.
- **Custom pipeline, chunking, structure analysis, embedding in an app** → Python SDK.
- **Many documents, low-latency, no GPU/ML install to manage, scale on demand**
  → Service Client against a `docling-serve` endpoint (self-hosted or the
  managed **Docling for IBM watsonx** service).
- **Minimize install size / avoid pulling torch and OCR engines you don't need**
  → docling-slim with targeted extras.

## Running without installing (uvx)

You can run the CLI without a persistent install:

```bash
uvx --from docling docling report.pdf --to md --output /tmp/
```

## Output conventions

- Always report the conversion status and (for PDFs) the page count.
- If the user does not specify a format, ask whether they want **Markdown** (readable) or **JSON / DoclingDocument** (structured, lossless).
- For tables, prefer `export_to_markdown()` / `export_to_dataframe()` on the table item (Python) — see references/python-sdk.md.
- If a converted PDF comes back near-empty, repeated, or full of `�`, the source is likely scanned or complex layout — retry with OCR or `--pipeline vlm` (see references/cli.md).

## Project Architecture

### Core Components

1. **DocumentConverter** - Main entry point for converting documents
2. **PipelineOptions** - Controls conversion behavior per format
3. **FormatOption** - Maps input formats to pipelines and backends
4. **Backends** - Format-specific parsers (PDF, DOCX, HTML, etc.)
5. **Pipelines** - Processing pipelines (StandardPdfPipeline, VlmPipeline, AsrPipeline, VideoPipeline)
6. **Models** - ML models for layout, OCR, table structure, VLM, picture description
7. **Chunking** - HybridChunker for RAG-ready chunks with metadata

### Key Files

- `docling/document_converter.py` - Main conversion logic
- `docling/datamodel/base_models.py` - Core data models (InputFormat, OutputFormat, ConversionStatus, etc.)
- `docling/pipeline/base_pipeline.py` - Base pipeline classes
- `docling/datamodel/pipeline_options.py` - Pipeline configuration options
- `docling/backend/` - Document backends for each format
- `docling/models/` - ML models for various tasks
- `docling/chunking/` - Document chunking for RAG

### Supported Input Formats

PDF, DOCX, DOC, PPTX, PPT, XLSX, XLS, ODT, ODS, ODP, HTML, Markdown, AsciiDoc,
CSV, images (PNG, JPEG, TIFF, etc.), Audio (WAV, MP3, etc.), Video (MP4, AVI, etc.),
XML (USPTO, JATS, XBRL, DocLang), LaTeX, Email (EML, MSG), EPUB, Box Notes, iWork Pages, EBCDIC, JSON (Docling format), WebVTT

### Export Formats

Markdown, JSON, YAML, HTML, HTML Split Page, Text, DocTags, VTT, DocLang, DCLX, Chunks

## Key Usage Patterns

### Minimal Python Conversion

```python
from docling.document_converter import DocumentConverter

converter = DocumentConverter()
result = converter.convert("report.pdf")   # local path or http(s) URL

doc = result.document                       # a DoclingDocument
print(doc.export_to_markdown())
data = doc.export_to_dict()                 # structured / lossless
```

### Configuring the Pipeline

```python
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions

pipeline_options = PdfPipelineOptions(
    do_ocr=True,                  # OCR scanned/image regions
    do_table_structure=True,      # detect table structure
    do_code_enrichment=False,     # code understanding
    do_formula_enrichment=False,  # formula understanding
    generate_page_images=False,   # keep page raster images
)

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options),
    }
)
result = converter.convert("report.pdf")
```

### VLM Pipeline (for complex layouts, handwriting, formulas)

```python
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import VlmPipelineOptions
from docling.datamodel import vlm_model_specs
from docling.pipeline.vlm_pipeline import VlmPipeline

pipeline_options = VlmPipelineOptions(
    vlm_options=vlm_model_specs.GRANITEDOCLING_TRANSFORMERS,
    generate_page_images=True,
)
converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(
            pipeline_cls=VlmPipeline,
            pipeline_options=pipeline_options,
        )
    }
)
result = converter.convert("report.pdf")
```

### Chunking for RAG

```python
from docling.chunking import HybridChunker
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer

tokenizer = HuggingFaceTokenizer.from_pretrained(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    max_tokens=512,
)
chunker = HybridChunker(tokenizer=tokenizer, merge_peers=True)

for chunk in chunker.chunk(result.document):
    embed_text = chunker.contextualize(chunk)   # heading-prefixed text to embed
    print(chunk.meta.headings)                  # heading breadcrumb
    print(chunk.meta.origin.page_no)            # source page
```

### Batch Conversion with Error Handling

```python
from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import ConversionStatus, InputFormat

converter = DocumentConverter(
    allowed_formats=[InputFormat.PDF, InputFormat.DOCX],
)

sources = ["a.pdf", "b.docx", "https://example.com/c.pdf"]
for result in converter.convert_all(sources, raises_on_error=False):
    if result.status == ConversionStatus.SUCCESS:
        print(result.input.file.name, "->", len(result.document.pages), "pages")
    elif result.status == ConversionStatus.PARTIAL_SUCCESS:
        print(result.input.file.name, "partial:", result.errors)
    else:
        print(result.input.file.name, "failed:", result.errors)
```

### Exporting Images and Tables

```python
from docling.datamodel.pipeline_options import PdfPipelineOptions

opts = PdfPipelineOptions(
    generate_page_images=True,
    generate_picture_images=True,
    images_scale=2.0,
)

from docling_core.types.doc import ImageRefMode

doc = result.document
doc.save_as_markdown("out.md", image_mode=ImageRefMode.EMBEDDED)
doc.save_as_markdown("out.md", image_mode=ImageRefMode.REFERENCED)

for table in doc.tables:
    df = table.export_to_dataframe(doc=doc)
    df.to_csv("table.csv", index=False)

for i, pic in enumerate(doc.pictures):
    img = pic.get_image(doc)
    if img is not None:
        img.save(f"figure_{i}.png")
```

### Offline / Air-gapped Models

```bash
docling-tools models download --output-dir /models   # fetch artifacts
```

```python
from pathlib import Path
from docling.datamodel.pipeline_options import PdfPipelineOptions

opts = PdfPipelineOptions(artifacts_path=Path("/models"))
```

## docling-slim Packaging

`docling-slim` is the same codebase but with no default dependencies — you opt into exactly what you need:

| Goal | Install |
|---|---|
| PDF → Markdown/JSON, no ML, plus CLI | `docling-slim[format-pdf,cli]` |
| Only talk to a remote service | `docling-slim[service-client]` |
| Office files (DOCX/PPTX/XLSX) | `docling-slim[format-office]` |
| Scanned PDFs with lightweight OCR | `docling-slim[format-pdf,feat-ocr-rapidocr]` |
| Local ML models | `docling-slim[models-local]` |
| Local VLM pipeline | `docling-slim[models-vlm-inline]` |
| Chunking for RAG | `docling-slim[feat-chunking]` |
| Everything (default) | `docling-slim[standard]` |
| Kitchen sink | `docling-slim[all]` |

## Framework Integrations

- **LangChain**: `langchain-docling` → `DoclingLoader`
- **LlamaIndex**: `llama-index-readers-docling` + `llama-index-node-parser-docling` → `DoclingReader` + node parser
- **Haystack**: `docling-haystack` → converter component

## References

- [CLI Reference](references/cli.md)
- [Python SDK Reference](references/python-sdk.md)
- [Structured Extraction](references/extraction.md)
- [RAG & Chunking](references/rag.md)
- [Service Client](references/service-client.md)
- [Slim Packaging](references/slim-packaging.md)

## Official Documentation

- Website: https://docling-project.github.io/docling/
- Technical Report: https://arxiv.org/abs/2408.09869
- Discord: https://docling.ai/discord