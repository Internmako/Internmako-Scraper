# Catatan sumber lowongan

Catatan per sumber di `sources.json`: isi `robots.txt` yang relevan, ToS, dan alasan sumber itu boleh dipakai. Setiap baris di `sources.json` harus punya baris yang sama (dengan `id` yang sama) di salah satu tabel di bawah.

## Cara memilih sumber

1. **Hanya lowongan publik.** Halaman harus bisa dibuka tanpa login. Situs yang memakai CAPTCHA atau perlindungan anti-bot hanya boleh dikurasi manual dan **tidak pernah** diambil otomatis.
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
| `telkom-indonesia` | Telkom Indonesia | https://careers.telkom.co.id/ | `manual_curated` | dicek ulang 2026-12-19: robots.txt melarang `USER_AGENT` kita · **dilarang** (kurasi manual saja) | belum ditinjau | Portal karier resmi Telkom |
| `pln` | PLN | https://web.pln.co.id/karier | `manual_curated` | robots.txt gagal diambil (ConnectionError, 2x) → dianggap tidak diizinkan · cek 2026-12-10 · **dilarang** | belum ditinjau | Halaman karier resmi PLN (ada UID Sulselrabar di Makassar) |
| `pelindo` | Pelindo | https://www.pelindo.co.id/karir | `manual_curated` | robots.txt dijawab 403 → dianggap melarang semua · cek 2026-12-10 · **dilarang** | belum ditinjau | Halaman karier resmi Pelindo (Regional 4 di Makassar) |
| `sig-semen-indonesia` | SIG (Semen Indonesia Group) | https://www.sig.id/karier | `manual_curated` | robots.txt dijawab 403 → dianggap melarang semua · cek 2026-12-10 · **dilarang** | belum ditinjau | Halaman karier resmi SIG (termasuk Semen Tonasa, Pangkep) |
| `bank-mandiri` | Bank Mandiri | https://www.bankmandiri.co.id/web/guest/mandiri-career | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Halaman karier resmi Bank Mandiri |
| `bri` | Bank Rakyat Indonesia | https://e-recruitment.bri.co.id/ | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal rekrutmen resmi BRI |
| `bni` | Bank Negara Indonesia | https://e-recruitment.bni.co.id/ | `manual_curated` | robots.txt gagal diambil (ConnectionError, 2x) → dianggap tidak diizinkan · cek 2026-12-10 · **dilarang** | belum ditinjau | Portal rekrutmen resmi BNI |
| `bca` | Bank Central Asia | https://karir.bca.co.id/ | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal karier resmi BCA (ada program magang) |
| `bank-sulselbar` | Bank Sulselbar | https://www.banksulselbar.co.id/karir | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Halaman karier resmi bank daerah Sulsel, berkantor pusat di Makassar |
| `kalla-group` | Kalla Group | https://kalla.co.id/ | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs resmi grup usaha berbasis Makassar |
| `vale-indonesia` | PT Vale Indonesia | https://www.valeindonesia.com/indonesia/career.html | `manual_curated` | `User-agent: *` hanya melarang `/*/-/categories/`, `/*/-/tags/`, `/c/portal/` · cek 2026-12-10 · **diizinkan** | belum ditinjau | Halaman karier resmi Vale Indonesia (Sorowako, Sulsel) |
| `pertamina` | Pertamina | https://recruitment.pertamina.com/ | `manual_curated` | tidak ada robots.txt (404) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal rekrutmen resmi Pertamina |
| `unilever` | Unilever | https://careers.unilever.com/en | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal karier resmi Unilever (termasuk Indonesia) |
| `astra` | Astra International | https://karir.astra.co.id/ | `manual_curated` | robots.txt gagal diambil (ConnectionError, 2x) → dianggap tidak diizinkan · cek 2026-12-10 · **dilarang** | belum ditinjau | Portal karier resmi Astra |

## Riset & kampus

