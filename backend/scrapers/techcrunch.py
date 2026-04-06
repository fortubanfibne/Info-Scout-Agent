"""
HawkFeedAI — TechCrunch Scraper
Uses TechCrunch's RSS feed (XML) — no anti-scraping risk.
"""

import logging
import feedparser
from .base import BaseScraper

logger = logging.getLogger(__name__)

TECHCRUNCH_RSS = "https://techcrunch.com/feed/"


class TechCrunchScraper(BaseScraper):
    SOURCE_NAME = "techcrunch"

    async def fetch_items(self) -> list[dict]:
        resp = await self.client.get(TECHCRUNCH_RSS)
        resp.raise_for_status()

        feed = feedparser.parse(resp.text)
        items = []

        for entry in feed.entries[: self.max_items]:
            # Extract clean summary (strip HTML tags)
            summary = entry.get("summary", "")
            if "<" in summary:
                from bs4 import BeautifulSoup
                summary = BeautifulSoup(summary, "html.parser").get_text(strip=True)

            # Truncate long summaries
            if len(summary) > 300:
                summary = summary[:297] + "..."

            # Extract tags/categories
            tags_list = [tag.get("term", "") for tag in entry.get("tags", [])]
            tags_str = ",".join(tags_list[:5]) if tags_list else "tech,techcrunch"

            items.append({
                "title": entry.get("title", ""),
                "url": entry.get("link", ""),
                "summary": summary,
                "author": entry.get("author", ""),
                "tags": tags_str,
            })

        return items
