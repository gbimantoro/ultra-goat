---
name: whatsapp-gtd-summary
description: Format summaries and notes into clean WhatsApp messages featuring an executive summary and actionable Getting Things Done (GTD) checklists. Use when the user asks for a WhatsApp summary, GTD checklist, actionable next actions, or wants notes, articles, transcripts, or discussions structured for sharing on WhatsApp.
file_names:
    - SKILL.md
---
# whatsapp-gtd-summary

Turn raw notes, discussions, articles, transcripts, or topics into concise, scannable WhatsApp messages containing a clear summary and an actionable Getting Things Done (GTD) checklist.

## When to Use

- The user asks for a summary formatted for WhatsApp.
- The user wants actionable items structured using Getting Things Done (GTD) principles.
- The user shares notes, transcripts, or ideas and asks to turn them into next actions or a shareable message.

## Steps

1. Identify the core subject and intended audience of the message from the user's input.
2. Write a short, plain-text WhatsApp header and a crisp summary (3 to 5 bullet points or short lines) highlighting key takeaways, decisions, or context.
3. Extract concrete, physical next actions in Getting Things Done (GTD) format. Start each action with a clear verb (such as "Send", "Review", "Confirm", "Draft", or "Schedule") and keep each item specific and doable.
4. Group actions by context or horizon when helpful (such as `@Next Actions`, `@Waiting For`, or `Projects / Follow-ups`), using simple WhatsApp formatting (`*bold*`, `_italic_`, and `[ ]` checkboxes).
5. Avoid Markdown tables, complex headings (`#`, `##`), or long paragraphs that break readability on mobile screens.
6. Output the ready-to-copy WhatsApp message clearly so the user can paste it directly into WhatsApp.

## Gotchas

- Do not turn vague wishes or multi-step goals into vague checklist items. Break a big goal into its immediate physical next step.
- Do not rely on complex Markdown syntax (like tables or code blocks for the message body itself) that looks cluttered in WhatsApp.
- Keep the summary factual to the provided source material and avoid inventing details not present in the input.
