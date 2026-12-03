---
name: satusehat-klaim-bpjs
description: Panduan teknis dan operasional integrasi Modul Pembiayaan Kesehatan - Klaim BPJS Kesehatan (JKN) berbasis Rekam Medis Elektronik (RME) di SATUSEHAT Platform (Playbook v2.0 Agustus 2026, prinsip No RME No Klaim, alur 8 langkah hingga Invoice, resource FHIR Coverage, CoverageEligibilityRequest, QuestionnaireResponse Q0006, CoverageEligibilityResponse, Encounter, Account, ChargeItem, Invoice, standar terminologi ICD-10/ICD-9-CM/LOINC/SNOMED-CT/KFA/KPTL, TTE ISDK, dan rules verifikasi klinis-billing). Gunakan saat tim IT RS/klinik atau manajemen merancang, memetakan payload FHIR, atau mengaudit kesiapan integrasi klaim BPJS-K/E-Klaim/V-Klaim dengan SATUSEHAT.
file_names:
    - SKILL.md
---
# SATUSEHAT Klaim BPJS Kesehatan (JKN)

Panduan komprehensif integrasi **Modul Pembiayaan Kesehatan - Klaim BPJS Kesehatan** berbasis Rekam Medis Elektronik (RME) di SATUSEHAT Platform, merujuk pada Buku Panduan SATUSEHAT (Playbook) v2.0 (24 Agustus 2026) dan kebijakan **No RME, No Klaim** (STRANAS PK KPK / SKB 5 Kementerian).

## Kapan Digunakan

- Merancang arsitektur dan alur integrasi SIMRS dengan SATUSEHAT, V-Klaim, dan E-Klaim (INA-CBG/iDRG).
- Memetakan elemen data dan payload FHIR untuk kepesertaan, eligibilitas SEP, kunjungan, akun penjamin, data medis, *billing*, dan *invoice*.
- Melakukan audit konsistensi klinis-pembiayaan (*cross-check* diagnosis, bukti penunjang, prosedur, obat, dan tagihan) sebelum pengajuan klaim JKN.
- Menyiapkan tanda tangan elektronik (TTE) berbasis Infrastruktur Sertifikat Digital Kesehatan (SATUSEHAT ISDK) untuk keabsahan dokumen klaim.

## Prinsip Kebijakan & Arsitektur ("No RME, No Klaim")

1. **Kebijakan Nasional:** Mengacu pada Strategi Nasional Pencegahan Korupsi (STRANAS PK) dan SKB 5 Kementerian, klaim JKN wajib berbasis RME terstandar dengan identitas tunggal pasien (**NIK** dan **IHS Number / Master Patient Index**).
2. **Validasi RME ke SATUSEHAT:** Aplikasi E-Klaim melakukan validasi keberadaan dan kelengkapan data RME pasien di SATUSEHAT berdasarkan `Encounter ID` sebelum pengajuan klaim diproses.
3. **Standar Terminologi Wajib:**
   - **Diagnosis:** ICD-10 (`http://hl7.org/fhir/sid/icd-10`)
   - **Prosedur / Tindakan Medis:** ICD-9-CM
   - **Laboratorium & Radiologi / Dokumen Klinis:** LOINC
   - **Istilah & Temuan Klinis:** SNOMED-CT
   - **Obat & Alat Kesehatan:** Kamus Farmasi dan Alat Kesehatan (KFA)
   - **Kode Pembiayaan Tindakan & Layanan:** KPTL
4. **Aturan Format Waktu & Tanggal:**
   - Semua *timestamp* dikirim dalam format **UTC +00:00** (WIB dikurangi 7 jam, WITA dikurangi 8 jam, WIT dikurangi 9 jam).
   - Tanggal pengiriman tidak boleh kurang dari **3 Juni 2014**.

## Alur Integrasi Klaim BPJS-K (Playbook v2.0)

