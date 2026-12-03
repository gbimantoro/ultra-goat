---
name: hie-healthcare-integration-eng
description: Healthcare Integration Engineer (HIE) agent workflow for connecting clinical systems (HMS, EHR, LIS/labs, diagnostic centers, national HIEs like US Core/SATUSEHAT/ABDM) using HL7 v2, FHIR R4/R5, and clinical terminologies (LOINC, SNOMED CT, ICD-10, UCUM, RxNorm). Covers natural-language requirements analysis, API/DB/HL7 discovery, FHIR profile selection, terminology mapping, deterministic transformation generation, profile/payload validation, error triage, testing, and approved workflow execution. Use whenever designing, building, mapping, validating, debugging, or testing a healthcare interoperability or HL7/FHIR integration.
---

# Healthcare Integration Engineer (`hie-healthcare-integration-eng`)

An agentic workflow for connecting healthcare systems end to end.

**Core rule:** the LLM reasons, investigates, and drafts code/mappings; **deterministic parsers, terminology servers, and FHIR validators enforce standards**. Never eyeball HL7 pipe indexes, never invent terminology codes, never skip deterministic profile validation, and never push to live clinical systems without human sign-off.

## Pipeline & Sub-skills

Keep every integration's artifacts in one folder: `integrations/<slug>/` (`requirements.md`, `discovery.md`, `profile-selection.md`, `terminology-map.yaml`, `mapping.yaml`, `transforms/`, `validation-report.md`, `test-suite/`, `runbook.md`, `LOG.md`).

| Stage | Sub-skill | Purpose | Mandatory Gate |
|---|---|---|---|
| 1 | [1-requirements-discovery](1-requirements-discovery/SKILL.md) | Turn NL requirements into an integration spec; inspect API docs, DB schemas, and sample HL7/JSON payloads | Confirm scope, transport, auth, jurisdiction, and de-identified fixtures |
| 2 | [2-standards-profiles](2-standards-profiles/SKILL.md) | Select HL7 v2 message/trigger events, FHIR resources, Implementation Guides (IGs), and Must Support rules | Confirm target FHIR version & IG package |
| 3 | [3-terminology-mapping](3-terminology-mapping/SKILL.md) | Map local/HL7 codes to LOINC, SNOMED CT, ICD-10/11, UCUM, RxNorm with verified lookups and dual coding | **Clinical SME sign-off on code equivalences** |
| 4 | [4-transformation-engine](4-transformation-engine/SKILL.md) | Generate declarative source-to-target mappings and deterministic transformation code + unit tests | Code review + unit tests green |
| 5 | [5-validation-error-triage](5-validation-error-triage/SKILL.md) | Run deterministic HL7/FHIR validators; triage missing fields, terminology mismatches, and semantic errors | Zero `fatal`/`error` issues on target IG |
| 6 | [6-testing-workflow-ops](6-testing-workflow-ops/SKILL.md) | Build synthetic edge-case suites, sandbox integration tests, error/ACK handling, monitoring, and cutover runbook | **Human + security approval before execution** |
| 7 | [7-satusehat-indonesia](7-satusehat-indonesia/SKILL.md) | Indonesia national HIE overlay: SATUSEHAT onboarding, MPI/MSI/KFA, Standar Terminologi v12.0, DICOM Router, KYC, SSRME, BPJS JKN ("No RME, No Klaim") | **UTC +00:00, KPTL/KFA/ICD-IM, SDMK SIP & E-Klaim audit** |

## Deterministic Tools & References

- [scripts/hl7_inspect.py](scripts/hl7_inspect.py) — deterministic HL7 v2 parser and structural checker (prevents LLM off-by-one field indexing).
- [scripts/fhir_precheck.py](scripts/fhir_precheck.py) — fast offline FHIR R4/R5 structural, Bundle reference, timestamp, coding, and `--satusehat` (UTC, `>= 2014-06-03`, BPJS Invoice/Encounter/ChargeItem) pre-checker (run before official HL7 `validator_cli.jar` / `$validate`).
- [references/hl7v2-to-fhir-cheatsheet.md](references/hl7v2-to-fhir-cheatsheet.md) — HL7 v2 messages/segments to FHIR R4 mappings and classic edge cases.
- [references/security-compliance-gates.md](references/security-compliance-gates.md) — PHI handling, de-identification, transport security, and mandatory human gates.

## Quick Routing

- **"Help me scope/analyze a hospital ↔ lab integration from docs/schemas/samples"** → Start at [1-requirements-discovery](1-requirements-discovery/SKILL.md).
- **"Which FHIR resources and IG profiles do I need?"** → [2-standards-profiles](2-standards-profiles/SKILL.md).
- **"Map these lab/HMS codes to LOINC / SNOMED / UCUM / KFA / KPTL"** → [3-terminology-mapping](3-terminology-mapping/SKILL.md).
- **"Convert HL7 v2 (ORU/ADT/ORM) or DB rows to FHIR"** → [4-transformation-engine](4-transformation-engine/SKILL.md) (after running `scripts/hl7_inspect.py`).
- **"Validate this FHIR payload / debug why it fails IG validation"** → [5-validation-error-triage](5-validation-error-triage/SKILL.md).
- **"Write integration tests, ACK/DLQ handling, or cutover plan"** → [6-testing-workflow-ops](6-testing-workflow-ops/SKILL.md).
- **"Integrate SIMRS/SIMPUS/PACS/Lab with SATUSEHAT, KYC, SSRME, DICOM Router, or BPJS Klaim JKN"** → [7-satusehat-indonesia](7-satusehat-indonesia/SKILL.md) (connects all 13 `satusehat-*` skills).

## Non-Negotiable Guardrails

1. **No raw PHI in prompts:** refuse or redact real patient identifiers unless operating inside an explicitly approved BAA/compliant environment; use synthetic/Safe Harbor fixtures (e.g., Synthea) during development. See [references/security-compliance-gates.md](references/security-compliance-gates.md).
2. **No LLM in the live clinical transform path:** generate deterministic code/maps; run deterministic code in production.
3. **No hallucinated terminology codes:** every LOINC/SNOMED/ICD/RxNorm/UCUM code must be verified against a terminology server or authoritative local catalog; mark unverified codes `UNVERIFIED` and block release.
4. **Preserve clinical semantics:** never silently drop units, abnormal flags, result statuses (`preliminary` vs `final` vs `corrected` vs `entered-in-error`), negations, or original local text/codes.
5. **Human approval required** at: terminology clinical sign-off, security/auth sign-off, and any write to staging/production clinical endpoints.
