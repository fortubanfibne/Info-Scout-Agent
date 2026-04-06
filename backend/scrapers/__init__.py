from .base import BaseScraper
from .hackernews import HackerNewsScraper
from .github import GitHubTrendingScraper
from .kr36 import Kr36Scraper
from .producthunt import ProductHuntScraper
from .techcrunch import TechCrunchScraper

__all__ = [
    "BaseScraper",
    "HackerNewsScraper",
    "GitHubTrendingScraper",
    "Kr36Scraper",
    "ProductHuntScraper",
    "TechCrunchScraper",
]
