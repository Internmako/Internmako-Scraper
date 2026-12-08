# Registri sumber

- `sources.json`: daftar sumber lowongan (tugas A1). Format tiap item:
  `{ "id", "name", "baseUrl", "sourceType", "robotsAllowed", "crawlIntervalHours", "notes" }`
  dengan `sourceType` salah satu `manual_curated`, `rss_api`, `html_scraper`, `partner_submission` (PRD F5.1).
- `SOURCES.md`: catatan per sumber — isi `robots.txt`, ToS, dan alasan sumber itu boleh dipakai.
