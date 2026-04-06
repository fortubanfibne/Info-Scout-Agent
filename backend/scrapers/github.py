"""
HawkFeedAI — GitHub Trending Scraper
Scrapes github.com/trending page (HTML parsing).
"""

import logging
from bs4 import BeautifulSoup
from .base import BaseScraper

logger = logging.getLogger(__name__)

GITHUB_TRENDING_URL = "https://github.com/trending"


class GitHubTrendingScraper(BaseScraper):
    SOURCE_NAME = "github"

    async def fetch_items(self) -> list[dict]:
        resp = await self.client.get(GITHUB_TRENDING_URL)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        items = []

        # Each trending repo is in an <article> tag
        articles = soup.select("article.Box-row")
        for article in articles[: self.max_items]:
            # Repo name: h2 > a
            name_tag = article.select_one("h2 a")
            if not name_tag:
                continue

            repo_path = name_tag.get("href", "").strip()
            repo_name = repo_path.lstrip("/")
            repo_url = f"https://github.com{repo_path}"

            # Description
            desc_tag = article.select_one("p")
            description = desc_tag.get_text(strip=True) if desc_tag else ""

            # Language
            lang_tag = article.select_one("[itemprop='programmingLanguage']")
            language = lang_tag.get_text(strip=True) if lang_tag else "Unknown"

            # Stars today
            stars_tag = article.select("span.d-inline-block.float-sm-right")
            stars_today = ""
            if stars_tag:
                stars_today = stars_tag[0].get_text(strip=True)

            # Total stars
            star_links = article.select("a.Link--muted.d-inline-block.mr-3")
            total_stars = ""
            if star_links:
                total_stars = star_links[0].get_text(strip=True).replace(",", "")

            score = 0
            try:
                score = float(total_stars) if total_stars else 0
            except ValueError:
                pass

            items.append({
                "title": repo_name,
                "url": repo_url,
                "summary": description,
                "score": score,
                "tags": f"github,{language.lower()},opensource",
                "author": repo_name.split("/")[0] if "/" in repo_name else "",
            })

        return items
