# Registri sumber

- `sources.json`: daftar sumber lowongan (tugas A1). Tingkat teratas adalah **array**; format tiap item:
  `{ "id", "name", "baseUrl", "sourceType", "robotsAllowed", "crawlIntervalHours", "tracks", "regions", "notes" }`
  - wajib: `id`, `name`, `baseUrl`, `sourceType`, `robotsAllowed`
  - `sourceType`: `manual_curated`, `rss_api`, `html_scraper`, atau `partner_submission` (PRD F5.1)
  - opsional: `crawlIntervalHours` (angka > 0), `tracks` (`corporate`/`research`/`government`), `regions` (`makassar`/`indonesia_other`/`international`), `notes`, `orgType`
  - `orgType`: tipe organisasi pemilik papan sesuai enum `org.type` kontrak (`corporate`, `bumn`, `startup`, `research_lab`, `university`, `government`, `ngo`). Dipakai konektor untuk `org.type` lowongan draft; kalau kosong dianggap `corporate`.
- `SOURCES.md`: catatan per sumber — isi `robots.txt`, ToS, dan alasan sumber itu boleh dipakai, plus sumber yang sengaja ditolak.
