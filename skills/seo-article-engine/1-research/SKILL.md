---
name: seo-article-research
description: Stage 1 of the SEO article engine. From a seed keyword or goal, gathers SEO metrics (paid API or free sources), the live SERP, competitor structure, search intent and ranking format, content and visual gaps, internal data, and validates claims. Use before writing any SEO article.
---

# Stage 1: Research (steps 1–9)

Inputs: `articles/profile.md`, the seed. Output: `articles/<slug>/research.md`. Run steps in order.

1. **Seed.** Take the keyword, topic, or goal. If it is a goal or "suggest topics", build 5–10 candidate keywords by buyer stage and score them with [topic-selection](../references/topic-selection.md). Present the top 3 with reasons; the user picks. Confirm the funnel stage and primary reader action from `profile.md`.
2. **SEO data enrichment.** With an SEO API: volume, difficulty, CPC, related and long-tail keywords, and trend; record source and date. Without one: follow [free-keyword-research](../references/free-keyword-research.md) (autocomplete, Trends, Search Console). Unmeasured values say "unknown".
3. **SERP snapshot.** Save the top 10 (rank, URL, title, snippet) plus SERP features (People Also Ask, AI Overview, video, forums) with the date to `serp-<date>.json`. If blocked, write "SERP not checked" and ask for a manual copy.
4. **Competitor extraction.** For each ranking page: H1–H3 outline, word count, media, tables, FAQ, update date, author.
5. **Intent and format.** Classify intent (learn, compare, buy, do) and the dominant format (guide, list, comparison, tool, video). State which format to match. Draft the title pattern to use (see [onpage-checklist](../references/onpage-checklist.md)).
6. **Content gaps.** Subtopics missing, thin, or outdated across pages. **Information-gain gate:** write one sentence on what this article will add that no top result has. If you cannot, say so and recommend a different keyword or angle.
7. **Visual gaps.** Diagrams, tables, charts, and screenshots the ranking pages lack.
8. **Internal research.** User docs, past articles, call notes, Search Console queries. Find existing pages that could cannibalize the keyword and pages to link to and from.
9. **External validation.** List every claim and number you may use with its source URL. Open each source; mark verified, unverified, or conflicting. Also check how AI answers (Google AI Overviews, ChatGPT, Perplexity) answer the query and which sources they cite.

## Done when

`research.md` has: metrics (with sources), SERP table, competitor outline table, intent/format verdict, information-gain sentence, content and visual gaps, internal sources, AI-answer notes, and a claims table. Show a 10-line summary and get the user's go-ahead on the keyword and intent.
