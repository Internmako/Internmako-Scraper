# Konfigurasi

- `normalization.json` (tugas A2): pemetaan teks bebas ke nilai baku (`region`, `mode`, `track`, `pay`).
- `countries.json` (tugas A3a.1): nama negara baku dan aliasnya untuk `locationCountry`.
- `closed-phrases.json` (tugas A5): frasa penanda lowongan sudah ditutup. Kalau memakai regex, harus kompatibel dengan JavaScript.

## Normalisasi (A2)

Kode: `src/internmako_scraper/normalize/` (`normalize_region`, `normalize_mode`, `normalize_track`, `normalize_pay`).
Loader menolak tabel yang memakai nilai di luar enum `contracts/vacancy.schema.json`.

Cek akurasi pada contoh berlabel (`tests/fixtures/normalization-labeled.json`, 129 contoh):

```bash
python -m internmako_scraper.normalize.accuracy
```

Hasil saat ini: region 100% (42), mode 100% (30), track 100% (32), pay 100% (25). Label "Kantor pusat" diubah ke `unknown` sejak A2.7.

Set held-out (`tests/fixtures/normalization-heldout.json`, 80 contoh): diambil acak (seed 20261219) dari 4.261 posting nyata hasil konektor pada 2026-12-19, **sebelum** aturan A2.7–A2.9 ditulis, tanpa input yang pernah dilihat di dry-run sebelumnya atau ada di set lama (satu kasus, mode "Hybrid", dibuang karena sudah ada di set lama). Dilabeli manual setelah aturan selesai.

```bash
python -m internmako_scraper.normalize.accuracy tests/fixtures/normalization-heldout.json
```

Hasil held-out: region 100% (45), filter magang 100% (16), mode 100% (9), pay 100% (10).
Catatan: sampel ini didominasi lokasi luar negeri (papan korporat global dan Ninja Van Malaysia), tanpa lokasi Indonesia/Makassar; ke-16 kasus filter semuanya bukan magang (judul magang sudah terpakai di dry-run sebelumnya); label dibuat oleh orang yang sama dengan penulis aturan. Perlu ditambah contoh Indonesia dari sumber manual.

Batasan:
- Contoh berlabel disusun bersamaan dengan aturan, jadi angka di atas optimistis. Ukur ulang dengan teks dari hasil `--dry-run` konektor.
- Lokasi yang tidak dikenal (mis. "Kantor pusat", "Remote", kota asing yang tidak ada di tabel) jadi `unknown` (None), bukan `indonesia_other`. Pemetaan konektor lalu mencoba judul dan kantor di sumber; kalau tetap tidak dikenal, posting ditahan di `out/<nama>-unresolved.json` untuk dilengkapi kurator.
- Pola "Kota, XX" dengan kode dua huruf besar selain `ID` dianggap luar negeri (kode negara bagian AS/Kanada atau kode negara). `Boise, ID` (Idaho) akan salah terbaca sebagai Indonesia.
- "Sulawesi Selatan" tanpa nama kota dianggap `indonesia_other`, bukan `makassar`.
- Teks tanpa penanda mode dianggap `onsite`; teks tanpa penanda bayaran tetap `unknown`.
- Kata riset di judul selalu menang atas tipe organisasi, kecuali frasa korporat seperti "market research", "UX research", "equity research", "R&D".

## Kota dan negara (A3a.1)

Kode: `src/internmako_scraper/normalize/location.py` (`parse_location`, `country_name`), dipakai `resolve_city_country` di `ingestion/mapping.py`.

- Urutan sumber: field terstruktur konektor (Workable `locations[0].city/country`, Lever `country`, JSON-LD `addressLocality`/`addressCountry`), lalu teks lokasi, lalu kantor Greenhouse. Kota dan negara diambil dari teks yang sama.
- Yang tidak tertulis dibiarkan kosong. Satu-satunya pengisian otomatis: negara "Indonesia" kalau region sudah terbaca Indonesia (mis. lokasi "Jakarta" saja).
- Kode negara dua huruf hanya dibaca dari field negara terstruktur; di teks bebas ("Denver, CO", "Indianapolis, IN") itu kode negara bagian, jadi negara kosong. Pengecualian: `US`, `UK`.
- Teks berisi daftar banyak kota (lebih dari 3 bagian, atau dua negara berbeda) dianggap bukan alamat: kota dan negara kosong. Dari beberapa tempat ("Jakarta / Kuala Lumpur") diambil yang pertama.
- Negara di luar `countries.json` dibiarkan kosong.

## Tag keahlian (A3a.2)

Kode: `src/internmako_scraper/normalize/skills.py` (`tag_skills`, `job_sections`), memakai `contracts/reference/skills.json` apa adanya.

- Teks yang dibaca: judul + deskripsi lengkap dari konektor (Greenhouse `content`, Lever `descriptionPlain` + `lists` + `additionalPlain`, JSON-LD `description`/`responsibilities`/`qualifications`/`skills`), tanpa bagian "About <perusahaan>", benefit, EEO/privasi. Workable widget tidak memberi deskripsi, jadi hanya judul.
- Nama dan alias ≥ 4 karakter: kata utuh, tidak peka huruf besar/kecil.
- Istilah ≤ 3 karakter: harus berdiri sendiri, ditulis sebagai singkatan (huruf besar, atau persis seperti nama taksonomi: `Git`, `R`, `C++`), dan untuk singkatan bermakna ganda (`R`, `TS`, `JS`, `PY`, `ML`, `EO`, `MC`, `LAS`, `KIA`, `MCH`, `DOE`, `EQ`, `PPI`, `SDM`) harus ada kata konteks di teks yang sama (`SHORT_CONTEXT`).
- Deskripsi lengkap tidak ditulis ke lowongan; `descriptionMd` tetap ringkasan ≤ 500 karakter.

## Prodi (A2, diperketat di A3a.4)

`studyPrograms.rules[]`: `keywords` (kata utuh di judul/departemen) -> `programs`; `exclude` opsional membatalkan aturan kalau ada di teks yang sama. Kata SDM umum ("HR", "people operations", "recruiting") hanya memetakan ke Manajemen, dan dibatalkan di konteks teknologi ("HR Technology" pada judul engineer). Psikologi hanya dari kata yang khas ("psychology", "organizational development", "psikotes", ...). "Operations" saja -> Manajemen; Teknik Industri butuh kata seperti "supply chain", "logistics", "warehouse".
