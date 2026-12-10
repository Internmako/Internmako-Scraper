# To-do fitur · Aradyzah (Data Pasokan Lowongan)

**Repo:** `Internmako/Internmako-Scraper` · **Cara kerja detail per tugas:** [`docs/onboarding/ARADYZAH.md`](../onboarding/ARADYZAH.md) · **Rujukan PRD utama:** `docs/PRD.md` di `Internmako-Web`

## Cara memakai daftar ini

1. Kerjakan item **dari atas ke bawah**. Ambil item paling atas yang belum dicentang.
2. Satu item = satu commit, dengan pesan commit **persis** seperti yang tertulis.
3. Centang item (`- [x]`) di file ini **di commit yang sama**.
4. Sebelum commit: `ruff check . && ruff format .`, `python scripts/validate_outputs.py`, `pytest -q`. Kalau gagal, perbaiki dulu.
5. Setiap tugas (A1, A2, …) punya branch sendiri. Setelah semua item di tugas itu tercentang, push dan buka PR ke `main`. Bryan yang me-merge.
6. Kalau item tidak jelas atau butuh mengubah `contracts/`, `scripts/`, atau `.github/`: berhenti, buat issue untuk Bryan.

## Aturan wajib (berlaku untuk semua item)

- Tidak pernah scraping LinkedIn, Instagram, Jobstreet, atau situs berlogin/CAPTCHA/anti-bot.
- Selalu cek `robots.txt`; jeda ≥ 5 detik per domain; pakai `USER_AGENT` dari `internmako_scraper`.
- Lowongan selalu `status: "draft"`. Tidak ada yang diterbitkan dari repo ini.
- Tes tanpa internet: pakai fixture di `tests/fixtures/`.
- Repo ini public: tidak ada kredensial atau data pribadi (nama/email/HP perekrut) di file mana pun.
- Format lowongan mengikuti `contracts/vacancy.schema.json`; id prodi dari `contracts/reference/study-programs.json` (mis. `s1-biologi`); slug skill dari `contracts/reference/skills-v1.json`.

---

## A1 — Registri sumber · branch `aradyzah/sources-registry`

PRD: F5.1, §21.1 · Selesai kalau: ≥ 40 sumber, semua punya keputusan `robots.txt`, validator lulus.

- [x] A1.1 `docs(sources): add sources notes template` — `sources/SOURCES.md` berisi tabel: id, nama, URL, tipe, isi `robots.txt` yang relevan, ToS, alasan boleh dipakai.
- [x] A1.2 `data(sources): add corporate and bumn career pages` — ≥ 10 sumber, termasuk yang punya kantor di Makassar.
- [x] A1.3 `data(sources): add research labs and university programs` — ≥ 10 sumber (BRIN, lab kampus, summer research luar negeri).
- [x] A1.4 `data(sources): add government internship programs` — ≥ 8 sumber instansi pemerintah.
- [x] A1.5 `data(sources): add greenhouse and lever public boards` — ≥ 10 papan publik startup.
- [ ] A1.6 `docs(sources): record robots.txt decision for every source` — setiap sumber punya `robotsAllowed` dan catatan di `SOURCES.md`; sumber yang dilarang ditandai `manual_curated`.

## A2 — Tabel normalisasi · branch `aradyzah/normalization`

PRD: F5.2, F4 · Selesai kalau: akurasi ≥ 95% per field pada contoh berlabel.

- [ ] A2.1 `feat(normalize): add normalization table loader` — `src/internmako_scraper/normalize/` memuat `config/normalization.json` dan menolak nilai di luar enum kontrak.
- [ ] A2.2 `data(config): add region mappings` — teks bebas lokasi → `makassar` / `indonesia_other` / `international`.
- [ ] A2.3 `data(config): add work mode and track mappings` — → `onsite`/`hybrid`/`remote` dan `corporate`/`research`/`government`.
- [ ] A2.4 `data(config): add pay status mappings` — "uang saku", "unpaid", "honorarium" → `paid`/`unpaid`/`unknown`.
- [ ] A2.5 `test(normalize): add labeled normalization cases` — ≥ 100 contoh berlabel di `tests/`.
- [ ] A2.6 `feat(normalize): report accuracy per field` — skrip mencetak akurasi tiap field; semua ≥ 95%.

