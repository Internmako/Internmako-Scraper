# Progres · Aradyzah (Data Pasokan Lowongan)

Rangkuman tugas yang sudah selesai. Daftar to-do lengkap ada di [`docs/prd/ARADYZAH.md`](../docs/prd/ARADYZAH.md).

_Terakhir diperbarui: 2026-12-10_

## Status

| Tugas | Status | Branch |
|---|---|---|
| A1 · Registri sumber | ✅ Selesai, menunggu review PR | `aradyzah/sources-registry` |
| A2 · Tabel normalisasi | Belum mulai | `aradyzah/normalization` |
| A3 · Batch lowongan nyata | Belum mulai | `aradyzah/vacancies-batch-XX` |
| A4 · Konektor Greenhouse & Lever | Belum mulai | `aradyzah/connector-greenhouse-lever` |
| A5 · Frasa "sudah ditutup" | Belum mulai | `aradyzah/closed-phrases` |
| A6 · Metrik kualitas pasokan | Belum mulai | `aradyzah/supply-metrics` |

---

## A1 · Registri sumber lowongan

**Hasil:** [`sources/sources.json`](sources.json) dan [`sources/SOURCES.md`](SOURCES.md).
**Target:** ≥ 40 sumber, semuanya punya keputusan `robots.txt`, ketiga jalur terwakili, tanpa LinkedIn/Instagram. ✅ Tercapai.

### Angka

| Kelompok | Jumlah |
|---|---|
| Korporat & BUMN | 14 |
| Riset & kampus | 13 |
| Pemerintah | 12 |
| Papan Greenhouse & Lever | 13 |
| Portal lowongan publik | 11 |
| **Total** | **63** |

- **Jalur:** `corporate` 37 · `research` 13 · `government` 13.
- **Region:** `makassar` 16 · `indonesia_other` 39 · `international` 25.
- **Tipe sumber:** `rss_api` 13 (Greenhouse/Lever) · `manual_curated` 50 · `html_scraper` 0.
- **`robots.txt`:** 52 diizinkan, 11 tidak:
  - 5 dijawab 403: Pelindo, SIG, CIFOR-ICRAF, Prosple, UN Careers.
  - 1 dijawab 503: CERN.
  - 5 gagal diakses, lalu dianggap dilarang: PLN, BNI, Astra, BI, Magang Berdampak.

### Cara kerja

1. Menyusun daftar kandidat per jalur, dengan prioritas halaman karier resmi dan program yang punya kantor di Makassar.
2. Mengecek `robots.txt` tiap domain memakai skrip sementara (tidak di-commit): `USER_AGENT` resmi, jeda ≥ 5 detik per domain, berhenti setelah 3 kali gagal, dan halaman hanya dibuka kalau diizinkan.
3. Untuk Greenhouse/Lever: memastikan papan benar-benar ada lewat endpoint JSON publik. Dari 52 token yang dicoba, 20 papan ada dan 13 dipilih.
4. URL yang ternyata salah (404/pindah) dicari ulang di sumber resmi, lalu dicek lagi.
5. Mencatat setiap keputusan di `SOURCES.md` (baris `robots.txt`, tanggal cek, alasan).

### Keputusan penting

- **Semua halaman karier dan portal sementara `manual_curated`.** Struktur halamannya belum dicek (statis atau dimuat JavaScript), dan ToS belum dibaca. Sumber bisa dinaikkan ke `html_scraper` lewat PR terpisah.
- **`robots.txt` yang gagal diakses dianggap melarang** (`robotsAllowed: false`), supaya aman.
- **Situs dengan CAPTCHA/anti-bot hanya kurasi manual:** Bank Sulselbar, SMERU, Pemkot Makassar, Indeed.
- **Portal agregator** (Glints, Kalibrr, KitaLulus, dll.) hanya dipakai sebagai petunjuk. Setiap lowongan dicocokkan ke halaman resmi pemberi kerja.
- **LinkedIn, Instagram, dan Jobstreet tidak dimasukkan,** sesuai aturan proyek (`CLAUDE.md`, onboarding §4, `BLOCKED_DOMAINS`, dan validator).

### Issue yang diangkat ke Bryan

| Masalah | Penyelesaian |
|---|---|
| Format `sources.json` di onboarding berbeda dengan validator | Diselesaikan di PR #6: array, `sourceType`, `crawlIntervalHours`, plus `tracks`/`regions`/`notes` opsional |
| `src/internmako_scraper.egg-info/` ikut ter-commit | Diselesaikan di PR #6: dihapus dari git dan masuk `.gitignore` |
| Daftar area commit di `CONTRIBUTING.md` belum memuat `config`, `normalize`, `metrics` | Diajukan; sementara memakai pesan commit persis dari PRD |

### Yang masih perlu ditindaklanjuti

- [ ] Kolom **ToS** masih `belum ditinjau` untuk semua sumber.
- [ ] Buka manual URL yang belum terverifikasi otomatis: Pelindo, SIG, CIFOR-ICRAF, A*STAR SIPGA.
- [ ] Cari ATS yang dipakai startup Indonesia; sebagian besar tidak punya papan publik Greenhouse/Lever.
- [ ] Cek ulang papan Elastic (ada posisi magang atau tidak).
- [ ] Untuk Bryan: validator hanya memblokir `jobstreet.co.id`, padahal Jobstreet sekarang juga memakai `id.jobstreet.com`.

### Commit

| Commit | Isi |
|---|---|
| `docs(sources): add sources notes template` | A1.1: template `SOURCES.md` |
| `data(sources): add corporate and bumn career pages` | A1.2: 14 sumber |
| `data(sources): add research labs and university programs` | A1.3: 13 sumber |
| `data(sources): add government internship programs` | A1.4: 12 sumber |
| `data(sources): add greenhouse and lever public boards` | A1.5: 13 papan |
| `docs(sources): record robots.txt decision for every source` | A1.6: ringkasan keputusan `robots.txt` |
| `data(sources): add public job portals` | Tambahan: 11 portal lowongan publik |
| `docs(sources): add progress summary` | Dokumen ini |
