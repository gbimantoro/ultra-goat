# Keyword research without paid tools

Use when no SEO API (DataForSEO, Ahrefs, Semrush) is connected. From `seo-field-research`.

**Guardrail:** never invent search volume, keyword difficulty, CPC, or who ranks. Write "not measured" or "unknown". That is a valid report.

## Sources, fastest first

1. **Google Autocomplete** (curl, no auth): `https://suggestqueries.google.com/complete/search?client=firefox&hl=<lang>&gl=<country>&q=<urlencoded>` returns a JSON array. Add a-z or question words (`how`, `what`, `vs`, `best`, `price`) after the seed to expand. Read the signals:
   - price queries, local variants, and competitor brands inside suggestions show intent;
   - no suggestions means weak demand.
2. **Google Trends** (no login): relative demand (0–100), region breakdown, related queries. Run `python3 scripts/trends_pull.py 'kw1' 'kw2' --geo US --regions --related` (see `google-trends-api.md`). Only 5-keyword chunks are comparable with each other; a single-keyword explore is normalized to its own scale.
3. **SERP check:** from datacenter IPs Google shows a captcha (`/sorry`), DuckDuckGo returns an anomaly page, and Bing is personalized. Use a browser tool when available. Otherwise write "SERP not checked". Never solve or bypass a captcha; ask the user for a manual SERP export instead.
4. **Search Console** (if given): queries with impressions but low position or CTR are the best quick wins.
5. **People Also Ask, related searches, forums (Reddit, Quora), YouTube search suggestions** for question phrasing and gaps.

## Output format

Best opportunity theme → top keywords → keywords to save → risks and caveats → compact table → next actions. Volume, KD, and CPC columns say "unknown" unless a tool produced them; use Trends average and autocomplete evidence as the real signals.

Prefer business fit and intent fit over raw volume. Price-intent and local variants are the fastest wins for service businesses.
