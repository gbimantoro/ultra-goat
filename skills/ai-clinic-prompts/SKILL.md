---
name: ai-clinic-prompts
description: "Write 150+ AI Clinic Playbook prompts by category with safety notes."
version: 1.0.0
author: BIMOS (Hermes Agent)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ai-clinic, prompts, prompt-library, safety, clinic]
    related_skills: [ai-clinic-curriculum, docpreneur-copywriting-workflow]
---

# AI Clinic Playbook — Prompt Writer

Draft the 150+ prompt library for the AI Clinic Playbook, organized by category.

## When to Use
- Building the prompt library (file `02_PRODUCT_BUILD.md`, section 4)
- Writing prompts by category for the Playbook
- Producing `prompt_library.md` as deliverable

## Category Spec (from 02)

| Category | Count |
|----------|-------|
| Safety and ethics | 10 |
| Patient communication | 30 |
| Admin and SOP | 25 |
| Staff and HR | 15 |
| Marketing and content | 30 |
| Operations and finance | 20 |
| Patient education and documentation support | 20 |

## Prompt Template (each prompt)

Each prompt must have:
1. **Title** — descriptive, actionable
2. **When to use** — context for the doctor
3. **Prompt text** with `[placeholders]` for clinic-specific details
4. **Fictional example input** — clearly fictional, no real patient data
5. **Example output** — realistic response
6. **Safety note** — what to watch for
7. **Review reminder** — "review before sending"

## Procedure

1. **Read source** — Load `02_PRODUCT_BUILD.md` and `00_MASTER_BRIEF.md`.
2. **Draft by category** — Work through all 7 categories in order.
3. **Use the template** — Every prompt follows the 7-element structure above.
4. **No diagnostic prompts** — Never write prompts for diagnosis or treatment.
5. **Fictional examples only** — Use clearly fictional patient/clinic cases.
6. **Write `prompt_library.md`** — Use `[DRAFT]` header, include `## Open Items`.
7. **Handoff** — Pass to Compliance Reviewer (T12 depends on T04).

## Output Format (per prompt)

```markdown
### [Title]
- **When:** [context]
- **Prompt:** `[prompt text with [placeholders]]`
- **Example input:** [fictional]
- **Example output:** [realistic]
- **Safety note:** [warning]
- **Review:** [reminder]
```

## Pitfalls
- Never include diagnostic or treatment prompts
- Never use real patient data
- Every prompt must have all 7 elements — incomplete prompts go back to drafter
- Mark anything regulatory as `NEEDS HUMAN/LEGAL REVIEW`
