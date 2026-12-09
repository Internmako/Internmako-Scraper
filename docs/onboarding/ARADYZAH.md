# Internmako · Data Pasokan Lowongan

**Pemilik:** Aradyzah
**Repo:** `Internmako/Internmako-Scraper` (kamu pemilik utamanya)
**Folder kerja:** `src/internmako_scraper/`, `sources/`, `config/`, `curated/`, `notebooks/`, `tests/`
**Label issue:** `ingestion`
**Kontak review & merge:** Bryan
**To-do fitur (dicentang per commit):** [`docs/prd/ARADYZAH.md`](../prd/ARADYZAH.md)

---

## 0. Internmako itu apa, dan kenapa bagianmu penting

Internmako adalah web gratis buat mahasiswa Unhas mencari magang. Ada tiga jalur: **korporat**, **riset & lab**, dan **pemerintah & BUMN**. Setiap lowongan ditampilkan sebagai "tiket" dengan alasan kenapa cocok buat prodi si mahasiswa.

Sebagus apa pun tampilannya, platform ini **tidak berguna kalau lowongannya sedikit, basi, atau cuma untuk anak IT**. PRD menetapkan target saat rilis:

- **≥ 150 lowongan aktif terverifikasi**
- tersebar di **≥ 8 rumpun jurusan** (bukan cuma IT)
- link lowongan rusak **< 3%**, dan median umur verifikasi **< 4 hari**

Kamu pemilik "pasokan" ini: dari mana lowongan datang, bagaimana dirapikan, dan bagaimana tetap segar.

Bagian PRD yang wajib kamu baca: **F4** (direktori lowongan), **F5** (pengumpulan data & kesehatan link), **§21** (strategi scraping), **§25** (metrik). Semuanya ada di `docs/PRD.md` di repo `Internmako-Web` (kamu punya akses baca).

---

## 1. Setup dari nol

### 1.1 Akun & akses
1. Pastikan kamu sudah menerima undangan ke organisasi GitHub **Internmako**.
2. Pasang **Git**, **Python 3.11+**, dan **VS Code** (atau editor lain).
3. Atur identitas git. Pakai email yang terdaftar di akun GitHub-mu, supaya commit tercatat di profilmu:
   ```bash
   git config --global user.name "Aradyzah ..."
   git config --global user.email "email-github-kamu@contoh.com"
   ```

### 1.2 Clone repo
```bash
git clone https://github.com/Internmako/Internmako-Scraper.git
cd Internmako-Scraper
```

Repo ini **public**, jadi kodenya bisa jadi portofolio. Konsekuensinya: jangan pernah menaruh API key, service account, atau data pribadi di dalamnya.

### 1.3 Folder kerjamu
```
src/internmako_scraper/
  connectors/          ← pengambil lowongan per sumber (Greenhouse, Lever, RSS, halaman publik)
  normalize/           ← kode normalisasi
  linkcheck/           ← cek tautan & frasa "sudah ditutup"
sources/
  sources.json         ← registri sumber
  SOURCES.md           ← catatan per sumber (robots.txt, ToS, alasan diizinkan)
config/
  normalization.json
  closed-phrases.json
curated/
  vacancies-batch-01.json   ← lowongan hasil kurasi manual
notebooks/             ← eksplorasi & metrik (output dihapus sebelum commit)
tests/
  fixtures/            ← contoh respons/halaman tersimpan untuk tes (tanpa internet)
contracts/             ← format data dari aplikasi (baca saja)
  vacancy.schema.json, organization.schema.json
  reference/skills-v1.json, study-programs.json, faculties.json
```

### 1.4 Virtual environment
```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate
pip install -e ".[dev]"
```
Library tambahan untuk tugasmu ditulis di bagian `dependencies` di `pyproject.toml` (boleh kamu ubah, sebutkan di deskripsi PR).

Jalankan `nbstripout --install` sekali, supaya output notebook otomatis dihapus saat commit.

Cek bahwa semuanya jalan:
```bash
python scripts/validate_outputs.py
pytest -q
```

