---
name: ai-clinic-curriculum
description: "Expand AI Clinic Playbook modules into lesson plans and video script outlines."
version: 1.0.0
author: BIMOS (Hermes Agent)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ai-clinic, curriculum, playbook, video-outline, lesson-plan]
    related_skills: [docpreneur-planning, docpreneur-copywriting-workflow, arms-framework]
---

# AI Clinic Playbook — Curriculum Architect

Expand the 6-module AI Clinic Playbook curriculum into lesson plans and video script outlines.

## When to Use
- Building out modules from file `02_PRODUCT_BUILD.md`
- Writing lesson objectives, key points, video script outlines (3–5 min each)
- Producing `curriculum_detail.md` as deliverable

## Prerequisites
- Read file `02_PRODUCT_BUILD.md` for module structure
- Read file `00_MASTER_BRIEF.md` for brand voice and working rules

## Module Map (from 02)

| Module | Topic | Lessons |
|--------|-------|---------|
| 1 | AI Safety and Ethics | 3 lessons |
| 2 | Patient Communication | 4 lessons |
| 3 | Admin and SOPs | 3 lessons |
| 4 | Clinic Marketing | 3 lessons |
| 5 | Operations | 3 lessons |
| 6 | 7-Day Implementation Sprint | 7 daily tasks |

## Procedure

1. **Read source** — Load `02_PRODUCT_BUILD.md` and `00_MASTER_BRIEF.md`.
2. **Expand each module** — For every module, write:
   - One-paragraph objective
   - Key points (3–5 bullets)
   - Video script outline (3–5 min): hook → problem → demo → takeaway
3. **Flag regulatory refs** — Mark any Indonesian regulation mention as `NEEDS HUMAN/LEGAL REVIEW`.
4. **Write `curriculum_detail.md`** — Use `[DRAFT]` header, include `## Open Items` at end.
5. **Handoff** — Pass to Prompt Writer (T04 depends on T03).

## Quality Bar
- Peer-to-peer voice (doctor to doctor), Bahasa Indonesia
- No diagnostic/treatment prompts in any lesson
- Every external fact has a named source
- Items needing legal review marked `NEEDS HUMAN/LEGAL REVIEW`

## Output Format
```markdown
[DRAFT]

## Module N: [Title]
### Objective
...
### Key Points
- ...
### Video Script Outline (3–5 min)
- Hook (0–30s): ...
- Problem (30–90s): ...
- Demo/Insight (90–240s): ...
- Takeaway (240–300s): ...

## Open Items
- ...
```

## Pitfalls
- Don't write video scripts as full narration — outline only, dr. Bimo records
- Don't include diagnostic prompts (Compliance Reviewer catches this)
- Don't use real patient data — fictional cases only
