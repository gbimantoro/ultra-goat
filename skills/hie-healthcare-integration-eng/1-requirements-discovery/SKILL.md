---
name: hie-requirements-discovery
description: Stage 1 of hie-healthcare-integration-eng. Turns natural-language healthcare integration requirements into a formal spec and analyzes existing API docs (OpenAPI/Postman), database schemas, and sample HL7 v2 / CDA / FHIR payloads. Use when starting a new HMS, EHR, lab, diagnostic, or national HIE integration.
---

# Stage 1: Requirements & System Discovery

Outputs: `integrations/<slug>/requirements.md` and `integrations/<slug>/discovery.md`.

## Workflow

1. **Check PHI safety first.** Read [../references/security-compliance-gates.md](../references/security-compliance-gates.md). If samples contain real PHI, ask for synthetic/de-identified samples before continuing.
2. **Translate natural-language requirements into an Integration Spec (`requirements.md`):**
   - **Use case & clinical workflow:** actors (e.g. Hospital HMS, External LIS, Diagnostic Center, National HIE), direction (`source -> target`, bidirectional), trigger events (admission, lab order, result release, cancellation, amendment, patient merge).
   - **Jurisdiction & compliance:** HIPAA/US Core, Indonesia SATUSEHAT/UU PDP, India ABDM, UK NHS, EU/IPS, or private HIE.
   - **Transport & auth:** MLLP (over TLS/VPN), HTTPS REST (SMART on FHIR / OAuth2 client credentials / mTLS / API key), SFTP, message broker, or IHE XDS/XCA.
   - **Delivery semantics:** sync vs async, ACK/NACK expectations, idempotency key, ordering guarantees (e.g. `ADT` before `ORU`, `final` never overwritten by stale `preliminary`), retry/backoff, and Dead-Letter Queue (DLQ) owner.
   - **SLAs & volumes:** peak messages/min, max latency, batch vs real-time, downtime replay expectations.
3. **Analyze existing technical artifacts (`discovery.md`):**
   - **HL7 v2 samples:** NEVER read pipe-delimited fields by eye. Run:
     ```bash
     python3 ../scripts/hl7_inspect.py path/to/sample.hl7 --json
     ```
     Record message types (`MSH-9`), HL7 versions (`MSH-12`), encoding quirks, repeating segments (`OBX`, `NTE`, `PID-3`), custom `Z`-segments, and local code systems.
   - **API docs (OpenAPI/Swagger/Postman/PDF):** extract base URLs, auth flows, pagination, rate limits, idempotency headers, error schemas, and exact JSON request/response fields.
   - **Database schemas (DDL/ERD/views):** extract primary/foreign keys, soft-delete/audit columns, timezone storage (UTC vs local naive timestamps), nullable fields, and lookup tables for local codes.
   - **Existing FHIR payloads:** run `python3 ../scripts/fhir_precheck.py path/to/sample.json` to inspect structure and baseline issues.
4. **Build the Source Field Inventory & Gap List:**
   - Table of `Source System | Location (segment.field / table.col / jsonpath) | Data Type | Nullable | Example (synthetic) | PHI? | Notes`.
   - List every ambiguity, undocumented code table, timezone assumption, or missing identifier (MRN, national ID, accession number, ordering clinician ID) as numbered questions for the source/target IT and clinical teams.

## Human Checkpoint

Do not move to Stage 2 until the user confirms:
- Clinical workflow scope & trigger events
- Transport, auth, and compliance jurisdiction
- Answers to blocking discovery gaps (especially patient matching identifiers and timestamp timezone).
