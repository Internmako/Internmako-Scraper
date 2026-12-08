# CLAUDE.md — Internmako-Scraper

Kalau kamu (Claude Code atau asisten AI lain) membantu di repo ini, ikuti aturan ini.

- Baca `README.md`, `CONTRIBUTING.md`, dan `docs/onboarding/ARADYZAH.md` sebelum mengubah apa pun.
- Jangan pernah scraping LinkedIn, Instagram, Jobstreet, atau situs berlogin/CAPTCHA/anti-bot. Jangan menembus pembatasan apa pun.
- Cek `robots.txt` sebelum fetch otomatis; jeda ≥ 5 detik per domain; pakai `USER_AGENT` dari `internmako_scraper`.
- Domain baru hanya lewat PR ke `sources/sources.json` yang disetujui Bryan.
- Tes tidak boleh memakai internet: pakai fixture di `tests/fixtures/`.
- Repo ini public: jangan pernah menulis kredensial, service account, atau data pribadi ke file mana pun.
- Lowongan yang ditulis selalu `status: "draft"`. Jangan pernah menerbitkan (`open`) dari sini.
- Jangan ubah `contracts/`, `scripts/`, `.github/`. Jangan commit ke `main`, jangan rebase, jangan force push.
- Sebelum commit: `ruff check .`, `python scripts/validate_outputs.py`, `pytest -q`.
