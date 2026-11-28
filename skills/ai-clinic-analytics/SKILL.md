---
name: ai-clinic-analytics
description: "Build weekly funnel dashboard and KPI tracking for AI Clinic Playbook."
version: 1.0.0
author: BIMOS (Hermes Agent)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ai-clinic, analytics, kpi, dashboard, funnel, metrics]
    related_skills: [ai-clinic-funnel, docpreneur-planning]
---

# AI Clinic Playbook — Analyst

Build and maintain the weekly funnel dashboard, track KPIs, flag drop-offs.

## When to Use
- Building the weekly funnel dashboard (T13)
- Tracking KPIs after launch
- Monthly review and hook optimization

## KPI Table (from 00)

| Metric | Starting Assumption | Check |
|--------|---------------------|-------|
| Posts per week | 3 Reels, 2 carousels, 1 Story day | Weekly |
| Comment-to-DM rate (keyword) | Track from day 1 | Weekly |
| DM conversation to link click | 30% | Weekly |
| Landing-page conversion | 3% | Weekly |
| Order bump take rate | 30% | Monthly |
| Upsell take rate | 8% | Monthly |
| Refund rate | Below 5% | Monthly |
| Cost per acquisition | ≤ Rp 250.000 | Weekly during ads |

## Procedure

1. **Build dashboard template** — Spreadsheet with all KPIs, weekly rows.
2. **Set up tracking** — UTM links on every link, funnel stage gates.
3. **Weekly review** — Pull metrics, flag drop-off points, propose fixes.
4. **Monthly review** — Top 3 and bottom 3 posts by saves/shares/comments; propose next month's hooks.
5. **Write `dashboard.md`** — Template + first week's data + observations.

## Output Format

```markdown
[DRAFT]

## Weekly Dashboard (Week N)
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Comments/Reel | ... | ... | 🟢🟡🔴 |
| DM start rate | ... | ... | 🟢🟡🔴 |
| LP conversion | 3% | ... | 🟢🟡🔴 |
| CPA | ≤250k | ... | 🟢🟡🔴 |

## Drop-off Analysis
- Where people leave the funnel: ...
- Proposed fix: ...

## Monthly Top/Bottom 3
- Top: ...
- Bottom: ...
- Next month hooks: ...

## Open Items
- ...
```

## Pitfalls
- Don't invent metrics — only report what's tracked
- CPA target is a starting limit, adjust after real data
- Month 1 will fall short — that's expected, don't overreact
- Always compare against the baseline assumptions in `00_MASTER_BRIEF.md`
