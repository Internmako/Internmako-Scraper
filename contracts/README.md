# Kontrak data (jangan diedit)

File di folder ini **disalin dari `Internmako-Web`** dan menjadi sumber kebenaran format data:

- `*.schema.json`: JSON Schema hasil ekspor skema Zod aplikasi (`src/db/models`).
- `reference/`: data acuan yang sedang dipakai aplikasi (109 skill v1, 13 kategori skill, 15 fakultas, 62 prodi). `skills.json` = taksonomi v2 (241 skill) dari rilis `Internmako-ML`; 109 slug v1 tetap ada di dalamnya.

Kalau format di sini terasa salah atau kurang, buat issue dan tag Bryan. Hanya Bryan yang memperbarui folder ini
(lewat PR sinkron dari `Internmako-Web`).
