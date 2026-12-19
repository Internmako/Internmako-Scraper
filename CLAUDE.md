# CLAUDE.md — Internmako-Scraper

Kalau kamu (Claude Code atau asisten AI lain) membantu di repo ini, ikuti aturan ini.

- Cari tahu dulu kamu membantu siapa (Aradyzah atau Bryan). Lalu baca, berurutan:
  1. `docs/prd/<NAMA>.md` (`ARADYZAH.md` atau `BRYAN.md`): to-do fitur bernomor. Kerjakan item paling atas yang belum dicentang, satu item = satu commit dengan pesan persis seperti tertulis, dan centang item itu (`- [x]`) di commit yang sama. Buka PR setelah semua item satu tugas selesai.
  2. `docs/onboarding/ARADYZAH.md`: langkah kerja per tugas, nama branch, format file (berlaku juga untuk Bryan).
  3. `README.md` dan `CONTRIBUTING.md`.
- Satu tugas (mis. A1 atau A4) = satu branch = satu PR. Jangan mengerjakan hal yang tidak ada di daftar.
- Kalau spesifikasi tidak menjawab, berhenti dan sarankan membuat issue untuk Bryan; jangan menebak.
- Jangan pernah scraping LinkedIn, Instagram, Jobstreet, atau situs berlogin/CAPTCHA/anti-bot. Jangan menembus pembatasan apa pun.
- Cek `robots.txt` sebelum fetch otomatis; jeda ≥ 5 detik per domain; pakai `USER_AGENT` dan `is_blocked_host()` dari `internmako_scraper`.
- Jangan mengerjakan item milik orang lain. Kalau butuh kode dari tugas orang lain yang belum ada di `main`, berhenti dan sarankan koordinasi.
- Domain baru hanya lewat PR ke `sources/sources.json` yang disetujui Bryan.
- **Jangan pernah menebak URL, slug akun, atau id** (mis. mencoba `apply.workable.com/api/.../accounts/<nama>` untuk banyak nama). Itu dianggap memindai dan membuat kita diblokir. Papan ATS hanya didaftarkan kalau tautannya ditemukan langsung di halaman karier resmi perusahaan.
- Kalau sebuah host menjawab 429 atau 403 berulang, **berhenti memakai host itu untuk sisa sesi**, catat di laporan, dan lanjutkan dengan sumber lain. Jangan menunggu lalu mencoba ulang berkali-kali.
- Tes tidak boleh memakai internet: pakai fixture di `tests/fixtures/`.
- Repo ini public: jangan pernah menulis kredensial, service account, atau data pribadi ke file mana pun.
- Lowongan yang ditulis selalu `status: "draft"`. Jangan pernah menerbitkan (`open`) dari sini.
- Jangan ubah `contracts/`, `scripts/`, `.github/`. Jangan commit ke `main`, jangan rebase, jangan force push.
- Sebelum commit: `ruff check .`, `python scripts/validate_outputs.py`, `pytest -q`.
