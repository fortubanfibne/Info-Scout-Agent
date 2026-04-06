"""
HawkFeedAI — Hacker News Scraper
Uses the official HN Firebase API (no auth required).
Docs: https://github.com/HackerNewsAPI/HN-API
"""

import logging
from .base import BaseScraper

logger = logging.getLogger(__name__)

HN_TOP_STORIES = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{item_id}.json"
HN_LINK = "https://news.ycombinator.com/item?id={item_id}"


class HackerNewsScraper(BaseScraper):
    SOURCE_NAME = "hackernews"

    async def fetch_items(self) -> list[dict]:
        # Step 1: Get top story IDs
        resp = await self.client.get(HN_TOP_STORIES)
        resp.raise_for_status()
        story_ids = resp.json()[: self.max_items]

        # Step 2: Fetch each story's detail (parallel via asyncio)
        import asyncio

        async def fetch_story(story_id: int) -> dict | None:
            try:
                r = await self.client.get(HN_ITEM_URL.format(item_id=story_id))
                r.raise_for_status()
                data = r.json()
                if not data or data.get("type") != "story":
                    return None
                return {
                    "title": data.get("title", ""),
                    "url": data.get("url", HN_LINK.format(item_id=story_id)),
                    "score": data.get("score", 0),
                    "author": data.get("by", ""),
                    "summary": f"Points: {data.get('score', 0)} | "
                               f"Comments: {data.get('descendants', 0)}",
                    "tags": "tech,hackernews",
                }
            except Exception as e:
                logger.warning(f"[HN] Failed to fetch story {story_id}: {e}")
                return None

        tasks = [fetch_story(sid) for sid in story_ids]
        results = await asyncio.gather(*tasks)
        return [r for r in results if r is not None]
