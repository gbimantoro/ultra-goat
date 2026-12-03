---
name: paper-orchestra
description: Transform unstructured research ideas, notes, and experimental logs into a structured, submission-ready academic paper in LaTeX using a multi-agent workflow (Outline, Literature Review, Visuals/Plotting, Section Writing, and Content Refinement) running directly in your current Gemini session with no external API keys. Use when the user asks to write a research paper, turn experimental logs or notes into a paper, generate an academic LaTeX manuscript, or run the PaperOrchestra pipeline.
file_names:
    - SKILL.md
---
# PaperOrchestra

Transform unstructured research materials (idea summaries, lab notes, experimental logs, tables) into a coherent, submission-ready academic manuscript in LaTeX using a coordinated multi-phase workflow executed directly in your current Gemini session—requiring zero external API keys or extra LLM SDKs.

## When to Use

* The user provides raw research ideas, methodology notes, or experimental results and asks to write or draft a scientific/academic paper.
* The user asks to run the `paper-orchestra` workflow or generate a conference-formatted LaTeX paper (e.g., NeurIPS, ICLR, CVPR, ICML, or generic IEEE/ACM).
* The user wants a literature review grounded in real, verified citations combined with structured section drafting and iterative refinement.

## Inputs Needed

Before starting Phase 1, gather or confirm three inputs from the user (if missing, extract what you can from the conversation and ask concisely for the rest):

1. **Idea Summary:** Core research problem, hypothesis, proposed methodology, and theoretical intuition.
2. **Experimental Log:** Raw numerical results, ablations, metrics, datasets, baselines, and key empirical observations.
3. **Target Venue / Format:** Conference or journal template (e.g., ICLR single-column, CVPR/NeurIPS double-column, or standard LaTeX `article`) and any existing figures/diagrams.

## Multi-Agent Pipeline Workflow

Execute these five specialized agent roles sequentially (or present checkpoints for long papers):

### Phase 1: Outline Agent
* Synthesize the Idea Summary and Experimental Log into a section-by-section blueprint: **Title, Abstract, Introduction, Related Work, Method, Experiments, Discussion/Limitations, Conclusion**.
* Map each experimental table and figure to the exact claim it supports so no numbers are orphaned or fabricated.
* Define key contributions as 3 crisp, verifiable bullet points for the Introduction.

### Phase 2: Literature Review Agent
* Use web search (`google:search`) to discover relevant prior work, foundational baselines, and recent 2024–2026 papers matching the problem domain.
* Verify every title, author list, venue, and publication year via search results before citing—never fabricate citations or BibTeX keys.
* Group citations thematically for the Related Work section and prepare a clean, valid `.bib` file (`references.bib`).

### Phase 3: Plotting & Visuals Agent
* Identify where figures clarify the architecture or empirical trends:
  * **Conceptual Architecture Diagram:** Generate clean TikZ/PGFPlots LaTeX code or a clear vector-ready layout spec illustrating the pipeline.
  * **Quantitative Plots:** Write reproducible Python (`matplotlib`/`seaborn`) scripts using exact numbers from the Experimental Log, or generate clean LaTeX `pgfplots` / `booktabs` tables.
* Ensure every figure and table has a descriptive caption, clear axis labels, and is explicitly referenced in the prose (`Figure~\ref{fig:...}`, `Table~\ref{tab:...}`).

### Phase 4: Section Writing Agent
* Draft each section in publication-grade academic LaTeX, adhering strictly to the target venue's layout and page constraints:
  * **Abstract:** Problem, gap, method, headline quantitative gain, and significance (150–250 words).
  * **Introduction:** Hook, problem motivation, limitations of prior work, overview of method, and bulleted contributions.
  * **Related Work:** Thematic synthesis contrasting prior methods against the proposed approach (avoid laundry-list summaries).
  * **Method:** Formal notation, problem formulation, step-by-step architecture/algorithm, and complexity/design rationale.
  * **Experiments:** Datasets, baselines, implementation details, main results (`booktabs` tables), ablations, and qualitative/error analysis.
  * **Conclusion & Limitations:** Summary of findings, honest limitations, and future directions.

### Phase 5: Content Refinement & Autorater Agent
* Audit the complete manuscript across four criteria:
  1. **Factual Grounding:** Cross-check every number in prose and tables against the user's Experimental Log. Flag any unsupported claim with `% TODO: verify metric`.
  2. **Citation Integrity:** Confirm every `\cite{...}` key exists in `references.bib` and matches a verified paper.
  3. **Narrative Flow & Clarity:** Eliminate repetitive transitions, passive bloat, and undefined mathematical symbols.
  4. **LaTeX Hygiene:** Verify balanced braces, valid `booktabs` (`\toprule`, `\midrule`, `\bottomrule`), proper math environments, and zero unescaped special characters (`%`, `_`, `&`).

## Output Format

Deliver the complete, compilable LaTeX manuscript (`main.tex`), the verified `references.bib` block, and any Python plotting scripts in clean fenced code blocks—or generate downloadable `.tex` / `.bib` / `.zip` files if requested.

## Gotchas

* **Never invent experimental data:** Only use metrics explicitly provided in the user's Experimental Log. Insert clear `% TODO` placeholders if a baseline or ablation number is missing.
* **Never hallucinate references:** Only include BibTeX entries verified via search results in the current session.
* **Single-session adaptation:** Because this runs directly in Gemini without external multi-process orchestration, keep long papers coherent by locking the notation table and `references.bib` keys before drafting sections.
