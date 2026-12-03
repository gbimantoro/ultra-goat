---
name: satusehat-standar-terminologi
description: Panduan Standar Terminologi SATUSEHAT (v12.0) yang memetakan elemen FHIR resource ke sistem terminologi resmi (ICD, LOINC, SNOMED-CT, KPTL, KFA). Gunakan saat memeriksa versi standar terminologi, path FHIR yang memiliki aturan terminologi, atau mencari tautan dokumen Standar Terminologi SATUSEHAT.
file_names:
    - SKILL.md
---
# SATUSEHAT Standar Terminologi

Dokumen Standar Terminologi SATUSEHAT menentukan daftar kode dan sistem terminologi yang wajib digunakan pada setiap elemen FHIR resource di SATUSEHAT.

## Kapan Digunakan

- Menentukan versi terbaru Standar Terminologi SATUSEHAT dan riwayat perubahannya.
- Mengecek elemen/path FHIR resource yang memiliki ketentuan terminologi terbaru (mis. `Encounter`, `Condition`, `Observation`, `Procedure`, `ServiceRequest`, `BodyStructure`, `BiologicallyDerivedProduct`, `DocumentReference`).
- Mengambil tautan resmi dokumen Standar Terminologi SATUSEHAT.

## Versi dan Cakupan Terbaru (v12.0 - 31 Oktober 2026)

1. **Penambahan Resource:** `BodyStructure` (`location`, `locationQualifier`).
2. **Pembaruan Path Terminologi Utama:**
   - `Encounter`: `serviceType`, `reasonCode`, `hospitalization.dischargeDisposition`, `location.extension.serviceClass.value`.
   - `Condition` & `Procedure`: `code`, `category`, `performer.function`.
   - `Observation` & `DiagnosticReport`: `code`, `valueCodeableConcept`, `component.code`, `interpretation`.
   - `ServiceRequest`, `Composition`, `QuestionnaireResponse`, `DocumentReference`, `Task`, `Patient`, `Location`, `BiologicallyDerivedProduct`.

## Tautan Dokumen Resmi

- Halaman Playbook: `https://satusehat.kemkes.go.id/platform/docs/id/terminology/standar-terminologi/`
- Unduhan Langsung v12.0: `https://drive.google.com/u/0/uc?id=1r_fHBmTYkqbaE3_g20RMcVztWHSsRHgP&export=download`
- Arsip Versi (V 2.1, V 2.2, V 2.3): `https://s.kemkes.go.id/docStandarTerminologiSATUSEHAT`
