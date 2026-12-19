# Aturan kerja

Tujuannya: beberapa orang bisa bekerja bersamaan **tanpa conflict** dan tanpa merusak data yang dipakai aplikasi.

## Folder

- Pemilik area mengubah folder miliknya (lihat README dan `.github/CODEOWNERS`).
- `contracts/`, `scripts/`, `.github/`, `CLAUDE.md`: hanya Bryan. Kalau butuh perubahan (mis. workflow terjadwal atau secret baru), buat issue.
- Library tambahan ditulis di `dependencies` di `pyproject.toml`, dan disebutkan di deskripsi PR.
- File milik orang lain **boleh dibaca, jangan diedit**. Kalau ada yang salah, buat issue dan tag pemiliknya.

## Branch & commit

- Jangan pernah commit langsung ke `main`. Selalu lewat branch dan PR.
- Nama branch: `<nama>/<topik>`, mis. `aradyzah/sources-registry`, `aradyzah/vacancies-batch-01`.
- Satu tugas = satu issue = satu branch = satu PR (boleh dipecah jadi beberapa PR kecil). PR kecil lebih cepat di-review.
- Pesan commit pakai format `jenis(area): ringkasan` dalam bahasa Inggris huruf kecil:
  - jenis: `feat`, `fix`, `data`, `test`, `docs`, `refactor`, `chore`
  - area: `sources`, `config`, `normalize`, `curated`, `ingestion`, `connectors`, `linkcheck`, `metrics`
  - contoh: `feat(ingestion): add greenhouse board connector`, `data(curated): add vacancies batch 01`

## Sinkron dengan main

```bash
git fetch origin
git merge origin/main
```

- **Jangan** `git rebase`, **jangan** `git push --force`.
- Lakukan minimal seminggu sekali, dan sebelum minta review.

## Pull request

1. Push branch-mu, buka PR ke `main`, isi template.
2. CI harus hijau: `ruff`, cek kebersihan, validasi lowongan/sumber, dan `pytest` (tanpa internet).
3. Minimal 1 approval dari Bryan. Bryan yang me-merge (metode **merge commit**).
4. Setelah merge, hapus branch-mu.

## Sebelum push, jalankan

```bash
ruff check . && ruff format .
python scripts/check_repo_hygiene.py
python scripts/validate_outputs.py
pytest -q
```

## Notebook & file besar

- Jalankan `pip install nbstripout && nbstripout --install` sekali, supaya output notebook otomatis terhapus saat commit.
- Tidak ada file > 5 MB. Fixture tes cukup potongan kecil halaman/respons.

## Data

- Hanya lowongan publik. Jangan simpan nama, email, atau nomor HP perekrut/kontak pribadi; cukup tautan lamaran resmi.
- Format wajib mengikuti `contracts/vacancy.schema.json`, `status` selalu `draft`. Validator menolak file yang tidak sesuai.
