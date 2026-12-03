---
name: hie-validation-error-triage
description: Stage 5 of hie-healthcare-integration-eng. Validates generated HL7/FHIR payloads using deterministic validators (offline precheck + HL7 FHIR Validator CLI / $validate), identifies missing fields, terminology mismatches, reference breaks, and clinical semantic errors, and produces a structured fix plan.
---

# Stage 5: Deterministic Validation & Error Triage

Inputs: generated payloads in `integrations/<slug>/`, `profile-selection.md`, `terminology-map.yaml`.
Output: `integrations/<slug>/validation-report.md`.

**Core rule:** Never declare a FHIR payload "valid" by visual inspection. Run deterministic validators and report their exact output.

## Validation Stack (run in order)

### 1. Fast Offline Structural Pre-check (always run first)

- For HL7 v2 inputs/outputs:
  ```bash
  python3 ../scripts/hl7_inspect.py path/to/message.hl7
  ```
- For FHIR JSON resources / Bundles:
  ```bash
  python3 ../scripts/fhir_precheck.py path/to/bundle.json
  # For Indonesia SATUSEHAT / BPJS-K payloads (enforces UTC +00:00, >= 2014-06-03, Encounter/Account/Invoice/ChargeItem rules):
  python3 ../scripts/fhir_precheck.py path/to/bundle.json --satusehat
  ```
  Catches broken JSON, missing FHIR R4 required fields, dangling internal Bundle references, missing `Coding.system`/`code`, `UNVERIFIED` placeholder codes, invalid ISO-8601 timestamps, and SATUSEHAT/BPJS-K temporal or linking defects in milliseconds.

### 2. Authoritative Profile & Terminology Validation (required before sign-off)

Offline pre-checks do NOT validate IG slicing, FHIRPath invariants, extensions, or full ValueSet bindings. Run one of:

- **HL7 Official FHIR Validator CLI** (preferred in CI):
  ```bash
  java -jar validator_cli.jar payload.json -version 4.0.1 \
    -ig hl7.fhir.us.core#6.1.0 \
    -profile http://hl7.org/fhir/us/core/StructureDefinition/us-core-observation-lab \
    -tx https://tx.fhir.org/r4
  ```
  *(Use `-tx n/a` only in air-gapped environments, and note that terminology binding checks were skipped.)*
- **Target FHIR Server `$validate` operation** (best check against target server quirks):
  ```bash
  curl -sS -X POST "$FHIR_BASE/Bundle/\$validate" \
    -H "Content-Type: application/fhir+json" \
    -H "Authorization: Bearer $TOKEN" \
    --data-binary @payload.json
  ```

If neither `validator_cli.jar` nor a `$validate` endpoint is available in this environment, record explicitly in `validation-report.md`: **"Profile & ValueSet validation NOT run (offline precheck only)"** — never pretend it passed.

## Error Triage Rubric

Group every issue from `OperationOutcome` / validator output into 5 buckets and prioritize fixes:

| Bucket | Examples | Fix Owner |
|---|---|---|
| 1. **Missing / Must Support fields** | Missing `Observation.status`, `subject`, `effectiveDateTime`, `Patient.identifier` | Stage 4 transform or Stage 1 source gap |
| 2. **Cardinality & datatype** | String in `valueQuantity.value`, invalid date/timezone, extra `0..1` item | Stage 4 transform |
| 3. **Reference & Bundle integrity** | `urn:uuid` not in `Bundle.entry`, missing `request.method`, relative ref mismatch | Stage 4 transform |
| 4. **Terminology / ValueSet mismatch** | Invalid LOINC/UCUM/HL7 code, wrong `system` URI, deprecated code | Stage 3 `terminology-map.yaml` + SME |
| 5. **Clinical semantic hazard** | Unit mismatch (mg/dL labeled mmol/L), wrong sign/comparator, `preliminary` overwriting `final`, wrong patient link | **BLOCKER** — fix & clinical review |

## Validation Report Format (`validation-report.md`)

1. **Verdict:** `PASS` (zero `fatal`/`error` on authoritative IG validator) / `PRECHECK_ONLY` / `BLOCKED`.
2. **Tools & IG versions run** (exact commands and exit codes).
3. **Issue table:** `Severity | Bucket | Location (JSONPath / HL7 seg) | Message | Root Cause | Concrete Fix`.
4. **Warnings disposition:** explain why each remaining warning is acceptable or how it will be resolved.

Loop back to Stage 3 or Stage 4 until zero `fatal`/`error` findings remain, then re-run validators to prove the fix.
