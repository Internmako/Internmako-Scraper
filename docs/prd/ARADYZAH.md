# PRD bagian Aradyzah — Data Pasokan Lowongan · Internmako

**Repo:** `Internmako/Internmako-Scraper`
**Sumber:** kutipan `docs/PRD.md` di `Internmako/Internmako-Web` (commit `6b0dcf0`), plus catatan penimpa di bawah.
**Panduan tugas langkah demi langkah:** [`docs/onboarding/ARADYZAH.md`](../onboarding/ARADYZAH.md)

Dokumen ini adalah **spesifikasi** untuk pekerjaanmu (dan untuk asisten AI yang membantumu). Isinya: apa yang harus dicapai, batasnya, dan kutipan PRD yang relevan. Cara mengerjakannya ada di panduan onboarding.

## Urutan prioritas kalau ada yang bertentangan

1. Aturan "tidak bisa ditawar" di panduan onboarding, `CONTRIBUTING.md`, dan `CLAUDE.md` repo ini.
2. Catatan penimpa (bagian berikut).
3. Format di `contracts/` (salinan skema aplikasi).
4. Kutipan PRD di bawah.

Kalau masih ragu, **jangan menebak**: buat issue dan tag Bryan.

## Catatan penimpa (keputusan setelah PRD ditulis)

- **Database aplikasi adalah Cloud Firestore**, bukan PostgreSQL/Supabase/Drizzle. Tidak ada `pg_trgm`, `tsvector`, atau SQL.
- **File (logo, CV) disimpan di Cloudinary**; CV selalu privat (`type: authenticated`).
- **Internmako dipecah jadi tiga repo** (PRD §19.3): `Internmako-Web` (aplikasi, satu-satunya yang di-deploy), `Internmako-ML` (taksonomi, skor, eval AI), `Internmako-Scraper` (pengumpulan lowongan).
- **Format data resmi ada di `contracts/`** (JSON Schema hasil ekspor dari aplikasi). Id prodi berbentuk `s1-<nama>`, mis. `s1-sistem-informasi`; daftarnya di `contracts/reference/study-programs.json`.
- **CV tidak pernah dikirim ke Gemini free tier** atau layanan AI gratis lain, termasuk CV sintetis.
- Repo ini **menulis ke Firestore hanya lewat workflow GitHub Actions** yang diatur Bryan (service account di GitHub Secrets), dan **hanya** lowongan `status: "draft"` serta perubahan status ke `uncertain`/`closed`. Penerbitan `draft → open` dilakukan kurator di aplikasi.
- Kanal ingesti PRD F5 dibagi: (1) impor cepat admin dan transisi tenggat ada di **Web**; (2) feed/API, (3) adaptor halaman publik, dan (4) cek tautan 72 jam ada di **repo ini**.
- Dedup (F5.3) dispesifikasikan Arya di `Internmako-ML` (`dedup.json`), tanpa `pg_trgm`. Kamu cukup menandai dugaan duplikat.
- Selama konektor belum jalan, hasilmu masuk sebagai file `curated/*.json` yang divalidasi CI.
- Repo ini **public**: tidak ada kredensial atau data pribadi di kode maupun riwayat commit.

## Ruang lingkupmu

**Termasuk:**
- Registri sumber legal beserta catatan `robots.txt`/ToS (`sources/`).
- Normalisasi teks bebas ke nilai baku (`config/normalization.json`, `normalize/`).
- Kurasi lowongan nyata per batch (`curated/`).
- Konektor papan publik Greenhouse/Lever dan adaptor halaman publik yang diizinkan (`connectors/`).
- Frasa "sudah ditutup" dan logika cek tautan (`config/closed-phrases.json`, `linkcheck/`).
- Metrik kualitas pasokan (`notebooks/`).

**Bukan tugasmu** (jangan dikerjakan, walau disebut di kutipan PRD):
- Konsol admin, antrean kurasi, impor cepat URL, cron tenggat (Bryan, repo Web).
- Taksonomi skill (Zizah) dan aturan dedup/skor (Arya), di repo ML.
- Scraping LinkedIn, Instagram, Jobstreet, atau situs berlogin/CAPTCHA/anti-bot. Tidak pernah, dengan alasan apa pun.
- Menerbitkan lowongan (`open`) atau menulis koleksi selain `vacancies`, `sources`, `ingestionRuns`.

## Peta tugas → PRD → selesai kalau

