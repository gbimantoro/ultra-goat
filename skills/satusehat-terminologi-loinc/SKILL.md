---
name: satusehat-terminologi-loinc
description: Panduan pemetaan dan penggunaan LOINC pada SATUSEHAT untuk Laboratorium, Radiologi, dan Kedokteran Nuklir serta Teranostik Molekuler. Gunakan saat memetakan pemeriksaan lab/radiologi (tes tunggal atau panel), memahami 6 komponen LOINC, atau menggunakan kode sementara Kemenkes berawalan X.
file_names:
    - SKILL.md
---
# SATUSEHAT Terminologi LOINC

Panduan penggunaan Logical Observation Identifiers Names and Codes (LOINC) untuk standardisasi permintaan dan hasil pemeriksaan penunjang di SATUSEHAT.

## Kapan Digunakan

- Memetakan nama pemeriksaan laboratorium atau radiologi fasyankes ke kode LOINC standar.
- Membedakan tes tunggal vs tes panel serta memahami 6 komponen LOINC.
- Menggunakan kode pemeriksaan sementara Kemenkes atau mengakses lampiran Kedokteran Nuklir.

## Struktur dan Aturan Penamaan LOINC

- **Format Kode:** Numerik 3-7 karakter dengan *check digit* setelah tanda hubung (contoh: `1558-6`, `2829-0`, `30341-2`).
- **Bentuk Penamaan:**
  1. **Fully Specified Name (FSN):** Terdiri dari 6 komponen (*Component/Analyte, Property, Timing, System/Specimen, Scale, Method*).
  2. **Long Common Name (LCN):** Direkomendasikan untuk pertukaran data di SATUSEHAT.
  3. **Short Name:** Maksimal 40 karakter.
- **Scale Umum:** `Qn` (Quantitative), `Ord` (Ordinal), `OrdQn`, `Nom` (Nominal), `Nar` (Narrative), `Multi`, `Doc`, `Set`.
- **Kode Sementara Kemenkes:** Pemeriksaan yang belum tersedia di LOINC diberi kode sementara berawalan `X` + 6 digit dimulai dari `X099080` (contoh: `X099080 Titer Anti-ABO`).

## Tipe Pemeriksaan

- **Laboratorium:** Terbagi menjadi Tes Tunggal (mis. `Glucose [mg/dl] in urine`) dan Tes Panel (mis. `Complete blood count [CBC]`). Template resmi: `https://s.kemkes.go.id/LOINCLaboratoriumv1o1`.
- **Radiologi:** Terbagi menjadi Tes Tunggal (mis. `XR Chest PA`, `36687-2` Thorax AP/Lat) dan Tes Panel (mis. `Bone age assessment`).
- **Kedokteran Nuklir & Teranostik Molekuler:** Lampiran resmi di `https://docs.google.com/spreadsheets/d/1ggx90l2mkiVZ946Bs4wwyJIQMsWQRf4q/edit?gid=0#gid=0`.