| id | Nama | URL | Tipe | robots.txt | ToS | Alasan boleh dipakai |
|---|---|---|---|---|---|---|
| `brin` | BRIN | https://brin.go.id/ | `manual_curated` | tidak ada robots.txt (404) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs resmi Badan Riset dan Inovasi Nasional |
| `brin-manajemen-talenta` | BRIN Manajemen Talenta | https://manajementalenta.brin.go.id/ | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal resmi program talenta & magang riset BRIN |
| `unhas-lppm` | LPPM Universitas Hasanuddin | https://lp2m.unhas.ac.id/ | `manual_curated` | `User-agent: *` · `Disallow:` (kosong) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs resmi lembaga riset Unhas (19 pusat riset) |
| `cifor-icraf` | CIFOR-ICRAF | https://www.cifor-icraf.org/careers/ | `manual_curated` | robots.txt dijawab 403 → dianggap melarang semua · cek 2026-12-10 · **dilarang** | belum ditinjau | Halaman karier resmi lembaga riset kehutanan (kantor di Bogor) |
| `smeru` | SMERU Research Institute | https://smeru.or.id/en/intership | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Halaman program magang resmi SMERU |
| `jpal` | J-PAL | https://www.povertyactionlab.org/careers | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Halaman karier resmi J-PAL (ada kantor Asia Tenggara di Jakarta) |
| `astar-sipga` | A*STAR SIPGA | https://www.a-star.edu.sg/Scholarships/for-undergraduate-studies/singapore-international-pre-graduate-award-sipga | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Halaman resmi program riset A*STAR untuk mahasiswa internasional |
| `oist-research-internship` | OIST Research Internship | https://www.oist.jp/admissions/research-internship | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Halaman resmi program magang riset OIST, Jepang |
| `utokyo-utrip` | University of Tokyo UTRIP | https://www.s.u-tokyo.ac.jp/en/utrip/ | `manual_curated` | tidak ada robots.txt (404) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Halaman resmi program magang riset musim panas Univ. Tokyo |
| `kaust-vsrp` | KAUST Internships (VSRP) | https://admissions.kaust.edu.sa/study/internships | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Halaman resmi program magang riset KAUST |
| `cern-summer-student` | CERN Summer Student Programme | https://summerstudent.web.cern.ch/ | `manual_curated` | robots.txt dijawab 503 → dianggap melarang sementara · cek 2026-12-10 · **dilarang** | belum ditinjau | Situs resmi program musim panas CERN (ada jalur negara non-anggota) |
| `epfl-summer` | Summer@EPFL | https://summer.epfl.ch/ | `manual_curated` | tidak ada robots.txt (404) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs pendaftaran resmi program magang riset EPFL |
| `eth-ssrf` | ETH Zurich Student Summer Research Fellowship | https://inf.ethz.ch/studies/summer-research-fellowship.html | `manual_curated` | tidak ada robots.txt (404) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Halaman resmi program riset musim panas ETH Zurich |

## Pemerintah

