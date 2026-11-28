---
name: markdown-to-docx
description: "Convert a Markdown file to a Word .docx using python-docx."
version: "1.0.0"
author: "curator"
license: "MIT"
metadata:
  hermes:
    tags: ["markdown", "docx", "conversion", "python-docx"]
    related_skills: ["docx"]
---

# Markdown → DOCX quick conversion

## When to Use
The user wants a Markdown file turned into a Word document right away. The Markdown is mostly headings (`# ## ###`), bullet/numbered lists, blank-line separated paragraphs, and occasional code fences. You do not need styles, tables, images or tracked changes.

## Prereqs
- python-docx installed. On PEP 668 systems you cannot `pip install --user` into the system venv.
  * If `python3 -m pip install --break-system-packages python-docx` works, use that.
  * Otherwise create a small venv with `uv` and use it for the conversion step.
- No LibreOffice needed for this conversion; PDF rendering is out of scope.

## Minimal converter
```python
from pathlib import Path
import re
from docx import Document
from docx.shared import Pt

md_path = Path("SUMMARY.md")
doc_path = Path("summary.docx")
text = md_path.read_text(encoding="utf-8")

doc = Document()
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

in_code = False
for line in text.splitlines():
    if line.startswith("```"):
        in_code = not in_code
        continue
    if in_code:
        doc.add_paragraph(line)
        continue
    if line.startswith("# "):
        doc.add_heading(line[2:].strip(), level=1)
    elif line.startswith("## "):
        doc.add_heading(line[3:].strip(), level=2)
    elif line.startswith("### "):
        doc.add_heading(line[4:].strip(), level=3)
    elif line.startswith("- ") or line.startswith("* "):
        doc.add_paragraph(line[2:].strip(), style='List Bullet')
    elif re.match(r'^\d+\.', line.strip()):
        content = re.sub(r'^\d+\.\s*', '', line.strip())
        doc.add_paragraph(content, style='List Number')
    elif line.strip() == '':
        doc.add_paragraph('')
    else:
        doc.add_paragraph(line)

doc.save(doc_path)
```

## Verification
- Open the DOCX and spot-check headings and lists.
- The converter does not preserve inline Markdown formatting (**bold**, *italic*), tables, or images. For those, use the full `docx_create.py` spec path from the `docx` skill.

## Pitfalls
- Run `docx_validate.py` on the output if you later edit it with the `docx` skill's scripts.
- Do not edit the `.docx` zip directly; use python-docx API or the provided scripts.
- This converter ignores inline markdown (bold, italics, code), tables, images, and blockquotes. For full fidelity, use a spec-based create.