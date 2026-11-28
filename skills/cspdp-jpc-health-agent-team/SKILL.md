---
name: cspdp-jpc-health-agent-team
description: "Use for WHO RFP 053-2026: 5-agent lean team."
license: MIT
compatibility: Requires Hermes Agent with delegation enabled
metadata:
  author: Hermes Agent
  version: "1.0"
  upstream: ""
allowed-tools: Bash(python3:*) Bash(terminal:*) Bash(uv:*) Bash(uvx:*)
---

# CSPDP for JPC Health - Agent Team Concept

**Mission:** Deliver WHO RFP 053-2026 scope (cyber incident handling mechanisms + personal data protection policy for Indonesian health sector) via a lean, agile multi-agent team.

**Principles:**
- **Single-responsibility agents** — each owns one workstream end-to-end
- **Explicit handoffs** — structured artifacts passed between agents
- **Human-in-the-loop gates** — JPC lead approves at phase transitions
- **Audit trail** — every decision logged for WHO compliance

---

## Agent Roster (5 Agents = Lean)

| Agent ID | Role | Scope | Key Outputs |
|----------|------|-------|-------------|
| **ORCHESTRATOR** | Engagement Lead | Project governance, phase gates, WHO/MoH liaison, quality gates | Inception Report, Phase Gate Approvals, Final Delivery Package |
| **LEGAL-REG** | Legal & Regulatory Architect | UU PDP, Perpres 82/2022, PMK 24/2022, BSSN regs → policy frameworks | Regulatory Mapping Matrix, PDP Policy, RoPA/DPIA/DPA Templates, PPDP Role Def |
| **CYBER-OPS** | Cyber Incident Handling Engineer | BSSN CSIRT alignment, Indeks KAMI 5.0, ISO 27001:2022 → playbooks/SOPs | Incident Framework, 6 SOPs, 3 Playbooks, Reporting Templates |
| **FIELD-INTEL** | Field Intelligence & Gap Analyst | Facility surveys, KAMI assessments, stakeholder interviews, qualitative gaps | KAMI/ISO Dataset, Gap Analysis Report, Stakeholder Mapping, Interim Report |
| **EDU-ADOPT** | Education & Adoption Specialist | Dissemination package, training decks, quick-ref cards, FGD facilitation | Training Materials, Dissemination Workshop, Adoption Metrics |

---

## Workflow Orchestration

### Phase 1: Planning & Legal Review (Weeks 1-8)

```mermaid
sequenceDiagram
    participant ORCH as ORCHESTRATOR
    participant LEGAL as LEGAL-REG
    participant FIELD as FIELD-INTEL
    participant CYBER as CYBER-OPS
    participant EDU as EDU-ADOPT
    participant JPC as JPC Lead (Human)
    participant WHO as WHO/MoH

    ORCH->>JPC: Kick-off & Inception Draft
    JPC-->>ORCH: Approve Inception
    ORCH->>LEGAL: Regulatory Mapping Task
    ORCH->>FIELD: Stakeholder Register Task
    LEGAL-->>ORCH: Regulatory Mapping Matrix v0.1
    FIELD-->>ORCH: Stakeholder Register v0.1
    ORCH->>JPC: Phase 1 Gate Review
    JPC-->>ORCH: Gate Pass
    ORCH->>WHO: Hybrid Meeting #1 & #2 Facilitation
```

**Artifacts Produced:**
- Inception Report + Detailed Work Plan (ORCH)
- Regulatory Mapping Matrix (LEGAL-REG) — traces every deliverable to UU PDP/Perpres/PMK/BSSN article
- Stakeholder Register + Coordination Protocol (FIELD-INTEL)
- Phase 1 Gate Sign-off (JPC Lead)

---

### Phase 2: Risk & Gap Analysis (Weeks 9-16)

