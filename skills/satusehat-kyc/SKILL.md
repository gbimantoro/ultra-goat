---
name: satusehat-kyc
description: Panduan teknis dan operasional integrasi fitur Verifikasi Profil / Know Your Customer (KYC) SATUSEHAT Mobile di Fasyankes (Modul KYC, alur verifikasi pasien, OAuth2 token, enkripsi hibrida RSA + AES, Library KYC PHP, endpoint /generate-url dan /challenge-code, serta Postman Collection KYC). Gunakan saat tim IT atau petugas RS/klinik menyiapkan, mengintegrasikan, atau memecahkan masalah verifikasi KYC SATUSEHAT Mobile.
file_names:
    - SKILL.md
---
# SATUSEHAT Know Your Customer (KYC)

Panduan komprehensif untuk mengintegrasikan dan menjalankan layanan Verifikasi Profil (Know Your Customer / KYC) SATUSEHAT Mobile di Fasilitas Pelayanan Kesehatan (Fasyankes) agar pasien dapat membuka akses Resume Medis dan SATUSEHAT RME.

## Kapan Digunakan

- Menyiapkan prasyarat teknis dan operasional layanan KYC di Rumah Sakit atau Fasyankes.
- Mengintegrasikan Modul KYC ke dalam SIMRS/SIMPUS menggunakan ReST API SATUSEHAT.
- Mengimplementasikan enkripsi payload RSA + AES untuk pemanggilan endpoint `/generate-url`.
- Menjalankan atau memperbaiki alur permintaan kode verifikasi (`/challenge-code`) dan validasi web (`validation-web`).

## Prasyarat Operasional dan Teknis Fasyankes

1. **Integrasi Dasar:** Sistem RME Fasyankes sudah terhubung dengan SATUSEHAT Platform dan memiliki `client_id` serta `client_secret` Production yang aktif.
2. **Integrasi Modul KYC:** SIMRS/SIMPUS mengintegrasikan Modul KYC SATUSEHAT (`http://link.kemkes.go.id/ModulKYC`).
3. **SDM dan Lokasi:** Menunjuk petugas/operator verifikator yang memiliki NIK valid dan menentukan loket/titik pelaksanaan KYC di Fasyankes (misalnya meja admisi atau loket informasi).
4. **Satu Kali Verifikasi:** Pasien hanya perlu melakukan verifikasi KYC satu kali di Fasyankes mana pun yang telah terhubung SATUSEHAT untuk mendapatkan tanda centang terverifikasi dan membuat PIN akses RME di SATUSEHAT Mobile (SSM).

## Alur Integrasi Teknis API KYC

### 1. Autentikasi OAuth 2.0 (`client_credentials`)

- **Base URL Auth:**
  - Sandbox: `https://api-satusehat-stg.dto.kemkes.go.id/oauth2/v1`
  - Production: `https://api-satusehat.kemkes.go.id/oauth2/v1`
- **Endpoint:** `POST <<auth_url>>/accesstoken?grant_type=client_credentials`
- **Header:** `Content-Type: application/x-www-form-urlencoded`
- **Body:** `client_id` dan `client_secret`
- **Output:** `access_token` (Bearer token, berlaku 3599 detik).

### 2. Enkripsi Hibrida RSA + AES (Library KYC)

Untuk melindungi identitas petugas operator (`agent_name` dan `agent_nik`), request dan response `/generate-url` menggunakan enkripsi hibrida.

- **Referensi Sumber Daya:**
  - Dokumentasi Resmi: `https://satusehat.kemkes.go.id/platform/docs/id/kyc/`
  - Download Library KYC (PHP + phpseclib): `https://link.kemkes.go.id/librarykyc`
  - Postman Collection KYC: `https://link.kemkes.go.id/postmancollectionkyc`
