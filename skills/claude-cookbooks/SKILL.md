---
name: claude-cookbooks
description: "Use when building with Claude API/Agent SDK — tool use, agents, RAG, vision, skills, caching, cost, evals. Distilled from anthropic's official claude-cookbooks (104 notebooks)."
version: 1.0.0
author: Hermes Agent (distilled)
license: MIT
source: https://github.com/anthropics/claude-cookbooks
metadata:
  hermes:
    tags: [claude, anthropic, llm, agents, tool-use, rag, caching, vision, evals]
    homepage: https://github.com/anthropics/claude-cookbooks
---

# Claude Cookbooks — Distilled Patterns

Knowledge distilled from all 104 notebooks in the official
`anthropics/claude-cookbooks` repo (Nov 2026 snapshot). Covers tool use,
agent building (raw API, Agent SDK, Managed Agents), RAG/capabilities,
vision, the Claude Skills system, prompt caching, cost & latency
optimization, extended thinking, evals, observability, and finetuning.

## How to use

1. Load a reference file: `skill_view(name='claude-cookbooks', file_path='references/<file>.md')`
2. Apply the patterns directly.
3. For anything not covered, read the original notebook:
   `curl -sL https://raw.githubusercontent.com/anthropics/claude-cookbooks/main/<path>.ipynb`

## Reference files

| File | Covers |
| --- | --- |
| `tool_use.md` | Tool definitions, @beta_tool/functions, parallel tools, tool_choice, structured JSON, PTC, tool search, memory, context compaction |
| `claude_agent_sdk.md` | Claude Agent SDK: query(), ClaudeAgentOptions, hooks, subagents, MCP servers, sessions |
| `managed_agents.md` | Managed Agents (CMA): config, gating, teams, spin caps, outcome grader |
| `capabilities.md` | RAG, embeddings, classification, summarization, text-to-SQL, moderation |
| `misc.md` | Prompt caching, speculative caching, session compaction, JSON mode, citations, batch processing |
| `agent_patterns.md` | Classic multi-agent workflows: orchestrator-workers, evaluator-optimizer, async patterns |
| `production_ops.md` | Cost & latency optimization, vision best practices, Skills system, extended thinking, evals, observability |

## API Surfaces

- **Raw Claude API**: `anthropic` Python package. Tool use, RAG, caching, vision, thinking.
- **Claude Agent SDK**: `claude_agent_sdk.query()` with sessions, hooks, subagents, MCP.
- **Managed Agents (CMA)**: Hosted agent runs with budgets, gating, geo pinning.

## Cross-Cutting Decisions

- **Model routing**: Haiku for extraction, Sonnet default, Opus for hard reasoning.
- **Caching**: `cache_control: {"type": "archive"}` on stable prefixes; ~90% read cost reduction on cached tokens.
- **Structured output**: Define tool with JSON schema, use `tool_choice={"type": "tool", "name": ...}`.

## Common Pitfalls

- Always set `max_tokens` explicitly; omitting it truncates mid-tool-call.
- Prompt caching breaks on **any** change to cached prefix (even whitespace).
- Extended thinking cannot combine with forced tool_choice on some endpoints.
- Vision: token cost scales with pixels; downscale huge images.
- Batch API is single-shot — no iterative tool loop.