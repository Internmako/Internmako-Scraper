# To-do fitur · Bryan (Konektor tambahan)

**Repo:** `Internmako/Internmako-Scraper` · **Rujukan PRD utama:** `docs/PRD.md` di `Internmako-Web` (F5 kanal 2, §21)

Tugas ini melengkapi konektor Greenhouse/Lever (A4) milik Aradyzah. Pakai format dan aturan yang sama dengan [`ARADYZAH.md`](ARADYZAH.md).

## Cara memakai daftar ini

1. Kerjakan item **dari atas ke bawah**. Ambil item paling atas yang belum dicentang.
2. Satu item = satu commit, dengan pesan commit **persis** seperti yang tertulis.
3. Centang item (`- [x]`) di file ini **di commit yang sama**.
4. Sebelum commit: `ruff check . && ruff format .`, `python scripts/validate_outputs.py`, `pytest -q`.
5. Setiap tugas punya branch sendiri. Setelah semua item satu tugas tercentang, push dan buka PR ke `main`.

## Ketergantungan

- **Pakai ulang, jangan duplikasi.** Penjaga `robots.txt` (A4.1), klien HTTP sopan (A4.2), dan pemetaan ke lowongan `draft` (A4.5) adalah milik A4. Kalau sudah ada di `main`, pakai itu. Kalau belum, mulai A7 setelah A4.1 dan A4.2 di-merge, atau sepakati dulu dengan Aradyzah siapa yang mengerjakannya.
- Normalisasi teks bebas (region, mode, jalur, pembayaran) memakai hasil A2 (`config/normalization.json`). Sebelum A2 di-merge, konektor cukup menyimpan teks aslinya; jangan membuat tabel normalisasi kedua.

## Aturan wajib (berlaku untuk semua item)

- Hanya endpoint **publik** yang memang disediakan untuk dibaca (API papan lowongan, data terstruktur di halaman karier). Tidak memakai login, token pribadi, atau endpoint internal.
- Cek `robots.txt`; jeda ≥ 5 detik per domain; pakai `USER_AGENT` dan `is_blocked_host()` dari `internmako_scraper`.
- Tidak pernah LinkedIn, Instagram, Jobstreet, atau situs berlogin/CAPTCHA/anti-bot.
- Simpan ringkasan + tautan ke lowongan asli, bukan salinan penuh deskripsi. Tidak menyimpan nama/email/HP perekrut.
- Lowongan selalu `status: "draft"`. Tes tanpa internet, pakai fixture di `tests/fixtures/`.
- Sumber baru masuk lewat PR ke `sources/sources.json` beserta catatan di `sources/SOURCES.md`.

---

## A7 — Konektor Ashby, Workable & SmartRecruiters · branch `bryan/connector-ats`

PRD: F5 kanal (2), §21.1 · Selesai kalau: ketiga konektor jalan dengan fixture offline, hasilnya lolos validator, dan minimal 5 papan nyata baru terdaftar di `sources.json`.

- [ ] A7.1 `docs(sources): survey ats used by indonesian companies` — di `sources/SOURCES.md`, catat perusahaan/startup Indonesia yang memakai Ashby, Workable, SmartRecruiters, atau ATS publik lain, beserta URL papannya dan hasil cek `robots.txt`.
- [ ] A7.2 `feat(connectors): add ashby job board connector` — API papan publik Ashby, tes dengan fixture JSON.
- [ ] A7.3 `feat(connectors): add workable job board connector` — sama untuk Workable.
- [ ] A7.4 `feat(connectors): add smartrecruiters job board connector` — sama untuk SmartRecruiters.
- [ ] A7.5 `feat(connectors): filter internship postings` — hanya posisi magang/intern/trainee (judul + jenis kerja), dengan tes kasus positif dan negatif dalam bahasa Indonesia dan Inggris.
- [ ] A7.6 `data(sources): register ats boards` — papan nyata hasil A7.1 masuk `sources/sources.json` sebagai `rss_api`.

## A8 — Adaptor JobPosting JSON-LD · branch `bryan/jsonld-adapter`

PRD: F5 kanal (3), §21.1 · Selesai kalau: adaptor membaca `JobPosting` schema.org dari halaman karier yang diizinkan `robots.txt`, dengan tes fixture HTML, dan hasilnya lolos validator.

- [ ] A8.1 `feat(connectors): parse jobposting json-ld from html` — ambil semua `<script type="application/ld+json">` berisi `JobPosting` (termasuk di dalam `@graph` dan array), abaikan JSON rusak tanpa crash.
- [ ] A8.2 `feat(connectors): map jobposting fields to vacancy drafts` — `title`, `hiringOrganization`, `jobLocation`, `jobLocationType` (TELECOMMUTE → remote), `employmentType` (INTERN), `validThrough` → `deadline`, `datePosted` → `openedAt`, `url` → `applicationUrl`.
- [ ] A8.3 `test(connectors): add jsonld fixtures from varied sites` — minimal 5 fixture HTML dengan bentuk berbeda (objek tunggal, array, `@graph`, tanggal tanpa jam, tanpa `validThrough`).
- [ ] A8.4 `feat(connectors): skip pages disallowed by robots or behind login` — tolak kalau `robots.txt` melarang, respons 401/403, atau halaman berisi formulir login/CAPTCHA.
- [ ] A8.5 `data(sources): promote verified career pages to jsonld` — sumber `manual_curated` yang terbukti punya `JobPosting` dan diizinkan `robots.txt` dinaikkan jadi `html_scraper`, dengan alasan di `SOURCES.md`.
