---
name: satusehat-panduan-registrasi
description: Panduan lengkap registrasi Fasyankes dan Sistem RME (Partner System maupun RME Mandiri) pada SATUSEHAT Platform (SSP). Gunakan saat membantu proses onboarding, pendaftaran sistem RME, syarat PSE/SNOMED CT/Sandbox, pemutakhiran data di DFO/REGFASYANKES/RS Online, atau aktivasi akun dan kode akses API Production SATUSEHAT.
file_names:
    - SKILL.md
---
# SATUSEHAT Panduan Registrasi

Panduan ini merangkum prosedur resmi pendaftaran Fasyankes dan Sistem RME ke SATUSEHAT Platform (SSP) berdasarkan dokumentasi SATUSEHAT Playbook.

## Kapan Digunakan

- Menjelaskan alur registrasi Fasyankes (pengguna vendor/mitra maupun RME mandiri) ke SATUSEHAT.
- Menyiapkan berkas dan persyaratan pendaftaran Sistem RME (Partner System / RME Mandiri) di SSP.
- Membantu pemecahan masalah kode akses API Production, aktivasi akun SSP, atau pemutakhiran data di portal Ditjen Keslan.

## Alur 1: Registrasi Sistem RME (Mitra/Vendor & RME Mandiri)

Setiap penyedia sistem RME maupun fasyankes yang mengembangkan RME secara mandiri wajib mendaftarkan sistemnya di SSP terlebih dahulu (verifikasi maks. 5 hari kerja; muncul di portal Ditjen Keslan maks. 3 hari kerja).

### Persyaratan Administrasi dan Teknis

1. **PSE Kominfo:** Wajib memiliki Nomor Tanda Daftar PSE.
   - Swasta/Private (via OSS): format `aaaaaa.bb/DJAI.PSE/MM/YYYY`.
   - Publik/Lembaga Negara: format `aaa`.
2. **Afiliasi SNOMED CT:** Ajukan lisensi di SNOMED International MLDS untuk memperoleh Nomor Afiliasi (*Application No. Approval*).
3. **Uji Coba Sandbox:**
   - Uji pengiriman minimal resource `Encounter` dan `Condition` di Sandbox hingga mendapat respon `200`/`201` (Postman).
   - Rekam layar (*screen record*) proses uji coba dan kirim ke `onboarding.satusehat@dto.kemkes.go.id`.
   - Ambil screenshot **Profil Pengguna** dan **Ringkasan transaksi FHIR** di menu Monitoring Integrasi SSP.
4. **Berkas Administrasi (PDF, maks. 10 MB):**
   - Surat Kuasa / Surat Tugas (identitas lengkap pemohon, ditandatangani kedua pihak).
   - Dokumentasi Sistem RME (screenshot semua fitur + manual, plus lampiran bukti uji coba Sandbox, email screen record, dan monitoring SSP).
   - Surat Pernyataan Variabel dan Meta Data (bermaterai, ditandatangani pimpinan atau penerima kuasa).
   - Daftar Faskes yang Menggunakan (wajib kode registrasi KMK; jika belum bermitra, kirim Surat Pernyataan Belum Bermitra ke `onboarding.satusehat@dto.kemkes.go.id` dengan subjek `"Surat Pernyataan Belum Bermitra"`).

### Langkah di Portal SSP

1. Buka `https://satusehat.kemkes.go.id/platform`, daftar/masuk akun SSP.
2. Pilih menu **Registrasi Institusi** lalu **Mulai pengisian**.
3. Pilih kategori institusi, lengkapi data sistem RME, isi survei keamanan, dan pantau status verifikasi (konfirmasi verifikasi ke `helpdesk@kemkes.go.id`).

## Alur 2: Registrasi Fasyankes & Kode Akses API Production

Fasyankes **tidak perlu** mendaftar akun SSP secara terpisah. Pengisian kontak SATUSEHAT di portal Ditjen Keslan otomatis membuat akun SSP.

1. **Pastikan Sistem RME Terdaftar:** Pastikan nama sistem RME sudah terverifikasi di SSP agar muncul di pilihan portal Ditjen Keslan.
2. **Pemutakhiran Data di Portal Ditjen Keslan:**
   - Klinik, Puskesmas, Lab, UTD: **Data Fasyankes Online (DFO)**.
   - TPMD dan TPMDG: **REGFASYANKES**.
   - Rumah Sakit: **RS Online**.
   - Kontak koordinasi Ditjen Yankes: `infomonev.yankes@gmail.com`.
3. **Aturan Pengisian:**
   - Pada Update Sistem RME: pilih **Ya**, pilih **Swasta/PSE melalui kerja sama**, ketik nama sistem RME (jangan pilih **Lain-lain**), centang semua checkbox.
   - Pada Update Data Kontak SATUSEHAT: gunakan **Email Integrasi** yang unik (1 email untuk 1 kode fasyankes, aktif, bukan email pribadi, dan bukan email akun penyedia RME).
4. **Ambil Kode Akses API Production & Aktivasi:**
   - Kode akses API Production muncul dalam **3 hari kerja** di DFO/REGFASYANKES/RS Online (jika terlambat, hubungi `helpdesk@kemkes.go.id`).
   - Cek kotak masuk email integrasi untuk tautan aktivasi akun dan pembuatan kata sandi SSP.

## Hal yang Sering Salah

- Memilih opsi **Lain-lain** saat mengisi nama sistem RME di DFO/REGFASYANKES/RS Online.
- Menggunakan email pribadi atau email yang sama untuk beberapa fasyankes sebagai Email Integrasi.
- Lupa melampirkan bukti email *screen record* Sandbox ke dalam PDF Dokumentasi Sistem saat registrasi Sistem RME.
