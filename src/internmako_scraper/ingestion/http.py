"""Klien HTTP sopan untuk semua pengambilan otomatis.

- `User-Agent` resmi (`internmako_scraper.USER_AGENT`) di setiap request.
- Jeda minimal 5 detik antar-request ke host yang sama (termasuk request robots.txt).
- Cek `robots.txt` sebelum setiap URL (lewat `RobotsGuard`).
- Menolak domain terlarang (`is_blocked_host`), juga kalau redirect berakhir di sana.
- Timeout per request, dan berhenti setelah 3 kegagalan beruntun (`TooManyFailures`).
"""

from __future__ import annotations

import time
from collections.abc import Callable
from urllib.parse import urlsplit

import requests

from internmako_scraper import MIN_DELAY_SECONDS_PER_DOMAIN, USER_AGENT, is_blocked_host
from internmako_scraper.ingestion.robots import RobotsGuard

DEFAULT_TIMEOUT_SECONDS = 20.0
MAX_CONSECUTIVE_FAILURES = 3


class BlockedHostError(PermissionError):
    """URL berasal dari domain yang tidak pernah boleh diambil."""


class TooManyFailures(RuntimeError):
    """Terlalu banyak kegagalan beruntun; berhenti, jangan mengulang terus."""


def _host(url: str) -> str:
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError(f"URL harus http(s): {url!r}")
    return parts.hostname.lower()


class PoliteClient:
    def __init__(
        self,
        session: requests.Session | None = None,
        *,
        min_delay: float = MIN_DELAY_SECONDS_PER_DOMAIN,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        max_consecutive_failures: int = MAX_CONSECUTIVE_FAILURES,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if min_delay < MIN_DELAY_SECONDS_PER_DOMAIN:
            raise ValueError(f"jeda minimal {MIN_DELAY_SECONDS_PER_DOMAIN} detik per domain")
        self.session = session or requests.Session()
        self.min_delay = min_delay
        self.timeout = timeout
        self.max_consecutive_failures = max_consecutive_failures
        self._sleep = sleep
        self._clock = clock
        self._last_request: dict[str, float] = {}
        self._failures = 0
        self.robots = RobotsGuard(self._fetch_robots)

    def _wait_turn(self, host: str) -> None:
        last = self._last_request.get(host)
        if last is not None:
            remaining = self.min_delay - (self._clock() - last)
            if remaining > 0:
                self._sleep(remaining)

    def _record_failure(self, url: str, reason: str) -> None:
        self._failures += 1
        if self._failures >= self.max_consecutive_failures:
            raise TooManyFailures(
                f"{self._failures} kegagalan beruntun (terakhir: {url}: {reason}); berhenti"
            )

    def _send(self, url: str) -> requests.Response:
        host = _host(url)
        if is_blocked_host(host):
            raise BlockedHostError(f"domain terlarang: {host}")
        self._wait_turn(host)
        try:
            resp = self.session.get(url, headers={"User-Agent": USER_AGENT}, timeout=self.timeout)
        except requests.RequestException as e:
            self._record_failure(url, type(e).__name__)
            raise
        finally:
            self._last_request[host] = self._clock()
        final_host = urlsplit(resp.url or url).hostname or host
        if is_blocked_host(final_host):
            raise BlockedHostError(f"redirect ke domain terlarang: {final_host}")
        if resp.status_code >= 500 or resp.status_code == 429:
            self._record_failure(url, f"HTTP {resp.status_code}")
        else:
            self._failures = 0
        return resp

    def _fetch_robots(self, url: str) -> tuple[int, str]:
        resp = self._send(url)
        return resp.status_code, resp.text

    def get(self, url: str) -> requests.Response:
        """GET yang patuh robots.txt, jeda per domain, dan daftar domain terlarang."""
        if is_blocked_host(_host(url)):
            raise BlockedHostError(f"domain terlarang: {_host(url)}")
        self.robots.check(url)
        return self._send(url)

    def get_json(self, url: str):
        resp = self.get(url)
        resp.raise_for_status()
        return resp.json()
