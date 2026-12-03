---
name: satusehat-master-data-msi
description: Panduan Master Sarana Index (MSI) SATUSEHAT untuk mencari data fasyankes terstandar (Rumah Sakit, Klinik, Puskesmas, Praktik Mandiri, Labkes, UTD) melalui ReST API Master Data. Gunakan saat mengambil kode SATUSEHAT sarana, kode registrasi fasyankes, koordinat, atau metadata administrasi fasyankes.
file_names:
    - SKILL.md
---
# SATUSEHAT Master Data - Master Sarana Index (MSI)

MSI menyediakan standar data 35 jenis Fasyankes di Indonesia yang dihimpun dari SISDMK, SIRS, SIMADA, dan portal Ditjen Yankes.

## Kapan Digunakan

- Mencari `kode_satusehat` (10 digit), `kode_sarana`, atau status verifikasi fasyankes.
- Mengambil daftar fasyankes berdasarkan jenis sarana atau wilayah administratif Kemendagri.

## Endpoint ReST API MSI

- **Base URL:** Sandbox `https://api-satusehat-stg.dto.kemkes.go.id/masterdata` | Production `https://api-satusehat.kemkes.go.id/masterdata`
- **Endpoint:** `GET /masterdata/v1/mastersaranaindex/mastersarana`
- **Header:** `Authorization: Bearer <access_token>`

### Parameter Query Utama

- **Wajib:** `limit` (maks. 2000), `page`, `jenis_sarana` (`104` Rumah Sakit, `103` Klinik, `102` PUSKESMAS, `101` Praktek Mandiri).
- **Filter Opsional:** `kode_satusehat`, `kode_sarana`, `nama`, `kode_provinsi` (2 digit), `kode_kabkota` (4 digit), `kode_kecamatan` (6 digit), `status_aktif` (`true`/`false`), `status_sarana` (`draft`, `verified`, `valid`, `reverified`), `sumber_identifier` (`satset`, `yankes_rs`, `yankes_klinik`, `puskesmas_pusdatin_baru`, `yankes_utd`, `yankes_labkes`, dll.), `lower_bound_updated_at`, `upper_bound_updated_at`.

### Field Response Utama

Mengembalikan `status_code`, `message`, `page`, `total_page`, dan array `data` berisi `kode_satusehat`, `kode_sarana`, `nama`, `telp`, `email`, `website`, `longitude`, `latitude`, `operasional`, `sarana_administrasi`, `alamat`, `provinsi`, `kabkota`, `jenis_sarana`, `subjenis`, `kelas_sarana`, `status_sarana`, dan `status_aktif`.
