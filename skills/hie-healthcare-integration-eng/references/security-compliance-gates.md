# Security, PHI & Human Approval Gates

Healthcare integrations handle regulated Protected Health Information (PHI). Security and clinical integrity are non-negotiable.

## 1. PHI Protection in Agentic Workflows

- **Never paste real PHI into non-BAA / unapproved LLM prompts**, issue trackers, chat transcripts, or git repositories.
- Before inspecting sample messages or database dumps, verify they are **synthetic** (e.g. Synthea) or **de-identified** (HIPAA Safe Harbor: remove all 18 identifiers — names, geographic subdivisions smaller than state, dates except year, phone/email/SSN/MRN/account numbers, device/URL/IP IDs, biometric/photo IDs).
- Never log raw patient payloads in application logs, metrics, or DLQ summaries visible to broad teams. Log only correlation IDs, `MSH-10`, resource type, and structured error codes.

## 2. Transport, Auth & Audit

- **FHIR REST:** TLS 1.2+ mandatory; prefer **SMART on FHIR** / OAuth 2.0 `client_credentials` with least-privilege scopes (e.g. `system/Observation.write`, never `system/*.*` unless justified) or mTLS.
- **HL7 v2 MLLP:** never run plaintext MLLP over the public internet — require TLS (`MLLP over TLS`) or private site-to-site VPN/WireGuard/IPsec.
- **Secrets:** load API keys, client secrets, and mTLS private keys from environment variables or a secret manager; never hardcode or commit credentials.
- **Auditability:** record who/what accessed or wrote clinical resources (`AuditEvent` or immutable audit trail) and preserve `Provenance` for transformed data where required by the target HIE.

## 3. Mandatory Human Approval Gates

The AI agent MUST pause and obtain explicit human approval before crossing any of these boundaries:

1. **Scope & Jurisdiction Gate (end of Stage 1):** confirm clinical workflow, data-residency/regulatory rules (HIPAA, UU PDP, GDPR, SATUSEHAT, ABDM), and patient-matching keys.
2. **Clinical Semantics Gate (end of Stage 3):** clinical SME / lab director signs off on all local-to-standard terminology mappings (`LOINC`, `SNOMED CT`, `ICD-10`, `UCUM`, `RxNorm`), especially `inexact`/`wider`/`narrower` equivalences and unit conversions.
3. **Validation Gate (end of Stage 5):** deterministic IG validator passes with zero `fatal`/`error` issues; all clinical semantic checks cleared.
4. **Live Execution Gate (Stage 6):** explicit human approval before deploying or sending any write request to staging/production clinical systems, with rollback plan ready.
