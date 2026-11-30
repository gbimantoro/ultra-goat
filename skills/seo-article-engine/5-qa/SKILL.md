---
name: seo-article-qa
description: Stage 5 of the SEO article engine. Runs separate visual QA and article QA, then compiles both reports into one review doc for the human to read before publishing. Use after visuals are in the draft.
---

# Stage 5: QA (steps 17–19)

Output: `articles/<slug>/qa.md` (the review doc). Run visual and article QA as separate passes, ideally by separate agents, because visuals and copy fail in different ways.

17. **Visual QA:** for each visual, compare it to the visual strategy brief. Check: shows what was asked, text is legible and spelled right, data matches the sources, readable on mobile, alt text present, file size sensible. Verdict per visual: pass, fix, or regenerate.
18. **Article QA:** check the draft against the brief, the sources, and the voice rules:
    - Does it follow the approved angle and cover the required sections and gaps?
    - Does it match the search intent and the ranking format?
    - Is every claim and number supported by an opened source? List any that are not.
    - Any leftover `[[VERIFY]]` or placeholders?
    - Does it sound like the author? Cite the voice rules it breaks. Flag AI-slop patterns (`../../no-ai-slop`).
    - Is the keyword used naturally? Do headings and the intro answer the query?
19. **Review doc:** one document with a summary (ready, or blocked and why), the visual report, the article report, unsourced claims, and a checklist of fixes. Apply fixes the user approves, then re-run the failed checks.

## Done when

The user has read the review doc and approved. Do not publish before then.