| Tugas | Rujukan PRD | Selesai kalau |
|---|---|---|
| A1 · Registri sumber | F5.1, §21.1 | ≥ 40 sumber, robots.txt dicatat, validator CI lulus |
| A2 · Tabel normalisasi | F5.2, F4 | akurasi ≥ 95% pada contoh berlabel |
| A3 · Batch lowongan nyata | F4, F12, §25 | ≥ 150 lowongan total (batch 30), ≥ 8 rumpun jurusan, semua status `draft`, validator lulus |
| A4 · Konektor Greenhouse/Lever | F5 kanal (2), §21.1 | cek robots, jeda 5 dtk, User-Agent resmi, tes dengan fixture offline |
| A5 · Frasa ditutup | F5.4, §21.2 | daftar frasa + tes, termasuk Google Forms "no longer accepting responses" |
| A6 · Metrik pasokan | §25, F4 | notebook + ringkasan: jumlah aktif, sebaran rumpun, link rusak, umur verifikasi |

---

## Kutipan PRD

> Teks di bawah disalin apa adanya dari PRD utama. Istilah teknis lama (PostgreSQL, `pg_trgm`, Drizzle, bucket privat, satu monolit) sudah ditimpa oleh catatan di atas.



### 1. Ringkasan Eksekutif

**InternMako** adalah platform terpusat untuk penemuan magang, persiapan lamaran, dan perencanaan kredit akademik yang dibangun awalnya bagi mahasiswa **Universitas Hasanuddin (UNHAS)** di semua fakultas dan program studi, sekaligus mengindeks peluang di lokasi **Makassar, Indonesia, dan Internasional**.

Saat ini, mahasiswa UNHAS menghadapi dua hambatan yang saling bertumpuk saat mencari magang:
1. **Penemuan yang Terfragmentasi & Tidak Andal:** Magang korporat, pemerintah, dan riset akademik tersebar di puluhan papan lowongan, akun Instagram, grup WhatsApp, portal kementerian, dan halaman laboratorium universitas, dengan tautan mati yang sering ditemukan serta ketidakjelasan kelayakan bagi mahasiswa non-Jawa atau non-IT.
2. **Kesenjangan Persiapan & Keselarasan Kurikulum:** Pelamar pertama kali kurang mendapatkan panduan terstruktur mengenai CV ramah ATS, cara mengirim *cold email* ke profesor, surat administrasi instansi pemerintah, dan estimasi kontribusi jam magang terhadap persyaratan **Mata Kuliah Penguatan Kompetensi (MKPK)** UNHAS di bawah Kurikulum 2023 (K23).

**Tesis Strategis MVP:**  
Alih-alih membangun sistem "AI LMS serba ada + web scraper universal" yang mahal dan rapuh serta rentan runtuh karena biaya pemeliharaan dan API, InternMako V1 berfokus pada siklus inti yang rapat dan tepercaya:
- **Direktori Multi-Jalur yang Terverifikasi & Segar** (Korporat, Riset, Pemerintah) yang didukung kurasi semi-otomatis, feed publik terstruktur, serta pengecekan kesehatan tautan/tenggat waktu otomatis setiap 72 jam.
- **Pencocokan Deterministik Tanpa Biaya yang Dapat Dijelaskan + Penyesuaian CV AI Berkuota**, dipasangkan dengan jembatan onboarding **Craftfolio** (`https://craftfolio-murex.vercel.app/`) yang mulus bagi mahasiswa yang belum memiliki CV.
- **Panduan Praktis & Templat Siap Pakai** (jalur Korporat & Riset + paket dokumen Pemerintah) yang dibangun sebagai pusat pembelajaran MDX yang ringan dan cepat, bukan LMS video yang berat.
- **Estimator MKPK & Pelacak Aktivitas yang Dapat Dikonfigurasi** untuk mengakomodasi perbedaan fakultas/prodi (termasuk standar K23 UNHAS 20 SKS non-kesehatan vs. 10 SKS kesehatan) dengan penyangkalan estimasi non-resmi yang jelas.

Platform ini diluncurkan **100% gratis untuk mahasiswa** dengan biaya infrastruktur berulang mendekati nol (\< \$15/bulan pada skala MVP).

### 7. Bukan Tujuan (*Non-Goals* — Di Luar Cakupan V1)

