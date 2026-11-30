---
name: seo-article-draft
description: Stage 3 of the SEO article engine. Builds an outline with visual slots and writes the full draft in the author's voice, leaving a short brief for every image and flowchart. Use after the brief is approved.
---

# Stage 3: Draft (steps 14–15)

Output: `articles/<slug>/draft.md`.

**Before starting:** load the user's voice DNA file (rules and samples). If there is none, tell the user the draft will be generic, and plan a `../../no-ai-slop` pass at the end.

14. **Outline with visual slots:** H1 and H2/H3 outline that follows the approved brief and matches the ranking format. Mark each visual slot from the visual strategy brief. Answer the main question near the top.
15. **Draft:** write the full article. Use the author's examples and opinions from the brief. Rules:
    - Put a placeholder wherever a visual goes: `[[IMAGE: id=hero | purpose=... | content=... | style=... | alt=...]]` or `[[FLOWCHART: id=... | nodes=... | flow=...]]`.
    - Every statistic or claim comes from the verified claims table, with its link.
    - Mark anything you could not source as `[[VERIFY: ...]]`.
    - Write for extraction: short self-contained answer paragraphs, descriptive headings, tables for comparisons (see `../../ai-seo`).
    - No filler intros or generic conclusions.

## Done when

The draft covers every required section, all placeholders have briefs, and the keyword is in the H1, the intro, and a few headings (naturally, not stuffed).
