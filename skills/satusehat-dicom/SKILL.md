---
name: satusehat-dicom
description: Panduan arsitektur, alur kerja DICOM Router, hierarki pencitraan, dan instalasi Docker/Windows Binary untuk integrasi radiologi ke SATUSEHAT. Gunakan saat merancang, menginstal, atau mendiagnosis integrasi PACS/Modality/MWL dengan SATUSEHAT DICOM Store dan resource FHIR ServiceRequest serta ImagingStudy.
file_names:
    - SKILL.md
---
# SATUSEHAT Sistem DICOM

Panduan integrasi pencitraan medis (radiologi) ke SATUSEHAT menggunakan standar DICOM (`.DCM`) dan SATUSEHAT DICOM Router.

## Kapan Digunakan

- Merancang alur integrasi SIMRS/SIMPUS, Modality, MWL, PACS, dan DICOM Router ke SATUSEHAT.
- Menginstal atau mengonfigurasi DICOM Router menggunakan Docker atau Windows Binary Installer.
- Mendiagnosis alur `ServiceRequest`, `ImagingStudy`, Wado URL, `Observation`, dan `DiagnosticReport` radiologi.

## Hierarki dan Arsitektur DICOM

Hierarki data DICOM dari umum ke spesifik: **Study** -> **Series** -> **Instance** -> **Frame**.

### Alur Integrasi End-to-End

1. **Order & Accession Number:** SIMRS/SIMPUS membuat order dan menghasilkan *Accession Number*, menyimpannya ke MWL (jika ada) atau input manual ke Modality, sekaligus melakukan `POST ServiceRequest` ke SATUSEHAT dengan *Accession Number* sebagai *identifier*.
2. **Akuisisi & C-STORE:** Modality mengambil gambar dan meng-emit event `C-STORE` (melalui PACS atau langsung) ke DICOM Router.
3. **Pemrosesan DICOM Router:**
   - Menerima file `.DCM` pada port `11112` dan mengekstrak *Accession Number*.
   - Memverifikasi `ServiceRequest` ke SATUSEHAT berdasarkan *Accession Number*.
   - Mengunggah file DICOM ke SATUSEHAT DICOM Store (memperoleh Wado URL).
   - Melakukan `POST ImagingStudy` ke SATUSEHAT (*basedOn* `ServiceRequest`) dan memperoleh `ImagingStudy.id`.
   - Menghapus file sementara lokal setelah berhasil.
4. **Pelaporan Hasil:** SIMRS/SIMPUS mengirim `Observation` dan `DiagnosticReport` (*basedOn* `ServiceRequest`) dengan mereferensikan `ImagingStudy.id`.

## Instalasi DICOM Router

Endpoint unduhan API `[GET]` memerlukan *Authorization Bearer Token* SATUSEHAT. File installer bersifat terbatas untuk keperluan integrasi resmi Kemenkes.

### Opsi 1: Docker (Direkomendasikan)

1. Unduh `docker-compose.zip`:
   - Sandbox: `https://api-satusehat-stg.dto.kemkes.go.id/dicom-router`
   - Production: `https://api-satusehat.kemkes.go.id/dicom-router`
2. Ekstrak dan jalankan `docker compose up -d`.
3. Konfigurasi melalui Web UI di `http://localhost:8080/config` atau edit `environment` pada `docker-compose.yml` (`ORG_ID`, `CLIENT`, `SECRET`, `URL`).
4. Port layanan berjalan pada `11112:11112`. Untuk pembaruan, jalankan `docker compose pull` lalu `docker compose up -d`.

### Opsi 2: Binary Installer (Windows)

1. Prasyarat: PC Windows dengan IP statis; pastikan port **8080** dan **11112** bebas karena tidak mendukung *custom port*.
2. Unduh `dicom-router.zip`:
   - Sandbox: `https://api-satusehat-stg.dto.kemkes.go.id/dicom-router-installer`
   - Production: `https://api-satusehat.kemkes.go.id/dicom-router-installer`
3. Ekstrak dan jalankan `dicom-router.exe` dengan sandi installer: **`dtokemkes`**.
4. Isi `org_id`, `client_id`, `client_secret`, dan `url` di `C://Program Files (x86)/DICOM Router/router.conf`.

## Hal yang Sering Salah

- Port `8080` atau `11112` bentrok dengan layanan lain saat memakai Windows Installer.
- *Accession Number* pada file DICOM dari Modality tidak cocok dengan *identifier* pada `ServiceRequest` yang dikirim SIMRS ke SATUSEHAT, sehingga pencocokan di DICOM Router gagal.
- Lupa menyimpan `ImagingStudy.id` atau tidak mengaitkannya pada `DiagnosticReport` ekspertise radiologi.