Untuk menjaga fokus rekayasa, anggaran, dan kepatuhan hukum, InternMako V1 **secara eksplisit mengecualikan**:
1. **Persetujuan Kredit Akademik Resmi:** InternMako **tidak** memberikan, menyetujui, atau menyinkronkan SKS MKPK resmi ke Neosia/SIKOLA UNHAS. Seluruh perhitungan MKPK adalah estimasi perencanaan mahasiswa.
2. **ATS Pemberi Kerja Dalam Aplikasi / Lamar 1-Klik Langsung (MVP):** InternMako mengarahkan mahasiswa ke portal/email lamaran eksternal yang terverifikasi (`application_url`) alih-alih membangun sistem pelacakan pelamar dua sisi penuh pada V1.
3. **Scraping Tanpa Izin pada Platform Berdinding Login:** InternMako **tidak akan pernah** melakukan scraping LinkedIn di balik dinding login, melewati CAPTCHA/proteksi anti-bot, atau melanggar `robots.txt`.
4. **Editor Visual CV Bawaan:** InternMako tidak akan membangun pembuat CV WYSIWYG pesaing; mahasiswa tanpa CV diarahkan secara mulus ke **Craftfolio** (`https://craftfolio-murex.vercel.app/`).
5. **LMS Berbasis Video Berat atau Bootcamp Langsung:** Jalur pembelajaran menggunakan teks ringkas yang mudah dipindai, daftar periksa, dan templat—tanpa infrastruktur streaming video, ujian berproktor, atau sertifikat berbayar di MVP.
6. **Skor Prediktif "Peluang Diterima":** Skor kecocokan hanya mengukur **keselarasan profil/CV terhadap persyaratan**, tidak pernah mengklaim *"Kamu memiliki peluang 82% diterima."*
7. **Aplikasi iOS/Android Native:** V1 diluncurkan sebagai aplikasi web responsif ramah seluler (siap PWA), bukan biner App Store / Play Store.

### 8. Prinsip Produk

1. **Kepercayaan & Asal-Usul (*Provenance*) di Atas Kuantitas:** Sepuluh lowongan terverifikasi dan segar dengan tenggat waktu jelas jauh lebih bernilai daripada 500 tautan usang hasil scraping. Setiap tips perusahaan harus menampilkan sumbernya (`Resmi`, `Sumber Publik`, `Pengalaman Alumni`, atau `Panduan Peran`).
2. **Panduan yang Dapat Dijelaskan, Bukan Skor Kotak Hitam:** Setiap persentase kecocokan harus menampilkan keahlian yang cocok secara persis, kata kunci yang belum ada, dan langkah berikutnya yang dapat ditindaklanjuti.
3. **Tanpa Jalan Buntu Awal (*Zero Cold-Start Dead Ends*):** Baik mahasiswa belum punya CV, belum punya pengalaman kerja, atau berasal dari fakultas non-teknologi, setiap layar menawarkan langkah lanjut yang konstruktif (mis. tautan Craftfolio, pemetaan pengalaman organisasi, tips persiapan tingkat peran).
4. **Deterministik Terlebih Dahulu, AI Hanya Saat Membuka Nuansa:** Gunakan logika deterministik yang cepat dan gratis untuk pemfilteran, pencocokan tag, dan hitungan SKS; cadangkan token LLM khusus untuk penguraian PDF tidak terstruktur serta saran perbaikan poin/celah CV yang dipersonalisasi.
5. **Pendamping yang Ramah, Bukan Mengintimidasi:** Dipandu oleh *Mako si Kartu Intern* (identitas visual `internmako`), teks dan antarmuka tetap hangat, menyemangati, dan bebas jargon sambil mempertahankan kepadatan informasi yang tinggi.

### 12. Kebutuhan fungsional yang berlaku

- **FR-TAX-01:** Memelihara tabel benih (*seed table*) kanonik seluruh Fakultas dan Program Studi UNHAS (dipetakan ke `cluster`: `non_health` [default 20 SKS] vs. `health` [default 10 SKS]) dan Taksonomi Keahlian multi-disiplin kanonik (~250 tag ternormalisasi di Teknik/IT, Data, Bisnis/Keuangan, Pemasaran/Komunikasi, Hukum/Kebijakan, Pertanian/Kelautan/Kehutanan, Riset Lab/Wet-Lab, Kesehatan, Desain).
- **FR-VAC-01:** Setiap lowongan harus bertransisi secara deterministik melalui status siklus hidup: `draft` → `open` → `closing_soon` (≤ 7 hari menuju tenggat) → `expired` (melewati tenggat) atau `uncertain` (anomali cek tautan) atau `closed` (terkonfirmasi tutup / diarsipkan admin).
- **FR-PRV-01:** Setiap tips atau wawasan rekrutmen yang terlampir pada organisasi atau lowongan harus membawa enum `source_type IN ('official', 'public_source', 'alumni_community', 'role_guide')`; catatan dengan `official` atau `public_source` mewajibkan `source_url` tidak null.

#### F4. Direktori Lowongan Magang Terpusat (`org-and-vacancies`)

