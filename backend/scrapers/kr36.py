"""
HawkFeedAI — 36kr Scraper
Scrapes 36kr.com hot articles from their news feed page.
"""

import logging
from bs4 import BeautifulSoup
from .base import BaseScraper

logger = logging.getLogger(__name__)

KR36_URL = "https://36kr.com/information/technology/"


class Kr36Scraper(BaseScraper):
    SOURCE_NAME = "36kr"

    async def fetch_items(self) -> list[dict]:
        resp = await self.client.get(KR36_URL)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        items = []

        # 36kr renders articles in structured cards
        # Try multiple selector strategies for resilience
        article_links = soup.select("a.article-item-title")
        if not article_links:
            # Fallback: try to find any links with articleId pattern
            article_links = soup.select("a[href*='/p/']")

        seen_urls = set()
        for link in article_links[: self.max_items * 2]:
            href = link.get("href", "")
            if not href:
                continue
            # Normalize URL
            if href.startswith("/"):
                href = f"https://36kr.com{href}"
            if href in seen_urls:
                continue
            seen_urls.add(href)

            title = link.get_text(strip=True)
            if not title or len(title) < 4:
                continue

            items.append({
                "title": title,
                "url": href,
                "summary": "",
                "tags": "tech,36kr,chinese",
            })

            if len(items) >= self.max_items:
                break

        return items
