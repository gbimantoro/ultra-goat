---
name: hie-testing-workflow-ops
description: Stage 6 of hie-healthcare-integration-eng. Builds synthetic integration test suites, ACK/NACK and DLQ error handling, sandbox execution workflows, monitoring, and cutover runbooks for healthcare HL7/FHIR integrations with mandatory human approval before live execution.
---

# Stage 6: Integration Testing, Workflow Execution & Operations

Inputs: `transforms/`, `validation-report.md`, `requirements.md`.
Outputs: `integrations/<slug>/test-suite/`, `integrations/<slug>/runbook.md`.

## 1. Synthetic Test Matrix (`test-suite/`)

Use strictly synthetic / de-identified data (Synthea or hand-crafted fixtures with clearly fake IDs like `TEST-MRN-0001`). Cover:

- **Happy paths:** one fixture per supported message/event type (`ADT^A01`, `ORM^O01`, `ORU^R01` single + multi-OBX panel).
- **Clinical lifecycle edge cases:**
  - Preliminary → Final → Corrected (`OBX-11=C`) → Cancelled/Entered-in-error (`OBX-11=D/W`).
  - Stale out-of-order delivery (`preliminary` arriving after `final` must NOT regress status).
  - Non-numeric/comparator lab values (`<0.05`, `>1000`, `Reactive`, embedded PDF/base64, multi-line `NTE`).
  - Patient merge (`ADT^A40`) or multi-identifier patient.
- **Error & resilience cases:**
  - Missing required field → deterministic rejection (`AE` ACK or HTTP `422` `OperationOutcome`) + DLQ entry, no partial corrupt write.
  - Unknown local terminology code → follows Stage 3 unmapped policy cleanly.
  - Duplicate delivery / retry → idempotent (no duplicate `Patient`, `DiagnosticReport`, or `Observation`).
  - Target timeout / HTTP `429` / `503` → bounded exponential backoff with jitter, then DLQ.
- **Golden-file & contract tests:** assert transform output matches approved snapshots AND passes `scripts/fhir_precheck.py` (and `validator_cli.jar` in CI).

## 2. Error Handling & Reliability Contract

- **HL7 v2 ACK mapping:**
  - `AA` (Application Accept): persisted & validated.
  - `AE` (Application Error): payload/data/terminology failure — do NOT blindly retry forever; route to DLQ with structured error context.
  - `AR` (Application Reject): transient downstream/system unavailability — safe to retry with backoff.
- **FHIR REST handling:** log `OperationOutcome`, distinguish `4xx` (data/auth bug → DLQ/alert) from `429`/`5xx` (retryable), respect `Retry-After`, and emit `AuditEvent` where required.
- **Never log raw PHI in error logs or metrics:** log message control ID (`MSH-10`), correlation ID, resource type, and error code — not patient names, DOBs, or clinical values.

## 3. Staging Sandbox & Approved Execution (`runbook.md`)

1. **Pre-execution checklist:**
   - [ ] Stage 3 clinical terminology sign-off recorded
   - [ ] Stage 5 authoritative IG validation passed with zero errors
   - [ ] Security/auth review completed (TLS/mTLS, least-privilege OAuth scopes, secrets in vault/env, no PHI in logs)
   - [ ] Synthetic end-to-end test suite passes against staging/sandbox endpoint
2. **Human approval gate:** present the runbook, exact target endpoint, auth scope, rollback plan, and sample `dry-run` output. **Wait for explicit user approval before executing any write against staging or production.**
3. **Production cutover & maintenance:**
   - Start with parallel shadow mode or limited canary (e.g., one lab/clinic/order type) and reconcile counts & clinical values with the receiving team.
   - Monitor: message throughput, error rate (`AE`/`AR`/`4xx`/`5xx`), DLQ depth, unmapped terminology rate, end-to-end latency, and upstream schema/IG version drift.
   - Document rollback procedure (pause consumer, preserve queue offset, replay after fix) and on-call escalation (IT owner + clinical steward).
