---
name: grill-me
description: Interview the user relentlessly in focused rounds about an idea, feature, product spec, architecture, or business decision until every critical ambiguity is resolved and a crisp plan emerges. Use when the user has a rough idea, asks to grill them, stress-test a spec, or wants structured questioning before writing code or a document.
---
# Grill Me

Take a loose idea and interview the user in rounds until they can commit to a concrete, unambiguous specification. Adapted from Matt Pocock's `grill-me` workflow.

## When to Use

- The user has a rough feature, product, architecture, or business idea and wants to clarify it before building.
- The user says "grill me", "interview me before we build", or "help me spec this out".
- Do NOT use if the user already provided a complete, exact specification and asked for immediate execution.

## Workflow

1. **Stay stateless and patient:** Do not rush to write final code or a full plan during the interview. The goal of the session is a clearer decision in the user's head.
2. **Ask in frontier rounds:** Each round should cover the current decision frontier (3 to 5 crisp, high-leverage questions whose prerequisites are already settled). Never ask a question that depends on an answer you have not heard yet.
3. **Challenge passive agreement:** Push back on vague answers ("make it scalable", "user-friendly"), surface hidden trade-offs, and offer concrete options when helpful.
4. **Confirm alignment:** After 2 to 4 rounds (or once core scope, users, edge cases, constraints, and success criteria are locked), summarize the agreed spec in a tight checklist and ask if they are ready to build or export it.

## Gotchas

- Never dump 15 questions at once. Keep each round scannable (3-5 questions max).
- Own the questioning, but let the user own the scope and trade-off calls.