Pada Playbook v2.0 (Agustus 2026), cakupan pengiriman data terstandar dari fasyankes ke SATUSEHAT difokuskan hingga tahap **Invoice**, sebelum pengajuan klaim via API E-Klaim dan proses purifikasi/verifikasi oleh BPJS Kesehatan:

1. **Pengiriman Data Kepesertaan oleh BPJS-K (`Coverage`):**
   - BPJS-K mengirimkan/memperbarui data kepesertaan (`Coverage.subscriberId` untuk nomor kartu BPJS, `Coverage.beneficiary` ke `Patient`, `Coverage.status`, jenis kepesertaan `group`, hak kelas `class` 1/2/3, dan `Coverage.extension.primaryCareProvider`).
2. **Pencarian Kepesertaan oleh Fasyankes (`GET Coverage`):**
   - Fasyankes memeriksa kepesertaan pasien saat kunjungan menggunakan parameter `patient` (IHS Number) dan `identifier` `https://sys-ids.kemkes.go.id/insurance-subscriber/{{Org_BPJS}}`.
3. **Permintaan & Respon Eligibilitas Peserta (`CoverageEligibilityRequest`, `QuestionnaireResponse`, `CoverageEligibilityResponse`):**
   - Mengirimkan permintaan eligibilitas dengan referensi `QuestionnaireResponse` (`https://fhir.kemkes.go.id/Questionnaire/Q0006`) yang memuat jenis pelayanan (`IMP`/`AMB`), data rujukan (`FKTP`/`FKRTL`, tanggal, nomor, PPK rujukan), diagnosa awal ICD-10, poli tujuan/eksekutif, status CoB, katarak, kecelakaan lalu lintas/suplesi, serta SKDP (nomor surat kontrol dan kode DPJP).
   - Respon eligibilitas (`CoverageEligibilityResponse`) mencatat **Nomor SEP** pada `identifier` dengan sistem `http://sys-ids.kemkes.go.id/jkn-claim-number` sebagai kunci pelacakan klaim.
4. **Pendaftaran & Pembaruan Kunjungan (`Encounter`):**
   - Mencatat `Encounter.class` (`IMP` untuk Rawat Inap, `AMB` untuk Rawat Jalan/IGD), `period.start`, `period.end`, DPJP (`participant`), *Length of Stay* (`length` dalam satuan `d`, `h`, atau `min` dari `http://unitsofmeasure.org`), lama perawatan ICU (`location` bertipe ICU beserta `period`), dan cara pulang (`hospitalization.dischargeDisposition`).
5. **Pengiriman Data Akun Penjamin (`Account`):**
   - Membuat resource `Account` yang menautkan pasien (`subject`), periode pelayanan (`servicedPeriod`), dan kartu BPJS-K (`coverage.coverage` dengan `coverage.priority`).
   - Wajib melakukan `PATCH Encounter` untuk mereferensikan `Account` tersebut ke kunjungan terkait.
6. **Pengiriman Data Medis & Klinis (`Observation`, `Condition`, `Procedure`, `ClinicalImpression`, dll.):**
   - Mengirimkan seluruh resume klinis sesuai modul pelayanan serta variabel khusus klaim INA-CBG: berat badan lahir, skor ADL, tekanan darah sistolik/diastolik, riwayat obstetri (Gravida, Partus, Abortus) via `Observation`, serta penggunaan ventilator via `Procedure`.
7. **Pengiriman Data Billing (`ChargeItem`):**
   - Berbeda dengan asuransi swasta yang membutuhkan pra-otorisasi, pada klaim BPJS-K `ChargeItem` dikirim setelah tindakan/layanan diberikan.
   - Memuat kode layanan/tindakan (**KPTL**) atau obat/alkes (**KFA**), `quantity`, `extension.unitPrice`, `extension.totalPrice`, serta pelaksana layanan (`performer.function` dan `performer.actor`).
   - Pastikan `ChargeItem.status = "billable"`, serta `subject` dan `context` konsisten dengan `Patient` dan `Encounter`.