---

## 2. Format data yang dipakai aplikasi

Aplikasi membaca data lowongan dengan skema yang sudah pasti. Salinannya ada di `contracts/vacancy.schema.json`. Hasil kerjamu **harus persis** mengikuti ini; `scripts/validate_outputs.py` (dan CI) akan menolak file yang tidak sesuai.

### 2.1 Nilai yang diizinkan (enum)

| Field | Nilai yang boleh |
|---|---|
| `track` | `corporate`, `research`, `government` |
| `region` | `makassar`, `indonesia_other`, `international` |
| `mode` | `onsite`, `hybrid`, `remote` |
| `pay` | `paid`, `unpaid`, `unknown` |
| `status` | `draft`, `open`, `closing_soon`, `expired`, `uncertain`, `closed` |
| `org.type` | `corporate`, `bumn`, `startup`, `research_lab`, `university`, `government`, `ngo` |

### 2.2 Satu lowongan

Id lowongan dan id organisasi harus **slug**: huruf kecil, angka, dan tanda hubung, misalnya `data-analyst-intern-nusantara-data-labs`.

```json
{
  "id": "asisten-riset-genomik-lab-x-2027",
  "title": "Asisten Riset Genomik",
  "track": "research",
  "roleCategory": "Riset Lab",
  "descriptionMd": "Membantu analisis sekuensing ...",
  "responsibilities": ["Menyiapkan sampel", "Menjalankan pipeline analisis"],
  "qualifications": ["Mahasiswa Biologi/Bioteknologi semester 5+", "Bisa Python atau R"],
  "org": { "id": "lab-x", "name": "Lab X", "type": "research_lab", "logo": null },
  "skills": ["python", "analisis-laboratorium"],
  "openToAllMajors": false,
  "studyProgramIds": ["s1-biologi"],
  "locationCity": "Makassar",
  "locationCountry": "Indonesia",
  "region": "makassar",
  "mode": "onsite",
  "pay": "paid",
  "payNote": "Rp1,5 jt/bulan",
  "durationWeeks": 16,
  "openedAt": "2026-12-01",
  "deadline": "2027-01-15",
  "applicationUrl": "https://contoh-resmi.ac.id/lowongan/123",
  "sourceUrl": "https://contoh-resmi.ac.id/lowongan/123",
  "status": "draft",
  "lastVerifiedAt": "2026-12-08"
}
```

Aturan penting:
- `skills` berisi **slug skill yang ada di taksonomi** (sekarang `contracts/reference/skills-v1.json`; nanti `skills.json` dari rilis `Internmako-ML` milik Zizah). Kalau skill-nya belum ada, catat di issue Zizah. Jangan mengarang slug baru.
- `studyProgramIds` harus id prodi yang ada. Daftarnya ada di `contracts/reference/study-programs.json`, mis. `s1-biologi`, `s1-sistem-informasi` (boleh dibaca, jangan diubah).
- Kalau lowongan terbuka untuk semua jurusan: `openToAllMajors: true`, dan `studyProgramIds` boleh kosong.
- `deadline` diisi `null` kalau lowongannya **rolling** (selama kuota ada).
- Tanggal ditulis `YYYY-MM-DD`. Aplikasi menyimpannya sebagai UTC dan menampilkannya dalam WITA.
- Field `fingerprint`, `searchTokens`, `createdAt`, dan `updatedAt` **tidak perlu diisi**, karena dihitung otomatis oleh aplikasi.

---

## 3. Tugas-tugasmu (urut dari yang paling dulu dibutuhkan)

Setiap tugas = 1 issue = 1 branch = 1 PR (atau beberapa PR kecil).

### A1 · Registri sumber lowongan
**Branch:** `aradyzah/sources-registry`
**Hasil:** `sources/sources.json` dan `sources/SOURCES.md`

