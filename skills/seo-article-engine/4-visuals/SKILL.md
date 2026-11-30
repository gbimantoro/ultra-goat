---
name: seo-article-visuals
description: Stage 4 of the SEO article engine. Generates the header image and in-article images and flowcharts for each placeholder using an image model API or a design brief. Use after the draft has placeholders.
---

# Stage 4: Visuals (step 16)

Inputs: `brief.md` (visual strategy), `draft.md`, and the visual and tool choices in `profile.md`. Output: `articles/<slug>/visuals/` and the draft with placeholders replaced. Match the brand colors and style in `profile.md`.

16. **Generate each visual:**
    - Header and illustration images: call the image model API with the placeholder brief. If no API, write a design brief (`visuals/<id>.md`: purpose, layout, text, colors, size) for a design tool.
    - Flowcharts and diagrams: prefer text-based sources (Mermaid or SVG) saved next to the render, so they stay editable and the text is accurate.
    - Tables and charts: render from the verified data; do not draw numbers from memory.
    - Use exact text in graphics; check spelling after generation.
    - Save as WebP/AVIF, set width and height, write descriptive alt text.
    - Replace each `[[IMAGE]]` / `[[FLOWCHART]]` with the file and alt text, and keep the original placeholder brief in a comment for QA.

Never ship an image the brief did not ask for.
