---
name: hie-standards-profiles
description: Stage 2 of hie-healthcare-integration-eng. Identifies the exact HL7 v2 message/trigger events, FHIR R4/R4B/R5 resources, Implementation Guides (IGs), profiles, Must Support elements, identifier systems, and Bundle patterns needed for a healthcare integration.
---

# Stage 2: Standards, Resources & FHIR Profile Selection

Inputs: `requirements.md`, `discovery.md`. Output: `integrations/<slug>/profile-selection.md`.
Reference: [../references/hl7v2-to-fhir-cheatsheet.md](../references/hl7v2-to-fhir-cheatsheet.md).

## Workflow

1. **Pin versions explicitly.** Never mix FHIR versions or guess IG versions. Record:
   - Source standard & version (e.g. HL7 v2.5.1, v2.3.1, proprietary REST v2, PostgreSQL schema)
   - Target FHIR version (`R4 4.0.1` default unless target requires `R4B` or `R5`)
   - Exact Implementation Guide package ID and version (e.g. `hl7.fhir.us.core#6.1.0`, `hl7.fhir.uv.ips#1.1.0`, SATUSEHAT Kemenkes R4 profiles, `hl7.fhir.uv.v2mappings`).
2. **Map workflows to standard messages & FHIR resources:**
   - **Patient demographics / ADT** (`ADT^A01/A04/A08/A40`) → `Patient`, `Encounter`, `Coverage`, `RelatedPerson`, `AllergyIntolerance`, `Condition`.
   - **Lab / diagnostic orders** (`ORM^O01`, `OML^O21`) → `ServiceRequest`, `Specimen`, `Task`, `Practitioner`/`PractitionerRole`, `Organization`.
   - **Lab / diagnostic results** (`ORU^R01`) → `DiagnosticReport`, `Observation` (one per `OBX` or panel + `hasMember`), `Specimen`, `ServiceRequest` (`basedOn`), `DocumentReference` (for embedded PDFs/reports).
   - **Clinical documents / notes** (`MDM^T02`, C-CDA) → `DocumentReference` or `Composition` (FHIR Document `Bundle`).
   - **Medications / pharmacy** (`RDE^O11`, `RAS^O17`) → `MedicationRequest`, `MedicationDispense`, `MedicationAdministration`.
   - **Scheduling** (`SIU^S12/S15`) → `Appointment`, `Slot`, `Schedule`.
3. **Define the exchange pattern (Bundle vs REST):**
   - `Bundle.type = transaction` (atomic create/update with conditional creates `ifNoneExist` and `urn:uuid:` internal refs) vs `message` (`MessageHeader` + referenced resources) vs individual REST `POST`/`PUT` calls.
   - Define **identity & matching strategy** for each entity: canonical `identifier.system` URIs (hospital MRN, national ID, lab accession number, clinician license/NPI) and whether target uses conditional references, `$match`, or deterministic server IDs.
4. **Extract Profile Constraints (`profile-selection.md`):**
   - For each target resource/profile, list:
     - Profile canonical URL (`meta.profile`)
     - Required elements (`min >= 1`) and Must Support (`MS`) elements
     - Required ValueSet bindings (`required` vs `extensible` vs `preferred`)
     - Required extensions (e.g. US Core race/ethnicity, SATUSEHAT administrative codes, original text)
     - Elements in source that have no standard FHIR field (decide: standard extension, custom extension, or intentionally excluded — document why).

## Done When

`profile-selection.md` pins exact standard/IG versions, lists every target resource + profile URL + `Bundle`/REST exchange pattern, defines canonical identifier systems, and accounts for every required and Must Support element against `discovery.md`.
