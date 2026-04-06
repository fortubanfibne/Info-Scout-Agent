"""
HawkFeedAI — Base Scraper
Abstract base class for all platform scrapers.
"""

import datetime
import logging
from abc import ABC, abstractmethod
from typing import Optional

import httpx

from ..config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class BaseScraper(ABC):
    """Abstract base class for all data source scrapers."""

    # Subclasses must set this
    SOURCE_NAME: str = ""

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=settings.scraper_timeout,
            follow_redirects=True,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/125.0.0.0 Safari/537.36"
                )
            },
        )
        self.max_items = settings.max_items_per_source

    async def close(self):
        await self.client.aclose()

    @abstractmethod
    async def fetch_items(self) -> list[dict]:
        """
        Fetch trending items from the source.
        Each item dict should have at minimum:
          - title: str
          - url: str
          - source: str  (= self.SOURCE_NAME)
        Optional fields:
          - summary: str
          - score: float
          - tags: str (comma-separated)
          - author: str
        """
        ...

    async def scrape(self) -> list[dict]:
        """
        Run the scraper with error handling and standardize output.
        """
        try:
            logger.info(f"[{self.SOURCE_NAME}] Starting scrape...")
            items = await self.fetch_items()
            # Ensure each item has required fields
            cleaned = []
            for item in items[: self.max_items]:
                item.setdefault("source", self.SOURCE_NAME)
                item.setdefault("scraped_at", datetime.datetime.utcnow())
                item.setdefault("scraped_date", datetime.date.today())
                if item.get("title") and item.get("url"):
                    cleaned.append(item)
            logger.info(
                f"[{self.SOURCE_NAME}] Scraped {len(cleaned)} items successfully."
            )
            return cleaned
        except httpx.HTTPStatusError as e:
            logger.error(f"[{self.SOURCE_NAME}] HTTP error {e.response.status_code}: {e}")
            return []
        except httpx.RequestError as e:
            logger.error(f"[{self.SOURCE_NAME}] Request error: {e}")
            return []
        except Exception as e:
            logger.error(f"[{self.SOURCE_NAME}] Unexpected error: {e}", exc_info=True)
            return []
        finally:
            await self.close()
