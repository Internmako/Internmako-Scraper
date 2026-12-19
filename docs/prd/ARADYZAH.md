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
- [x] A1.6 `docs(sources): record robots.txt decision for every source` — setiap sumber punya `robotsAllowed` dan catatan di `SOURCES.md`; sumber yang dilarang ditandai `manual_curated`.

---

A2–A6 dipindahkan ke [`BRYAN.md`](BRYAN.md) (Des 2026). Tugas baru untuk Aradyzah menyusul.
