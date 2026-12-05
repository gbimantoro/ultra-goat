---
name: gsc-long-query-rewrite
description: Move pages sitting on Google page 2 (positions ~8-15) toward #1 using one Google Search Console regex filter that surfaces long, question-style queries, then adding the exact question as an H2 with a two-sentence answer. Use when the user wants quick SEO wins from existing content, mentions Search Console, low CTR, high impressions, or "page 2 to page 1".
---

# Page 2 to #1 with One Search Console Filter

## The filter
Regex for queries of **8 or more words** (long, conversational questions):

```
^(\S+\s+){7,}\S+$
```

## Steps
1. **Open Search Console** > Performance > Search results.
2. **Set the date range** to the last 16 months (maximum history) for more data.
3. **Add the filter:** click Add filter > Query > change "Queries containing" to **Custom (regex)** > "Matches regex" > paste the line above > Apply. Now only queries with 8+ words remain.
4. **Sort by impressions** (click the Impressions column header, descending).
5. **Look for questions** where a page of yours is shown many times but clicked rarely (high impressions, low CTR). Click the query, then the Pages tab to see which URL is shown.
6. **Add the question to that page:** use the query word-for-word as an H2 heading, and directly under it write a two-sentence answer (answer first, one useful detail).
7. **Prioritize by position:** in the Pages view, focus on URLs at positions 8-15 with the most impressions; these are the closest to a jump to page one.
8. Request re-indexing of the updated URL in Search Console and re-check in 2-4 weeks.

## Example (from the video)
- Query: "how long should running shoes last before you replace them" (4,812 impressions, 0.9% CTR, page at position 9.4)
- Fix: H2 = the exact question; answer below: "Most running shoes last 300 to 500 miles. Replace them sooner if the midsole feels flat."
- Result shown: page moves to position 1.2 for the query.

## Tips
- Match the searcher's wording exactly in the heading; keep the answer concise and scannable (also helps featured snippets and AI answers).
- Don't rewrite whole pages; add a targeted section per question.
- Track before/after position and CTR per page.

## Source
Learned from a short-form video "Page 2 to #1 on Google with one Search Console filter".