- **Deskripsi:** Direktori terstruktur, dapat dicari, dan multi-faset yang menyatukan magang Korporat, Riset, dan Pemerintah dengan navigasi geografis 3 tingkat yang eksplisit (**Makassar**, **Luar Makassar / Indonesia**, **Internasional**) serta transparansi kesegaran data.
- **Masalah Pengguna yang Diselesaikan:** Mahasiswa harus mengecek 10+ platform tersebar yang tidak punya filter peran lokal Makassar, asisten riset, atau kelayakan jurusan.
- **Cerita Pengguna:** *Sebagai mahasiswa, saya ingin mencari dan memfilter magang berdasarkan jurusan, tingkat lokasi (Makassar, Nasional, Internasional), mode kerja, status berbayar, dan tenggat waktu—sambil mengetahui kapan setiap tautan terakhir diverifikasi.*
- **Kebutuhan Fungsional:**
  - `F4.1` Menyimpan dan menampilkan metadata lowongan yang komprehensif: Judul, Tautan Organisasi, Jalur (`corporate`, `research`, `government`), Kategori Peran (mis. Software, Data, Marketing, Keuangan, Agribisnis, Riset Lab, Kebijakan/Hukum, Operasional, Kesehatan Masyarakat), Deskripsi, Tanggung Jawab, Kualifikasi, Jurusan/Fakultas yang Memenuhi Syarat (boolean `all_majors` + tag spesifik), Keahlian Wajib, Kota/Negara Lokasi, **Tingkat Lokasi** (`makassar`, `indonesia_other`, `international`), Mode Kerja (`onsite`, `hybrid`, `remote`), Kompensasi (`paid`, `unpaid`, `allowance_unknown`), Durasi (bulan/minggu), Tanggal Buka, Tenggat Lamaran, URL/Email Lamaran, URL Sumber, `last_verified_at`, dan Status (`open`, `closing_soon`, `uncertain`, `closed`, `expired`).
  - `F4.2` Menyediakan pencarian teks penuh instan (judul, organisasi, keahlian, deskripsi) + filter yang dapat digabungkan: Tingkat Lokasi (`Semua`, `Makassar`, `Luar Makassar / Nasional`, `Internasional`), Jalur (`Korporat`, `Riset / Lab`, `Pemerintah / BUMN`), Prodi/Fakultas, Tag Keahlian, Mode Kerja, Status Berbayar, Tenggat (`Segera Tutup ≤ 7 hari`), tag durasi memenuhi syarat MKPK, dan Urutan (`Paling Cocok`, `Terbaru`, `Deadline Terdekat`).
  - `F4.3` Menampilkan lencana kesegaran & status pada setiap kartu:
    - `Open` (hijau/teal), `Closing Soon` (≤ 7 hari sebelum tenggat, coral), `Uncertain — Cek Link Asli` (amber, jika pengecekan tautan mengembalikan pengalihan ambigu atau > 14 hari belum diverifikasi tanpa tenggat tetap), `Expired / Closed` (disembunyikan secara default dari pencarian utama, tetap dapat diakses lewat URL langsung/daftar tersimpan).
  - `F4.4` Fungsionalitas Bookmark/Simpan + pelacak status lamaran pribadi yang ringan (`Saved` → `Preparing` → `Applied` → `Interview` → `Accepted` / `Rejected`).
- **Perilaku yang Diharapkan:** Mengubah filter memperbarui parameter kueri URL (`?loc=makassar&track=research&mode=hybrid`) agar pencarian mudah dibagikan (mis. dibagikan di grup WhatsApp angkatan UNHAS) dan mengembalikan hasil terpaginasi dalam \< 300 ms.
- **Kriteria Penerimaan:**
  - Tab Tingkat Lokasi (`Makassar`, `Luar Makassar / Indonesia`, `Internasional`) memfilter dengan akurat tanpa menyembunyikan peran `Remote` saat pengguna mengaktifkan *"Sertakan Remote"*.
  - Lowongan kedaluwarsa/tutup dikecualikan dari umpan default dan diberi lencana jelas jika diakses lewat tautan langsung atau bookmark.
- **Prioritas:** **MVP — Wajib Ada (*Must Have*)**
- **Ketergantungan:** `identity-onboarding` (hanya untuk pengurutan personal & bookmark; penelusuran publik berfungsi tanpa login!).
- **Kasus Tepi (*Edge Cases*):** Lowongan memiliki penerimaan bergulir (*rolling admission*, tanpa tenggat tetap) → tampilkan `"Rolling / Selama Kuota Tersedia"` dan wajibkan verifikasi tautan berkala 10 hari agar tidak terus-menerus berstatus `open` selamanya.

#### F5. Pengumpulan Data Magang, Kurasi & Alur Kesehatan Tautan (`data-ingestion`)