| id | Nama | URL | Tipe | robots.txt | ToS | Alasan boleh dipakai |
|---|---|---|---|---|---|---|
| `kemenkeu` | Kementerian Keuangan | https://www.kemenkeu.go.id/ | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs resmi Kemenkeu |
| `kemnaker-maganghub` | Kemnaker MagangHub | https://maganghub.kemnaker.go.id/ | `manual_curated` | dicek ulang 2026-12-19: robots.txt melarang `USER_AGENT` kita · **dilarang** (kurasi manual saja) | belum ditinjau | Portal resmi program magang nasional Kemnaker |
| `kemlu` | Kementerian Luar Negeri | https://kemlu.go.id/ | `manual_curated` | tidak ada robots.txt (404) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs resmi Kemlu |
| `bank-indonesia` | Bank Indonesia | https://www.bi.go.id/id/karier/internship-program.aspx | `manual_curated` | robots.txt gagal diambil (ConnectionError, 2x) → dianggap tidak diizinkan · cek 2026-12-10 · **dilarang** | belum ditinjau | Halaman program magang resmi BI (ada kantor perwakilan Sulsel) |
| `ojk` | Otoritas Jasa Keuangan | https://ojk.go.id/ | `manual_curated` | tidak ada robots.txt (404) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs resmi OJK |
| `bps-sulsel` | BPS Provinsi Sulawesi Selatan | https://sulsel.bps.go.id/ | `manual_curated` | dicek ulang 2026-12-19: robots.txt melarang `USER_AGENT` kita · **dilarang** (kurasi manual saja) | belum ditinjau | Situs resmi BPS Sulsel di Makassar |
| `pemprov-sulsel` | Pemprov Sulawesi Selatan | https://sulselprov.go.id/ | `manual_curated` | dicek ulang 2026-12-19: robots.txt melarang `USER_AGENT` kita · **dilarang** (kurasi manual saja) | belum ditinjau | Situs resmi Pemprov Sulsel |
| `pemkot-makassar` | Pemkot Makassar | https://makassarkota.go.id/ | `manual_curated` | tidak ada robots.txt (404) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs resmi Pemkot Makassar |
| `bmkg` | BMKG | https://www.bmkg.go.id/ | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs resmi BMKG |
| `kpk` | KPK | https://www.kpk.go.id/ | `manual_curated` | tidak ada robots.txt (404) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs resmi KPK |
| `komdigi` | Kementerian Komunikasi dan Digital | https://www.komdigi.go.id/ | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs resmi Komdigi |
| `kemdiktisaintek-magang-berdampak` | Kemdiktisaintek Magang Berdampak | https://simbelmawa.kemdiktisaintek.go.id/magang | `manual_curated` | robots.txt gagal diambil (ConnectionError, 2x) → dianggap tidak diizinkan · cek 2026-12-10 · **dilarang** | belum ditinjau | Portal resmi program Magang Berdampak |

## Papan publik Greenhouse & Lever

| id | Nama | URL | Tipe | robots.txt | ToS | Alasan boleh dipakai |
|---|---|---|---|---|---|---|
| `greenhouse-xendit` | Xendit (Greenhouse) | https://boards.greenhouse.io/xendit | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |
| `lever-ninjavan` | Ninja Van (Lever) | https://jobs.lever.co/ninjavan | `rss_api` | `api.lever.co`: `User-agent: *` · `Allow: /` · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Lever, tanpa login |
| `greenhouse-stripe` | Stripe (Greenhouse) | https://boards.greenhouse.io/stripe | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |
| `greenhouse-databricks` | Databricks (Greenhouse) | https://boards.greenhouse.io/databricks | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |
| `greenhouse-coinbase` | Coinbase (Greenhouse) | https://boards.greenhouse.io/coinbase | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |
| `greenhouse-datadog` | Datadog (Greenhouse) | https://boards.greenhouse.io/datadog | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |
| `greenhouse-pinterest` | Pinterest (Greenhouse) | https://boards.greenhouse.io/pinterest | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |
| `greenhouse-airbnb` | Airbnb (Greenhouse) | https://boards.greenhouse.io/airbnb | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |
| `greenhouse-mongodb` | MongoDB (Greenhouse) | https://boards.greenhouse.io/mongodb | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |
| `greenhouse-figma` | Figma (Greenhouse) | https://boards.greenhouse.io/figma | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |
| `greenhouse-duolingo` | Duolingo (Greenhouse) | https://boards.greenhouse.io/duolingo | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |
| `greenhouse-cloudflare` | Cloudflare (Greenhouse) | https://boards.greenhouse.io/cloudflare | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |
| `greenhouse-gitlab` | GitLab (Greenhouse) | https://boards.greenhouse.io/gitlab | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-10 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login |

## Papan ATS perusahaan Indonesia (A7)

