---
name: satusehat-master-data-kfa
description: Panduan Kamus Farmasi dan Alat Kesehatan (KFA) SATUSEHAT mencakup API KFA v1 (Harga JKN), v2 (Detail & Pencarian Produk Farmasi), dan v3 (Alkes Varian & Template). Gunakan saat memetakan obat/alkes ke kode KFA, mencari produk berdasarkan NIE/LKPP/template/kemasan, atau mengambil data harga JKN dan zat aktif.
file_names:
    - SKILL.md
---
# SATUSEHAT Master Data - Kamus Farmasi dan Alat Kesehatan (KFA)

KFA adalah master data standar Farmasi, Obat, dan Alat Kesehatan dari BPOM dan LKPP di SATUSEHAT.

## Kapan Digunakan

- Mengambil detail produk farmasi/alkes berdasarkan kode `kfa`, `nie`, atau `lkpp`.
- Mencari daftar produk farmasi atau alkes dengan paginasi dan filter kategori/varian/template.
- Mengambil harga produk JKN per regional atau memetakan `Medication`, `MedicationRequest`, dan `Device` ke KFA.

## Base URL & Autentikasi

Seluruh endpoint memerlukan header `Authorization: Bearer <access_token>`:

- **v1:** Sandbox `https://api-satusehat-stg.dto.kemkes.go.id/kfa` | Production `https://api-satusehat.kemkes.go.id/kfa`
- **v2:** Sandbox `https://api-satusehat-stg.dto.kemkes.go.id/kfa-v2` | Production `https://api-satusehat.kemkes.go.id/kfa-v2`
- **v3 (ALKES):** Sandbox `https://api-satusehat-stg.dto.kemkes.go.id/kfa-v3` | Production `https://api-satusehat.kemkes.go.id/kfa-v3`

## Daftar Endpoint

1. **Harga Produk JKN (v1):** `GET /kfa/farmalkes-price-jkn`
   - Query wajib: `page`, `limit`, `kfa_code`; opsional: `region_code` (`regional1`-`regional6`), `document_ref`.
2. **Detail Produk (v2):** `GET /kfa-v2/products`
   - Query wajib: `identifier` (`kfa`, `nie`, atau `lkpp`), `code`.
   - Mengembalikan `ucum`, `dosage_form`, `rute_pemberian`, `active_ingredients`, `atc_l1`-`atc_l5`, `fix_price`, `het_price`, `product_template`, `packaging_ids`, `cvx_info`.
3. **Pencarian Produk (v2):** `GET /kfa-v2/products/all`
   - Query wajib: `page`, `size`, `product_type` (mis. `farmasi`); opsional: `from_date`, `to_date`, `farmalkes_type`, `keyword`, `template_code` (PAV: `92xxxxxx`/`82xxxxxx`), `packaging_code` (PAK: `94xxxxxx`/`84xxxxxx`).
4. **Alkes Produk Varian (v3):** `POST /kfa-v3/alkes/products`
   - JSON Body: `page` (wajib), `size`, `state` (`draft`/`valid`), `active`, `kfa_code`, `reference_code` (NIE BPOM/LKPP dipisah koma), `search`, `updated_from_date`, `updated_to_date`, `farmalkes_type` (`device,pkrt`), `category_code`, `sub_category_code`, `type_code`, `sub_type_code`.
5. **Alkes Produk Template (v3):** `POST /kfa-v3/alkes/template`
   - JSON Body sama dengan varian tanpa `reference_code`.
