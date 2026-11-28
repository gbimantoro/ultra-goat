---
name: paper-orchestra
description: Use when running PaperOrchestra paper writing agents.
version: 1.0.0
author: hermes
license: Apache-2.0
metadata:
  hermes:
    tags: [research, latex, multi-agent, benchmark, academic-writing]
    related_skills: [arxiv, grounded-citations, firecrawl-research-papers]
---

# PaperOrchestra + PaperWritingBench

## When to Use

- User wants to install/run/adapt Google's PaperOrchestra (multi-agent
  research paper writing pipeline) or cites the repo/arXiv 2604.05018.
- User wants to load or evaluate on the `yiwen-song/PaperWritingBench`
  dataset (200-paper benchmark for AI paper-writing systems).
- Task involves turning raw research materials (idea + experimental logs)
  into submission-ready LaTeX with literature review and plots.

Google Cloud AI Research multi-agent framework that turns unconstrained pre-writing
materials (idea.md, experimental_log.md) into submission-ready LaTeX PDFs with
literature synthesis, plots, and conceptual diagrams.
Paper: arXiv 2604.05018 (COLM 2026). Repo: https://github.com/google-research/paper-orchestra

## Install

```bash
git clone https://github.com/google-research/paper-orchestra.git
cd paper-orchestra
conda create -n paper_orchestra python=3.11 -y
conda activate paper_orchestra
pip install -r requirements.txt
```

`.env` in repo root (only fill what you use):
```
SEMANTIC_SCHOLAR_API_KEY=...   # required for literature agent
GEMINI_API_KEY=...             # OR VERTEX_AI_PROJECT + VERTEX_AI_LOCATION
OPENAI_API_KEY=...             # if using OpenAI writer/reflection models
SMTP_EMAIL=...                 # optional, demo email
SMTP_PASSWORD=...
```
Dataset used for paper generation is NOT in the repo; download separately into `datasets/`.

## Run

```bash
./paper_writing_cli.sh
# or
python paper_writing_cli.py \
  --raw_materials_dir /path/raw_materials/ \
  --latex_template_dir templates/cvpr2025 \
  --output_dir /path/output/ \
  --use_plotting true \
  --writer_model_name <model> \
  --reflection_model_name <model>
```
Interactive demo: `frontend/` (Streamlit) — see `frontend/README.md`.

## Pipeline (5 agents)

Entry: `write_single_paper` in `methods/paper_writer.py` (linear) or
`methods/paper_writer_with_plotting.py` (Literature + Plotting run in parallel
via ThreadPoolExecutor). Retry logic: 3 attempts for LLM failures / LaTeX errors.

1. **Outline Agent** (`methods/agents/outline_agent.py`) — reads idea.md,
   experimental_log.md, template .tex, conference guidelines → `outline.json`
   with `plotting_plan` (figure_id, plot_type=plot|diagram, aspect_ratio),
   literature strategy (search queries), and section writing plan with
   mandatory citation hints.
2. **Literature Review Agent** (`HybridLiteratureAgent`) — 4 phases:
   parallel Google Search (10 workers) → Semantic Scholar enrichment
   (abstracts, citation counts, cutoff_date enforced) → generate
   `references.bib` + `citation_map.json` → write Introduction & Related Work
   into template.tex.
3. **Section Writing Agent** — drafts Methodology/Experiments/Conclusion from
   outline + citation map + experimental data; integrates generated figures.
4. **Content Refinement Agent** — compiles LaTeX, finds formatting/logic
   errors, up to 3 self-reflection rounds in `content_refinement_workdir/`.
5. **Plotting Agent** (optional, `--use_plotting true`) — Gemini image models
   for diagrams + data plots from the plotting_plan.

### Output layout (per run)
```
raw_materials/            # input: idea.md, experimental_log.md, figures
outline.json              # OutlineAgent blueprint
literature_agent_output/  # citation_map.json, references.bib, search logs
latex_writeup/            # active LaTeX workspace (pdflatex)
content_refinement_workdir/
final_paper.pdf
```

## Project structure
- `methods/` — agents + orchestrators
- `templates/` (in cloned repo) — cvpr2025, iclr2025; add own venue as a subfolder
- `autoraters/` — automated evaluation
- `utils/` — LLM calls, PDF handling, Semantic Scholar

## Autoraters (`autoraters/`)
- `agent_review.py` — simulated peer review (AgentReview personas; ensemble of
  3 reviewers + meta-reviewer, 1-10 rubric scores)
- `lit_review_quality.py` — scores clarity/depth/connectivity/presentation of
  Intro + Related Work; penalizes low citation density (avg_citation_count=58)
- `citation_f1.py` — LLM classifies refs P0 (must-have) / P1 (good-to-have),
  then computes reference F1
- Side-by-side (SxS) comparison between model outputs

## PaperWritingBench

First benchmark for AI paper-writing systems: 200 reverse-engineered papers
(CVPR 2025 + ICLR 2025) with raw materials stripped from published PDFs.
HF: `yiwen-song/PaperWritingBench` (apache-2.0, n<1K, split=test, config=default).

Verified working (2026-11): venv at `~/.venv-pwb` (datasets 5.2.0, Python 3.11):
```bash
~/.venv-pwb/bin/python ~/.hermes/skills/research/paper-orchestra/scripts/load_paperwritingbench.py
```
Direct load also works: `from datasets import load_dataset; load_dataset("yiwen-song/PaperWritingBench")`
→ `test` split, 200 rows, columns `[venue, id, num_figures, num_tables, paper_dir]`,
venues 100× cvpr2025 + 100× iclr2025, figures 1–25, tables 0–24.

Contents:
- `metadata.json` (the loaded rows) — `{venue, id, num_figures, num_tables, paper_dir}`
- `datasets.zip` — full raw materials: `cvpr2025/papers/<id>/`, `iclr2025/...`
  each with Idea Summary (I) + Experimental Log (E) reverse-engineered from the paper

Typical eval loop: read metadata.json → extract `datasets.zip` → feed each
`paper_dir`'s raw materials into `paper_writing_cli.py` → score PDF with the
autoraters (AgentReview, lit-review quality, Citation F1) → compare vs baselines.

## Notes / pitfalls
- Semantic Scholar API key is required for literature synthesis; without it the
  lit agent cannot verify citations (papers must respect `cutoff_date`).
- Writer vs reflection models are separate flags — reflection agent judges/refines.
- PaperOrchestra beat baselines by 50–68% (lit review) and 14–38% (overall)
  absolute win rate in human eval — useful reference point for claims.
- Not an officially supported Google product (Apache 2.0).