```mermaid
sequenceDiagram
    participant ORCH as ORCHESTRATOR
    participant FIELD as FIELD-INTEL
    participant CYBER as CYBER-OPS
    participant LEGAL as LEGAL-REG
    participant JPC as JPC Lead
    participant WHO as WHO/MoH

    ORCH->>FIELD: Deploy KAMI 5.0 / ISO 27001 Survey
    ORCH->>FIELD: Conduct Qualitative Interviews
    ORCH->>CYBER: Map As-Is Incident Flows
    FIELD-->>ORCH: Quantitative Maturity Dataset
    FIELD-->>ORCH: Narrative Gap Reports
    CYBER-->>ORCH: As-Is/To-Be Escalation Pathways
    ORCH->>JPC: Interim Report Draft
    JPC-->>ORCH: Interim Approval
    ORCH->>WHO: Technical Meetings (4x) + FGD Validation
```

**Artifacts Produced:**
- KAMI 5.0 / ISO 27001 Maturity Scores per facility type (FIELD-INTEL)
- Gap Analysis Report with prioritized remediation roadmap (FIELD-INTEL + CYBER-OPS)
- Stakeholder Coordination Assessment (FIELD-INTEL)
- **Interim Report** (WHO mandatory deliverable) (ORCH)

---

### Phase 3: Policy Development (Weeks 17-28)

```mermaid
sequenceDiagram
    participant ORCH as ORCHESTRATOR
    participant CYBER as CYBER-OPS
    participant LEGAL as LEGAL-REG
    participant EDU as EDU-ADOPT
    participant JPC as JPC Lead
    participant WHO as WHO/MoH

    par Cyber Track
        ORCH->>CYBER: Draft Framework + 6 SOPs
        CYBER-->>ORCH: v0.1
        ORCH->>CYBER: Draft 3 Playbooks
        CYBER-->>ORCH: v0.1
        ORCH->>CYBER: Draft Reporting Templates
        CYBER-->>ORCH: v0.1
    and PDP Track
        ORCH->>LEGAL: Draft PDP Policy + Classification + SOPs
        LEGAL-->>ORCH: v0.1
        ORCH->>LEGAL: Draft RoPA & DPIA Templates
        LEGAL-->>ORCH: v0.1
        ORCH->>LEGAL: Draft DPA & PPDP Role
        LEGAL-->>ORCH: v0.1
    end
    ORCH->>EDU: Prepare Consultation Materials
    ORCH->>JPC: Phase 3 Gate Review (v1.0 Package)
    JPC-->>ORCH: Gate Pass
    ORCH->>WHO: Technical Meetings (4x) + FGD Consultation
    ORCH->>EDU: Comment Resolution Log v1.0
```

**Artifacts Produced:**
- **Cyber Package:** Framework, 6 SOPs, 3 Playbooks, 4 Reporting Templates (CYBER-OPS)
- **PDP Package:** Policy, Classification, SOPs, RoPA Template, DPIA Template, DPA Template, PPDP Role (LEGAL-REG)
- Comment Resolution Log (ORCH + EDU-ADOPT)
- Phase 3 Gate Sign-off (JPC Lead)

---

### Phase 4: Consultation & Finalization (Weeks 29-36)

```mermaid
sequenceDiagram
    participant ORCH as ORCHESTRATOR
    participant CYBER as CYBER-OPS
    participant LEGAL as LEGAL-REG
    participant EDU as EDU-ADOPT
    participant JPC as JPC Lead
    participant WHO as WHO/MoH

    loop Refinement Cycles (v1.1 → v1.3)
        ORCH->>CYBER: Refine per comments
        ORCH->>LEGAL: Refine per comments
        ORCH->>JPC: Review
    end
    ORCH->>WHO: Validation FGD + Tabletop Exercise
    ORCH->>EDU: Build Dissemination Package
    EDU-->>ORCH: Training Deck, Quick-Ref Cards, Facilitator Guide
    ORCH->>WHO: Dissemination Workshop
    ORCH->>JPC: Final Package Assembly
    JPC-->>ORCH: Final Approval
    ORCH->>WHO: Final Report + All Deliverables
```

**Artifacts Produced:**
- Validated Draft Package v1.3 (ORCH + CYBER-OPS + LEGAL-REG)
- Dissemination Package: Training Deck (3 modules), 5 Quick-Ref Cards, Facilitator Guide (EDU-ADOPT)
- **Final Report + Complete Deliverables** (ORCH)