## A3 — Batch lowongan nyata · branch `aradyzah/vacancies-batch-XX`

PRD: F4, F12, §25 · Selesai kalau: ≥ 150 lowongan total, tersebar di ≥ 8 rumpun jurusan, validator lulus.

- [ ] A3.1 `data(curated): add vacancies batch 01` — 30 lowongan di `curated/vacancies-batch-01.json`.
- [ ] A3.2 `data(curated): add vacancies batch 02` — 30 lowongan, utamakan rumpun non-IT.
- [ ] A3.3 `data(curated): add vacancies batch 03` — 30 lowongan, termasuk ≥ 10 jalur riset.
- [ ] A3.4 `data(curated): add vacancies batch 04` — 30 lowongan, termasuk ≥ 10 jalur pemerintah/BUMN.
- [ ] A3.5 `data(curated): add vacancies batch 05` — 30 lowongan, isi rumpun yang masih kurang.
- [ ] A3.6 `docs(curated): add coverage summary per major cluster` — tabel jumlah lowongan per rumpun di `curated/README.md`.

## A4 — Konektor papan publik · branch `aradyzah/connector-greenhouse-lever`

PRD: F5 kanal (2), §21.1 · Selesai kalau: konektor jalan dengan fixture offline, cek robots, jeda 5 detik, hasil lolos validator.

- [ ] A4.1 `feat(ingestion): add robots.txt guard` — fungsi yang menolak URL kalau `robots.txt` melarang, dengan tes fixture.
- [ ] A4.2 `feat(ingestion): add polite http client` — jeda ≥ 5 detik per domain, `USER_AGENT` resmi, timeout, menolak domain terlarang.
- [ ] A4.3 `feat(ingestion): add greenhouse board connector` — ambil dari API papan publik Greenhouse, tes memakai fixture JSON.
- [ ] A4.4 `feat(ingestion): add lever board connector` — sama untuk Lever.
- [ ] A4.5 `feat(ingestion): map connector output to vacancy drafts` — hasil dinormalisasi (A2) jadi lowongan `draft` sesuai kontrak.
- [ ] A4.6 `feat(ingestion): add dry-run command` — `python -m internmako_scraper.run --dry-run` menulis hasil ke file JSON lokal, bukan ke database.

## A5 — Frasa "sudah ditutup" · branch `aradyzah/closed-phrases`

PRD: F5.4, §21.2 · Selesai kalau: frasa ID & EN tercakup, kasus Google Forms tertangani, tes lulus.

- [ ] A5.1 `data(config): add closed phrases list` — `config/closed-phrases.json`, bahasa Indonesia & Inggris.
- [ ] A5.2 `feat(linkcheck): detect closed vacancy pages` — fungsi yang membaca status HTTP + isi halaman → `open` / `uncertain` / `closed`.
- [ ] A5.3 `test(linkcheck): cover google forms and 404 cases` — termasuk "is no longer accepting responses", 404/410, 403/5xx.
- [ ] A5.4 `feat(linkcheck): require two consecutive closed checks` — baru `closed` setelah 2 pemeriksaan beruntun (PRD F5.4).

## A6 — Metrik kualitas pasokan · branch `aradyzah/supply-metrics`

PRD: §25, F4 · Selesai kalau: notebook dan ringkasan menjawab keempat metrik.

- [ ] A6.1 `feat(metrics): add supply quality notebook` — `notebooks/supply-quality.ipynb` (tanpa output saat commit).
- [ ] A6.2 `docs(metrics): report active count and major coverage` — jumlah lowongan aktif dan sebaran per rumpun (target ≥ 150 dan ≥ 8 rumpun).
- [ ] A6.3 `docs(metrics): report broken links and verification age` — persentase link rusak (target < 3%) dan median umur verifikasi (target < 4 hari).
