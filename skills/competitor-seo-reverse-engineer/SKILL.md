---
name: competitor-seo-reverse-engineer
description: Crawl competitor sitemap, find keyword gaps. Generate content calendar. Use when reverse-engineering competitor SEO strategies, discovering competitor pages via sitemap.xml, finding keyword gaps, or building a prioritized content calendar.
version: 1.0.0
file_names:
    - SKILL.md
    - references/gap-analysis.md
    - scripts/sitemap-crawler.py
author: Hermes Agent
license: MIT
tags: [seo, competitor, ahrefs, content-calendar, keyword-gap, sitemap]
---
# Competitor SEO Reverse-Engineer

Reverse-engineer competitor SEO strategy using a 3-step automated workflow. This skill implements the viral TikTok/X method:
1. Crawl competitor sitemap to find all pages
2. Analyze keyword gaps with Ahrefs/Moz/SearchConsole
3. Generate prioritized content calendar for auto-publishing

## When to Use

Use this skill when:
- You need to identify content opportunities from competitor sites
- Building a content calendar based on keyword gaps
- Systematically reverse-engineering SEO wins
- Planning to outrank a specific competitor

## Prerequisites

**Connect one of these SEO connectors in Claude:**
- **Ahrefs** (recommended): Requires Ahrefs API token
- **Moz**: Requires Moz Access ID + Secret Key
- **SearchConsole**: Requires GSC property verification

## Setup

### Ahrefs MCP (Recommended)
```bash
# Install Ahrefs MCP server
npm install -g @ahrefs/mcp@0.0.11

# Set API token in environment
export AHREFS_API_TOKEN=your_token_here
```

### Firecrawl MCP (for sitemap crawling)
```bash
# Install Firecrawl MCP
npm install -g @firecrawl/mcp

# Set API key
export FIRECRAWL_API_KEY=your_key_here
```

## Workflow

### Step 1: Discover competitor pages via sitemap.xml

**Method A - Direct sitemap parse:**
```bash
curl -s https://competitor.com/sitemap.xml | \
  grep -oP '(?<=<loc>).*?(?=</loc>)' > pages.txt
```

**Method B - Firecrawl full crawl (JS-rendered sites):**
```
seo firecrawl crawl https://competitor.com
```

### Step 2: Get search volume + keyword gaps

**Using Ahrefs MCP:**
```
ahrefs organic_keywords url=https://competitor.com
ahrefs content_explorer term="industry + "competitor name"
```

**Or compare with your Search Console:**
```
gsc performance query="competitor_keyword"
# Find terms showing up for competitor but NOT you
```

### Step 3: Generate content calendar (CSV/JSON)

Output format:
```csv
date,topic,keyword,intent,content_type,url,status
2026-12-01,"[Keyword] Guide","keyword phrase","informational","guide","/blog/keyword-guide","draft"
2026-12-03,"[Keyword] Comparison","keyword vs alternative","commercial","comparison","/blog/keyword-vs-alternative","draft"
```

## Tools Needed

| Tool | Purpose | MCP/CLI |
|------|---------|---------|
| Firecrawl | Full site crawl, sitemap parsing | `@firecrawl/mcp` |
| Ahrefs | Keyword volume, ranking data | `@ahrefs/mcp` |
| Moz | Domain authority, linking data | `@moz/urlmetrics` |
| GSC | Search Console API access | `@google-search-console` |

## Example Commands

```bash
# Full competitor reverse-engineer
seo competitor-analyze https://competitor.com

# Just sitemap discovery
seo sitemap-crawl https://competitor.com/sitemap.xml

# Keyword gap analysis
seo keyword-gap --competitor https://competitor.com --mine

# Generate calendar (30 days)
seo content-calendar --competitor https://competitor.com --days 30
```

## Output Files

| File | Description |
|------|-------------|
| `competitor_pages.csv` | All discovered competitor URLs |
| `keyword_gaps.csv` | Keywords competitor ranks for but you don't |
| `content_calendar.csv` | Prioritized publishing schedule |
| `competitor_analysis.md` | Full report with findings |

## Key Insights from Viral Tweet

> "Ahrefs studied 14 billion pages and almost 97% get zero traffic. Your competitor's traffic sits on a handful of pages."

**The strategy:**
1. **`/` + `sitemap.xml`** - Shows ALL pages (hidden pages get traffic!)
2. **Compare ranked keywords** - Find "uncontested" opportunities
3. **Auto-generate content** - Systematize publishing on gaps

## Verification

After generating calendar:
```bash
# Verify no duplicate topics
csvsql "SELECT topic, count(*) FROM content_calendar GROUP BY topic HAVING count > 1"

# Verify unique keywords
csvsql "SELECT keyword, count(*) FROM content_calendar GROUP BY keyword HAVING count > 1"
```

## Cost Considerations

| API | Calls | Cost |
|-----|-------|------|
| Ahrefs | 1 keyword lookup | ~$0.01 |
| Firecrawl | 100 pages | 100 credits |
| GSC | Free (if verified) | $0 |

Estimate costs before large crawls!
