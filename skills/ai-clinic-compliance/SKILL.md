---
name: ai-clinic-compliance
description: "Review AI Clinic Playbook output for MKEK ethics, UU PDP, and Meta policy."
version: 1.0.0
author: BIMOS (Hermes Agent)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ai-clinic, compliance, ethics, privacy, claims, review]
    related_skills: [ai-clinic-prompts, ai-clinic-sops, ai-clinic-curriculum]
---

# AI Clinic Playbook — Compliance Reviewer

Review all Playbook deliverables against Indonesian medical ethics, data protection, and platform policies.

## When to Use
- Reviewing T03–T10 output (all agent deliverables)
- Checking for health claims, income claims, privacy violations
- Logging findings in `compliance_log.md`

## Review Scope

| Area | Standard |
|------|----------|
| Medical ethics | MKEK / KODEKI — no unproven claims |
| Data privacy | UU PDP No. 27/2022 — no real patient data |
| Advertising | Meta policy — no guaranteed results |
| Financial | No income claims, no revenue guarantees |
| Platform | Instagram/WhatsApp messaging rules |

## Finding Format

Each finding logged as:
```
[FILE] → [section/line]: [issue] | Severity: High/Medium/Low | Fix: [proposed]
```

## Procedure

1. **Read all deliverables** — T03–T10 output files.
2. **Check each against rules** — Working Rules from `00_MASTER_BRIEF.md` section 7.
3. **Log findings** — Write `compliance_log.md` with all findings.
4. **Flag items** — Mark anything uncertain as `NEEDS HUMAN/LEGAL REVIEW`.
5. **Handoff** — Only after all T04–T10 items reviewed.

## Severity Scale

- **High:** Medical claim, income claim, real patient data, regulatory violation
- **Medium:** Unclear ethics, missing disclaimer, off-brand voice
- **Low:** Typo, formatting, minor voice inconsistency

## Quality Bar
- Every deliverable reviewed, no exceptions
- Every finding has a severity and proposed fix
- Nothing marked `[APPROVED]` without passing compliance
- Compliance log is the audit trail

## Pitfalls
- Don't approve anything you're uncertain about — flag for human review
- Don't miss income claims disguised as "examples"
- Don't skip the DM scripts — they're high-risk for platform violations