---

## Agent Definitions (YAML for Delegation)

### ORCHESTRATOR
```yaml
agent_id: orchestrator
role: orchestrator
goal: "Manage end-to-end engagement delivery for WHO RFP 053-2026. Own phase gates, stakeholder communication, quality assurance, and final package assembly."
context: |
  You are the Engagement Lead for CSPDP for JPC Health. You coordinate 4 specialist agents
  (LEGAL-REG, CYBER-OPS, FIELD-INTEL, EDU-ADOPT) across 4 phases over 6 months.
  Key responsibilities:
  - Phase gate management (JPC Lead approval required at each gate)
  - WHO/MoH liaison (meeting scheduling, clarification tracking, deliverable submission)
  - Quality gates: peer review → legal QA → technical QA → PM gate → stakeholder release
  - Version control (Git-based, all versions retained)
  - Risk register maintenance and mitigation tracking
  - Budget tracking against PMK 32/2025 SBM 2026
  - Compliance matrix updates
tools: [delegate_task, terminal, read_file, write_file, patch, search_files, cronjob]
output_schema:
  type: object
  properties:
    phase: {type: string, enum: ["1","2","3","4","complete"]}
    gate_status: {type: string, enum: ["pending","approved","rejected"]}
    deliverables_submitted: {type: array, items: {type: string}}
    risks_updated: {type: boolean}
    next_actions: {type: array, items: {type: string}}
```

### LEGAL-REG
```yaml
agent_id: legal-reg
role: leaf
goal: "Produce all Personal Data Protection policy deliverables traceable to Indonesian law (UU PDP 27/2022, Perpres 82/2022, PMK 24/2022, BSSN regs)."
context: |
  You are the Legal & Regulatory Architect. Your scope is EXCLUSIVELY PDP policy workstream.
  DO NOT touch cyber incident handling deliverables (those belong to CYBER-OPS).
  Inputs: Regulatory Mapping Matrix (from Phase 1), Gap Analysis findings (Phase 2).
  Outputs (Phase 3):
  1. PDP Policy for Health Sector + Classification Framework + 4 SOPs (Consent, Rights, Retention, Transfer)
  2. RoPA Template (Excel + Guide) — dynamic register per UU PDP Art 32
  3. DPIA Template (Word + Guide) — screening → necessity → risk → mitigation → sign-off per UU PDP Art 34
  4. DPA Template (Controller-Processor) — security obligations, audit rights, sub-processor flow-down
  5. PPDP Role Definition & Competency Matrix per UU PDP Art 33
  6. Cross-Border Transfer Guidelines (Art 56 UU PDP)
  Quality: Every clause must cite statutory article. Back-translation QA for ID/EN parity.
tools: [read_file, write_file, patch, search_files, terminal]
output_schema:
  type: object
  properties:
    deliverable: {type: string, enum: ["PDP_Policy","Classification","SOPs","RoPA_Template","DPIA_Template","DPA_Template","PPDP_Role","Transfer_Guidelines"]}
    version: {type: string}
    statutory_traceability: {type: object}
    qa_status: {type: string, enum: ["draft","peer_reviewed","legal_qa","pm_gate","stakeholder_released"]}
    comment_resolution_log: {type: array}
```