Hasil survei A7.1. Konektor: Workable (`connectors/workable.py`), Lever, Greenhouse.

| id | Nama | URL | Tipe | robots.txt | ToS | Alasan boleh dipakai |
|---|---|---|---|---|---|---|
| `workable-ajaib` | Ajaib (Workable) | https://apply.workable.com/ajaib/ | `rss_api` | `apply.workable.com`: `User-agent: *` · `Disallow:` (kosong) · cek 2026-12-19 · **diizinkan** | belum ditinjau | API widget publik Workable, tanpa login; fintech Indonesia (Jakarta) |
| `workable-intrepid-asia` | Intrepid Asia (Workable) | https://apply.workable.com/intrepid-asia/ | `rss_api` | `apply.workable.com`: `User-agent: *` · `Disallow:` (kosong) · cek 2026-12-19 · **diizinkan** | belum ditinjau | API widget publik Workable, tanpa login; ada magang berbayar di Jakarta |
| `workable-midplaza` | Midplaza Holding (Workable) | https://apply.workable.com/midplaza/ | `rss_api` | `apply.workable.com`: `User-agent: *` · `Disallow:` (kosong) · cek 2026-12-19 · **diizinkan** | belum ditinjau | API widget publik Workable, tanpa login; korporat Jakarta & Bali |
| `lever-gotogroup` | GoTo Group (Lever) | https://jobs.lever.co/GoToGroup | `rss_api` | `api.lever.co`: `User-agent: *` · `Allow: /` · cek 2026-12-19 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Lever, tanpa login; Jakarta & Surabaya |
| `greenhouse-dkatalis` | DKatalis (Greenhouse) | https://boards.greenhouse.io/dkatalislabs | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-19 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login; Jakarta |
| `greenhouse-dkjago-internship` | DKatalis & Bank Jago (Greenhouse) | https://boards.greenhouse.io/dkjagointernship | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-19 · **diizinkan** | belum ditinjau | API papan publik Greenhouse khusus magang; kosong saat dicek, dipantau untuk periode berikutnya |
| `greenhouse-acommerce` | aCommerce (Greenhouse) | https://boards.greenhouse.io/acommerce | `rss_api` | `boards-api.greenhouse.io`: `User-agent: *` · `Disallow: /embed/` saja · cek 2026-12-19 · **diizinkan** | belum ditinjau | API papan lowongan publik resmi Greenhouse, tanpa login; ditautkan dari halaman karier resmi (https://www.acommerce.asia/career/); e-commerce enabler dengan kantor Jakarta |

## Portal lowongan publik

Portal agregator hanya dipakai sebagai **petunjuk** lowongan. Setiap lowongan dari sini dicocokkan ke halaman resmi pemberi kerja, dan `applicationUrl` diisi dengan link lamaran resmi bila ada.