Langkah:
1. Kumpulkan **≥ 40 sumber** lowongan magang yang legal diakses, dengan campuran:
   - halaman karier perusahaan dan BUMN (termasuk yang ada di Makassar),
   - BRIN, lab universitas, program riset luar negeri (summer research),
   - instansi pemerintah yang membuka magang,
   - papan karier publik berbasis **Greenhouse** atau **Lever** (biasanya startup).
2. Untuk setiap sumber, buka `https://domain/robots.txt` lalu catat apakah halaman lowongannya boleh diakses bot.
3. Tentukan tipe sumber:
   - `manual_curated`: dikurasi manual oleh admin (paling aman),
   - `rss_api`: ada RSS atau API publik resmi,
   - `html_scraper`: halaman statis publik yang diizinkan `robots.txt`,
   - `partner_submission`: dikirim langsung oleh mitra.
4. Isi `sources.json`:
   ```json
   [
     {
       "id": "greenhouse-contoh-startup",
       "name": "Contoh Startup (Greenhouse)",
       "sourceType": "rss_api",
       "baseUrl": "https://boards.greenhouse.io/contohstartup",
       "robotsAllowed": true,
       "crawlIntervalHours": 72,
       "tracks": ["corporate"],
       "regions": ["indonesia_other"],
       "notes": "Pakai endpoint JSON publik papan, bukan halaman HTML"
     }
   ]
   ```
   Tingkat teratas file adalah **array**. Field wajib: `id`, `name`, `baseUrl`, `sourceType`, `robotsAllowed`. Field opsional: `crawlIntervalHours`, `tracks` (`corporate`/`research`/`government`), `regions` (`makassar`/`indonesia_other`/`international`), `notes`.
5. Di `SOURCES.md`, jelaskan cara kamu memilih sumber dan sumber mana yang **sengaja ditolak** beserta alasannya (misalnya butuh login atau dilarang `robots.txt`).

**Selesai kalau:** ada ≥ 40 sumber, semuanya punya status `robotsAllowed`, tidak ada satu pun yang berasal dari LinkedIn atau Instagram, dan ketiga jalur terwakili.

### A2 · Tabel normalisasi
**Branch:** `aradyzah/normalization`
**Hasil:** `config/normalization.json` + kode & tes di `src/internmako_scraper/normalize/`

Teks dari sumber itu berantakan ("Kota Makassar", "MKS", "Jakarta Selatan", "WFH", "Hybrid (3 hari kantor)"). Tugasmu membuat aturan yang mengubahnya ke nilai baku.

```json
{
  "version": 1,
  "region": {
    "makassar": ["makassar", "kota makassar", "mks", "gowa", "maros", "sungguminasa"],
    "indonesia_other_default": true,
    "international_countries": ["singapore", "japan", "taiwan", "australia", "malaysia", "korea"]
  },
  "mode": {
    "remote": ["remote", "wfh", "work from home", "dari rumah"],
    "hybrid": ["hybrid", "wfo/wfh", "fleksibel"],
    "onsite": ["onsite", "on-site", "wfo", "di kantor"]
  },
  "track": {
    "research": ["asisten riset", "research assistant", "laboratorium", "lab", "brin", "summer research"],
    "government": ["dinas", "kementerian", "pemerintah", "badan", "balai", "pemkot", "pemprov"],
    "corporate_default": true
  },
  "roleCategory": {
    "Software": ["software", "developer", "programmer", "frontend", "backend"],
    "Data": ["data analyst", "data science", "business intelligence"],
    "Marketing": ["marketing", "social media", "content"],
    "Keuangan": ["finance", "akuntansi", "accounting", "keuangan"]
  }
}
```

Langkah:
1. Ambil ≥ 100 contoh teks lokasi, mode, dan judul dari sumber-sumbermu (simpan di `tests/fixtures/`).
2. Susun aturannya. Perhatikan **urutan**: misalnya "Asisten Riset di Bank X" harus masuk `research`, bukan `corporate`.
3. Tulis fungsi Python `normalize_region(text)`, `normalize_mode(text)`, `normalize_track(title, org_type)`, dan `normalize_role(title)`.
4. Tulis tes `pytest` dengan ≥ 100 kasus. Target **akurasi ≥ 95%** pada contoh yang sudah kamu label.