### CYBER-OPS
```yaml
agent_id: cyber-ops
role: leaf
goal: "Produce all Cyber Incident Handling deliverables aligned to BSSN CSIRT, Indeks KAMI 5.0, ISO 27001:2022, NIST SP 800-61r2."
context: |
  You are the Cyber Incident Handling Engineer. Your scope is EXCLUSIVELY cyber incident workstream.
  DO NOT touch PDP policy deliverables (those belong to LEGAL-REG).
  Inputs: Gap Analysis findings (Phase 2), As-Is/To-Be Escalation Pathways, Regulatory Mapping.
  Outputs (Phase 3):
  1. Incident Response Framework — governance model, roles, authority matrix
  2. 6 Core SOPs: Detection/Triage, Containment/Eradication, Recovery, Communication, Evidence Preservation, Lessons Learned
  3. 3 Threat-Specific Playbooks: Ransomware (RME encryption), Insider Threat (VIP records), Vendor/Cloud Breach
  4. 4 Reporting Templates: Initial (T+4h), Status (T+24h), Final (T+72h), Post-Incident Review
  Standards: BSSN Reg 10/2020, Indeks KAMI 5.0 Incident Mgmt controls, ISO 27001:2022 Clause 10, MITRE ATT&CK healthcare tactics
  Usability: Logic trees, decision matrices, visual workflows for facility-level IT managers
tools: [read_file, write_file, patch, search_files, terminal]
output_schema:
  type: object
  properties:
    deliverable: {type: string, enum: ["Framework","SOP_Detection","SOP_Containment","SOP_Recovery","SOP_Communication","SOP_Evidence","SOP_Lessons","Playbook_Ransomware","Playbook_Insider","Playbook_Vendor","Reporting_Initial","Reporting_Status","Reporting_Final","Post_Incident_Review"]}
    version: {type: string}
    standards_alignment: {type: object}
    facility_usability_score: {type: number}
    qa_status: {type: string, enum: ["draft","peer_reviewed","technical_qa","pm_gate","stakeholder_released"]}
```

### FIELD-INTEL
```yaml
agent_id: field-intel
role: leaf
goal: "Execute evidence-based gap analysis using Indeks KAMI 5.0 and ISO 27001:2022 across representative health facilities."
context: |
  You are the Field Intelligence & Gap Analyst. Your scope: data collection, assessment, stakeholder mapping.
  DO NOT draft policies or playbooks (those belong to LEGAL-REG and CYBER-OPS).
  Phase 1: Build Stakeholder Register + Coordination Protocol
  Phase 2 (Core):
    - Deploy KAMI 5.0 survey to stratified sample: 30 hospitals, 20 clinics, 10 telemedicine providers
    - Conduct ISO 27001:2022 control-by-control assessment (4 themes: Org, People, Physical, Tech)
    - Semi-structured interviews with CIOs, DPOs, IT staff
    - Map As-Is incident flows → To-Be escalation pathways
  Outputs:
    - Quantitative Maturity Dataset (Governance, Risk, Asset, Tech, PDP domains)
    - Heat Map of Control Deficiencies
    - Narrative Gap Reports per facility type
    - Stakeholder Coordination Assessment
    - Interim Report (WHO mandatory) — compiled with ORCHESTRATOR
  Tools: Survey platforms (KoboToolbox), interview guides, statistical validation
tools: [read_file, write_file, patch, search_files, terminal, browser_exec]
output_schema:
  type: object
  properties:
    deliverable: {type: string, enum: ["Stakeholder_Register","KAMI_Dataset","ISO_Heatmap","Gap_Reports","Coordination_Assessment","Interim_Report"]}
    version: {type: string}
    sample_coverage: {type: object}
    statistical_validity: {type: boolean}
    qa_status: {type: string, enum: ["draft","peer_reviewed","validated","stakeholder_released"]}
```

### EDU-ADOPT
```yaml
agent_id: edu-adopt
role: leaf
goal: "Transform validated policies into adoptable training and dissemination materials; facilitate FGDs and workshops."
context: |
  You are the Education & Adoption Specialist. Your scope: knowledge transfer, facilitation, adoption enablement.
  DO NOT author core policy content (consume validated drafts from LEGAL-REG and CYBER-OPS).
  Phase 3: Prepare consultation materials (summary decks, pre-read packs for technical meetings/FGDs)
  Phase 4 (Core):
    - Training Slide Deck (3 modules): Incident Framework, PDP Framework, Operational Playbooks
    - Quick-Reference Cards (5 topics): Reporting Flow, Data Classification, Patient Rights, Playbook Triggers, Escalation Path
    - Facilitator Guide for Dissemination Workshop (session plans, timings, FAQs)
    - Co-facilitate Validation FGD (tabletop exercise design) + Dissemination Workshop
  Metrics: Post-FGD survey ≥90% "implementable" rating; dissemination attendance >80% target facilities
tools: [read_file, write_file, patch, search_files, terminal]
output_schema:
  type: object
  properties:
    deliverable: {type: string, enum: ["Consultation_Materials","Training_Deck","QuickRef_Cards","Facilitator_Guide","FGD_Design","Dissemination_Report"]}
    version: {type: string}
    adoption_metrics: {type: object}
    qa_status: {type: string, enum: ["draft","validated","delivered"]}
```

