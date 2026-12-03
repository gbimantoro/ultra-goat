---
name: satusehat-ssrme
description: Panduan lengkap operasional dan teknis integrasi SATUSEHAT Rekam Medis Elektronik (SSRME) V2.0/V2.1 untuk SDM Kesehatan dan Tim IT Fasyankes (alur consent normal 6 digit kode akses dan emergency, viewer RME nasional dan DICOM, endpoint POST /ssrme/v2/ntl/chl dan /ssrme/v2/ntl/shl, Postman Collection SSRME, serta Dashboard Monitoring SSRME). Gunakan saat membantu RS/klinik menyiapkan prasyarat, integrasi API CHLink/SHLink, SOP admisi/dokter, atau memantau kepatuhan implementasi SSRME.
file_names:
    - SKILL.md
---
# SATUSEHAT Rekam Medis Elektronik (SSRME)

Panduan komprehensif implementasi dan integrasi SATUSEHAT Rekam Medis Elektronik (SSRME) V2.0/V2.1 bagi Rumah Sakit, Fasilitas Pelayanan Kesehatan (Fasyankes), SDM Kesehatan, dan Tim IT.

## Kapan Digunakan

- Menyiapkan prasyarat teknis, jaringan, perangkat keras, dan operasional integrasi SSRME di RS/Fasyankes.
- Mengimplementasikan endpoint API `POST /ssrme/v2/ntl/chl` (CHLink) dan `POST /ssrme/v2/ntl/shl` (SHLink) ke dalam SIMRS/RME.
- Menyusun SOP penggunaan SSRME untuk petugas Admisi/Perawat dan Dokter (alur *consent* normal maupun *emergency*).
- Menggunakan Postman Collection SSRME atau memantau capaian implementasi melalui Dashboard Monitoring Kemenkes.

## Prasyarat Fasyankes & SDM Kesehatan

### Prasyarat Fasyankes

1. **Integrasi SATUSEHAT Platform:** Sistem RME Fasyankes sudah terhubung dengan SATUSEHAT Platform serta memiliki `client_id` dan `client_secret` Production yang aktif.
2. **Pengiriman Data Real-Time:** Fasyankes rutin mengirimkan data kunjungan dan rekam medis secara *real-time* ke SATUSEHAT.
3. **Layanan KYC Aktif:** Fasyankes memiliki layanan Verifikasi Profil (KYC) SATUSEHAT Mobile yang beroperasi untuk pasien.
4. **Spesifikasi Teknis per Titik Akses:**
   - **Perangkat Keras:** Prosesor minimal setara Intel Core i3 generasi ke-8 ke atas, RAM minimal 8 GB, ruang penyimpanan kosong minimal 5 GB.
   - **Jaringan & Keamanan:** Bandwidth 10 Mbps *dedicated*, latensi kurang dari 150 ms ke server SATUSEHAT, Port 443 terbuka dengan *whitelist* domain/IP SATUSEHAT, serta pembatasan maksimal 2 tab SSRME per operator.

### Prasyarat SDM Kesehatan

1. Memiliki Surat Izin Praktik (SIP) yang terdaftar dan masih aktif di **SATUSEHAT SDMK** pada fasyankes tempat pelayanan.
2. Pasien melakukan kunjungan aktif di fasyankes terkait.
3. Memahami alur verifikasi profil (KYC) pasien melalui SATUSEHAT Mobile.

## Alur Operasional Akses RME Nasional

### 1. Alur Persetujuan Normal (Consent-Based Access)

*Prasyarat:* Pasien memiliki akun SATUSEHAT Mobile (SSM) yang sudah terverifikasi KYC.

1. **Pasien:** Membuat 6 karakter **Kode Akses Resume Medis** di aplikasi SATUSEHAT Mobile sebelum menuju meja pendaftaran (kode berlaku selama **24 jam**).
2. **Admisi / Perawat:** Membuka halaman **Persetujuan SSRME** pada SIMRS, lalu menginput 6 karakter kode akses yang dibagikan pasien. Jika pasien belum membuat kode, petugas mengarahkan pasien membuatnya di SSM terlebih dahulu.
3. **Dokter:** Mengklik tombol akses **SSRME** di dalam SIMRS saat sesi konsultasi untuk membuka ringkasan RME Nasional pasien.
4. **Transparansi Pasien:** Pasien menerima notifikasi *real-time* di SSM dan dapat memantau riwayat akses beserta rincian data yang dibuka oleh dokter.

### 2. Alur Kondisi Gawat Darurat (Emergency Access)

Digunakan untuk pasien gawat darurat yang tidak memungkinkan memberikan kode akses SSM:

1. **Pasien:** Datang ke IGD/Admisi dalam kondisi darurat, didampingi pengantar atau wali.
2. **Admisi / Perawat:** Membuka halaman **Akses Emergency SSRME**, mengisi alasan kondisi darurat, data identitas pengantar/wali (nama, NIK, hubungan), serta foto bukti pendukung (opsional).
3. **Dokter:** Membuka SSRME dari SIMRS untuk melihat riwayat RME Nasional pasien guna mendukung penanganan cepat.
4. **Audit Trail:** Seluruh akses darurat tercatat secara otomatis dan transparan di aplikasi SATUSEHAT Mobile pasien.

