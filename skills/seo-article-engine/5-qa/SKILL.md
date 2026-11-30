---
name: seo-article-qa
description: Stage 5 of the SEO article engine. Runs separate visual QA and article QA (brief, sources, voice, anti-slop, on-page SEO, AI-search structure), then compiles one review doc for the human to read before publishing. Use after visuals are in the draft.
---

# Stage 5: QA (steps 17–19)

Output: `articles/<slug>/qa.md`. Run visual QA and article QA as separate passes (separate agents if possible); visuals and copy fail in different ways. Use [anti-slop](../references/anti-slop.md) in detect mode, [onpage-checklist](../references/onpage-checklist.md), and [ai-search](../references/ai-search.md).

17. **Visual QA.** For each visual compare it with the visual strategy brief: shows what was asked; text legible and spelled right; numbers match sources; readable on mobile; alt text present; file size sensible. Verdict: pass, fix, or regenerate.
18. **Article QA.**
    - **Brief:** follows the approved angle, covers required sections and gaps, matches intent and format, delivers the information gain, ends with the right CTA.
    - **Sources:** every claim and number matches an opened source; list unsupported claims; no leftover `[[VERIFY]]`, `[NEED]`, or placeholders.
    - **Voice:** compare against `profile.md` rules and samples; quote lines that break them.
    - **Anti-slop (detect mode):** quote each flagged line, name the pattern, give a short fix. Do not score or guess whether AI wrote it.
    - **On-page SEO:** title, meta, H1, headings, keyword placement, internal links, images and alt text, cannibalization, E-E-A-T (byline, first-hand evidence, dates).
    - **AI-search structure:** direct answers, extractable blocks, cited statistics, no keyword stuffing, content in plain HTML.
19. **Review doc.** One document: verdict (ready or blocked and why), visual report, article report with quoted lines, unsupported claims, top 5 fixes ranked, and a checklist. Apply fixes the user approves, then re-run the failed checks.

## Done when

The user has read the review doc and approved. Do not publish before then.
