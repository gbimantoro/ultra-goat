---
name: google-design-toolkit
description: Router and reference guide for Google's 11-resource UI, motion, and AI media design toolkit. Connects gemini-frontend-design, design-md (with spec + Atmospheric Glass example), extract-design-md, enhance-prompt, modern-web-guidance, and a11y-debugging, plus Google's Nano Banana image prompting guide, Veo 3.1 video prompting guide, AI-era visual identity principles, and Learn Responsive Design. Use when building UI/frontend, writing DESIGN.md, generating images/video with Gemini/Nano Banana/Veo, or auditing accessibility and responsive layouts.
---

# Google Design Toolkit (11 Resources)

Entry point for Google's UI, motion, accessibility, and generative media design toolkit.

## Installed Skills (1–7)

| # | Resource | Skill | Source |
|---|---|---|---|
| 1 | Gemini Frontend Design | [gemini-frontend-design](../gemini-frontend-design/SKILL.md) | `google-gemini/demolab` |
| 2 | `DESIGN.md` specification | [design-md](../design-md/SKILL.md) ([spec](../design-md/references/spec.md)) | `google-labs-code/design.md` & `stitch-skills` |
| 3 | Atmospheric Glass (`DESIGN.md` example) | [atmospheric-glass](../design-md/references/atmospheric-glass/DESIGN.md) | `google-labs-code/design.md` |
| 4 | `/extract-design-md` | [extract-design-md](../extract-design-md/SKILL.md) | `google-labs-code/stitch-skills` |
| 5 | `/enhance-prompt` | [enhance-prompt](../enhance-prompt/SKILL.md) | `google-labs-code/stitch-skills` |
| 6 | `/modern-web-guidance` | [modern-web-guidance](../modern-web-guidance/SKILL.md) | `GoogleChrome/modern-web-guidance` |
| 7 | `/a11y-debugging` | [a11y-debugging](../a11y-debugging/SKILL.md) | `ChromeDevTools/chrome-devtools-mcp` |

## Prompting & Design Guides (8–11)

Distilled in [references/guides.md](references/guides.md):

8. **Nano Banana prompting guide** (Gemini 3.1 Flash Image / Gemini 3 Pro Image) — reference blending (up to 14 images), semantic masking, quoted text rendering, aspect ratios.
9. **Veo 3.1 prompting guide** — `[Cinematography] + [Subject] + [Action] + [Context] + [Style & ambiance]`, synchronized dialogue/SFX/ambient audio, first-and-last-frame transitions, ingredients-to-video, timestamp prompting.
10. **Google's AI-era visual identity** — hue-shifted neighboring gradients ("1 + 1 = 3" intersections), single-hue tool recognition, unified hardware/software contours, bioluminescent motion.
11. **Learn Responsive Design** (`web.dev/learn/design`) — media & container queries, macro/micro layouts, fluid typography, responsive images, and internationalization.

## Quick Routing

- **New website / landing page / app UI:** run `enhance-prompt` → `gemini-frontend-design` + `modern-web-guidance` → verify with `a11y-debugging`.
- **Match an existing site or brand:** run `extract-design-md` to produce `DESIGN.md` (use `design-md` + `atmospheric-glass` as format reference).
- **Generate hero imagery or video:** follow `references/guides.md` (Nano Banana for keyframes, Veo 3.1 for motion).
