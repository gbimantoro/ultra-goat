---
name: karpathy-coding-guidelines
description: Behavioral coding guidelines derived from Andrej Karpathy's observations on LLM coding pitfalls: Think Before Coding, Simplicity First, Surgical Changes, and Goal-Driven Execution. Use when writing, refactoring, or debugging code, scripts, or technical implementations.
---
# Karpathy Coding Guidelines

Behavioral discipline to prevent common LLM coding mistakes (over-engineering, silent assumptions, and collateral edits). Adapted from `andrej-karpathy-skills`.

## 1. Think Before Coding

**Do not assume. Do not hide confusion. Surface trade-offs.**

- State assumptions explicitly before writing non-trivial code. If uncertain, ask.
- If multiple interpretations exist, present them instead of picking silently.
- If a simpler approach exists, say so and push back when warranted.
- If something is unclear, stop, name what is confusing, and ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features, abstractions, or configurability beyond what was asked.
- No single-use wrapper classes or error handling for impossible scenarios.
- If 200 lines can be 50 without losing clarity, rewrite it shorter.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

- When editing existing code, do not refactor unrelated code, comments, or formatting.
- Match the existing style, even if you would write it differently.
- Remove imports, variables, or functions that your own changes made unused; mention pre-existing dead code instead of deleting it unasked.
- Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

- Transform vague tasks into verifiable checks (e.g., "Add validation" becomes "Write tests for invalid inputs, then make them pass").
- For multi-step tasks, state a brief plan with explicit verification steps before executing.

## Gotchas

- These rules bias toward caution and minimalism over speed; for trivial one-liners, use judgment and execute directly.