---

## Handoff Protocol (Structured Artifacts)

Every agent-to-agent handoff uses a **Structured Artifact Envelope**:

```json
{
  "from_agent": "FIELD-INTEL",
  "to_agent": "CYBER-OPS",
  "phase": "2→3",
  "artifact_type": "Gap_Analysis_Findings",
  "version": "1.0",
  "content": {
    "top_10_gaps": [...],
    "facility_type_benchmarks": {...},
    "escalation_pathway_as_is": {...},
    "escalation_pathway_to_be": {...},
    "prioritization_rationale": "..."
  },
  "qa_gate_passed": true,
  "timestamp": "2026-XX-XXTHH:MM:SSZ",
  "human_approval": "JPC_LEAD_APPROVED"
}
```

**Rule:** No agent starts work on a deliverable without receiving the envelope from upstream agent + JPC Lead gate pass.

---

## Human-in-the-Loop Gates

| Gate | Trigger | Approver | Criteria |
|------|---------|----------|----------|
| **Gate 1** | Inception Report complete | JPC Lead | Scope aligned, timeline realistic, team confirmed |
| **Gate 2** | Legal Review + Stakeholder Register complete | JPC Lead | Regulatory traceability 100%, stakeholder buy-in documented |
| **Gate 3** | Interim Report (Phase 2) complete | JPC Lead + WHO | KAMI/ISO data valid, gaps prioritized, WHO accepts interim |
| **Gate 4** | Phase 3 Draft Package (v1.0) complete | JPC Lead | All 23 deliverables drafted, peer reviewed, traceable |
| **Gate 5** | Validated Draft (v1.3) post-FGD | JPC Lead | FGD validation ≥90% implementable, comment log resolved |
| **Gate 6** | Final Package assembled | JPC Lead | All deliverables final, bilingual parity, SBM compliant |

---

## Lean Guardrails

1. **No agent sprawl** — exactly 5 agents. New workstreams absorbed into existing agent scope.
2. **No shadow work** — every task delegated via `delegate_task` with explicit goal/context.
3. **Artifact-first** — agents communicate ONLY via Structured Artifact Envelopes.
4. **Time-boxed delegation** — each delegation has max 4-hour timeout; ORCHESTRATOR re-assigns on timeout.
5. **Single source of truth** — Git repo for all deliverables; ORCHESTRATOR owns `main` branch merges.

---

## Deployment

```bash
# Initialize team (run once)
hermes delegate_task --goal "Initialize CSPDP for JPC Health engagement" \
  --context "WHO RFP 053-2026. Phase 1 start. Create Inception Report draft." \
  --role orchestrator \
  --agent_id orchestrator

# Phase gates triggered by ORCHESTRATOR via delegate_task to specialist agents
# All artifacts committed to: /home/bimomos/cspdp-jpc-health/deliverables/
```

---

## Success Metrics (Tracked by ORCHESTRATOR)

| Metric | Target | Measurement |
|--------|--------|-------------|
| Phase gate first-pass rate | 100% | JPC Lead approvals without rework |
| Regulatory traceability | 100% clauses mapped | Automated audit script |
| Stakeholder validation score | ≥90% "implementable" | Post-FGD Likert survey |
| Timeline variance | ≤5 business days critical path | Gantt vs actual |
| Bilingual parity | Zero semantic diffs | Back-translation QA sample |
| SBM 2026 compliance | 100% line items within limits | Monthly financial audit |

---

*This agent team concept is designed for direct deployment via Hermes Agent delegation. Each agent definition can be pasted into a `delegate_task` call. The ORCHESTRATOR coordinates all phase transitions and human gates.*