---
name: seo-article-intake
description: Stage 0 of the SEO article engine. Interviews the user about goals, audience, business, and writing style, and saves a reusable profile.md that every later stage reads. Use before the first article, or when goals, audience, or voice change.
---

# Stage 0: Intake (ask before you research)

Output: `articles/profile.md` (shared by all articles) and a short `articles/<slug>/goal.md` (this article only). If `profile.md` exists, show a 5-line summary and ask only what is new or changed. Also read `.agents/product-marketing.md` or `.claude/product-marketing.md` if present and skip anything it already answers.

Ask in two short rounds. Use multiple-choice where possible, offer a recommended default, and never ask what you can infer from the site or files the user shared. Stop when you can state the audience, goal, and voice in 3 lines and the user confirms.

## Round 1: goals and audience (required)

1. **Business:** What do you sell or do, and what URL is the site? Who is the ideal customer, and what problem brings them to you?
2. **Goal of the content:** traffic, leads or signups, sales, brand authority, or AI-answer visibility? What should the reader do after reading (the one action)?
3. **Audience:** who reads this (role, expertise level, country/language), what do they already know, and what do they worry about? Where do they search (Google, AI assistants, YouTube, Reddit)?
4. **Funnel stage:** awareness ("what is"), consideration ("best", "vs"), decision ("pricing", "alternatives"), or how-to for existing users?
5. **Topic input:** a seed keyword, a goal ("get leads for X"), or "suggest topics for me"? Any topics, claims, or competitors off limits?

## Round 2: writing style (required)

6. **Voice sources:** Do you have a voice file, past articles, or posts I can read? If yes, ask for 2–3 samples (200+ words each). A sample beats any description. If no, continue with the questions below.
7. **Tone:** pick up to 3: plain and direct, friendly, expert and technical, opinionated, playful or witty, formal.
8. **Point of view:** first person ("I/we") or neutral? Can I use your real experience, numbers, and client stories? (Never invent them. Ask for them in stage 2.)
9. **Format preferences:** length (short under 1,200, standard 1,500–2,500, long 3,000+ words), heading style, bullets versus prose, emoji, em dashes, humor.
10. **Words and rules:** words or phrases you love or hate, spelling variant (US/UK/other), brand terms, claims you must never make (legal, medical, financial).
11. **Competitors or writers you want to sound like, or not like.**

## Round 3: operating mode (ask once)

12. **Data tools:** DataForSEO/Ahrefs/Semrush API key available? If not, we use free sources and label numbers as estimates. Search Console access?
13. **Visuals:** image model API, a design tool, or text-only diagrams (Mermaid)?
14. **Publishing target:** CMS (which?), git repo (which folder and format), or a document to copy from? Do you want approval before anything goes live? (Default: yes.)
15. **Human involvement:** I will pause at the brief and at the review doc. Anything else you want to approve?

## Save

Write `profile.md`:

```markdown
# Profile
Business: ... | Site: ... | Offer: ...
Audience: role, level, language, pains, where they search
Goal: primary goal + the one reader action
Funnel stage default: ...
Voice: tone words, POV, sentence habits, banned/preferred words, spelling, formatting rules
Voice samples: paths/links
Constraints: off-limit topics/claims, legal notes
Tools: SEO data source, image source, publishing target, approval rules
```

Voice rules should be observable ("average sentence ~14 words, uses 'ship' not 'deliver', no em dashes") rather than adjectives ("friendly"). When samples exist, derive 5–8 such rules from them and show them to the user for approval.
