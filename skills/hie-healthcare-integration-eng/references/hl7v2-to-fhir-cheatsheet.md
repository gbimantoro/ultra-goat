# HL7 v2 to FHIR R4 Mapping Cheatsheet

Reference for Stages 2 & 4 (aligned with HL7 `v2-to-fhir` IG). Always confirm against your target IG's profiles and local conventions.

## Common HL7 v2 Messages → FHIR R4 Resources

| Message^Trigger | Clinical Event | Primary FHIR R4 Resources |
|---|---|---|
| `ADT^A01` / `A04` / `A08` | Admit / Register / Update | `Patient`, `Encounter`, `Organization`, `Practitioner`, `Coverage`, `AllergyIntolerance`, `Condition` |
| `ADT^A03` | Discharge | `Encounter` (`status=finished`, `period.end`, `hospitalization.dischargeDisposition`) |
| `ADT^A40` | Patient Merge | `Patient.link` (`type=replaced-by`) or target server `$merge` |
| `ORM^O01` / `OML^O21` | Lab / General Order | `ServiceRequest`, `Patient`, `Encounter`, `Specimen`, `Practitioner`, `Task` |
| `ORU^R01` | Lab / Diagnostic Result | `DiagnosticReport`, `Observation`, `Specimen`, `ServiceRequest` (`basedOn`), `DocumentReference` |
| `MDM^T02` | Document Notification | `DocumentReference`, `Patient`, `Encounter`, `Practitioner` |
| `RDE^O11` / `RAS^O17` | Medication Order / Admin | `MedicationRequest`, `MedicationAdministration`, `Medication` |
| `SIU^S12` / `S15` | Schedule / Cancel Appt | `Appointment`, `Patient`, `Practitioner`, `Location` |

## Key Segments & High-Frequency Fields

| Segment | Field | HL7 Meaning | FHIR R4 Target |
|---|---|---|---|
| `MSH` | `MSH-3/4/5/6` | Sending/Receiving App & Facility | `MessageHeader.source/destination` or `Provenance` |
| `MSH` | `MSH-7` | Message Date/Time | `MessageHeader` / `Bundle.timestamp` |
| `MSH` | `MSH-9` | Message Type^Trigger | Routing / `MessageHeader.eventCoding` |
| `MSH` | `MSH-10` | Message Control ID | `Bundle.identifier` / idempotency key |
| `PID` | `PID-3` | Patient Identifier List (repeating) | `Patient.identifier[]` (map assigning authority `PID-3.4` to URI) |
| `PID` | `PID-5` | Patient Name (`Family^Given^Middle`) | `Patient.name[]` |
| `PID` | `PID-7` | Date of Birth | `Patient.birthDate` (`YYYY-MM-DD`) |
| `PID` | `PID-8` | Administrative Sex (Table `0001`) | `Patient.gender` (`M`→`male`, `F`→`female`, `O`→`other`, `U`→`unknown`) |
| `PV1` | `PV1-2` | Patient Class (Table `0004`) | `Encounter.class` (`I`→`IMP`, `O`→`AMB`, `E`→`EMER`) |
| `PV1` | `PV1-19` | Visit Number | `Encounter.identifier` |
| `PV1` | `PV1-44/45` | Admit / Discharge DateTime | `Encounter.period.start` / `.end` |
| `ORC` | `ORC-2/3` | Placer / Filler Order Number | `ServiceRequest.identifier` / `requisition` |
| `OBR` | `OBR-4` | Universal Service Identifier | `DiagnosticReport.code` (LOINC/local dual coding) |
| `OBR` | `OBR-7/22` | Observation / Result Change Time | `DiagnosticReport.effectiveDateTime` / `issued` |
| `OBR` | `OBR-25` | Result Status (Table `0123`) | `DiagnosticReport.status` (`P`→`preliminary`, `F`→`final`, `C`→`corrected`, `X`→`cancelled`) |
| `OBX` | `OBX-2` | Value Type (`NM`, `ST`, `CWE`, `ED`) | Chooses `Observation.value[x]` |
| `OBX` | `OBX-3` | Observation Identifier | `Observation.code` (LOINC + local dual coding) |
| `OBX` | `OBX-5` | Observation Value | `valueQuantity` / `valueString` / `valueCodeableConcept` |
| `OBX` | `OBX-6` | Units | `valueQuantity.unit` + UCUM `valueQuantity.code` |
| `OBX` | `OBX-7/8` | Reference Range / Abnormal Flags | `Observation.referenceRange` / `interpretation` (Table `0078`) |
| `OBX` | `OBX-11` | Observation Result Status (`0085`) | `Observation.status` (`P`→`preliminary`, `F`→`final`, `C`→`corrected`, `D`/`W`→`entered-in-error`) |
| `NTE` | `NTE-3` | Comment | `.note[].text` on the immediately preceding `OBR`/`OBX`/`PID` |
| `SPM` | `SPM-2/4` | Specimen ID / Type | `Specimen.identifier` / `Specimen.type` (SNOMED CT) |

## Classic Pitfalls

1. **MSH field numbering:** `MSH-1` IS the field separator `|`, and `MSH-2` is `^~\&`. Every other segment starts at field 1 after the first `|`. Always use a parser (`scripts/hl7_inspect.py`), never raw `split("|")[n]` from memory.
2. **Numeric comparators in `OBX-5`:** labs frequently send `<0.5` or `>=100` even when `OBX-2=NM` or `SN`. Parse into `Quantity.comparator` + `Quantity.value`, never crash on `float()`.
3. **Timezone ambiguity:** HL7 timestamps without offset (`20261203143000`) are usually hospital local time, NOT UTC. Confirm the facility timezone in Stage 1.
4. **Delete semantics:** `""` in an HL7 field explicitly means "clear existing value"; an empty field means "unchanged".
5. **Status regression:** out-of-order queues can deliver an older `P` (`preliminary`) after `F`/`C`. Guard updates using result timestamp + status precedence.
