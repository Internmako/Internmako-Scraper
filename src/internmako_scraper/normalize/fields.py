"""Fungsi normalisasi per field. Semua aturan ada di `config/normalization.json`."""

from __future__ import annotations

from internmako_scraper.normalize.table import NormalizationTable, default_table


def normalize_region(text: str | None, table: NormalizationTable | None = None) -> str | None:
    """Teks lokasi bebas -> `makassar` / `indonesia_other` / `international`, atau None.

    Urutan: Makassar raya dulu, lalu kota/provinsi Indonesia, lalu negara/kota/negara bagian
    luar negeri dan pola "Kota, XX" (kode wilayah selain ID). "Jakarta atau Singapura" jadi
    `indonesia_other`. Lokasi yang tidak dikenal (mis. "Remote", "Kantor pusat") -> None:
    jangan ditebak.
    """
    return (table or default_table())["region"].normalize(text)


def normalize_mode(text: str | None, table: NormalizationTable | None = None) -> str:
    """Teks mode kerja bebas -> `onsite` / `hybrid` / `remote`.

    Hybrid dicek dulu (mis. "WFO/WFH"), lalu remote, lalu onsite. Tanpa petunjuk -> default
    tabel (`onsite`, karena papan lowongan biasanya hanya menandai yang remote/hybrid).
    """
    return (table or default_table())["mode"].normalize(text)


def normalize_track(
    title: str | None,
    org_type: str | None = None,
    org_name: str | None = None,
    table: NormalizationTable | None = None,
) -> str:
    """Judul + tipe organisasi -> `corporate` / `research` / `government`.

    Urutan: kata riset di judul menang ("Asisten Riset di Bank X" -> research), lalu
    `org.type` (`research_lab`/`university` -> research, `government`/`bumn` -> government),
    lalu kata pemerintah di judul (atau di nama organisasi kalau `org_type` tidak diketahui).
    """
    t = table or default_table()
    field = t["track"]
    if field.classify(title) == "research":
        return "research"
    if org_type in t.track_by_org_type:
        return t.track_by_org_type[org_type]
    text = title if org_type else " ".join(x for x in (title, org_name) if x)
    return field.normalize(text)


def normalize_pay(text: str | None, table: NormalizationTable | None = None) -> str:
    """Teks kompensasi bebas -> `paid` / `unpaid` / `unknown`.

    Penanda tidak dibayar dicek dulu ("tidak ada uang saku" -> unpaid), lalu penanda dibayar
    ("uang saku", "honorarium", nominal "Rp1,5 jt"). Tanpa petunjuk -> `unknown`, jangan ditebak.
    """
    return (table or default_table())["pay"].normalize(text)


def normalize_study_programs(
    *texts: str | None, table: NormalizationTable | None = None
) -> list[str]:
    """Judul/departemen -> daftar id prodi (bisa kosong kalau tidak ada yang cocok).

    Contoh: "Data Analyst Intern" -> s1-statistika, s1-matematika, s1-ilmu-komputer, ...
    Daftar kosong berarti bidangnya tidak dikenali; pemanggil memutuskan (mis. terbuka untuk
    semua jurusan).
    """
    return (table or default_table()).study_programs(*texts)
