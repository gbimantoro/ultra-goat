# Competitor SEO Reverse-Engineering Reference

## Core Strategy (from viral TikTok/X by @borjafat)

> "Ahrefs studied 14 billion pages and almost 97% get zero traffic. Your competitor's traffic sits on a handful of pages."

### The 3-Step Workflow

1. **Sitemap Discovery** - Access `/sitemap.xml` to find ALL pages (including hidden ones that drive traffic)
2. **Keyword Gap Analysis** - Compare competitor's ranked keywords vs your Search Console to find uncontested topics
3. **Auto Content Calendar** - Systematically create content for each gap

## Key Tactics

### Hidden Pages Get Traffic
- Competitor's `sitemap.xml` reveals pages you never see in search results
- Many high-performing pages are buried in subfolders
- `/sitemap.xml` trick: add to any URL to see every indexed page

### 97% Traffic Concentration
- 97% of all web pages receive zero organic traffic
- Competitor success = small % of pages driving most traffic
- Target those high-performing pages for content inspiration

### Keyword Gap Formula
```
Competitor Top Pages → Keyword Research → Your Search Console → Uncontested Topics → Content Calendar
```

## API Connector Options

| Connector | Use Case | Setup |
|-----------|----------|-------|
| Ahrefs | Keyword volume, ranking data | Ahrefs API token |
| Moz | Domain authority, linking | Access ID + Secret Key |
| SearchConsole | Your site's actual performance | Property verification |

## Cost Model

| API | Per Call | Notes |
|-----|----------|-------|
| Ahrefs | ~$0.01 | 1 keyword lookup |
| Firecrawl | 1 credit/100 pages | Free tier: 500/month |
| GSC | Free | If property verified |

## URL Patterns That Signal Content Gaps

- `/signup/*` → Conversion page gaps
- `/blog/*` → Content topic gaps  
- `/products/*` → Product comparison gaps
- `/guides/*` → Tutorial gaps
- `/compare/*` → Direct competitor gaps