> [!WARNING]
> **Tinjauan Realitas Teknis & Hukum Kritis — Strategi Scraping:**  
> Scraping browser *headless* otomatis terhadap LinkedIn atau portal kerja yang dilindungi Cloudflare melanggar Ketentuan Layanan (*Terms of Service*), memicu pemblokiran IP, berisiko tuntutan penghapusan hukum, dan menciptakan utang pemeliharaan tinggi bagi tim mahasiswa.  
> **Arsitektur yang Direkomendasikan:** **Alur Ingesti Patuh 4-Saluran**: (1) **Impor Cepat Berbasis URL oleh Admin** (tempel URL publik atau teks poster → server mengambil skema OpenGraph/JSON-LD `JobPosting` yang diizinkan + ekstraksi bidang 1-kali opsional dengan Flash-Lite → tinjauan manusia 30 detik), (2) **Feed API Publik / RSS / Sitemap yang Diizinkan**, (3) **Adaptor Terarah untuk Halaman Statis Publik Universitas/Pemerintah** (mematuhi `robots.txt` secara ketat + batas laju sopan), dan (4) **Worker Kesehatan Tautan & Tenggat Otomatis Setiap 72 Jam**.

> [!NOTE]
> **Pembagian repo (Des 2026):** kanal (1) impor cepat admin dan transisi tenggat tetap di `Internmako-Web`. Kanal (2) feed/API, (3) adaptor halaman publik, dan (4) pengecekan tautan 72 jam dijalankan oleh repo terpisah `Internmako-Scraper` (GitHub Actions terjadwal) yang hanya menulis lowongan berstatus `draft` dan perubahan ke `uncertain`/`closed`. Mesin dedup F5.3 memakai spesifikasi `dedup.json` dari `Internmako-ML` (tanpa `pg_trgm`). Rincian: `docs/REPOS.md`.

- **Deskripsi:** Ingesti backend, normalisasi, deduplikasi, antrean moderasi admin, dan mesin kesegaran/kedaluwarsa terjadwal untuk menjaga Direktori Lowongan tetap akurat.
- **Masalah Pengguna yang Diselesaikan:** Agregator cepat berubah menjadi kuburan lowongan duplikat dan tautan lamaran 404.
- **Cerita Pengguna:** *Sebagai kurator/operator sistem InternMako, saya ingin impor lowongan semi-otomatis, deteksi duplikasi, dan pemeriksaan tautan/tenggat otomatis setiap 3–5 hari agar daftar lowongan tetap legal, bersih, dan segar dengan usaha admin \< 3 jam/minggu.*
- **Kebutuhan Fungsional:**
  - `F5.1` **Registri Sumber:** Melacak setiap sumber ingesti (`source_type`: `manual_curated`, `rss_api`, `html_scraper`, `partner_submission`), URL dasar, status `robots_txt_allowed`, interval crawl (72–120 jam), jumlah kegagalan, dan skor keandalan.
  - `F5.2` **Alat Impor Cepat URL/Teks (Konsol Admin):** Kurator menempelkan URL lowongan publik atau teks pengumuman mentah → backend memeriksa `robots.txt`, mengurai tag meta / JSON-LD Schema.org `JobPosting`, menormalisasi tag (Tingkat Lokasi, Prodi, Keahlian), menandai potensi duplikat, dan menahannya sebagai `draft` untuk publikasi 1-klik.
  - `F5.3` **Mesin Deduplikasi:** Menghitung sidik jari ternormalisasi `hash(lowercase(org_name) + normalized_title + location_tier)` ditambah kemiripan judul trigram (`pg_trgm > 0.85` dalam rentang 45 hari) untuk menggabungkan tautan multi-sumber alih-alih membuat kartu ganda.
  - `F5.4` **Tugas Terjadwal Kesegaran & Kedaluwarsa (Setiap 72 Jam):**
    - Transisi otomatis `open` → `closing_soon` ketika `deadline - now <= 7 days`.
    - Transisi otomatis ke `expired` ketika `now > deadline` (akhir hari WITA).
    - Melakukan pemeriksaan `HEAD`/`GET` yang sopan (1 permintaan / 5 detik per domain, `User-Agent: InternMakoLinkChecker/1.0` khusus) pada `application_url`: jika HTTP `404`/`410` atau frasa halaman tutup (*"lowongan sudah ditutup"*, *"no longer accepting applications"*) muncul pada 2 pemeriksaan beruntun → tandai `closed` atau `uncertain` dan masukkan antrean pengecekan admin.
- **Perilaku yang Diharapkan:** Scraper yang gagal atau perubahan DOM eksternal tidak pernah menjatuhkan platform atau mempublikasikan data rusak; sistem menaikkan `consecutive_failures`, menjeda konektor setelah 3 kegagalan, dan memberi tahu admin sementara saluran manual/RSS tetap berjalan normal.
- **Kriteria Penerimaan:**
  - Nol eksekusi scraper terhadap domain yang melarang bot di `robots.txt` atau tercantum pada daftar blokir ToS (mis. halaman berlogin LinkedIn).
  - Lowongan duplikat yang diimpor dari dua sumber menautkan URL sumber sekunder alih-alih membuat daftar publik kedua.
  - Lowongan yang melewati tenggat otomatis berhenti muncul di hasil pencarian `open` dalam waktu 1 jam setelah tengah malam WITA.
