# To-do fitur · Bryan (Data Pasokan Lowongan)

**Repo:** `Internmako/Internmako-Scraper` · **Rujukan PRD utama:** `docs/PRD.md` di `Internmako-Web` (F5 kanal 2, §21)

A1 (registri 63 sumber) sudah diselesaikan Aradyzah; hasilnya ada di `sources/`. Sejak Des 2026, A2–A8 dikerjakan Bryan.

**Urutan kerja:** A2 → A4 → A5 → A7 → A8 → A2b → A3 → A6. Konektor dibuat dulu supaya batch lowongan (A3) bisa memakai hasil `--dry-run` sebagai bahan, lalu metrik (A6) dihitung dari data yang sudah ada.

## Cara memakai daftar ini

1. Kerjakan item **dari atas ke bawah**. Ambil item paling atas yang belum dicentang.
2. Satu item = satu commit, dengan pesan commit **persis** seperti yang tertulis.
3. Centang item (`- [x]`) di file ini **di commit yang sama**.
4. Sebelum commit: `ruff check . && ruff format .`, `python scripts/validate_outputs.py`, `pytest -q`.
5. Setiap tugas punya branch sendiri. Setelah semua item satu tugas tercentang, push dan buka PR ke `main`.

## Ketergantungan

- A4.5, A7, dan A8 memetakan teks bebas lewat normalisasi A2 (`config/normalization.json`). Jangan membuat tabel normalisasi kedua.
- A7 dan A8 memakai penjaga `robots.txt` (A4.1), klien HTTP sopan (A4.2), dan pemetaan ke lowongan `draft` (A4.5). Jangan menduplikasi.
- Skill pakai slug dari `contracts/reference/skills-v1.json` atau `contracts/reference/skills.json` (241 skill v2 dari `Internmako-ML`, rilis taksonomi Zizah). Prodi pakai `contracts/reference/study-programs.json`.

## Aturan wajib (berlaku untuk semua item)

- Hanya endpoint **publik** yang memang disediakan untuk dibaca (API papan lowongan, data terstruktur di halaman karier). Tidak memakai login, token pribadi, atau endpoint internal.
- Cek `robots.txt`; jeda ≥ 5 detik per domain; pakai `USER_AGENT` dan `is_blocked_host()` dari `internmako_scraper`.
- Tidak pernah LinkedIn, Instagram, Jobstreet, atau situs berlogin/CAPTCHA/anti-bot.
- Simpan ringkasan + tautan ke lowongan asli, bukan salinan penuh deskripsi. Tidak menyimpan nama/email/HP perekrut.
- Lowongan selalu `status: "draft"`. Tes tanpa internet, pakai fixture di `tests/fixtures/`.
- Sumber baru masuk lewat PR ke `sources/sources.json` beserta catatan di `sources/SOURCES.md`.

---

## A2 — Tabel normalisasi · branch `bryan/normalization`

PRD: F5.2, F4 · Selesai kalau: akurasi ≥ 95% per field pada contoh berlabel.

- [x] A2.1 `feat(normalize): add normalization table loader` — `src/internmako_scraper/normalize/` memuat `config/normalization.json` dan menolak nilai di luar enum kontrak.
- [x] A2.2 `data(config): add region mappings` — teks bebas lokasi → `makassar` / `indonesia_other` / `international`.
- [x] A2.3 `data(config): add work mode and track mappings` — → `onsite`/`hybrid`/`remote` dan `corporate`/`research`/`government`.
- [x] A2.4 `data(config): add pay status mappings` — "uang saku", "unpaid", "honorarium" → `paid`/`unpaid`/`unknown`.
- [x] A2.5 `test(normalize): add labeled normalization cases` — ≥ 100 contoh berlabel di `tests/`.
- [x] A2.6 `feat(normalize): report accuracy per field` — skrip mencetak akurasi tiap field; semua ≥ 95%.

### A2b — Perbaikan normalisasi dari data nyata · branch `bryan/normalization-fixes`

Dikerjakan **sebelum A3**. Konektor jalan berulang, jadi koreksi harus di tabel/aturan, bukan per lowongan di file batch (koreksi per lowongan akan tertimpa di jalan berikutnya).

- [x] A2.7 `fix(normalize): map foreign locations to international` — kota/negara di luar Indonesia (mis. Bucharest, Belgrade, Detroit) jadi `international`. Kenali nama negara dan kota besar dunia, serta pola "Kota, Negara"; yang tidak dikenal jatuh ke `unknown`, bukan `indonesia_other`.
- [x] A2.8 `fix(connectors): exclude staff roles that mention intern` — "Intern Program Manager", "Internship Coordinator", "Internal …" bukan posisi magang. Kata intern/magang/trainee harus menjadi peran, bukan objek yang dikelola.
- [x] A2.9 `fix(normalize): read paid status from titles` — "Paid Internship", "Magang Berbayar", "uang saku" di judul → `paid`.
- [x] A2.10 `test(normalize): add held-out cases from real postings` — ≥ 60 contoh dari hasil `--dry-run` nyata yang **tidak** dipakai saat menulis aturan, dilabeli manual; laporkan akurasi di set ini terpisah dari set lama.

