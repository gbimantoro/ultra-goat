---
name: arms-framework
description: ARMS Framework for Agentic OS architecture (Applications, Routines, Memory, Skills).
category: software-development
tags: [agent-architecture, arms-framework, skills, memory, routines, applications, agentic-os]
version: "1.0.0"
author: "Hermes"
license: "MIT"
metadata:
  hermes:
    tags: [agent-architecture, arms-framework, skills, memory, routines, applications, agentic-os]
    related_skills: [hermes-agent-skill-authoring, systematic-debugging, plan]
---

## When to Use
Use when designing Agentic OS architecture, creating skill systems, setting up memory/router patterns, implementing automated routines, or building external connectivity layers. Applies the Bottom-Up Maturity Model (Skills → Memory → Routines → Applications).

# ARMS Framework: Agentic OS Architecture

## Overview
The **ARMS Framework** (Applications, Routines, Memory, Skills) transitions from basic prompting to 99th-percentile agentic efficiency via a Bottom-Up Maturity Model.

## Four Pillars

### 1. Skills (Actionable SOPs) - Foundation
**Rule:** If a task is performed twice, codify as a skill.

| Level | Description | Implementation |
|-------|-------------|----------------|
| L1: Basic | Anchor logic in Claude Desktop "Customize" layer | Skill Creator skill transforms insights to commands |
| L2: Rich Reference | Folder-based skills; skill.md as **Router** | Points to external assets (brand guidelines, HTML, palettes) |
| L3: Headless | `claude -p` for one-shot execution | Integrates into dashboards/automated command centers |

### 2. Memory (Contextual Architecture) - Retrieval
Human FS = visual hierarchy (inefficient). Agent OS = machine-optimized retrieval.

| Level | Description |
|-------|-------------|
| L1: File Workspace | Local directory as agent's persistent "home" |
| L2: Router Files | `claude.md` as central router to Department routers (content.md, community.md) to 60k+ files parsed in fewest steps |
| L3: Visual Second Brain | Connection graph for navigation + stakeholder communication |

### 3. Routines (Automated Execution) - Proactive
Scheduled prompts agent sends to itself.

| Level | Description |
|-------|-------------|
| L1: Local | Claude Desktop app routines (e.g., YouTube to Substack) |
| L2: Cloud-Persistent | Always-on cloud (Hermes) for 24/7 execution |
| L3: Sync/VPS | SyncThing + VPS with Claude Code = single persistent platform |

### 4. Applications (External Connectivity) - Reach
| Level | Description |
|-------|-------------|
| L1: Native | Built-in Connectors in Claude Desktop |
| L2: Search/Community | Search Connectors skill to GitHub, CLIs, APIs, MCPs |
| L3: Custom Micro-Apps | CLI Printing Press, Image Masonry Grids, Landing Pads |

### 5. Model Routing (Compute Allocation) - Compute Optimization
**Layered model injection across the ARMS framework for cost + quality optimization:**

| Model | Use Case | Weighted Usage | Example |
|-------|----------|----------------|---------|
| `frontal-coding-pro` | Heavy reasoning, coding, creative strategy | 25-55% | VSL generation, ROAS modeling, claim substantiation |
| `limbic-agent-endurance` | Long-run orchestration, multi-step workflows | 50-55% | Creative director coordination, track lead decisions, cross-track handoffs |
| `spinal-reflex-fast` | Fast routing, simple lookups | 15-20% | Airtable swipe file lookup, DM template retrieval, query routing |

**Model Injection Pattern** (before delegation to any sub-agent/skill):
```
Use model: <model_name>. Execute [task] requiring [complexity].
```

**Agent→Model Matrix** (standard distribution):
- **Central Router/Coordination** → `limbic-agent-endurance`
- **Heavy Creative/Analyst** (Copywriter, Visual, Analytics, Governance) → `frontal-coding-pro`
- **Simple Routers** (Department Routers, Agent Coordinators) → `spinal-reflex-fast`

## Virtual Command Center
Central dashboard with:
- Event/Calendar summaries
- Email flagging widgets (AI-prioritized)
- Artifact Rings (searchable generation history)
- Skills Decks (trigger skills with model/effort control)
- Second Brain Visualizers (architecture comms)

## Business Application
"Design Mockup" approach: industry-specific mockups to visualize transition from "using AI" to "owning Agentic OS." Standardized ARMS foundation = rapid configuration.

## Implementation Prompts
| Target | Directive |
|--------|-----------|
| Router Files | Create claude.md + department markdown files |
| Thick Skills | Convert bloated skills to rich reference structure |
| Headless | Integrate skills via `claude -p` logic |
| Search Connectors | Find official/community connectors (CLI/API/MCP) |
| Cloud Sync | SyncThing setup between local and cloud |

## BIMOS Integration Notes
- BIMOS already uses: Skills (15+ specialized), Memory (Google Sheets/Notion/Airtable), Routines (Mon-Fri weekly rhythm), Applications (Tracking, Creative, Copy)
- Apply ARMS maturity levels to each pillar
- docpreneur-biz: Indonesian clinic-business platform with 20 lead magnets + 20 webinar series, gated by WhatsApp Group, owned by dr. Bimo, bridge to JoC Pro + Senalogy. Skills batch-generated from HTML source (20 LM + 20 WB = 42 skills). Model routing: frontal-coding-pro (copy/design/analysis), limbic-agent-endurance (orchestration), spinal-reflex-fast (routing/lookups).

## Reference Files
- `references/bimos-multi-track-implementation.md` - Concrete BIMOS 3-track agency deployment
- `references/docpreneur-biz-batch-pattern.md` - Batch generation of 41+ HTML assets into modular skills

## Reference Files
- `references/bimos-multi-track-implementation.md` - Concrete BIMOS 3-track agency deployment