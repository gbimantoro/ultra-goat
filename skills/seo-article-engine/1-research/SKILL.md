---
name: seo-article-research
description: Stage 1 of the SEO article engine. From a seed keyword, gathers SEO metrics, the live SERP, competitor page structure, search intent and ranking format, content and visual gaps, internal data, and validates claims. Use before writing any SEO article.
---

# Stage 1: Research (steps 1–9)

Output: `articles/<slug>/research.md`. Run the steps in order.

1. **Seed:** take the topic, seed keyword, or goal. If it is a goal, propose 3 candidate keywords and let the user pick.
2. **SEO data enrichment:** via the SEO API, get search volume, keyword difficulty, CPC, and related/long-tail keywords. Record the source and date. No API: use `../../seo-field-research` and mark values as estimates.
3. **SERP snapshot:** save the top 10 results (rank, URL, title, snippet, SERP features such as People Also Ask, AI Overview, video) as of now. Save the raw copy to `serp-<date>.json`.
4. **Competitor extraction:** for each ranking page, fetch and record H1–H3 outline, word count, media count, tables, FAQ, publish/update date, and author.
5. **Intent and format:** classify intent (learn, compare, buy, do) and the dominant ranking format (guide, list, comparison table, tool, video). Say which format the article must match and why.
6. **Content gaps:** list subtopics that most pages miss, cover thinly, or have outdated (old versions, prices, stats).
7. **Visual gaps:** list the diagrams, tables, charts, and screenshots the ranking pages lack.
8. **Internal research:** pull from the user's docs, past articles, call notes, and Search Console data (queries, impressions, position). Note existing pages that could rank for this keyword (cannibalization risk) and pages to link to.
9. **External validation:** list every claim and number you plan to use with its source URL; open the source and confirm. Mark each as verified, unverified, or conflicting.

## Done when

`research.md` has: metrics, SERP table, competitor outline table, intent and format verdict, gaps (content and visual), internal sources, and a claims table with verification status.