## A4 — Konektor papan publik · branch `bryan/connector-greenhouse-lever`

PRD: F5 kanal (2), §21.1 · Selesai kalau: konektor jalan dengan fixture offline, cek robots, jeda 5 detik, hasil lolos validator.

- [x] A4.1 `feat(ingestion): add robots.txt guard` — fungsi yang menolak URL kalau `robots.txt` melarang, dengan tes fixture.
- [x] A4.2 `feat(ingestion): add polite http client` — jeda ≥ 5 detik per domain, `USER_AGENT` resmi, timeout, menolak domain terlarang.
- [x] A4.3 `feat(ingestion): add greenhouse board connector` — ambil dari API papan publik Greenhouse, tes memakai fixture JSON.
- [x] A4.4 `feat(ingestion): add lever board connector` — sama untuk Lever.
- [x] A4.5 `feat(ingestion): map connector output to vacancy drafts` — hasil dinormalisasi (A2) jadi lowongan `draft` sesuai kontrak.
- [x] A4.6 `feat(ingestion): add dry-run command` — `python -m internmako_scraper.run --dry-run` menulis hasil ke file JSON lokal, bukan ke database.

## A5 — Frasa "sudah ditutup" · branch `bryan/closed-phrases`

PRD: F5.4, §21.2 · Selesai kalau: frasa ID & EN tercakup, kasus Google Forms tertangani, tes lulus.

- [x] A5.1 `data(config): add closed phrases list` — `config/closed-phrases.json`, bahasa Indonesia & Inggris.
- [x] A5.2 `feat(linkcheck): detect closed vacancy pages` — fungsi yang membaca status HTTP + isi halaman → `open` / `uncertain` / `closed`.
- [x] A5.3 `test(linkcheck): cover google forms and 404 cases` — termasuk "is no longer accepting responses", 404/410, 403/5xx.
- [x] A5.4 `feat(linkcheck): require two consecutive closed checks` — baru `closed` setelah 2 pemeriksaan beruntun (PRD F5.4).

## A7 — Konektor Ashby, Workable & SmartRecruiters · branch `bryan/connector-ats`

PRD: F5 kanal (2), §21.1 · Selesai kalau: ketiga konektor jalan dengan fixture offline, hasilnya lolos validator, dan minimal 5 papan nyata baru terdaftar di `sources.json`.

- [x] A7.1 `docs(sources): survey ats used by indonesian companies` — di `sources/SOURCES.md`, catat perusahaan/startup Indonesia yang memakai Ashby, Workable, SmartRecruiters, atau ATS publik lain, beserta URL papannya dan hasil cek `robots.txt`.
- [x] A7.2 `feat(connectors): add ashby job board connector` — API papan publik Ashby, tes dengan fixture JSON.
- [x] A7.3 `feat(connectors): add workable job board connector` — sama untuk Workable.
- [x] A7.4 `feat(connectors): add smartrecruiters job board connector` — sama untuk SmartRecruiters.
- [x] A7.5 `feat(connectors): filter internship postings` — hanya posisi magang/intern/trainee (judul + jenis kerja), dengan tes kasus positif dan negatif dalam bahasa Indonesia dan Inggris.
- [x] A7.6 `data(sources): register ats boards` — papan nyata hasil A7.1 masuk `sources/sources.json` sebagai `rss_api`.

## A8 — Adaptor JobPosting JSON-LD · branch `bryan/jsonld-adapter`

PRD: F5 kanal (3), §21.1 · Selesai kalau: adaptor membaca `JobPosting` schema.org dari halaman karier yang diizinkan `robots.txt`, dengan tes fixture HTML, dan hasilnya lolos validator.

- [x] A8.1 `feat(connectors): parse jobposting json-ld from html` — ambil semua `<script type="application/ld+json">` berisi `JobPosting` (termasuk di dalam `@graph` dan array), abaikan JSON rusak tanpa crash.
- [x] A8.2 `feat(connectors): map jobposting fields to vacancy drafts` — `title`, `hiringOrganization`, `jobLocation`, `jobLocationType` (TELECOMMUTE → remote), `employmentType` (INTERN), `validThrough` → `deadline`, `datePosted` → `openedAt`, `url` → `applicationUrl`.
- [x] A8.3 `test(connectors): add jsonld fixtures from varied sites` — minimal 5 fixture HTML dengan bentuk berbeda (objek tunggal, array, `@graph`, tanggal tanpa jam, tanpa `validThrough`).
- [x] A8.4 `feat(connectors): skip pages disallowed by robots or behind login` — tolak kalau `robots.txt` melarang, respons 401/403, atau halaman berisi formulir login/CAPTCHA.
- [x] A8.5 `data(sources): promote verified career pages to jsonld` — sumber `manual_curated` yang terbukti punya `JobPosting` dan diizinkan `robots.txt` dinaikkan jadi `html_scraper`, dengan alasan di `SOURCES.md`.

