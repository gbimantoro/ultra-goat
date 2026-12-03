---
name: hie-satusehat-indonesia
description: Stage 7 / Indonesia national HIE overlay for hie-healthcare-integration-eng. Complete SATUSEHAT Kemenkes RI integration guide covering SSP onboarding, OAuth2, Master Data (MPI/IHS Number, MSI, KFA v1–v3), Standar Terminologi v12.0 (ICD-10/9-CM/O/MM/PM/IM, LOINC + X099080+, SNOMED-CT MLDS, KPTL), DICOM Router radiology, Patient KYC (RSA+AES), SSRME (CHLink/SHLink), and BPJS Kesehatan JKN "No RME, No Klaim" (Playbook v2.0). Use whenever integrating SIMRS, SIMPUS, LIS, PACS, or healthtech systems with SATUSEHAT or BPJS Kesehatan in Indonesia.
---

# SATUSEHAT Indonesia Integration Overlay (`hie-satusehat-indonesia`)

Applies Indonesia's **SATUSEHAT Kemenkes RI** and **BPJS Kesehatan (JKN)** rules across Stages 1–6 of `hie-healthcare-integration-eng`. Links directly to the 13 domain-specific `satusehat-*` skills in this repo for full endpoint parameters and official Kemenkes spreadsheets.

## 1. Environments, Auth & Onboarding

Detail: [satusehat-panduan-registrasi](../../satusehat-panduan-registrasi/SKILL.md)

| Service | Sandbox (`stg`) | Production |
|---|---|---|
| OAuth2 Auth | `https://api-satusehat-stg.dto.kemkes.go.id/oauth2/v1` | `https://api-satusehat.kemkes.go.id/oauth2/v1` |
| FHIR R4 | `https://api-satusehat-stg.dto.kemkes.go.id/fhir-r4/v1` | `https://api-satusehat.kemkes.go.id/fhir-r4/v1` |
| Master Data (MSI) | `https://api-satusehat-stg.dto.kemkes.go.id/masterdata` | `https://api-satusehat.kemkes.go.id/masterdata` |
| KFA v1 / v2 / v3 | `https://api-satusehat-stg.dto.kemkes.go.id/kfa` (`-v2`, `-v3`) | `https://api-satusehat.kemkes.go.id/kfa` (`-v2`, `-v3`) |
| KYC | `https://api-satusehat-stg.dto.kemkes.go.id/kyc/v1` | `https://api-satusehat.kemkes.go.id/kyc/v1` |
| SSRME | `https://api-satusehat-stg.dto.kemkes.go.id/ssrme/v2/ntl` | `https://api-satusehat.kemkes.go.id/ssrme/v2/ntl` |
| DICOM Router | `https://api-satusehat-stg.dto.kemkes.go.id/dicom-router` | `https://api-satusehat.kemkes.go.id/dicom-router` |

- **Auth:** `POST /oauth2/v1/accesstoken?grant_type=client_credentials` (`x-www-form-urlencoded` with `client_id` & `client_secret`, backend server-to-server only; Bearer token `expires_in = 3599s`, refresh proactively).
- **Onboarding prerequisites:** PSE Kominfo registration, SNOMED CT MLDS Affiliate License approval number, Sandbox proof (`Encounter` + `Condition` returning `200`/`201` + screen recording emailed to `onboarding.satusehat@dto.kemkes.go.id`), SSP institution registration, and Fasyankes update in DFO / REGFASYANKES / RS Online using a **unique 1-email-per-fasyankes** integration email (never pick `Lain-lain` for RME system name).

## 2. Master Data & Identity Resolution

- **Patient / MPI (IHS Number):** [satusehat-master-data-mpi](../../satusehat-master-data-mpi/SKILL.md)
  - Standard NIK: `GET /Patient?identifier=https://fhir.kemkes.go.id/id/nik|{nik}` → if missing, `POST /Patient` (requires Kemendagri `address-extension`: `province`, `city`, `district`, `village`, `rt`, `rw`) verified by Dukcapil.
  - Newborn: `nik-ibu` + `multipleBirthInteger` + `RelatedPerson` (`MTH`) linked to mother's IHS Number.
  - Non-NIK (WNA): lookup by `name` (≥3 chars) + `birthdate` + `gender`.
