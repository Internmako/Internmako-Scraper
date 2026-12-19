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

Hasil saat ini: region 100% (42), mode 100% (30), track 100% (32), pay 100% (25). Label "Kantor pusat" diubah ke `unknown` sejak A2.7.

Batasan:
- Contoh berlabel disusun bersamaan dengan aturan, jadi angka di atas optimistis. Ukur ulang dengan teks dari hasil `--dry-run` konektor.
- Lokasi yang tidak dikenal (mis. "Kantor pusat", "Remote", kota asing yang tidak ada di tabel) jadi `unknown` (None), bukan `indonesia_other`. Pemetaan konektor lalu mencoba judul dan kantor di sumber; kalau tetap tidak dikenal, posting ditahan di `out/<nama>-unresolved.json` untuk dilengkapi kurator.
- Pola "Kota, XX" dengan kode dua huruf besar selain `ID` dianggap luar negeri (kode negara bagian AS/Kanada atau kode negara). `Boise, ID` (Idaho) akan salah terbaca sebagai Indonesia.
- "Sulawesi Selatan" tanpa nama kota dianggap `indonesia_other`, bukan `makassar`.
- Teks tanpa penanda mode dianggap `onsite`; teks tanpa penanda bayaran tetap `unknown`.
- Kata riset di judul selalu menang atas tipe organisasi, kecuali frasa korporat seperti "market research", "UX research", "equity research", "R&D".
