# Internmako-Scraper

Pengumpul lowongan magang untuk [Internmako](https://github.com/Internmako): platform gratis buat mahasiswa Unhas mencari magang korporat, riset, dan instansi pemerintah.
Platform independen karya mahasiswa — bukan sistem resmi Universitas Hasanuddin.

Repo ini **tidak di-deploy ke server**. Nanti ia berjalan sebagai workflow GitHub Actions terjadwal yang:

1. mengambil lowongan dari sumber yang **diizinkan** (API papan Greenhouse/Lever, RSS, halaman publik kampus/pemerintah),
2. merapikannya ke format aplikasi (`contracts/vacancy.schema.json`),
3. menulisnya ke Firestore **hanya sebagai `draft`**, lalu kurator menyetujuinya di konsol admin `Internmako-Web`,
4. mengecek tautan lowongan yang sudah tayang setiap 72 jam dan menandai yang `uncertain` atau `closed`.

## Pemilik

| Area | Pemilik | To-do fitur | Panduan tugas |
|---|---|---|---|
| Registri sumber (A1, selesai) | Aradyzah | [docs/prd/ARADYZAH.md](docs/prd/ARADYZAH.md) | [docs/onboarding/ARADYZAH.md](docs/onboarding/ARADYZAH.md) |
| Normalisasi, konektor, cek tautan, kurasi, metrik (A2–A8) | Bryan | [docs/prd/BRYAN.md](docs/prd/BRYAN.md) | [docs/onboarding/ARADYZAH.md](docs/onboarding/ARADYZAH.md) |
| Kontrak data, CI, workflow terjadwal, secrets | Bryan | — | — |

## Struktur

```
src/internmako_scraper/   ← paket Python (connectors/, normalize/, linkcheck/)
sources/                  ← registri sumber + catatan robots.txt/ToS
config/                   ← tabel normalisasi, frasa "sudah ditutup"
curated/                  ← lowongan hasil kurasi manual (JSON, status draft)
notebooks/                ← eksplorasi & metrik pasokan
tests/fixtures/           ← respons/halaman tersimpan (tes tidak memakai internet)
contracts/                ← format data dari aplikasi (jangan diedit)
scripts/                  ← validasi & cek kebersihan (dipakai CI)
```

## Mulai cepat

```bash
git clone https://github.com/Internmako/Internmako-Scraper.git
cd Internmako-Scraper
python -m venv .venv
# Windows: .venv\Scripts\activate    Mac/Linux: source .venv/bin/activate
pip install -e ".[dev]"
python scripts/validate_outputs.py
pytest -q
```

## Menjalankan konektor (dry-run)

```bash
python -m internmako_scraper.run --dry-run                              # semua sumber rss_api
python -m internmako_scraper.run --dry-run --source greenhouse-xendit   # satu sumber
```

Konektor (Greenhouse, Lever, Workable, Ashby, SmartRecruiters) hanya membaca sumber `rss_api` dengan `robotsAllowed: true`, lewat klien yang cek `robots.txt`, jeda ≥ 5 detik per domain, dan berhenti setelah 3 kegagalan beruntun.
Sumber `html_scraper` dibaca lewat adaptor JobPosting JSON-LD, dan dilewati kalau halamannya 401/403 atau berisi formulir login/CAPTCHA. Hanya posisi magang/intern/trainee yang disimpan, dan hanya yang berlokasi di Indonesia atau remote dan terbuka untuk pelamar Indonesia (luar negeri onsite/hybrid dibuang; remote dibuang kalau lokasi atau deskripsi lengkapnya membatasi ke negara lain dan tidak menyebut Indonesia/Asia Tenggara/APAC). Jumlah yang dibuang per alasan dicetak dan ditulis ke `out/<nama>-dropped.json`. Hasil ditulis ke `out/dry-run-YYYY-MM-DD.json` (tidak di-commit) sebagai lowongan `draft`; tidak ada yang ditulis ke database. Posting yang lokasinya tidak dikenali (termasuk remote tanpa negara, mis. "Remote - APAC") ditahan di `out/<nama>-unresolved.json`.

## Aturan scraping (tidak bisa ditawar)

- **Tidak pernah** scraping LinkedIn, Instagram, Jobstreet, atau situs yang butuh login, punya CAPTCHA, atau anti-bot.
- **Selalu cek `robots.txt`** sebelum mengambil otomatis. Kalau dilarang, sumber itu hanya lewat kurasi manual.
- **Sopan:** minimal 5 detik antar-request ke domain yang sama, `User-Agent: InternMakoLinkChecker/1.0 (+https://github.com/Internmako/Internmako-Scraper)`.
- Simpan **ringkasan** + tautan ke sumber asli, bukan salinan halaman.
- Domain baru harus disetujui Bryan lewat PR ke `sources/sources.json`.
- Repo ini **public**: tidak ada API key, service account, atau data pribadi di kode maupun di riwayat commit. Kredensial Firestore hanya ada di GitHub Secrets.

Aturan kerja git ada di [CONTRIBUTING.md](CONTRIBUTING.md).