| id | Nama | URL | Tipe | robots.txt | ToS | Alasan boleh dipakai |
|---|---|---|---|---|---|---|
| `glints` | Glints | https://glints.com/id/opportunities/jobs/explore | `manual_curated` | `User-agent: *` hanya melarang halaman akun (`*/settings`, `*/oauth2`, `*/opportunities/jobs/recommended$`, dll.) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal lowongan publik; daftar bisa dibuka tanpa login |
| `kalibrr` | Kalibrr | https://www.kalibrr.id/home | `manual_curated` | `User-agent: *` hanya melarang `/root`, `/candidate/profile` · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal lowongan publik; daftar bisa dibuka tanpa login |
| `kitalulus` | KitaLulus | https://www.kitalulus.com/lowongan | `manual_curated` | `User-agent: *` melarang `/auth/`, `/my/`; halaman `/lowongan` diizinkan · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal lowongan publik; daftar bisa dibuka tanpa login |
| `dealls` | Dealls | https://dealls.com/loker | `manual_curated` | `User-agent: *` · `Allow: /` · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal lowongan & magang publik; daftar bisa dibuka tanpa login |
| `karir-com` | Karir.com | https://karir.com/search-lowongan | `manual_curated` | `User-agent: *` melarang `/karir/`, `/jobs/`, `/klasika/`, `/php/`; halaman pencarian diizinkan · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal lowongan publik; daftar bisa dibuka tanpa login |
| `loker-id` | Loker.id | https://www.loker.id/cari-lowongan-kerja | `manual_curated` | `User-agent: *` · `Disallow:` (kosong) · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal lowongan publik; daftar bisa dibuka tanpa login |
| `indeed-id` | Indeed Indonesia | https://id.indeed.com/ | `manual_curated` | `User-agent: *` tanpa larangan untuk path ini · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal lowongan publik |
| `prosple-id` | Prosple Indonesia | https://id.prosple.com/ | `manual_curated` | robots.txt dijawab 403 → dianggap melarang semua · cek 2026-12-10 · **dilarang** | belum ditinjau | Portal magang & lulusan baru publik |
| `disnakerja` | Disnakerja | https://www.disnakerja.com/ | `manual_curated` | `User-agent: *` hanya melarang `/wp-admin/` · cek 2026-12-10 · **diizinkan** | belum ditinjau | Situs info lowongan publik |
| `un-careers` | UN Careers | https://careers.un.org/ | `manual_curated` | robots.txt dijawab 403 → dianggap melarang semua · cek 2026-12-10 · **dilarang** | belum ditinjau | Portal karier & magang resmi PBB |
| `idealist` | Idealist | https://www.idealist.org/en/internships | `manual_curated` | `User-agent: *` melarang `/en/careers/` dan halaman login pihak ketiga; `/en/internships` diizinkan · cek 2026-12-10 · **diizinkan** | belum ditinjau | Portal magang publik organisasi nirlaba |

## Survei ATS perusahaan Indonesia (A7.1)

Dicek **2026-12-19**. Kandidat dicari lewat mesin pencari (kata kunci domain ATS + Jakarta/Indonesia/intern), lalu tiap papan dibuka lewat endpoint JSON publiknya memakai `PoliteClient` (`robots.txt` dicek, jeda ≥ 5 detik per domain, `USER_AGENT` resmi). Jumlah lowongan = isi papan saat dicek; "magang" = judul berisi intern/internship/magang/trainee sebagai kata utuh.

### robots.txt host API ATS

| ATS | Host API | robots.txt (cek 2026-12-19) | Keputusan |
|---|---|---|---|
| Workable | `apply.workable.com` (`/api/v1/widget/accounts/{akun}`) | `User-agent: *` · `Disallow:` (kosong) | **diizinkan** |
| Ashby | `api.ashbyhq.com` (`/posting-api/job-board/{papan}`) | robots.txt dijawab **401** → dianggap melarang semua. Halaman `jobs.ashbyhq.com` juga `Disallow: /api/` | **dilarang** |
| SmartRecruiters | `api.smartrecruiters.com` (`/v1/companies/{id}/postings`) | `User-agent: LinkedInBot` `Allow: /v1/companies/`; `User-agent: *` `Disallow: /` | **dilarang** |
| Greenhouse | `boards-api.greenhouse.io` | `Disallow: /embed/` saja (lihat tabel Greenhouse & Lever) | diizinkan |
| Lever | `api.lever.co` | `Allow: /` (lihat tabel Greenhouse & Lever) | diizinkan |

Konektor Ashby dan SmartRecruiters tetap dibuat (dites dengan fixture), tapi `PoliteClient` akan menolak request-nya selama robots.txt di atas tidak berubah. Papan Ashby/SmartRecruiters hanya boleh lewat kurasi manual.

### Papan yang ditemukan