- **Setup Library Referensi:**
  1. Salin library ke web server dan jalankan `composer install` untuk memasang `phpseclib`.
  2. Salin `satusehat.ini.template` menjadi `satusehat.ini`, lalu isi `client_id` dan `client_secret`.
  3. Untuk bahasa pemrograman selain PHP 5.6, kembangkan fungsi enkripsi mandiri dengan skema berikut:
     - Bangkitkan pasangan kunci RSA (`public_key` dan `private_key`).
     - Bangkitkan kunci simetris AES (`symmetric-key`).
     - Sertakan `public_key` RSA milik Fasyankes ke dalam payload JSON, lalu enkripsi seluruh payload menggunakan AES `symmetric-key`.
     - Enkripsi AES `symmetric-key` menggunakan **RSA Public Key SATUSEHAT**.
     - Gabungkan hasil enkripsi kunci AES dan hasil enkripsi pesan ke dalam blok PEM Base64 (`RFC 2045`) berbingkai `-----BEGIN ENCRYPTED MESSAGE-----` dan `-----END ENCRYPTED MESSAGE-----`.
     - Dekripsi response menggunakan `private_key` RSA Fasyankes untuk membuka kunci AES, lalu dekripsi pesan response menggunakan kunci AES tersebut.

### 3. Generate URL Validasi Web (iFrame)

- **Base URL KYC:**
  - Sandbox: `https://api-satusehat-stg.dto.kemkes.go.id/kyc/v1`
  - Production: `https://api-satusehat.kemkes.go.id/kyc/v1`
- **Endpoint:** `POST <<base_url>>/generate-url`
- **Headers:**
  - `Authorization: Bearer <access_token>`
  - `Content-Type: text/plain`
- **Struktur Payload JSON (sebelum enkripsi):**
  - `agent_name` (string): Nama petugas verifikator Fasyankes.
  - `agent_nik` (string): NIK petugas verifikator Fasyankes.
  - `public_key` (string): RSA Public Key yang dibangkitkan oleh sistem Fasyankes.
- **Format Body Request & Response:** Teks terenkripsi diawali baris `-----BEGIN ENCRYPTED MESSAGE-----\r\n` dan diakhiri `-----END ENCRYPTED MESSAGE-----`.
- **Hasil Dekripsi Response (`200 OK`):** Menghasilkan `data.token` (UUID) dan `data.url` (`https://api-satusehat-.../kyc/v1/validation-web/<token>`) yang disematkan sebagai **iFrame** pada antarmuka SIMRS/SIMPUS.

### 4. Generate Kode Verifikasi (`challenge-code`)

Digunakan untuk memicu pengiriman kode verifikasi 6 digit ke aplikasi SATUSEHAT Mobile milik pasien.

- **Endpoint:** `POST <<base_url>>/challenge-code`
- **Headers:**
  - `Authorization: Bearer <access_token>`
  - `Content-Type: application/json`
- **Request Body:**
  ```json
  {
    "metadata": {
      "method": "request_per_nik"
    },
    "data": {
      "nik": "16_DIGIT_NIK_PASIEN",
      "name": "Nama Lengkap Pasien"
    }
  }
  ```
- **Response (`200 OK`):** Mengembalikan `nik`, `name`, `ihs_number`, `challenge_code` (6 digit), `created_timestamp`, dan `expired_timestamp` (masa berlaku 5 menit).

## Alur Operasional Verifikasi di Loket RS

1. Pasien mengunduh dan masuk ke aplikasi **SATUSEHAT Mobile (SSM)** menggunakan email atau nomor HP terdaftar.
2. Petugas membuka halaman/iFrame Modul KYC pada SIMRS, lalu menginput **NIK** dan **Nama Lengkap** pasien sesuai KTP.
3. Sistem memanggil `/challenge-code` dan kode verifikasi muncul pada aplikasi SSM pasien (berlaku 5 menit).
4. Petugas memverifikasi kecocokan fisik pasien dengan identitas KTP, lalu pasien/petugas menyelesaikan konfirmasi kode verifikasi pada alur KYC.
5. Status profil pasien di SSM berubah menjadi terverifikasi (centang hijau/biru) dan pasien dapat membuat **PIN akses Resume Medis** serta membuat **Kode Akses SSRME**.

## Hal yang Sering Salah

- **Format Header PEM Terenkripsi:** Lupa menyertakan karakter baris baru (`\r\n`) tepat setelah `-----BEGIN ENCRYPTED MESSAGE-----` atau salah mengatur `Content-Type` (`text/plain` untuk `/generate-url`, sedangkan `application/json` untuk `/challenge-code`).
- **Ketidaksesuaian Nama/NIK:** Menginput nama pasien tidak sesuai data Dukcapil/KTP sehingga gagal menemukan `ihs_number` saat memanggil `/challenge-code`.
- **Token Kadaluarsa:** Tidak memperbarui `access_token` OAuth2 sebelum `expires_in` (3599 detik) habis atau menggunakan kredensial Sandbox pada endpoint Production.
