---
name: ai-clinic-sops
description: "Write 12 SOP templates and clinic AI policy for the AI Clinic Playbook."
version: 1.0.0
author: BIMOS (Hermes Agent)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ai-clinic, sop, policy, templates, clinic-operations]
    related_skills: [ai-clinic-curriculum, ai-clinic-compliance]
---

# AI Clinic Playbook — SOP Writer

Draft 12 SOP templates and the one-page clinic AI policy in plain Indonesian.

## When to Use
- Writing SOP templates from the spec in `02_PRODUCT_BUILD.md`
- Drafting the clinic AI policy template
- Producing `sop_templates.md` as deliverable

## SOP List (12 templates, from 02)

1. Patient registration
2. Appointment reminders and no-show follow-up
3. Patient complaint handling
4. Informed consent explanation script
5. Post-visit follow-up
6. Staff onboarding
7. Daily opening and closing checklist
8. Infection control checklist
9. Medical record and data privacy
10. Social media posting and ethics
11. Supplies and inventory
12. Referral management

## Procedure

1. **Read source** — Load `02_PRODUCT_BUILD.md` and `00_MASTER_BRIEF.md`.
2. **Draft each SOP** — Plain Indonesian with `[placeholders]` for clinic-specific fields.
3. **Mark regulatory refs** — Any Indonesian regulation reference gets `NEEDS HUMAN/LEGAL REVIEW`.
4. **Draft AI policy** — One-page clinic AI use policy (Module 1 deliverable).
5. **Write `sop_templates.md`** — Use `[DRAFT]` header, include `## Open Items`.
6. **Handoff** — Pass to Compliance Reviewer (T12 depends on T05).

## Output Format (per SOP)

```markdown
### [SOP Name]
**Purpose:** [one line]
**Owner:** [role]
**Frequency:** [when]

**Steps:**
1. ...
2. ...

**Template/Form:** [placeholder fields]
**Regulatory ref:** [if any — mark NEEDS HUMAN/LEGAL REVIEW]
```

## Quality Bar
- Plain Indonesian, actionable, no jargon
- Every SOP has: purpose, owner, frequency, steps, template placeholders
- Regulatory references flagged for human review
- Consistent with Clinic AI Policy template

## Pitfalls
- Don't write legal language — flag for review instead
- Don't omit placeholder fields — doctors need to customize
- Don't mix SOP format — use the template above consistently