| Perusahaan | ATS | URL papan | Lowongan / magang saat dicek | Lokasi utama | Catatan |
|---|---|---|---|---|---|
| Ajaib | Workable | https://apply.workable.com/ajaib/ | 107 / 3 | Jakarta (juga Bangkok, Manila, Bengaluru) | fintech; ada magang (Business Growth, Multimedia Designer, Product Manager) |
| Intrepid Asia | Workable | https://apply.workable.com/intrepid-asia/ | 89 / 5 | Jakarta, Kuala Lumpur, Manila, Bangkok, Ho Chi Minh City | e-commerce enabler Asia Tenggara; magang berbayar |
| Midplaza Holding | Workable | https://apply.workable.com/midplaza/ | 10 / 0 | Jakarta Pusat, Bali | korporat; belum ada magang |
| DVI Solution | Workable | https://apply.workable.com/dvi-solution/ | 8 / 0 | Jakarta, Manila, Singapura | tidak didaftarkan: tidak ada magang dan bukan perusahaan Indonesia |
| Kartu Prakerja | Workable | https://apply.workable.com/kartu-prakerja/ | 0 / 0 | Jakarta Pusat | tidak didaftarkan: papan kosong saat dicek |
| GoTo Group | Lever | https://jobs.lever.co/GoToGroup | 29 / 1 (Data Scientist Intern) | Jakarta, Surabaya, Singapura | papan `gotogroup` dengan nama ini ada (catatan A1 sebelumnya mengecek nama lain) |
| DKatalis | Greenhouse | https://boards.greenhouse.io/dkatalislabs | 13 / 0 | Jakarta, Singapura | perusahaan teknologi di balik Bank Jago |
| DKatalis & Jago (papan magang) | Greenhouse | https://boards.greenhouse.io/dkjagointernship | 0 / 0 | Jakarta | papan khusus magang; kosong saat dicek, pernah memuat Data/Tech Internship (terlihat di hasil pencarian) |
| Proforest | SmartRecruiters | https://jobs.smartrecruiters.com/Proforest | tidak dibuka (API dilarang robots.txt) | Jakarta | magang komunikasi Jakarta (deadline 2026-12-07, sudah lewat, menurut hasil pencarian); hanya kandidat kurasi manual |
| Papan Ashby perusahaan Indonesia | Ashby | — | — | — | tidak ditemukan lewat pencarian; API juga dilarang robots.txt |

### Papan tambahan (A3a, cek 2026-12-19)

Aturan Bryan sejak 2026-12-19: papan ATS hanya didaftarkan kalau link-nya ditemukan langsung di halaman karier resmi perusahaan. Nama akun/slug ATS **tidak boleh ditebak** (itu sama dengan memindai, dan Workable sempat membatasi kita dengan 429 "too many requests for resources that do not exist" setelah percobaan menebak nama akun). Workable dilewati sampai 2026-12-20.

| Perusahaan | ATS | URL papan | Bukti dari halaman karier resmi | Lowongan / magang saat dicek | Keputusan |
|---|---|---|---|---|---|
| aCommerce | Greenhouse | https://boards.greenhouse.io/acommerce | https://www.acommerce.asia/career/ memuat embed `boards.greenhouse.io/embed/job_board/js?for=acommerce` (dibuka lewat `PoliteClient`) | 80 / 2 (Jakarta) | **didaftarkan** (`greenhouse-acommerce`) |
| Amartha, AMODA | Workable | — | belum dicek di halaman karier resmi | — | tidak didaftarkan; cek dulu halaman karier resminya setelah Workable boleh diakses lagi |

## Cek JobPosting JSON-LD untuk promosi ke `html_scraper` (A8.5)

Dicek **2026-12-19** dengan adaptor `connectors/jsonld.py` (`fetch_page`: robots.txt, jeda ≥ 5 detik, tolak 401/403, formulir login, dan CAPTCHA). Yang dicek: `baseUrl` semua sumber `manual_curated` dengan `robotsAllowed: true`, kecuali 4 sumber ber-CAPTCHA (`bank-sulselbar`, `smeru`, `pemkot-makassar`, `indeed-id`) dan portal agregator yang ToS-nya belum ditinjau.