### 3. Cakupan Data pada Viewer SSRME Lintas Faskes

- **Tab Rangkuman:** Gabungan data lintas kunjungan mencakup data demografis pasien, diagnosis utama, obat terakhir, alergi, hasil laboratorium, tindakan medis, tanda vital, dan radiologi.
- **Tab Riwayat Lengkap:** Detail kronologis per kunjungan sesuai rentang periode pemeriksaan yang dipilih.
- **Tab Radiologi (DICOM):** Daftar *imaging study*, viewer citra radiologi, beserta laporan hasil pemeriksaan.

## Spesifikasi Teknis Integrasi API SSRME

- **Sumber Daya Referensi:**
  - Postman Collection SSRME: `https://www.postman.com/satusehat/satusehat-public/collection/3la2mhe/satusehat-rme` (atau `s.kemkes.go.id/postmanssrme`)
  - Dashboard Monitoring Implementasi SSRME: `https://dashboard.kemkes.go.id/views/DashboardMonitoringImplementasiSSRME/DashboardMonitoringImplementasiSSRME`

### 1. Autentikasi OAuth 2.0

- **Sandbox Auth:** `https://api-satusehat-stg.dto.kemkes.go.id/oauth2/v1/accesstoken?grant_type=client_credentials`
- **Production Auth:** `https://api-satusehat.kemkes.go.id/oauth2/v1/accesstoken?grant_type=client_credentials`
- Gunakan `client_id` dan `client_secret` pada body (`application/x-www-form-urlencoded`) dari backend server-to-server untuk mendapatkan Bearer `access_token`.

### 2. Generate CHLink (URL Persetujuan / Consent)

Digunakan untuk memperoleh URL persetujuan akses RME Nasional (Consent Health Link).

- **Endpoint:**
  - Sandbox: `POST https://api-satusehat-stg.dto.kemkes.go.id/ssrme/v2/ntl/chl`
  - Production: `POST https://api-satusehat.kemkes.go.id/ssrme/v2/ntl/chl`
- **Headers:** `Authorization: Bearer <access_token>`, `Content-Type: application/json`
- **Request Body:**
  ```json
  {
    "patient_id": "P20395079728",
    "patient_name": "Tn. Asep Mulyana",
    "practitioner_id": "10009880010",
    "practitioner_name": "dr. Ratna Dewi, Sp.M",
    "organization_id": "10000004",
    "organization_name": "RS Contoh",
    "type_medical_summary": "EMERGENCY"
  }
  ```
  *(Catatan: Properti `type_medical_summary: "EMERGENCY"` ditambahkan khusus untuk alur persetujuan gawat darurat).*

### 3. Generate SHLink (URL Viewer RME Nasional)

Digunakan untuk membangkitkan Smart Health Link (`shlinkUrl`) yang dibuka saat dokter menekan tombol SSRME di SIMRS.

- **Endpoint:**
  - Sandbox: `POST https://api-satusehat-stg.dto.kemkes.go.id/ssrme/v2/ntl/shl`
  - Production: `POST https://api-satusehat.kemkes.go.id/ssrme/v2/ntl/shl`
- **Headers:** `Authorization: Bearer <access_token>`, `Content-Type: application/json`
- **Request Body:** Memuat 6 atribut wajib (`patient_id`, `patient_name`, `practitioner_id`, `practitioner_name`, `organization_id`, `organization_name`).
- **Response (`200 OK`):** Mengembalikan `consentId`, `expiredAt` (ISO 8601), `partial` (boolean), dan `shlinkUrl` yang dirender pada tombol SSRME di SIMRS.

## Praktik Keamanan Wajib

- Simpan `client_secret` hanya di sisi *backend* server (dilarang keras diekspos di *frontend*/browser).
- Jangan mencatat `access_token` ke dalam file log aplikasi.
- Perlakukan `shlinkUrl` sebagai URL sensitif dengan masa berlaku terbatas dan batasi akses hanya bagi SDM Kesehatan berwenang melalui HTTPS.

## Hal yang Sering Salah

- **Membuka SHLink Tanpa Proses Consent:** Dokter langsung membuka tombol SSRME sebelum petugas admisi memproses CHLink (kode akses 6 digit atau form darurat), sehingga akses ditolak.
- **SIP Nakes Tidak Aktif di SDMK:** `practitioner_id` dokter tidak memiliki SIP aktif yang tertaut ke `organization_id` rumah sakit di SATUSEHAT SDMK.
- **Kredensial Bocor di Client-Side:** Memanggil endpoint `/oauth2/v1/accesstoken` atau `/ssrme/v2/ntl/shl` langsung dari JavaScript browser alih-alih melalui *backend* SIMRS.