- **Prioritas:** **MVP — Wajib Ada (*Must Have*)** (Impor Cepat Admin + JSON-LD/RSS + Cron Kesehatan/Kedaluwarsa 72 jam); **Fase 2** (Adaptor institusional otomatis yang diperluas).
- **Ketergantungan:** `org-and-vacancies`.
- **Kasus Tepi (*Edge Cases*):** URL pendek (`bit.ly`, Google Forms) yang mengembalikan HTTP 200 meskipun respons formulir sudah ditutup → deteksi string Google Forms `"is no longer accepting responses"` di badan respons dan ubah ke `closed`.

#### F12. Peluang Magang Riset (`org-and-vacancies`)

- **Deskripsi:** Dukungan kelas satu di Direktori Lowongan dan Profil Organisasi untuk magang riset akademik domestik dan internasional, asisten lab, program BRIN/lembaga riset, serta beasiswa riset musim panas (*summer research fellowships*).
- **Masalah Pengguna yang Diselesaikan:** Papan lowongan tradisional memaksakan skema korporat (gaji, tautan HR) yang tidak cocok untuk lowongan riset akademik (cakupan pendanaan/uang saku, pembimbing/grup lab, bidang riset, syarat LoR/transkrip).
- **Cerita Pengguna:** *Sebagai mahasiswa yang berorientasi riset, saya ingin memfilter secara khusus program riset terverifikasi dan lowongan lab universitas—lengkap dengan bidang riset, cakupan pendanaan, kelayakan, dan URL program resmi.*
- **Kebutuhan Fungsional:**
  - `F12.1` Memperluas metadata lowongan (melalui kolom `research_metadata` nullable/JSONB yang rapi pada `vacancies`, menghindari fragmentasi tabel) untuk menampilkan: Bidang/Topik Riset, Lab Tuan Rumah / Grup Riset / Nama PI (jika publik), Jenis Pendanaan (`Fully Funded`, `Partial / Stipend`, `Unfunded / Academic Credit`, `Unknown`), Dokumen Akademik Wajib (`Academic CV`, `Transcript`, `Statement of Interest`, `Recommendation Letter`, `English Proficiency`), dan Semester/IPK Minimum jika dinyatakan resmi.
  - `F12.2` Mewajibkan **URL Sumber Program / Lab Resmi** untuk setiap lowongan riset dan menampilkan pintasan langsung ke panduan *Jalur Riset: Cold Email & Academic CV*.
- **Perilaku yang Diharapkan:** Memfilter `Jalur = Riset / Lab` memunculkan baik program tahunan terstruktur (mis. BRIN MBKM/Asisten Riset, OIST, UTRIP, CERN Openlab, Amgen Scholars) maupun panggilan asisten laboratorium lokal/UNHAS.
- **Kriteria Penerimaan:**
  - Lowongan riset menampilkan chip dokumen akademik wajib dan jenis pendanaan dengan jelas di halaman detail.
  - Setiap lowongan riset menautkan ke domain resmi `.ac.id`, `.edu`, `.go.id`, `.org`, atau domain program terverifikasi.
- **Prioritas:** **MVP — Wajib Ada (*Must Have*)** (Ditangani secara rapi sebagai jalur utama di dalam `org-and-vacancies` alih-alih aplikasi terpisah).
- **Ketergantungan:** `org-and-vacancies`, `learning-hub`.
- **Kasus Tepi (*Edge Cases*):** Profil lab yang terus-menerus "terbuka menerima *cold email*" vs. beasiswa dengan tenggat tetap → dibedakan lewat `listing_subtype` (`structured_program` vs. `open_lab_opportunity`).

### 21. Strategi Scraping & Pengumpulan Data

#### 21.1 Triase Hukum, Etika & Teknis Sumber Data