**Selesai kalau:** tes lulus, akurasi tercatat di README, dan kasus yang masih salah ditulis sebagai "batasan".

### A3 · Batch lowongan nyata
**Branch:** `aradyzah/vacancies-batch-01` (lalu `-02`, `-03`, …)
**Hasil:** `curated/vacancies-batch-XX.json`

Langkah:
1. Kurasi lowongan **nyata** secara manual, **30 per batch**.
2. Setiap lowongan: buka link aslinya, pastikan masih buka, lalu isi semua field sesuai §2.
3. Sebar per batch: minimal 5 rumpun jurusan, ketiga jalur, dan ketiga region.
4. Isi `lastVerifiedAt` dengan tanggal kamu mengecek.
5. Status awal semua lowongan `draft`. Bryan atau kurator yang menerbitkannya.

**Selesai (per batch) kalau:** 30 lowongan valid sesuai skema, semua link sudah dibuka manual, dan tidak ada duplikat dengan batch sebelumnya.
**Target total:** ≥ 150 lowongan dari ≥ 8 rumpun sebelum rilis beta.

### A4 · Konektor papan publik Greenhouse & Lever
**Branch:** `aradyzah/connector-greenhouse-lever`
**Hasil:** `src/internmako_scraper/connectors/` + tes

Beberapa perusahaan memakai Greenhouse atau Lever, yang menyediakan **endpoint JSON publik** untuk daftar lowongan. Itu jauh lebih legal dan stabil daripada mengambil halaman HTML.

Langkah:
1. Untuk setiap sumber `rss_api` di `sources.json`, ambil daftar lowongan dari endpoint publiknya.
2. Saring hanya yang **magang** (judul mengandung "intern", "magang", "internship", "trainee", dan sejenisnya).
3. Normalisasi dengan fungsi dari A2, lalu keluarkan JSON sesuai §2 (status `draft`).
4. Wajib ada pengaman:
   - cek `robots.txt` sebelum request,
   - **jeda minimal 5 detik** antar-request ke domain yang sama,
   - header `User-Agent: InternMakoLinkChecker/1.0 (+email-kontak-tim)`,
   - kalau gagal 3 kali berturut-turut, berhenti dan catat error, jangan mengulang terus-menerus.
5. Tes **tidak boleh** butuh internet. Simpan contoh respons JSON di `tests/fixtures/`, lalu tes konektor pakai file itu.

**Selesai kalau:** `pytest` lulus tanpa internet, menjalankan konektor menghasilkan file JSON valid, dan ada catatan cara menjalankannya di README.

### A5 · Frasa "lowongan sudah ditutup"
**Branch:** `aradyzah/closed-phrases`
**Hasil:** `config/closed-phrases.json` + tes

Aplikasi akan mengecek link setiap 72 jam. Kalau halaman masih bisa dibuka (HTTP 200) tapi isinya "lowongan sudah ditutup", sistem harus tahu.

```json
{
  "version": 1,
  "phrases": {
    "id": ["lowongan sudah ditutup", "pendaftaran telah ditutup", "kuota sudah terpenuhi"],
    "en": ["no longer accepting applications", "this position has been filled", "job is closed"],
    "google_forms": ["is no longer accepting responses", "tidak lagi menerima tanggapan"]
  }
}
```

Langkah: kumpulkan ≥ 30 frasa dari halaman nyata, simpan ≥ 20 contoh halaman (yang ditutup dan yang masih buka) di `tests/fixtures/`, lalu tes bahwa yang tutup terdeteksi dan yang buka tidak salah terdeteksi.

**Selesai kalau:** ≥ 95% halaman tutup terdeteksi, dan 0 halaman buka salah terdeteksi di set uji.

### A6 · Metrik kualitas pasokan
**Branch:** `aradyzah/supply-metrics`
**Hasil:** `notebooks/supply-quality.ipynb` + ringkasan di README