**Hasil: 0 sumber dipromosikan.** Tidak ada `baseUrl` yang memuat `JobPosting`. Halaman landing karier biasanya hanya berisi daftar/tautan; `JobPosting` (kalau ada) ada di halaman detail per lowongan, yang belum dibaca adaptor. Semua sumber tetap `manual_curated`.

| id | Hasil cek 2026-12-19 |
|---|---|
| `telkom-indonesia` | robots.txt sekarang melarang `https://careers.telkom.co.id/` untuk `USER_AGENT` kita (berbeda dari cek 2026-12-10) |
| `bank-mandiri` | halaman berisi formulir login → dilewati |
| `bri` | terbuka, 0 `JobPosting` (halaman 212 byte, konten dimuat JavaScript) |
| `bca` | terbuka, 0 `JobPosting` |
| `kalla-group` | koneksi diputus server (ConnectionError) |
| `vale-indonesia` | terbuka, 0 `JobPosting` |
| `pertamina` | terbuka, 0 `JobPosting` (konten dimuat JavaScript) |
| `unilever` | terbuka, 0 `JobPosting` di halaman landing |
| `brin` | terbuka, 0 `JobPosting` |
| `brin-manajemen-talenta` | terbuka, 0 `JobPosting` |
| `unhas-lppm` | terbuka, 0 `JobPosting` |
| `jpal` | terbuka, 0 `JobPosting` |
| `astar-sipga` | `baseUrl` menjawab 404 (halaman pindah) |
| `oist-research-internship` | terbuka, 0 `JobPosting` |
| `utokyo-utrip` | terbuka, 0 `JobPosting` |
| `kaust-vsrp` | terbuka, 0 `JobPosting` |
| `epfl-summer` | terbuka, 0 `JobPosting` |
| `eth-ssrf` | terbuka, 0 `JobPosting` |
| `kemenkeu` | terbuka, 0 `JobPosting` |
| `kemnaker-maganghub` | robots.txt sekarang melarang untuk `USER_AGENT` kita (berbeda dari cek 2026-12-10) |
| `kemlu` | terbuka, 0 `JobPosting` |
| `ojk` | terbuka, 0 `JobPosting` |
| `bps-sulsel` | robots.txt sekarang melarang untuk `USER_AGENT` kita (berbeda dari cek 2026-12-10) |
| `pemprov-sulsel` | robots.txt sekarang melarang untuk `USER_AGENT` kita (berbeda dari cek 2026-12-10) |
| `bmkg` | challenge anti-bot Cloudflare (`/cdn-cgi/challenge-platform`) → dilewati |
| `kpk` | terbuka, 0 `JobPosting` |
| `komdigi` | terbuka, 0 `JobPosting` |

Empat sumber yang robots.txt-nya kini melarang (`telkom-indonesia`, `kemnaker-maganghub`, `bps-sulsel`, `pemprov-sulsel`) sudah diperbarui jadi `robotsAllowed: false` di `sources.json` (2026-12-19).

## Keputusan robots.txt

63 sumber awal dicek pada **2026-12-10**; 6 papan ATS (A7) dicek pada **2026-12-19**. Setiap domain dicek sekali dengan `USER_AGENT` resmi, dengan jeda ≥ 5 detik per domain dan berhenti setelah 3 kali gagal beruntun. Halaman hanya dibuka kalau `robots.txt` mengizinkan.

Cara membaca hasilnya:

| Hasil cek `robots.txt` | Keputusan | `robotsAllowed` |
|---|---|---|
| Ada, dan tidak melarang path lowongan | diizinkan | `true` |
| Tidak ada (404) | diizinkan (tidak ada larangan) | `true` |
| Dijawab 401/403 | dianggap melarang semua | `false` |
| Dijawab 5xx | dianggap melarang sementara (RFC 9309) | `false` |
| Gagal diambil (koneksi ditolak/timeout) | tidak bisa dipastikan, dianggap melarang | `false` |

