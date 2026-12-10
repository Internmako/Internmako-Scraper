# Catatan sumber lowongan

Catatan per sumber di `sources.json`: isi `robots.txt` yang relevan, ToS, dan alasan sumber itu boleh dipakai. Setiap baris di `sources.json` harus punya baris yang sama (dengan `id` yang sama) di salah satu tabel di bawah.

## Cara memilih sumber

1. **Hanya lowongan publik.** Halaman harus bisa dibuka tanpa login, tanpa CAPTCHA, dan tanpa perlindungan anti-bot.
2. **Tidak pernah** LinkedIn, Instagram, atau Jobstreet (lihat `BLOCKED_DOMAINS` di `src/internmako_scraper/__init__.py`).
3. **Cek `robots.txt`** di `https://<domain>/robots.txt` untuk path halaman lowongan, sebagai `User-agent: *` dan sebagai `USER_AGENT` resmi (`InternMakoLinkChecker/1.0`). Pengecekan dilakukan sekali per domain, dengan jeda ≥ 5 detik.
4. **Pilih tipe sumber** sesuai urutan berikut (yang paling atas paling diutamakan):
   - `rss_api`: ada RSS atau API publik resmi, mis. endpoint JSON papan Greenhouse/Lever.
   - `html_scraper`: halaman statis publik yang diizinkan `robots.txt`.
   - `manual_curated`: dibaca dan dikurasi manual oleh admin. Wajib dipakai kalau `robots.txt` melarang, halaman butuh JavaScript berat, atau ada pembatasan lain.
   - `partner_submission`: lowongan dikirim langsung oleh mitra.
5. **ToS** hanya diisi kalau benar-benar sudah dibaca. Kalau belum, tulis `belum ditinjau`.
6. Simpan **ringkasan** lowongan dan tautan ke sumber asli saja, bukan salinan halaman.

## Arti kolom

| Kolom | Isi |
|---|---|
| id | `id` di `sources.json` (slug: huruf kecil, angka, tanda hubung) |
| Nama | Nama organisasi atau program |
| URL | `baseUrl`: halaman karier atau papan lowongan |
| Tipe | `sourceType` |
| robots.txt | Baris `Allow`/`Disallow` yang relevan untuk path lowongan, tanggal cek, dan keputusan (`diizinkan`/`dilarang`/`tidak ada robots.txt`) |
| ToS | Ringkasan ketentuan yang relevan, atau `belum ditinjau` |
| Alasan boleh dipakai | Kenapa sumber ini sah dipakai, mis. halaman karier publik resmi, API publik terdokumentasi |

## Korporat & BUMN

| id | Nama | URL | Tipe | robots.txt | ToS | Alasan boleh dipakai |
|---|---|---|---|---|---|---|

## Riset & kampus

| id | Nama | URL | Tipe | robots.txt | ToS | Alasan boleh dipakai |
|---|---|---|---|---|---|---|

## Pemerintah

| id | Nama | URL | Tipe | robots.txt | ToS | Alasan boleh dipakai |
|---|---|---|---|---|---|---|

## Papan publik Greenhouse & Lever

| id | Nama | URL | Tipe | robots.txt | ToS | Alasan boleh dipakai |
|---|---|---|---|---|---|---|

## Sumber yang ditolak

Sumber di bawah ini sengaja **tidak** dimasukkan ke `sources.json`.

| Sumber | Alasan ditolak |
|---|---|
| LinkedIn (`linkedin.com`) | Dilarang aturan proyek; butuh login dan memakai perlindungan anti-bot. |
| Instagram (`instagram.com`) | Dilarang aturan proyek; butuh login dan memakai perlindungan anti-bot. |
| Jobstreet (`jobstreet.co.id`) | Dilarang aturan proyek. |
