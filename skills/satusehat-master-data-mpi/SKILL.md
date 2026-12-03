---
name: satusehat-master-data-mpi
description: Panduan Master Patient Index (MPI) SATUSEHAT untuk mendapatkan, membuat, dan memperbarui IHS Number pasien (pasien dengan NIK, bayi baru lahir, dan pasien tanpa NIK) melalui ReST API FHIR Patient dan RelatedPerson. Gunakan saat mengintegrasikan pencarian/registrasi pasien atau validasi Dukcapil di SATUSEHAT.
file_names:
    - SKILL.md
---
# SATUSEHAT Master Data - Master Patient Index (MPI)

MPI adalah *single-source-of-truth* data demografi pasien nasional di SATUSEHAT yang menerbitkan **IHS Number** (`{patient-ihs-number}`) untuk resource `Patient`.

## Kapan Digunakan

- Mencari atau mendaftarkan pasien dengan NIK, bayi baru lahir (menggunakan NIK Ibu), atau pasien tanpa NIK di SATUSEHAT.
- Menyusun request `GET`, `POST`, atau `PATCH` pada endpoint `/fhir-r4/v1/Patient` dan `RelatedPerson`.

## Skenario dan Persyaratan Data Minimum

1. **Pasien dengan NIK:**
   - Field wajib: `identifier` (`https://fhir.kemkes.go.id/id/nik`), `name`, `birthDate` (`YYYY-MM-DD`), `gender` (`male`/`female`), `address` dan `address-extension` (kode wilayah Kemendagri: `province`, `city`, `district`, `village`, `rt`, `rw`).
   - Alur: `GET /Patient` (cari by NIK/IHS) -> jika belum ada, `POST /Patient` (diverifikasi Dukcapil) -> terima IHS Number. Pembaruan sebagian menggunakan `PATCH /Patient/{id}` (JSON Patch `replace`).
2. **Pasien Bayi Baru Lahir:**
   - Field wajib: `identifier` (`nik` dan `nik-ibu`), `name` (atau `Bayi Ny. [Nama ibu]`), `birthDate`, `gender`, `multipleBirthInteger` (`0` tunggal; `1`, `2`, dst. kembar), `address` orang tua.
   - Alur: `GET` atau `POST` data Ibu untuk dapat IHS Ibu -> `POST` pasien bayi -> `POST RelatedPerson` (relasi `MTH`) dan `PUT` link ke record Ibu.
3. **Pasien Tanpa NIK (mis. WNA):**
   - Pencarian menggunakan `name` (min. 3 karakter), `birthdate` (`YYYY-MM-DD`), dan `gender` (`male`/`female`). Response mengembalikan IHS Number dengan alamat termasking.

## Endpoint ReST API MPI

- **Base URL Auth:** Sandbox `https://api-satusehat-stg.dto.kemkes.go.id/oauth2/v1` | Production `https://api-satusehat.kemkes.go.id/oauth2/v1`
- **Base URL FHIR:** Sandbox `https://api-satusehat-stg.dto.kemkes.go.id/fhir-r4/v1` | Production `https://api-satusehat.kemkes.go.id/fhir-r4/v1`
- **Akses Token:** `POST /oauth2/v1/accesstoken?grant_type=client_credentials` (`client_id`, `client_secret`, `x-www-form-urlencoded`).
- **Cari Patient:** `GET /fhir-r4/v1/Patient?identifier=https://fhir.kemkes.go.id/id/nik|{nik}` atau `?identifier=https://fhir.kemkes.go.id/id/nik-ibu|{nik-ibu}` atau `?name=...&birthdate=...&gender=...`
- **Detail / Tambah / Ubah:** `GET /Patient/{id}`, `POST /Patient`, `PATCH /Patient/{id}`.