8. **Pengiriman Tagihan Akhir (`Invoice`):**
   - Dikirim setelah pasien selesai perawatan (*discharge*) dengan merangkum seluruh `lineItem` (`chargeItemReference`, `priceComponent`), `totalNet`, dan `totalGross`.
9. **Pengajuan Klaim, TTE ISDK, Purifikasi & Verifikasi (`Claim`, `Bundle`, `ClaimResponse`):**
   - Fasyankes memicu pengajuan melalui API E-Klaim; E-Klaim memvalidasi RME di SATUSEHAT lalu mengirimkan `Claim` beserta `Bundle` RME yang dibubuhi **Tanda Tangan Elektronik (TTE) SATUSEHAT ISDK** (sertifikat X.509 & *JSON Signature* pada resource `Provenance` berbasis kunci privat *self-custodial* pasca-KYC).
   - BPJS-K mengembalikan status purifikasi dan verifikasi melalui `ClaimResponse` (notifikasi via *webhook*), dengan selisih biaya pasien (*excess*) dicatat pada `item.adjudication` kategori `copay`.

## Checklist Audit & Rules Verifikasi Klaim RME

Sebelum klaim diajukan, pastikan sistem memenuhi seluruh aturan validasi silang berikut:

- **Identitas & Nakes:** `Patient`, `Organization`, dan `Encounter` valid; seluruh `Practitioner`/`PractitionerRole` memiliki STR dan SIP aktif di SISDMK/SDMK.
- **Diagnosis & Bukti Klinis:**
  - Diagnosis primer (`Encounter.diagnosis.rank = 1`) dan sekunder (`rank >= 2`) memakai kode ICD-10 valid dan didukung narasi penalaran klinis (`ClinicalImpression`).
  - Setiap diagnosis harus tertaut dengan bukti objektif: misalnya fraktur didukung `ServiceRequest` + `ImagingStudy` + `DiagnosticReport` radiologi; diabetes didukung `Observation` glukosa darah (LOINC `2345-7`) dan terapi `MedicationRequest`/`MedicationAdministration`.
- **Prosedur & Laporan Operasi:** Setiap `Procedure` (ICD-9-CM) tertaut ke `Condition` terkait, dilengkapi dokumen pendukung (misalnya `DocumentReference` LOINC `11504-8` untuk *Operation Note*), dan memiliki `ChargeItem` berkode KPTL.
- **Konsistensi Billing & Temporal:**
  - Tidak ada `Procedure` atau `ChargeItem` yatim tanpa referensi ke `Condition` dan `Encounter`.
  - Seluruh waktu `Observation`, `Procedure`, `Medication`, dan `ChargeItem` berada di dalam rentang `Encounter.period.start` hingga `Encounter.period.end`.
  - Status kunjungan akhir wajib ditutup (`Encounter.status = "finished"`).

## Hal yang Sering Salah

- **Lupa Melakukan `PATCH Encounter` dengan `Account`:** Data `Account` penjamin BPJS-K sudah dibuat, tetapi tidak ditautkan ke `Encounter` sehingga validasi penjamin saat klaim gagal.
- **Konversi Zona Waktu Keliru:** Mengirimkan waktu lokal WIB/WITA/WIT tanpa mengurangi 7/8/9 jam ke format `UTC +00:00`, menyebabkan anomali validasi temporal rawat inap/jalan.
- **ChargeItem Tanpa KPTL/KFA atau Tanpa Tautan Diagnosis:** Mengirimkan item tagihan tanpa kode standar KPTL (tindakan) atau KFA (obat/alkes), atau tidak merujuk pada `Condition` yang relevan sehingga memicu pending/purifikasi klaim.
- **Encounter Belum Berstatus `finished`:** Mengirimkan `Invoice` atau memicu E-Klaim sebelum `Encounter.status` diperbarui menjadi `finished` beserta `period.end` dan `dischargeDisposition`.