- **Facility / MSI:** [satusehat-master-data-msi](../../satusehat-master-data-msi/SKILL.md) — `GET /masterdata/v1/mastersaranaindex/mastersarana` (`jenis_sarana`: `104` RS, `103` Klinik, `102` Puskesmas, `101` Praktek Mandiri) for 10-digit `kode_satusehat`.
- **Pharmacy & Medical Devices / KFA:** [satusehat-master-data-kfa](../../satusehat-master-data-kfa/SKILL.md) — v1 JKN pricing (`/kfa/farmalkes-price-jkn`), v2 pharmacy detail/search (`/kfa-v2/products`, PAV `92xxxxxx`/`82xxxxxx`, PAK `94xxxxxx`/`84xxxxxx`), v3 alkes (`/kfa-v3/alkes/products` & `/template`).
- **Practitioners:** verify `Practitioner`/`PractitionerRole` have active STR & SIP registered in **SATUSEHAT SDMK** tied to the facility `Organization`.

## 3. Mandatory Terminologies (Standar Terminologi v12.0)

Master index: [satusehat-standar-terminologi](../../satusehat-standar-terminologi/SKILL.md)

| Clinical Domain | SATUSEHAT Standard | Skill Reference |
|---|---|---|
| Diagnosis (`Condition`), cancer, maternal/perinatal, iDRG | **ICD-10**, **ICD-O** (Topography + Morphology), **ICD-MM/PM**, **ICD-IM (2026)** | [satusehat-terminologi-icd](../../satusehat-terminologi-icd/SKILL.md) |
| Clinical procedures (`Procedure`) | **ICD-9-CM** / **ICD-9-CM IM** | [satusehat-terminologi-icd](../../satusehat-terminologi-icd/SKILL.md) |
| Billing procedures & services (`ChargeItem`) | **KPTL** (with ICD-9-CM → KPTL v2.0 mapping) | [satusehat-terminologi-kptl](../../satusehat-terminologi-kptl/SKILL.md) |
| Lab, Radiology, Nuclear Medicine, Clinical Docs (`Observation`, `ServiceRequest`, `DiagnosticReport`, `DocumentReference`) | **LOINC** (LCN recommended; Kemenkes temporary codes `X099080`+ when absent in LOINC) | [satusehat-terminologi-loinc](../../satusehat-terminologi-loinc/SKILL.md) |
| Chief complaints, clinical findings, body sites, consciousness, prognosis | **SNOMED-CT** (free Affiliate License via MLDS Indonesia) | [satusehat-terminologi-snomed-ct](../../satusehat-terminologi-snomed-ct/SKILL.md) |
| Drugs & medical devices (`Medication`, `MedicationRequest`, `Device`, `ChargeItem`) | **KFA** + **UCUM** units (`http://unitsofmeasure.org`) | [satusehat-master-data-kfa](../../satusehat-master-data-kfa/SKILL.md) |

## 4. National Subsystems & Modules

### A. Radiology / DICOM Router
Detail: [satusehat-dicom](../../satusehat-dicom/SKILL.md)
- Flow: SIMRS creates `Accession Number` & `POST ServiceRequest` → Modality/PACS emits `C-STORE` (port `11112`) → **SATUSEHAT DICOM Router** (Docker recommended; Windows installer requires free ports `8080` & `11112`) verifies `ServiceRequest`, uploads `.DCM` to DICOM Store (Wado URL), and `POST ImagingStudy` → SIMRS sends `Observation` & `DiagnosticReport` referencing `ImagingStudy.id`.
- Critical invariant: DICOM `Accession Number` MUST exactly match `ServiceRequest.identifier`.

### B. Patient Profile Verification (KYC)
Detail: [satusehat-kyc](../../satusehat-kyc/SKILL.md)
- `/kyc/v1/generate-url` uses hybrid **RSA + AES** encryption with `Content-Type: text/plain` and exact PEM framing (`-----BEGIN ENCRYPTED MESSAGE-----\r\n...-----END ENCRYPTED MESSAGE-----`) to return the iFrame validation URL.
- `/kyc/v1/challenge-code` (`application/json`) triggers a 6-digit verification code in SATUSEHAT Mobile (5-minute TTL) using exact Dukcapil NIK + full name.

