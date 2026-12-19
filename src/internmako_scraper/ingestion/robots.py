"""Penjaga `robots.txt`: URL ditolak kalau robots.txt situsnya melarang bot kita.

Aturan saat robots.txt tidak bisa dibaca (mengikuti praktik umum mesin pencari, versi hati-hati):
- 404/410: tidak ada robots.txt -> boleh.
- 401/403: akses robots.txt ditolak -> anggap semua dilarang.
- status lain (5xx, 429, dst.) atau error jaringan -> anggap semua dilarang.

Hasil dicache per origin (skema + host + port), jadi robots.txt cuma diambil sekali per situs.
"""

from __future__ import annotations

from collections.abc import Callable
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

from internmako_scraper import USER_AGENT

# fetch(url) -> (status HTTP, isi teks). Error jaringan dilempar sebagai OSError
# (termasuk requests.RequestException); exception lain diteruskan ke pemanggil.
RobotsFetcher = Callable[[str], tuple[int, str]]


class RobotsDisallowed(PermissionError):
    """URL dilarang oleh robots.txt situsnya."""


def robots_url(url: str) -> str:
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError(f"URL tidak valid untuk dicek robots.txt: {url!r}")
    return f"{parts.scheme}://{parts.netloc}/robots.txt"


def parse_robots(text: str) -> RobotFileParser:
    parser = RobotFileParser()
    parser.parse(text.splitlines())
    return parser


class RobotsGuard:
    def __init__(self, fetch: RobotsFetcher, user_agent: str = USER_AGENT) -> None:
        self._fetch = fetch
        self._user_agent = user_agent
        # origin robots.txt URL -> parser, atau True (semua boleh) / False (semua dilarang)
        self._cache: dict[str, RobotFileParser | bool] = {}

    def _rules_for(self, url: str) -> RobotFileParser | bool:
        key = robots_url(url)
        if key not in self._cache:
            try:
                status, text = self._fetch(key)
            except OSError:
                self._cache[key] = False
            else:
                if status in (404, 410):
                    self._cache[key] = True
                elif 200 <= status < 300:
                    self._cache[key] = parse_robots(text)
                else:
                    self._cache[key] = False
        return self._cache[key]

    def allowed(self, url: str) -> bool:
        rules = self._rules_for(url)
        if isinstance(rules, bool):
            return rules
        return rules.can_fetch(self._user_agent, url)

    def check(self, url: str) -> None:
        """Lempar `RobotsDisallowed` kalau URL dilarang."""
        if not self.allowed(url):
            raise RobotsDisallowed(f"robots.txt melarang {url}")
