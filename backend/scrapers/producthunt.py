"""
HawkFeedAI — Product Hunt Scraper
Scrapes Product Hunt posts via their public page.
"""

import logging
from bs4 import BeautifulSoup
from .base import BaseScraper

logger = logging.getLogger(__name__)

PRODUCTHUNT_URL = "https://www.producthunt.com/"


class ProductHuntScraper(BaseScraper):
    SOURCE_NAME = "producthunt"

    async def fetch_items(self) -> list[dict]:
        resp = await self.client.get(PRODUCTHUNT_URL)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        items = []

        # Product Hunt uses heavy JS rendering, but some metadata is in the HTML
        # Try to extract from data attributes or visible elements
        # The page has structured product cards
        product_links = soup.select("a[href*='/posts/']")

        seen_urls = set()
        for link in product_links[: self.max_items * 3]:
            href = link.get("href", "")
            if not href:
                continue
            if href.startswith("/"):
                href = f"https://www.producthunt.com{href}"
            if href in seen_urls or "/posts/" not in href:
                continue
            seen_urls.add(href)

            title = link.get_text(strip=True)
            if not title or len(title) < 3:
                continue

            items.append({
                "title": title,
                "url": href,
                "summary": "",
                "tags": "product,ai,startup",
            })

            if len(items) >= self.max_items:
                break

        return items
