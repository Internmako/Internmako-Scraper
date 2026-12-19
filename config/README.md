# Konfigurasi

- `normalization.json` (tugas A2): pemetaan teks bebas ke nilai baku (`region`, `mode`, `track`, `pay`).
- `closed-phrases.json` (tugas A5): frasa penanda lowongan sudah ditutup. Kalau memakai regex, harus kompatibel dengan JavaScript.

## Normalisasi (A2)

Kode: `src/internmako_scraper/normalize/` (`normalize_region`, `normalize_mode`, `normalize_track`, `normalize_pay`).
Loader menolak tabel yang memakai nilai di luar enum `contracts/vacancy.schema.json`.

Cek akurasi pada contoh berlabel (`tests/fixtures/normalization-labeled.json`, 129 contoh):

```bash
python -m internmako_scraper.normalize.accuracy
```

Hasil saat ini: region 100% (42), mode 100% (30), track 100% (32), pay 100% (25).

Batasan:
- Contoh berlabel disusun bersamaan dengan aturan, jadi angka di atas optimistis. Ukur ulang dengan teks dari hasil `--dry-run` konektor.
- Teks lokasi tanpa nama kota/negara (mis. "Kantor pusat", "Remote") jatuh ke default `indonesia_other`.
- "Sulawesi Selatan" tanpa nama kota dianggap `indonesia_other`, bukan `makassar`.
- Teks tanpa penanda mode dianggap `onsite`; teks tanpa penanda bayaran tetap `unknown`.
- Kata riset di judul selalu menang atas tipe organisasi, kecuali frasa korporat seperti "market research", "UX research", "equity research", "R&D".
