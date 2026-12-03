---
name: hie-terminology-mapping
description: Stage 3 of hie-healthcare-integration-eng. Maps local hospital/lab codes and HL7 v2 coded tables to standard clinical terminologies (LOINC, SNOMED CT, ICD-10/11, RxNorm/KFA, UCUM, HL7 v2/FHIR value sets) using verified terminology lookups, dual coding, and ConceptMaps with mandatory clinical SME sign-off.
---

# Stage 3: Clinical Terminology Mapping

Inputs: `discovery.md`, `profile-selection.md`. Output: `integrations/<slug>/terminology-map.yaml` (and optional FHIR `ConceptMap` JSON).

**Hard rule:** NEVER invent or rely on memory for a clinical code (LOINC, SNOMED CT, ICD-10, RxNorm, UCUM). A wrong LOINC code (e.g., serum vs urine, mass vs molar concentration) is a patient-safety defect.

## Standard Code Systems

| Domain | Standard System | Canonical FHIR `system` URI |
|---|---|---|
| Lab tests, vitals, clinical observations | LOINC | `http://loinc.org` |
| Clinical findings, body sites, specimens, procedures | SNOMED CT | `http://snomed.info/sct` |
| Diagnoses | ICD-10 / ICD-10-CM / ICD-11 | `http://hl7.org/fhir/sid/icd-10` (or `-cm` / `http://id.who.int/icd/release/11/mms`) |
| Units of measure | UCUM | `http://unitsofmeasure.org` |
| Medications | RxNorm (US) / local national (e.g. KFA ID, dm+d UK) | `http://www.nlm.nih.gov/research/umls/rxnorm` (or IG-mandated URI) |
| Billing procedures & services (Indonesia SATUSEHAT) | KPTL (mapped from ICD-9-CM v2.0) | See [7-satusehat-indonesia](../7-satusehat-indonesia/SKILL.md) (`Standar Terminologi v12.0`, `ICD-IM`, `LOINC X099080+`, `KFA`) |
| HL7 v2 / FHIR administrative & status tables | HL7 Terminology (THO) | `http://terminology.hl7.org/CodeSystem/...` |

## Workflow

1. **Inventory all coded fields** from `discovery.md` and `profile-selection.md`:
   - Structural/administrative tables (HL7 v2 `0001` sex, `0004` patient class, `0078` abnormal interpretation, `0085` obs result status, `0123` report status).
   - Clinical local catalogs (lab test catalog, specimen types, units, diagnosis/procedure lists, medication formulary).
2. **Verify every target code deterministically:**
   - Query a FHIR Terminology Server (`$lookup`, `$validate-code`, `$expand`, `$translate` on tx.fhir.org, Snowstorm, Ontoserver, or national terminology server) OR validate against an official local file/API (LOINC CSV, SNOMED RF2, UMLS, UCUM table).
   - For LOINC lab mappings, check all 6 axes before matching: **Component, Property (MCnc vs SCnc), Time, System (Ser/Plas vs Urine vs Bld), Scale (Qn vs Ord vs Nom), Method**. Mismatching `MCnc` (mg/dL) with `SCnc` (mmol/L) or specimen type is invalid.
   - If no live terminology lookup or authoritative catalog is available, mark the entry `status: UNVERIFIED` and `review_required: true`. Never mark an unverified code as production-ready.
3. **Preserve clinical fidelity with dual coding:**
   - Emit both the standardized `Coding` AND the original local `Coding` (with a scoped local system URI like `https://hospital.example.org/CodeSystem/lis-tests`) plus `CodeableConcept.text` set to the original human display string.
   - Record equivalence per FHIR `ConceptMap` (`equivalent`, `wider`, `narrower`, `inexact`, `unmatched`) and note any unit conversion factor required alongside UCUM code normalization (e.g. `mg/dL` vs `mmol/L`, `%` vs `1`).
4. **Define unmapped-code runtime behavior:**
   - Decide per field: pass through local coding only (if binding is `extensible`/`preferred`), route to quarantine/DLQ + alert terminology steward (if binding is `required` or clinically critical), or reject with `AE` / HTTP `422`. Never silently substitute a default code.

## Mapping Table Schema (`terminology-map.yaml`)

```yaml
- field: OBX-3 -> Observation.code
  source_system: https://lis.example.org/codes/tests
  source_code: "GLU_F"
  source_display: "Fasting Glucose (Serum)"
  source_unit: "mg/dL"
  target_system: http://loinc.org
  target_code: "1558-6"
  target_display: "Fasting glucose [Mass/volume] in Serum or Plasma"
  target_ucum: "mg/dL"
  equivalence: equivalent
  verification: "tx.fhir.org $lookup 2026-12-03" # or UNVERIFIED
  clinical_signoff: pending # approved_by: <name, date>
```

## Mandatory Human Checkpoint

Present all `UNVERIFIED`, `wider`, `narrower`, `inexact`, and `unmatched` mappings to a clinical SME / lab director for explicit sign-off before production deployment.
