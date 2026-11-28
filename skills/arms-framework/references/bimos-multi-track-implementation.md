# BIMOS Multi-Track Agency ARMS Implementation Reference

Concrete deployment example of the ARMS Framework in the BIMOS marketing agency, with 3 business tracks, 15 specialized agents, and a Mon-Fri weekly rhythm.

## Directory Structure
```
bimos-agency/
├── claude.md (Central Router)
├── departments/ (L2 Memory Routers)
│   ├── content.md
│   ├── community.md
│   ├── finance.md
│   └── legal-compliance.md
├── skills/ (L1 Skills → L2 Routers)
│   ├── track-1-new-offer-lab.md
│   ├── track-2-growth-engine.md
│   ├── track-3-influencer-studio.md
│   └── creative-director-queue.md
├── routines/weekly-cloud-routines.md (Pillar 3)
├── applications/connectors-and-microapps.md (Pillar 4)
├── virtual-command-center.md (VCC)
├── model-assignment-matrix.md (Model Routing Pillar)
└── maturity-roadmap.md (Bottom-Up L1→L5)
```

## Pillar 4 (Model Routing) - Critical

**Signals learned during this session:**
- User wants specific model assignments, not generic "use the best model"
- Workload-based injection (heavy/long/fast) is the right design pattern
- 25-55% distribution per model (heavy: 25%, long: 50-55%, fast: 15-20%)

**Anti-pattern caught:** Avoid creating 1:1 specific-skills-per-model mappings; instead use 3-class model routing (heavy/long-run/fast) and inject as directed.

## Setup Steps for Next Session
1. Load `~/.hermes/skills/arms-framework/bimos-agency/claude.md` (Central Router)
2. Call `skill_view()` on any department router in `departments/`
3. Each department router contains model injection directives — use them before delegation
4. For model override at the Hermes CLI level, use:
   ```bash
   use --model=<model_name>  # or claude -p --model=<model_name>
   ```

## Pillar 3 Routines - Schedule (Mon-Fri WIB)
- Monday 09:00 → Strategy & brief generation
- Tuesday 09:00 → Asset production orchestration
- Wednesday 09:00 → QA & pre-flight review
- Thursday 09:00 → Campaign launch & DM automation
- Friday 09:00 → Performance analytics & memory capitalization

## Cross-Track Synergy (BIMOS superpower)
| Source | Asset | Target | Application |
|--------|-------|--------|------------|
| Track 1 | Validation LPs | Track 2 | Campaign LPs (CAMP-001/002) |
| Track 2 | Email nurture | Track 3 | Outbound DM automation (8% reply rate) |
| Track 2 | Winning ad angles | Track 1 | Validation ad tests |
| Track 3 | Influencer content | Track 1 | UGC for product launches |

## Memory Sources (Pillar 2)
- **Primary**: Google Sheets (job_log, content_calendar, campaign_briefs, offers, lead_pipeline, client_accounts, offers_template_library, knowledge_memory)
- **Secondary**: Airtable base5o4QydskvqdnZc (Swipe File, Creative Assets)
- **Tertiary**: Notion copy_playbook (9 sections)
