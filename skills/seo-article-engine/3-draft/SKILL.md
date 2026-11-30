---
name: seo-article-draft
description: Stage 3 of the SEO article engine. Builds an outline with visual slots and writes the full draft in the author's voice using the profile and samples, leaving a brief for each image and flowchart, then self-checks for AI slop. Use after the brief is approved.
---

# Stage 3: Draft (steps 14–15)

Inputs: `profile.md` (voice rules and samples), `brief.md`, `research.md`. Output: `articles/<slug>/draft.md`. Read [voice-and-copy](../references/voice-and-copy.md), [ai-search](../references/ai-search.md), and [anti-slop](../references/anti-slop.md) first.

If there is no voice sample or rule set, say so and ask for one; otherwise draft with the plainest tone and warn that it will be generic.

14. **Outline with visual slots.** H1 and H2/H3 outline following the approved brief and the ranking format. Put the direct answer near the top. Mark each visual slot. Show the outline to the user only if the brief left structure open.
15. **Draft.**
    - Write section by section (decompose and lock). Apply the three-question gate to every line.
    - Use the author's quotes, numbers, and examples from the brief. Where proof is missing, use `[NEED: ...]`; never invent it.
    - Each key claim and statistic gets its source and date from the verified claims table; unverified items get `[[VERIFY: ...]]`.
    - Lead sections with the answer; keep key answer passages self-contained (about 40–60 words); use tables for comparisons and numbered lists for steps; add an FAQ only for real questions.
    - Keyword in the H1, first 100 words, and a few headings, naturally. No stuffing.
    - Placeholders: `[[IMAGE: id=hero | purpose=... | content=... | style=... | alt=...]]` and `[[FLOWCHART: id=... | nodes=... | flow=...]]`.
    - Author byline, "Last updated" date, and a CTA matching the reader action in the profile.
    - **Self-check:** run the anti-slop self-check; fix from the facts rather than by swapping synonyms.

## Done when

All required sections exist, every placeholder has a brief, no unflagged unsupported claims remain, and the anti-slop self-check passes.
