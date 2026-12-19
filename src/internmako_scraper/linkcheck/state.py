"""Status tautan dari pemeriksaan beruntun (PRD F5.4).

Satu pemeriksaan `closed` belum cukup: hasilnya `uncertain` dulu. Status `closed` baru
diberikan kalau DUA pemeriksaan berturut-turut sama-sama `closed`. Pemeriksaan `open` atau
`uncertain` di antaranya memutus rangkaian (hitungan kembali ke 0).

Catatan: scraper hanya boleh menulis perubahan ke `uncertain`/`closed`; `open` di sini adalah
vonis tautan, bukan izin menerbitkan lowongan.
"""

from __future__ import annotations

from dataclasses import dataclass

from internmako_scraper.linkcheck.detect import CLOSED, OPEN, UNCERTAIN, CheckResult

CLOSED_CHECKS_REQUIRED = 2


@dataclass(frozen=True)
class LinkState:
    status: str = OPEN  # open / uncertain / closed
    consecutive_closed: int = 0


def apply_check(state: LinkState, result: CheckResult | str) -> LinkState:
    """Gabungkan hasil satu pemeriksaan ke status tautan sebelumnya."""
    verdict = result.verdict if isinstance(result, CheckResult) else result
    if verdict == CLOSED:
        count = state.consecutive_closed + 1
        status = CLOSED if count >= CLOSED_CHECKS_REQUIRED else UNCERTAIN
        return LinkState(status, count)
    if verdict == OPEN:
        return LinkState(OPEN, 0)
    if verdict == UNCERTAIN:
        return LinkState(UNCERTAIN, 0)
    raise ValueError(f"vonis tidak dikenal: {verdict!r}")