Ringkasan:

| | Jumlah |
|---|---|
| Total sumber | 69 |
| `robotsAllowed: true` | 58 |
| `robotsAllowed: false` | 11: `pln`, `pelindo`, `sig-semen-indonesia`, `bni`, `astra`, `cifor-icraf`, `cern-summer-student`, `bank-indonesia`, `kemdiktisaintek-magang-berdampak`, `prosple-id`, `un-careers` |
| `rss_api` (Greenhouse/Lever/Workable) | 19 |
| `manual_curated` | 50 |
| `html_scraper` | 0 |

- Semua sumber dengan `robotsAllowed: false` bertipe `manual_curated`. Artinya admin hanya membuka halamannya secara manual; bot tidak mengambilnya.
- Sumber halaman yang diizinkan `robots.txt` untuk sementara juga `manual_curated`. Sumber itu bisa dinaikkan ke `html_scraper` lewat PR terpisah, setelah struktur halamannya dicek (lowongan ada di HTML statis, bukan dimuat JavaScript).
- Empat sumber diizinkan `robots.txt` tapi memakai CAPTCHA/anti-bot: `bank-sulselbar`, `smeru`, `pemkot-makassar`, `indeed-id`. Keempatnya **tidak boleh** diambil otomatis, walaupun `robotsAllowed: true`.
- Portal agregator (bagian "Portal lowongan publik") belum ditinjau ToS-nya, jadi semuanya hanya kurasi manual.
- Sebaran: jalur `corporate` 43, `research` 13, `government` 13. Region `makassar` 16, `indonesia_other` 45, `international` 29. (Diperbarui 2026-12-19 setelah 6 papan ATS A7 ditambahkan.)

## Sumber yang ditolak

Sumber di bawah ini sengaja **tidak** dimasukkan ke `sources.json`.

| Sumber | Alasan ditolak |
|---|---|
| LinkedIn (`linkedin.com`) | Dilarang aturan proyek; butuh login dan memakai perlindungan anti-bot. |
| Instagram (`instagram.com`) | Dilarang aturan proyek; butuh login dan memakai perlindungan anti-bot. |
| Jobstreet (`jobstreet.co.id`, sekarang juga `id.jobstreet.com`) | Dilarang aturan proyek (`CLAUDE.md`, onboarding §4, dan `BLOCKED_DOMAINS`). Catatan untuk Bryan: validator hanya memblokir `jobstreet.co.id`, belum `id.jobstreet.com`. |

## Kandidat yang belum dimasukkan

| Kandidat | Alasan |
|---|---|
| Bosowa Group | Halaman karier resmi tidak ditemukan (`bosowa.co.id/karir` 404); lowongannya hanya muncul di agregator. |
| Papan Greenhouse/Lever startup Indonesia/Asia Tenggara (Kredivo, Halodoc, Mekari, Ajaib, Flip, Pintu, Glints, Akulaku, eFishery, Ruangguru, Stockbit, Amartha, Tiket, Traveloka, Gojek/GoTo, Tokopedia, Grab, ShopBack, Carousell, dan lain-lain) | Saat dicek 2026-12-10, endpoint publik Greenhouse/Lever menjawab 404, artinya tidak ada papan publik dengan nama itu. Kemungkinan mereka memakai ATS lain; perlu dicari lagi. |
| Papan Greenhouse/Lever yang ada tapi tidak relevan saat ini (Wise, Okta, Twilio, Reddit, Dropbox, Binance) | Saat dicek 2026-12-10 tidak ada posisi magang. Bisa dicek ulang nanti. |
| Papan Greenhouse Elastic | Papan aktif, tapi belum dipastikan apakah ada posisi magang. Ditunda ke batch berikutnya. |
