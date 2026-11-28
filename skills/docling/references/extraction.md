# Structured Extraction (DocumentExtractor)

Docling's `DocumentExtractor` (beta) lets you pull specific typed fields out of a
document rather than converting the whole thing. Define what you want with a
Pydantic model and the extractor uses the document structure + VLM to find it.

> This is a beta API — expect minor breaking changes.

## Basic usage

```python
from docling.document_extractor import DocumentExtractor
from pydantic import BaseModel
from typing import List, Optional

class Invoice(BaseModel):
    invoice_number: str
    date: str
    vendor: str
    total_amount: float
    line_items: List[dict]

extractor = DocumentExtractor()
result = extractor.extract("invoice.pdf", target_model=Invoice)

if result.success:
    invoice = result.extracted_data
    print(invoice.invoice_number, invoice.total_amount)
else:
    print("Extraction failed:", result.errors)
```

## How it works

1. Convert the document to `DoclingDocument` (using your chosen pipeline).
2. The extractor feeds relevant document sections + your Pydantic schema to a
   VLM (or the standard pipeline's LLM).
3. Returns a populated instance of your model (or validation errors).

## Configuration

```python
from docling.document_extractor import DocumentExtractor, ExtractionOptions
from docling.datamodel.pipeline_options import VlmPipelineOptions
from docling.datamodel import vlm_model_specs
from docling.pipeline.vlm_pipeline import VlmPipeline

extraction_opts = ExtractionOptions(
    vlm_pipeline_options=VlmPipelineOptions(
        vlm_options=vlm_model_specs.GRANITEDOCLING_TRANSFORMERS,
        generate_page_images=True,
    ),
    # Optional: provide examples for few-shot
    examples=[
        {"input": "example1.pdf", "output": Invoice(...).model_dump()},
    ],
)

extractor = DocumentExtractor(extraction_options=extraction_opts)
result = extractor.extract("invoice.pdf", target_model=Invoice)
```

## When to use extraction vs. full conversion

| Use extraction when… | Use full conversion when… |
|---|---|
| You only need a few known fields (invoice #, total, date) | You need the full document structure |
| The schema is stable and known upfront | You're exploring unknown document types |
| You want validated, typed output directly | You need Markdown/JSON for downstream chunking |
| Latency matters — extracting is faster than full VLM | You need tables, figures, and full fidelity |

## Supported model features

- All Pydantic v2 types: primitives, `List`, `Optional`, `Literal`, `Enum`
- Nested models for complex structures
- `Field(description="...")` hints the VLM
- `Annotated` for custom validation