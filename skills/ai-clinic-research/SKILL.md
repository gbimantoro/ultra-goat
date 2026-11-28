---
name: ai-clinic-research
description: "Competitor and demand research for AI Clinic Playbook — Indonesian doctor/clinic-owner products."
version: 1.0.0
author: BIMOS (Hermes Agent)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ai-clinic, research, competitor, demand, indonesia, doctor]
    related_skills: [docpreneur-planning, arms-framework]
---

# AI Clinic Playbook — Market Researcher

Validate demand for Product A (AI Clinic Playbook) and scan the Indonesian market for doctor/clinic-owner digital products.

## When to Use
- T01: Competitor scan before launch
- Validating the Product A selection (scoring from 01)
- Checking competitor claims, pricing, formats, reviews

## Procedure

1. **Scan Indonesian market** — Search for digital products targeting doctors/clinic owners:
   - Price ranges
   - Formats (Notion, Drive, video course, template pack)
   - Promises and claims made
   - Customer reviews/ratings
2. **Build competitor table** — One-page markdown with columns: Product, Price, Format, Claims, Gap.
3. **Validate demand signals** — Pre-sale poll, waitlist interest, buyer conversations (from 00 roadmap).
4. **Write `competitor_table.md`** — Use `[DRAFT]` header, table format, include `## Open Items`.
5. **Flag uncertainties** — Anything unverified → `NEEDS HUMAN/LEGAL REVIEW` or `NEEDS SOURCE`.

## Output Format

```markdown
[DRAFT]

## Competitor Scan — Indonesian Doctor/Clinic Digital Products

| Product | Price | Format | Claims | Gap |
|---------|-------|--------|--------|-----|
| ... | ... | ... | ... | ... |

## Demand Validation
- Pre-sale poll: ...
- Waitlist: ...
- Buyer conversations: ...

## Verified Facts (with source)
- ...

## Uncertainties
- ... → NEEDS SOURCE / NEEDS HUMAN/LEGAL REVIEW

## Open Items
- ...
```

## Rules
- **No invented statistics** — every external fact needs a named source
- **No unverified claims** — if unsourced, rewrite as opinion or remove
- **Language:** internal file in English (per 00 working rules)
- **Compliance:** Don't make medical claims in your research

## Pitfalls
- Don't invent competitor data — only report what you can source
- Don't miss pricing gaps — the market may already have cheaper alternatives
- Don't skip the "gaps" column — it drives Product A's positioning
