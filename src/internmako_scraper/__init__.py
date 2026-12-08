"""Internmako-Scraper: pengumpul lowongan magang yang sopan dan patuh robots.txt."""

__version__ = "0.1.0"

USER_AGENT = "InternMakoLinkChecker/1.0 (+https://github.com/Internmako/Internmako-Scraper)"
MIN_DELAY_SECONDS_PER_DOMAIN = 5.0
BLOCKED_DOMAINS = frozenset(
    {"linkedin.com", "www.linkedin.com", "instagram.com", "www.instagram.com", "jobstreet.co.id"}
)
