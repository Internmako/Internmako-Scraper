"""Internmako-Scraper: pengumpul lowongan magang yang sopan dan patuh robots.txt."""

__version__ = "0.1.0"

USER_AGENT = "InternMakoLinkChecker/1.0 (+https://github.com/Internmako/Internmako-Scraper)"
MIN_DELAY_SECONDS_PER_DOMAIN = 5.0
# Domain yang tidak pernah boleh diambil, termasuk semua subdomainnya
# (mis. id.jobstreet.com, www.linkedin.com). Pakai is_blocked_host(), jangan cocokkan manual.
BLOCKED_DOMAINS = frozenset(
    {"linkedin.com", "lnkd.in", "instagram.com", "jobstreet.co.id", "jobstreet.com"}
)


def is_blocked_host(host: str) -> bool:
    """True kalau host sama dengan atau subdomain dari salah satu BLOCKED_DOMAINS."""
    h = host.lower().rstrip(".")
    return any(h == d or h.endswith("." + d) for d in BLOCKED_DOMAINS)
