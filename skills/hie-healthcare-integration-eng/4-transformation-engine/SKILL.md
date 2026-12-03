---
name: hie-transformation-engine
description: Stage 4 of hie-healthcare-integration-eng. Produces declarative source-to-target field mappings and deterministic transformation code (Python, TypeScript, Mirth/NextGen Connect, Liquid/FHIR Converter, or FHIR Mapping Language) with unit tests for HL7 v2, API, or DB to FHIR integrations.
---

# Stage 4: Mapping & Deterministic Transformation Logic

Inputs: `profile-selection.md`, `terminology-map.yaml`, `discovery.md`.
Outputs: `integrations/<slug>/mapping.yaml`, `integrations/<slug>/transforms/` (executable code + unit tests).

**Core rule:** the LLM authors the mapping spec and deterministic code; runtime execution uses **zero LLM calls** on clinical payloads.

## Workflow

1. **Write the declarative mapping spec (`mapping.yaml`) first.**
   - Every target FHIR element maps explicitly to source path(s), transform rule, null/missing behavior, terminology lookup key, and IG cardinality.
   - Review `mapping.yaml` against `profile-selection.md` to confirm zero uncovered `min >= 1` or Must Support fields before writing code.
2. **Choose the smallest fit-for-purpose runtime** (match the user's stack):
   - **Python / TypeScript service:** pure transform module (`transform(raw_input, terminology_map) -> (bundle, warnings)`) with zero hidden network calls so it is trivially testable.
   - **Mirth Connect / NextGen Connect / Rhapsody / Iguana:** clean JS transformer template + channel config notes.
   - **Microsoft FHIR Converter (Liquid) or FHIR Mapping Language (FML):** when the target HIE already runs those engines.
3. **Implement mandatory healthcare edge-case rules:**
   - **HL7 v2 parsing:** use a real parser (or `../scripts/hl7_inspect.py` conventions) honoring `MSH-1`/`MSH-2` delimiters, component/subcomponent splitting (`^`, `&`), repeating fields (`~`), and HL7 escape unescaping (`\F\`, `\S\`, `\R\`, `\E\`, `\T\`, `\.br\`).
   - **Null vs empty in HL7 v2:** empty field means "not provided / do not change"; explicit `""` (two double quotes) means "delete/null existing value". Handle both distinctly.
   - **Timestamps:** convert HL7 DTM (`YYYY[MM[DD[HH[MM[SS[.S+]]]]]][+/-ZZZZ]`) to valid FHIR `date`/`dateTime`/`instant`. Always attach the confirmed source timezone if omitted; never silently treat local hospital time as UTC.
   - **Identifiers & idempotency:** derive deterministic `fullUrl` (`urn:uuid:...` via UUIDv5 over `source_system + resource_type + natural_key`) or conditional `PUT`/create so replaying the same message updates instead of creating duplicate patients or observations.
   - **Result lifecycle & safety:**
     - Map `OBX-11` cleanly (`P`→`preliminary`, `F`→`final`, `C`→`corrected`, `D`/`W`→`entered-in-error`). Never allow a stale `preliminary` message to overwrite a `final`/`corrected` result.
     - Preserve `OBX-5` type accurately (`NM`→`valueQuantity` with UCUM, `ST`/`TX`/`FT`→`valueString`, `CE`/`CWE`→`valueCodeableConcept`, `ED`→`DocumentReference`/attachment) — do not coerce non-numeric strings like `<0.5` into invalid floats (use `Quantity.comparator = "<"` + `value = 0.5`).
     - Attach trailing `NTE` segments to the exact preceding `OBR` or `OBX` (`note`), not blindly to the whole report.
     - Preserve `OBX-7` reference ranges (`referenceRange`) and `OBX-8` abnormal flags (`interpretation`).
   - **Patient merge (`ADT^A40`) & unknown fields:** handle `MRG` segment explicitly (`Patient.link` / target merge API); log unmapped `Z`-segments cleanly without crashing.
4. **Write deterministic unit tests** alongside the transform covering: happy path, missing optional fields, `<`/`>` comparator values, corrected/cancelled results, repeating `OBX`+`NTE`, timezone conversion, and unmapped local codes.

## Done When

- `mapping.yaml` covers all required/MS elements in `profile-selection.md`.
- Transform code is pure, deterministic, runs cleanly on synthetic fixtures, and all unit tests pass.
- Generated output is handed straight to Stage 5 (`5-validation-error-triage`) for deterministic validation.