| Kategori Sumber | Kebijakan Scraping / Ingesti | Metode yang Direkomendasikan |
|---|---|---|
| **Mitra Resmi / Lab UNHAS / Kiriman Pemberi Kerja** | Diizinkan sepenuhnya (pihak pertama) | Konsol Admin / Formulir Kiriman Terstruktur (`partner_submission`). |
| **Portal Pemerintah & Pengumuman Lab Universitas Publik** (mis. panggilan publik BRIN, daftar publik Magenta/kampus, halaman riset musim panas internasional `.edu`/`.ac.jp`) | Diizinkan **hanya** jika `robots.txt` mengizinkan dan halaman terbuka publik tanpa dinding login | Adaptor HTTP + HTML/JSON-LD/RSS ringan terjadwal setiap **72–120 jam** (`1 req / 5 dtk`, `User-Agent` jelas beserta email kontak). |
| **Halaman Karier Perusahaan (Greenhouse, Lever, Workable, JSON-LD `JobPosting` publik Kalibrr/Glints)** | API Publik (JSON papan Greenhouse/Lever) atau metadata `JobPosting` publik apabila diizinkan ToS/`robots.txt` | Utamakan endpoint JSON papan publik resmi (mis. API papan publik Greenhouse/Lever) atau Impor Cepat URL Admin; simpan ringkasan ternormalisasi yang ringkas + tautan kembali ke sumber asli alih-alih menyalin hak cipta kata per kata. |
| **LinkedIn, Instagram, Portal Berdinding Login / Anti-Bot** | **Dilarang Keras untuk Scraping Otomatis** | **Jangan pernah melakukan scraping.** Kurator yang menemukan magang publik sah yang diumumkan perusahaan di LinkedIn/Instagram menempelkan **URL lamaran resmi perusahaan** ke Impor Cepat Admin (`manual_curated`). |

#### 21.2 Mesin Status Kesegaran & Kedaluwarsa Lowongan

```mermaid
stateDiagram-v2
  [*] --> draft : Diimpor via Feed atau Impor Cepat Admin
  draft --> open : Tervalidasi otomatis (feed tepercaya) atau Disetujui Kurator
  open --> closing_soon : Tenggat <= 7 hari lagi
  open --> uncertain : HTTP 403/5xx, pengalihan ambigu, atau >14h belum terverifikasi (rolling)
  closing_soon --> expired : Waktu WITA saat ini > application_deadline
  open --> expired : Waktu WITA saat ini > application_deadline
  open --> closed : 2x beruntun HTTP 404/410 atau frasa tutup terdeteksi
  closing_soon --> closed : Dikonfirmasi tutup sebelum tenggat
  uncertain --> open : Kurator atau cek berikutnya mengonfirmasi aktif
  uncertain --> closed : Kurator atau cek ke-2 mengonfirmasi tutup
```

- **Transparansi Kesegaran di UI:** Setiap kartu menampilkan `"Diverifikasi [X] hari lalu"` di samping atribusi sumber (`Sumber: Situs Karir Resmi [Nama Organisasi]`), ditambah tombol pelaporan kerumunan mahasiswa 1-klik (*"Lapor lowongan sudah tutup / link rusak"* — 3 laporan mahasiswa otomatis mengubah status ke `uncertain` dan memberi tahu kurator!).

### 23. Keamanan, Privasi & AI yang Bertanggung Jawab

CV mahasiswa mengandung Informasi Pengenal Pribadi (PII) sensitif: nomor telepon, alamat rumah, IPK/transkrip, NIM, dan riwayat organisasi. InternMako menerapkan **Privacy-by-Design** yang selaras dengan **Undang-Undang Pelindungan Data Pribadi Indonesia (UU PDP No. 27 Tahun 2022)**:

#### 23.1 Pengamanan Privasi Data & Penyimpanan CV (Wajib MVP)
- **Persetujuan Terinformasi Eksplisit:** Sebelum mengunggah CV, tampilkan pemberitahuan persetujuan 3 poin yang jelas untuk menjelaskan: (1) di mana PDF disimpan, (2) apakah teks diproses oleh Gemini API (dikonfigurasi pada tingkat berbayar/API di mana data tidak dipakai melatih model fondasi, atau disensor PII sebelum panggilan LLM), dan (3) cara menghapus data secara permanen dalam 1 klik.
- **Penyensoran PII Pra-LLM:** Sebelum mengirim teks polos CV terekstrak ke Gemini untuk analisis keahlian/poin, jalankan pembersih regex ringan yang menyamarkan nomor telepon, nomor NIK/NIM, alamat jalan, dan alamat email (`[REDACTED_PHONE]`, `[REDACTED_EMAIL]`)—LLM hanya membutuhkan keahlian, jurusan, proyek, dan poin peran!
- **Bucket Privat + URL Bertanda Tangan Berumur Pendek:** File PDF CV tinggal di bucket non-publik dengan Row-Level Security ketat / kepemilikan diperiksa server (`user_id == session.user.id`); unduhan menghasilkan URL bertanda tangan 60 detik, tidak pernah URL statis publik.
- **Kebijakan Penghapusan Keras & Retensi:**
  - Menghapus CV atau menghapus akun (`Hapus Akun & Seluruh Data`) langsung membersihkan objek PDF dari penyimpanan dan menghapus berantai di `student_cvs`, `cv_vacancy_analyses`, dan `student_profiles`.
  - Akun tidak aktif yang belum terverifikasi (> 18 bulan tanpa login) menerima pemberitahuan 30 hari sebelum pembersihan file CV otomatis.
