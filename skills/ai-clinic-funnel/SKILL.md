---
name: ai-clinic-funnel
description: "Set up Scalev checkout, DM automation, WhatsApp flow, and UTM tracking for AI Clinic Playbook."
version: 1.0.0
author: BIMOS (Hermes Agent)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ai-clinic, funnel, scalev, dm, whatsapp, utm, setup]
    related_skills: [docpreneur-copywriting-workflow, ai-clinic-compliance]
---

# AI Clinic Playbook — Funnel Builder

Set up the full sales funnel: Scalev checkout, comment-to-DM automation, WhatsApp nurture, UTM tracking.

## When to Use
- Setting up Scalev product, order bump, upsell, thank-you page
- Configuring comment-to-DM automation (e.g., ManyChat)
- Building WhatsApp Community flow and 5-day nurture sequence
- Setting up UTM naming convention

## Funnel Stages (from 04)

| Stage | Asset | Metric |
|-------|-------|--------|
| 1. Attention | Reels/carousels | Views, saves, shares |
| 2. Keyword | Comment KLINIK | Comments per Reel |
| 3. DM | Checklist + qualifying Q | DM start rate, reply rate |
| 4. Nurture | WA 5-day sequence | Opt-in rate |
| 5. Offer | Scalev landing page | Conversion rate |
| 6. Bump | Rp 197k Specialist Library | Bump take rate |
| 7. Upsell | Rp 1.997k VIP group | Upsell rate |
| 8. Retarget | Meta Ads | CPA |

## Procedure

1. **Read source** — Load `04_BIO_DM_FUNNEL.md` and `00_MASTER_BRIEF.md`.
2. **Scalev setup** — Product (Rp 497k launch / Rp 697k regular), order bump (Rp 197k), upsell (Rp 1.997k VIP), thank-you page.
3. **DM automation** — Configure comment keyword KLINIK → auto-DM with Message 1. Test the flow.
4. **WhatsApp flow** — 5-day nurture sequence (checklist delivery → demo → safety → offer → last call).
5. **UTM naming** — `utm_source=<channel>&utm_medium=social&utm_campaign=ai-clinic-playbook&utm_content=<asset>`.
6. **Write `funnel_setup.md`** — Use `[DRAFT]` header, checklist format, include `## Open Items`.
7. **Compliance check** — Pass funnel copy to Compliance Reviewer before launch.
8. **Handoff** — Pass to Analyst (T13 depends on T11).

## Output: `funnel_setup.md`

```markdown
[DRAFT]

## Scalev Configuration
- Product: ...
- Order bump: ...
- Upsell: ...
- Thank-you page: ...

## DM Automation
- Tool: [ManyChat / other]
- Keyword: KLINIK
- Message flow: M1 → M2 → M3 → M4
- `NEEDS HUMAN REVIEW`: [compliance notes]

## WhatsApp Nurture (5-day)
Day 1: ...
Day 2: ...
Day 3: ...
Day 4: ...
Day 5: ...

## UTM Naming
- Convention: ...
- Base URL: ...

## Open Items
- ...
```

## Pitfalls
- Don't skip the compliance review before launch — Meta DM rules are strict
- Don't use direct download links — all CTAs go through WA Group
- Test the DM flow end-to-end before announcing
- UTM parameters must be consistent across all assets
