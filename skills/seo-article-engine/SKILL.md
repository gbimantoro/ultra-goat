---
name: seo-article-engine
description: End-to-end agent pipeline that turns one seed keyword into a published SEO article in 21 steps across 6 stages (research, brief, draft, visuals, QA, publish), with the human in the loop at the angle, voice, and review points. Use when the user wants to write or publish an SEO article from a keyword or topic, build a repeatable content engine, or asks for SERP research, a content brief, a draft with visuals, article QA, or publish prep (meta, schema, internal links, CMS or git).
---

# SEO Article Engine

One keyword in, published article out. Each stage is its own sub-skill; run them in order and keep every artifact in one folder per article: `articles/<slug>/` (`research.md`, `brief.md`, `draft.md`, `visuals/`, `qa.md`, `publish.md`). Swap the seed keyword and rerun for the next article.

Based on Shann Holmberg's "How to Build Your Own SEO Engine with Agents" (21 steps, 4 human checkpoints).

## Stages

| Stage | Steps | Sub-skill | Human checkpoint |
|---|---|---|---|
| 1 Research | 1–9 | [1-research](1-research/SKILL.md) | confirm seed keyword/goal |
| 2 Brief | 10–13 | [2-brief](2-brief/SKILL.md) | **answer questions; approve angle (cannot be delegated)** |
| 3 Draft | 14–15 | [3-draft](3-draft/SKILL.md) | needs a voice file or anti-slop pass first |
| 4 Visuals | 16 | [4-visuals](4-visuals/SKILL.md) | none |
| 5 QA | 17–19 | [5-qa](5-qa/SKILL.md) | **read the review doc before publishing** |
| 6 Publish | 20–21 | [6-publish](6-publish/SKILL.md) | approve before pushing live |

## Prerequisites (ask once, before stage 1)

- **AI model:** any; works best with Claude, Grok, or Hermes Agent plus a cheaper model for extraction/decisions.
- **SEO data API key:** DataForSEO, Ahrefs, or similar. If none, use [seo-field-research](../seo-field-research/SKILL.md) and label every number as unverified; never invent volume, difficulty, or SERP data.
- **Voice DNA file:** the user's voice rules plus 2–3 writing samples. If missing, run [no-ai-slop](../no-ai-slop/SKILL.md) on the draft and warn that output will be more generic.
- **Image generation:** an image model API, or a design brief handed to a design tool.
- **Publishing target:** CMS API, or the git repo the site builds from.

## Rules

- Do not skip the brief. Research can be automated; the angle is the author's call.
- Never publish without the user reading the review doc.
- Cite only sources you opened. Anything unverifiable is flagged, not softened.
- Log what was done in `articles/<slug>/LOG.md` so a run can resume.

## Related skills in this repo

[content-strategy](../content-strategy/SKILL.md) (what to write), [copywriting](../copywriting/SKILL.md), [no-ai-slop](../no-ai-slop/SKILL.md), [ai-seo](../ai-seo/SKILL.md) (AI-citation formatting), [ai-visibility-seo-playbook](../ai-visibility-seo-playbook/SKILL.md), [seo-audit](../seo-audit/SKILL.md), [programmatic-seo](../programmatic-seo/SKILL.md).