- **Tanpa Unggah KTM / KTP di MVP:** Hindari pengumpulan foto Kartu Tanda Mahasiswa (KTM) atau KTP sama sekali untuk menghilangkan risiko kebocoran biometrik/identitas.

#### 23.2 Keamanan Aplikasi & Pagar AI yang Bertanggung Jawab
- **Penguatan Unggahan:** Terapkan `Content-Type: application/pdf`, pemeriksaan *magic-byte* `%PDF-`, payload maks 5 MB, dan ekstraksi teks sisi server (`unpdf` di memori tanpa eksekusi shell) untuk mencegah vektor SSRF/XXE/injeksi perintah.
- **Autentikasi & RBAC:** Cookie sesi HTTP-only, `Secure`, `SameSite=Lax`; proteksi CSRF pada mutasi; pemeriksaan peran sisi server yang ketat (`student`, `curator`, `admin`) pada setiap rute `/admin` dan Server Action.
- **Keamanan Tautan Eksternal:** Validasi seluruh bidang `application_url` dan `source_url` terhadap protokol `https://` / `mailto:` (memblokir URI `javascript:`/`data:`), render dengan `rel="noopener noreferrer nofollow"`, peringatkan pengguna jika tautan eksternal mengarah ke obrolan pribadi WhatsApp/Telegram mentah atau meminta pembayaran di muka (*"Waspada penipuan: magang resmi tidak memungut biaya pendaftaran"*).
- **AI Bertanggung Jawab & Anti-Halusinasi:**
  - Jangan pernah menyajikan skor kompatibilitas sebagai probabilitas diterima kerja.
  - Jangan pernah menghasilkan tahapan wawancara perusahaan yang dikarang.
  - Landaskan saran CV AI secara ketat pada teks CV yang ada (`temperature: 0.2`, skema Zod terstruktur dengan bidang `source_evidence_from_cv` yang mewajibkan model mengutip poin mahasiswa mana yang sedang diperbaiki).

### 25. Metrik Produk, KPI & Model Keberlanjutan

#### 25.1 Metrik Bintang Utara (*North Star Metric*)
**Aksi Lamaran Berkualitas Mingguan (*Weekly Qualified Application Actions* / WQAA):** Jumlah mahasiswa aktif unik per minggu yang melihat lowongan terverifikasi, memeriksa panduan kecocokan/persiapannya, dan mengklik untuk melamar (atau memajukan lowongan tersimpan ke `Sudah Melamar` / mencatat jam magang MKPK aktif).

#### 25.2 Metrik MVP vs. Metrik Jangka Panjang

| Kategori | Metrik MVP (Bulan 1–3 — Validasi) | Metrik Jangka Panjang (Bulan 4–12 — Skala & Luaran) |
|---|---|---|
| **Akuisisi & Aktivasi** | Mahasiswa terdaftar; % cakupan fakultas UNHAS (target ≥ 10/17 fakultas); Tingkat penyelesaian onboarding (≥ 65%); Tingkat lampiran CV termasuk yang kembali dari Craftfolio (≥ 50%). | Pangsa rujukan organik; impresi SEO pada kueri magang riset/Makassar Indonesia; pangsa `@student.unhas.ac.id` terverifikasi. |
| **Penemuan & Keterlibatan** | Lowongan `open` aktif terverifikasi (≥ 150); Tayangan detail lowongan/pengguna; Konversi Pencarian-ke-Bookmark (≥ 20%); CTR Lamar Keluar (≥ 15%). | Kelekatan WAU/MAU (target ≥ 30%); Tingkat buka email ringkasan (≥ 40%) & CTR (≥ 10%); Pengunjung berulang mingguan. |
| **Nilai Persiapan & MKPK** | Cek Kecocokan CV Tingkat 1 & Tingkat 2 per WAU; Tingkat salin/unduh templat; Pengaturan kalkulator MKPK & entri magang tercatat. | Tingkat penyelesaian modul Jalur Pembelajaran; Penyelesaian latihan simulasi (Fase 2); Luaran *"Diterima Magang"* yang dilaporkan mandiri! |
| **Kualitas Pasokan & Kepercayaan** | Tingkat laporan tautan rusak/kedaluwarsa (\< 3% dari tayangan); Median hari sejak `last_verified_at` (\< 4 hari). | % lowongan dikirim langsung oleh mitra/lab UNHAS (target ≥ 30% pasokan baru pada Bulan ke-12). |