## A3 — Batch lowongan nyata · branch `bryan/vacancies`

PRD: F4, F12, §25 · Selesai kalau: ≥ 150 lowongan total, tersebar di ≥ 8 rumpun jurusan, validator lulus.

Satu branch untuk seluruh A3 (`bryan/vacancies`), satu commit per batch. Buka PR setelah A3.6.

Setiap lowongan harus **nyata dan masih buka**: halaman resminya sudah dibuka dan dicek (oleh orang, atau lewat konektor/adaptor yang patuh `robots.txt`), `sourceUrl` dan `applicationUrl` mengarah ke halaman resmi pemberi kerja, dan `lastVerifiedAt` diisi tanggal pengecekan. **Dilarang** mengarang lowongan, organisasi, tanggal, atau tautan. Kalau satu field tidak tertulis di sumbernya, isi `null`/`unknown`, jangan ditebak. Hasil konektor A4/A7/A8 boleh dipakai sebagai bahan, tetap dicek per lowongan.

**Keputusan Bryan (2026-12-19):** hanya lowongan **di Indonesia** atau **remote yang terbuka untuk pelamar dari Indonesia**. Lowongan luar negeri yang onsite/hybrid dibuang (biasanya hanya untuk mahasiswa atau pemegang izin kerja di negara itu). Riset internasional (OIST, KAUST, dll.) masuk lewat kurasi manual, bukan konektor. Jumlah per batch boleh kurang dari 30; sisanya ditambah admin secara manual di konsol Web.

### A3a — Perbaikan sebelum batch dibuat ulang

- [x] A3a.1 `feat(normalize): extract location city and country` — isi `locationCity` dan `locationCountry` dari data konektor (lokasi, kantor, JSON-LD). Kalau tidak tertulis, biarkan kosong; jangan ditebak.
- [x] A3a.2 `feat(normalize): tag skills from taxonomy aliases` — cocokkan nama + alias dari `contracts/reference/skills.json` ke judul, kualifikasi, dan tanggung jawab (kata utuh, tidak peka huruf besar/kecil). Alias ≤ 3 huruf (`ts`, `ml`, `qa`, `mc`, …) hanya dicocokkan kalau berdiri sendiri dan konteksnya jelas. Tes dengan kasus positif dan negatif.
- [x] A3a.3 `feat(connectors): keep indonesia or remote roles open to indonesia` — buang posting luar negeri yang onsite/hybrid. Posting remote disimpan hanya kalau deskripsi **lengkap** (sebelum diringkas) tidak membatasi ke negara lain, atau menyebut Indonesia/Asia Tenggara/APAC/worldwide. Posting yang dibuang dicatat jumlahnya per alasan.
- [x] A3a.4 `fix(normalize): tighten study program mapping` — kata seperti "HR", "operations", "people" saja tidak cukup untuk memetakan ke Psikologi; tambah kasus uji untuk "Forward Deployed Engineer Intern (HR Technology)" dan "Institutional Operations Intern".
- [ ] A3a.5 `data(curated): rebuild batches 01 and 02 with new filters` — buat ulang `vacancies-batch-01.json` dan `-02.json` dari dry-run baru, cek ulang tiap lowongan dengan detektor "sudah ditutup", `lastVerifiedAt` hari ini. Batch 01 = korporat Indonesia, batch 02 = remote terbuka untuk Indonesia + sisa korporat Indonesia.

- [x] A3.1 `data(curated): add vacancies batch 01` — maks. 30 lowongan (dibuat ulang di A3a.5) di `curated/vacancies-batch-01.json`.
- [x] A3.2 `data(curated): add vacancies batch 02` — maks. 30 lowongan (dibuat ulang di A3a.5), utamakan rumpun non-IT.
- [ ] A3.3 `data(curated): add vacancies batch 03` — 30 lowongan, termasuk ≥ 10 jalur riset.
- [ ] A3.4 `data(curated): add vacancies batch 04` — 30 lowongan, termasuk ≥ 10 jalur pemerintah/BUMN.
- [ ] A3.5 `data(curated): add vacancies batch 05` — 30 lowongan, isi rumpun yang masih kurang.
- [ ] A3.6 `docs(curated): add coverage summary per major cluster` — tabel jumlah lowongan per rumpun di `curated/README.md`.

## A6 — Metrik kualitas pasokan · branch `bryan/supply-metrics`

PRD: §25, F4 · Selesai kalau: notebook dan ringkasan menjawab keempat metrik.

- [ ] A6.1 `feat(metrics): add supply quality notebook` — `notebooks/supply-quality.ipynb` (tanpa output saat commit).
- [ ] A6.2 `docs(metrics): report active count and major coverage` — jumlah lowongan aktif dan sebaran per rumpun (target ≥ 150 dan ≥ 8 rumpun).
- [ ] A6.3 `docs(metrics): report broken links and verification age` — persentase link rusak (target < 3%) dan median umur verifikasi (target < 4 hari).