Hitung dari semua batch:
- jumlah lowongan per jalur, region, rumpun jurusan, dan `roleCategory`,
- persentase lowongan yang terbuka untuk semua jurusan,
- median hari sejak `lastVerifiedAt`,
- daftar rumpun jurusan yang masih **kurang** lowongan, sebagai target kurasi berikutnya.

---

## 4. Aturan yang tidak bisa ditawar

- **Dilarang scraping LinkedIn, Instagram, Jobstreet**, atau situs apa pun yang butuh login, punya CAPTCHA, atau anti-bot.
- **Selalu cek `robots.txt`.** Kalau dilarang, sumber itu hanya boleh lewat kurasi manual.
- **Jeda ≥ 5 detik** per request ke domain yang sama.
- Simpan **ringkasan** lowongan plus link ke sumber asli. Jangan menyalin seluruh halaman orang lain.
- Jangan commit `.env`, kunci API, atau file > 5 MB.
- Dari laptopmu, Firestore asli **tidak boleh** kamu tulis. Selama tahap awal, hasilmu masuk lewat file JSON di `curated/`, lalu Bryan yang memasukkannya.
- Nanti, penulisan otomatis ke Firestore hanya dilakukan workflow terjadwal di GitHub Actions dengan service account yang disimpan di GitHub Secrets (diatur Bryan), dan **hanya sebagai `draft`** atau perubahan status ke `uncertain`/`closed`. Scraper tidak pernah menerbitkan lowongan; kurator yang menyetujuinya di konsol admin.

---

## 5. Alur git (berlaku untuk setiap tugas)

```bash
# 1. Mulai dari main terbaru
git checkout main
git pull

# 2. Buat branch untuk tugas ini
git checkout -b aradyzah/normalization

# 3. Kerja, commit kecil-kecil
git add src config sources curated tests
git commit -m "feat(ingestion): add region normalization rules"

# 4. Sinkron dengan main (setiap hari & sebelum buka PR)
git fetch origin
git merge origin/main

# 5. Push & buka PR di GitHub
git push -u origin aradyzah/normalization
```

- Kamu pemilik utama repo ini: boleh mengubah `src/**`, `sources/**`, `config/**`, `curated/**`, `notebooks/**`, `tests/**`, dan bagian `dependencies` di `pyproject.toml`.
- **Jangan ubah** `contracts/**`, `scripts/**`, `.github/**`, `CLAUDE.md`. Kalau butuh perubahan di situ (mis. workflow terjadwal), buat issue untuk Bryan.
- Sebelum push: `ruff check . && ruff format .`, `python scripts/validate_outputs.py`, `pytest -q`.
- **Jangan** `git push --force`, dan jangan rebase branch yang sudah di-push.
- Kalau `git merge origin/main` konflik di file yang bukan milikmu: jalankan `git merge --abort`, lalu tanya Bryan.
- Format pesan commit: `feat(ingestion): …`, `data(ingestion): …`, `test(ingestion): …`, `docs(ingestion): …`.

### Isi deskripsi PR
```
Tugas: A2 · Tabel normalisasi
Closes #<nomor issue>

Apa yang berubah:
- config/normalization.json (v1)
- src/internmako_scraper/normalize/*.py + 112 kasus tes

Hasil:
- Akurasi region 98%, mode 97%, track 95% (112 contoh berlabel)

Cara tes:
pytest -q
```

PR di-merge oleh Bryan setelah **CI hijau** dan **di-approve**.

---

## 6. Kalau bingung

- Pertanyaan soal **skema data** atau sesuatu yang perlu diubah di aplikasi: buat issue dan tag Bryan.
- Skill yang belum ada di taksonomi: buat issue berlabel `taxonomy` di repo `Internmako-ML` untuk Zizah.
- Lowongan yang kamu curigai duplikat: catat di issue berlabel `matching` di repo `Internmako-ML` untuk Arya (dia yang membuat aturan deduplikasi).
