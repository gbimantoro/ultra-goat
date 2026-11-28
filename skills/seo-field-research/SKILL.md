---
name: seo-field-research
description: Use when gathering SEO/keyword data without paid tools.
---

# SEO Field Research (no paid tools)

Workflow for keyword research and SEO audits when OpenSEO MCP / Ahrefs / Semrush are NOT connected. Every technique below uses free, first-party, or bot-tolerant endpoints. The OpenSEO guardrail still applies: never invent volume/KD/CPC/SERP composition — write "not measured" / "unknown" instead.

## Data sources, in order of speed

1. **Google Autocomplete** (curl, no auth) — real demand + intent evidence in seconds:
   `https://suggestqueries.google.com/complete/search?client=firefox&hl=id&gl=id&q=<urlencoded>` → JSON array of suggestions. Read the signals: price queries ("bayar berapa"), local variants ("homecare jakarta selatan"), competitor brands inside suggestions (halodoc, imuni...), dead terms (no suggestions = weak demand).
2. **Google Trends API** (curl/python, no auth) — relative demand (0-100), province/city breakdown, related queries. Needs cookie warmup + token-based widgetdata calls; see `references/google-trends-api.md` and `scripts/trends_pull.py`.
3. **SERP competition check** — from datacenter IPs: Google serves captcha (`/sorry`), DuckDuckGo html returns 202 anomaly, Bing returns personalized garbage. Use the browser tool when available; otherwise state "SERP not checked" — never fabricate who ranks.
4. **Site-native evidence (audits)** — fetch robots.txt, sitemap.xml (check it is XML, NOT the SPA homepage fallback — a sitemap URL returning homepage HTML is a big finding), homepage head (title length, canonical, OG, JSON-LD), status codes incl. one fake URL (soft-404 test), the www subdomain, http→https redirect.

## Keyword research output (OpenSEO keyword-research format)
Best opportunity theme → top keywords → keywords to save → risks/caveats → compact table → next actions. Volume/KD/CPC columns say "unknown" unless a tool produced them; cite Trends avg + autocomplete evidence as the real signals instead.

## Static-site SEO fix workflow (Tailwind/static HTML)

- **Batch-inject missing head tags, idempotently**: for each HTML file add canonical (from its real URL), Open Graph + twitter card (title/desc taken from existing `<title>`/`meta description`), JSON-LD (Organization+WebSite on all; FAQPage where a FAQ section exists — parse `<h3>`/`<p>` pairs). Skip files that already have the tag. HTML FRAGMENTS without `<head>` exist in real repos — move them out of the deploy (unlinked drafts) instead of trying to tag them.
- **Sitemap + robots**: generate `sitemap.xml` from the BUILT file list; append `Sitemap:` line to robots.txt (preserve the site's existing crawler rules — do not overwrite deliberate AI-crawler blocks).
- **404**: add `404.html` to dist, then confirm unknown URLs return 404, not a 200 homepage clone.
- **Cloudflare Pages trap**: CF auto-308s `/foo.html` → `/foo`. Canonical, og:url, sitemap `<loc>`, internal links must use extensionless URLs (`/index.html` → `/`). If you skip this you get canonical/redirect mismatches (see cloudflare-pages-deployment skill).
- **Batch-edit safety**: python `re.sub` replacement functions must return the FULL replacement string; the classic bug is `m.group(0).replace(m.group(1), new_url)` where group(1) is a prefix — that mangles the tag. Commit the good state to git BEFORE running risky batch edits so `git checkout -- .` recovers from a mangling bug.
- **Verify after deploy**: real subpage serves distinct content, fake URL 404s, sitemap is XML, robots has Sitemap line, assets (css/og-image) return 200.

## Guardrails
- Never invent volume/KD/CPC/SERP composition. "Not measured" is a report, not a weakness.
- Trends single-keyword explores normalize each term to its own scale — only 5-keyword chunk comparisons are cross-term comparable.
- Prefer business-fit and intent-fit over chasing volume; price-intent and local variants are the fastest wins for service businesses.
