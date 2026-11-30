# Writing for Google and AI answers (one article, both audiences)

From `ai-seo`. Use in stages 3 (draft) and 6 (publish). Good SEO is the foundation; AI visibility adds structure and authority. Write for people; do not write a separate version "for AI".

## Structure: make passages extractable

AI systems extract passages, not pages. Every key claim should stand alone.
- Lead every section with the direct answer. Keep key answer passages around 40–60 words.
- Use H2/H3 headings phrased like real queries.
- Block patterns: definition block ("What is X?"), numbered steps ("How to X"), comparison table ("X vs Y"), pros/cons, FAQ, statistic blocks with sources.
- Tables beat prose for comparisons; numbered lists beat paragraphs for processes; one idea per paragraph.
- Primary content must be in the initial HTML, not hidden behind JavaScript tabs.

## Authority: make it citable

Methods ranked by visibility boost in the Princeton GEO study (KDD 2024, Perplexity): cite sources (+40%), add statistics (+37%), add expert quotations (+30%), authoritative tone (+25%), clarity (+20%), technical terms (+18%), fluency (+15–30%). **Keyword stuffing lowers visibility (about -10%).** Treat these figures as directional.

- Give specific numbers with source and date; prefer original data over summaries of data.
- Named author with credentials and a short bio; expert quotes with name and title.
- Show "Last updated" and refresh competitive topics at least quarterly.
- Citation is not recommendation: being cited is about useful content, being recommended depends on web-wide consensus (reviews, forums, press). Self-promotional "best X" listicles can backfire for emerging brands.

## Formats that tend to get cited

Original research and data, definitive guides, owned official pages (docs, pricing) with clear structure. Comparison and listicle citation rates are volatile across platforms; check the SERP and AI answers for the query before choosing. Weak: unstructured posts, thin or gated or PDF-only content, undated pages with no author.

## What not to do

1. Write separate content "for AI".
2. Chop pages into tiny AI-bait fragments; use normal paragraphs and headings.
3. Mass-produce thin variations (scaled content abuse).
4. Fake citations, invented awards, fake reviews, or spam in communities.
5. Treat all AI crawlers the same: `GPTBot`, `ClaudeBot`, and `Google-Extended` (training) differ from `OAI-SearchBot`, `Claude-SearchBot`, and `PerplexityBot` (search and retrieval). Decide separately.
6. Skip E-E-A-T: author identity, first-hand experience, transparent sourcing.

## Schema for articles

`Article`/`BlogPosting` (author, dates), `HowTo` for real step lists, `FAQPage` for real Q&A, `ItemList` for comparisons. Structured data helps parsing but no study shows a fixed AI-citation lift; keep it matching visible content.

## Monitoring (after publish)

Test the target query and 3–5 related prompts in Google AI Overviews, ChatGPT, Perplexity, and Gemini monthly; record brands mentioned and sources cited separately; re-run after edits.
