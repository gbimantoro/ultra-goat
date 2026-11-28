---
name: bimos-marketing-agency
description: "Use when running BIMOS AI marketing agency workflows."
version: 1.0.0
author: Bim
license: MIT
platforms: [linux, macos, windows]
tags: [marketing, agency, AI, automation, n8n, workflows, content, sales, growth]
metadata:
  hermes:
    tags: [marketing, agency, AI, automation, n8n, workflows, content, sales, growth]
    homepage: https://github.com/bimomos/bimos
    related_skills: [google-workspace, airtable, notion, xurl, baoyu-infographic, claude-design]
---

# BIMOS Marketing AI Agency

**BIMOS** is an integrated operating system for building, selling, and scaling products and services through AI-assisted strategy, production, distribution, sales, and analytics.

## Core Business Tracks

### Track 1: New Offer Lab
Develops new digital products, physical products, and services from idea to launch.
- Validate market demand
- Define product specifications
- Create launch assets
- Launch a sellable offer

### Track 2: Internal Growth Engine
Increases revenue from existing products and services.
- Create faster campaign cycles
- Improve conversion
- Lower acquisition cost
- Improve retention and repeat purchase

### Track 3: AI Influencer Studio
Sells BIMOS as a productized service to external clients.
- Deliver always-on short-form content
- Maintain a consistent AI persona
- Route engagement into client sales flows
- Retain clients through measurable ROI

## Five-Layer Architecture

1. **Foundation** - Strategic source of truth (brand voice, ICP, offer stack, content pillars, pricing, compliance, CTA library)
2. **Agents** - Specialized operators with single responsibility, fixed prompts, defined inputs/outputs
3. **Workflows** - Sequenced handoffs connecting agent outputs to business outcomes
4. **Memory** - Persistent records of what works/fails (top hooks, failed drafts, approved claims, platform timing, client preferences)
5. **Governance** - Control mechanisms (brand QA, compliance QA, business QA, approval logging, exception handling)

## Quick Start

### Load the skill
```bash
# In Hermes
skill_view bimos-marketing-agency
```

### Initialize BIMOS data stores (Google Sheets)
Create these tabs in your Google Sheet:
- `job_log`
- `content_calendar`
- `campaign_briefs`
- `offers`
- `lead_pipeline`
- `client_accounts`
- `creative_assets`
- `qa_reviews`
- `performance_metrics`
- `prompt_library`
- `knowledge_memory`

### Build Order (n8n Workflows)
1. `BIMOS - Master Control`
2. `BIMOS - Approval Gate`
3. `BIMOS - Track 2 Internal Growth`
4. `BIMOS - Memory Update`
5. `BIMOS - Reporting Workflow`
6. `BIMOS - Track 1 Product Development`
7. `BIMOS - Track 3 AI Influencer Delivery`
8. `BIMOS - Failure Recovery`

## Visual Production Workflow (Creative Team)

All campaign visual + caption assets follow this role ownership:

| Role | Responsibility |
|------|----------------|
| **BIMOS Chief of Staff** | Orchestrates batches, splits work per LM/channel, tracks delivery in `job_log`, routes to Approval Gate |
| **BIMOS Creative Director** | Sets design direction, issues tokens/templates before builds, does visual QA (contact sheet) before handoff |
| **BIMOS Visual Designer** (×N, parallel) | Builds the actual images via HTML/CSS → PNG pipeline. Summon SEVERAL in parallel — one agent per batch partition (e.g. 20 LMs → 4 designers × 5 LMs) |
| **BIMOS Copywriter** | Writes captions/scripts matching each visual's subject after visuals are locked |

**Flow**: Chief of Staff dispatches batch → Creative Director issues direction + design tokens → N Visual Designers render partitions in parallel → Copywriter writes captions per subject → Creative Director QA → Approval Gate → publish.

**Canonical render pipeline (no GPU)**:
- HTML/CSS at exact canvas size (IG 1080×1350 4:5, LinkedIn 1200×628), Plus Jakarta Sans, brand tokens → Playwright headless screenshot at 1:1 px → PNG.
- Rebuild: `python3 build.py && python3 screenshot.py`.
- Working examples: `/home/bimomos/docpreneur-biz/campaign/60day-plan/assets/ig-carousels/lm01-05/` (carousels) and `assets/linkedin/lm01-20/` (cards).

**Brand rule (Docpreneur)**: no "Lead Magnet" / LM number on any in-design element. Cover badge reads **Docpreneur Tips**. Caption CTA → landing page → WhatsApp group (no direct download links).

## Commands / Usage

### Start a new Track 1 project
```bash
# Via n8n webhook or Google Sheets trigger
# Payload: { "type": "track_1", "idea": "...", "source": "...", "category": "..." }
```

### Run weekly Track 2 cycle
```bash
# Cron trigger or manual
# Fetches active offers, creates campaign brief, generates assets, publishes
```

### Onboard Track 3 client
```bash
# Form trigger / webhook
# Payload: { "client_name": "...", "niche": "...", "goals": "...", "budget": ... }
```

## Key Integrations

| Tool | Purpose |
|------|---------|
| n8n | Automation layer |
| Google Sheets | Primary database |
| Notion | Operating docs & memory (optional) |
| WhatsApp / Typebot | Client communication |
| Social publishing APIs | Content distribution |
| AI generation APIs | Content creation |

## Weekly Rhythm

| Day | Focus |
|-----|-------|
| Monday | Review trends, choose offers, approve briefs, set weekly tests |
| Tuesday | Write scripts, generate creative, update pages |
| Wednesday | Edit assets, run QA, finalize captions |
| Thursday | Publish, launch outbound, manage DMs, optimize ads |
| Friday | Review analytics, archive learnings, improve prompts, plan next week |

## Governance Rules

- Nothing publishes without `QA = approved`
- No media spend scales without threshold sample size and target metrics
- No new offer launches without a conversion path and fulfillment confidence
- No regulated claims publish without compliance review
- Every workflow writes to central job log
- Every campaign updates knowledge base with results

## References

See the full docs in `~/bimos/docs/`:
- `bimos-n8n-build-spec.md` - Detailed n8n node-by-node workflow specs
- `bimos-operating-manual.md` - Complete operating manual
- `bimos-org-chart.md` - Leadership structure and accountability