### C. Cross-Facility National RME Viewer (SSRME V2.0/V2.1)
Detail: [satusehat-ssrme](../../satusehat-ssrme/SKILL.md)
- Requires real-time SATUSEHAT submission, active KYC, and doctor's active SIP in SDMK.
- Sequence (backend-only): `POST /ssrme/v2/ntl/chl` (normal 6-char 24h SSM patient consent code OR `type_medical_summary: "EMERGENCY"` with guardian details) → `POST /ssrme/v2/ntl/shl` returning time-limited `shlinkUrl`. Never call SHLink before CHLink consent completes; never log `access_token` or expose `client_secret` in the browser.

### D. BPJS Kesehatan (JKN) — "No RME, No Klaim" (Playbook v2.0)
Detail: [satusehat-klaim-bpjs](../../satusehat-klaim-bpjs/SKILL.md)
Execute in strict order:
1. `GET Coverage` (`patient` IHS Number + `https://sys-ids.kemkes.go.id/insurance-subscriber/{{Org_BPJS}}`).
2. `CoverageEligibilityRequest` + `QuestionnaireResponse` (`https://fhir.kemkes.go.id/Questionnaire/Q0006`) → `CoverageEligibilityResponse` yielding **Nomor SEP** (`http://sys-ids.kemkes.go.id/jkn-claim-number`).
3. `POST Encounter` (`IMP`/`AMB`, DPJP `participant`, `length` in UCUM `d`/`h`/`min`, ICU `location.period`).
4. `POST Account` (linked to `Patient` + BPJS `Coverage`) **AND mandatory `PATCH Encounter`** to link `Encounter.account`.
5. Clinical resume & INA-CBG variables (`Condition` with primary `rank=1` & secondary `rank>=2`, `ClinicalImpression`, `Observation` incl. birth weight/ADL/BP/GPA/lab, `Procedure` ICD-9-CM incl. ventilator, `DiagnosticReport`, `MedicationRequest`/`Administration`, `DocumentReference` e.g. LOINC `11504-8` Operation Note).
6. `POST ChargeItem` (`status="billable"`, coded with **KPTL** or **KFA**, `quantity`, `unitPrice`/`totalPrice` extensions, `performer`, linked to `Patient` & `Encounter`).
7. Update `Encounter` to `status="finished"` with `period.end` and `hospitalization.dischargeDisposition`, then `POST Invoice` summarizing all `ChargeItem` line items.
8. Trigger E-Klaim (validates RME in SATUSEHAT by `Encounter ID`) + **SATUSEHAT ISDK** X.509/JSON Signature (`Provenance`) → `Claim` / `Bundle` → `ClaimResponse` (webhook; excess patient cost in `copay`).

## 5. SATUSEHAT Hard Rules & Deterministic Precheck

Before sending any payload to SATUSEHAT Sandbox or Production, run:

```bash
python3 ../scripts/fhir_precheck.py path/to/payload.json --satusehat
```

Enforces these SATUSEHAT-specific invariants in addition to base FHIR R4 checks:
1. **Strict UTC (`+00:00` / `Z`) timestamps:** convert WIB (`-7h`), WITA (`-8h`), WIT (`-9h`) to UTC; reject local `+07:00`/`+08:00`/`+09:00` offsets.
2. **Minimum submission date:** no clinical date/timestamp earlier than **`2014-06-03`** (excluding `Patient.birthDate`).
3. **BPJS/Invoice readiness:** when an `Invoice` is paired with an `Encounter`, verify `Encounter.status == "finished"`, `Encounter.account` is linked (catches missed `PATCH Encounter`), and every clinical/billing timestamp lies inside `Encounter.period.start..end`.
4. **ChargeItem completeness:** verify `status == "billable"`, `context` (`Encounter`), and KPTL/KFA coding.
5. **Cross-audit before E-Klaim:** every diagnosis (`Condition`) must have objective clinical backing (`Observation`/`DiagnosticReport`/`Procedure`), and zero orphan `Procedure`/`ChargeItem` records may exist without `Condition`/`Encounter` references.
