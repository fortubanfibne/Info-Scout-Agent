"""
HawkFeedAI — Core Pipeline
Orchestrates the full scrape → analyze → report → push workflow.
"""

import asyncio
import datetime
import logging

from .scrapers import (
    HackerNewsScraper,
    GitHubTrendingScraper,
    Kr36Scraper,
    ProductHuntScraper,
    TechCrunchScraper,
)
from .analyzer import analyze_trends
from .report_generator import generate_report
from .database import save_trend_items, save_report, get_trends_by_date
from .pusher import push_report

logger = logging.getLogger(__name__)

# All available scrapers
SCRAPER_CLASSES = [
    HackerNewsScraper,
    GitHubTrendingScraper,
    TechCrunchScraper,
    Kr36Scraper,
    ProductHuntScraper,
]


async def run_full_pipeline(target_date: datetime.date | None = None) -> dict:
    """
    Execute the complete HawkFeedAI pipeline:
      1. Scrape all sources concurrently
      2. Save to database
      3. AI analysis via DeepSeek
      4. Generate Markdown/HTML report
      5. Save report to database
      6. Push to configured channels

    Returns a summary dict.
    """
    target_date = target_date or datetime.date.today()
    date_str = target_date.isoformat()

    logger.info(f"{'='*60}")
    logger.info(f"🦅 HawkFeedAI Pipeline Starting — {date_str}")
    logger.info(f"{'='*60}")

    # ---- Step 1: Scrape all sources concurrently ----
    logger.info("📡 Step 1/5: Scraping all sources...")

    async def run_scraper(scraper_cls):
        scraper = scraper_cls()
        return await scraper.scrape()

    tasks = [run_scraper(cls) for cls in SCRAPER_CLASSES]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    all_items = []
    scrape_results = {}
    for cls, result in zip(SCRAPER_CLASSES, results):
        name = cls.SOURCE_NAME
        if isinstance(result, Exception):
            logger.error(f"[{name}] Scraper failed: {result}")
            scrape_results[name] = {"status": "error", "count": 0}
        else:
            all_items.extend(result)
            scrape_results[name] = {"status": "ok", "count": len(result)}
            logger.info(f"[{name}] ✅ Got {len(result)} items")

    logger.info(f"📊 Total items scraped: {len(all_items)}")

    if not all_items:
        logger.warning("No items scraped from any source. Aborting pipeline.")
        return {"status": "no_data", "items": 0, "scrape_results": scrape_results}

    # ---- Step 2: Save to database ----
    logger.info("💾 Step 2/5: Saving to database...")
    saved_count = await save_trend_items([{
        "title": item["title"],
        "url": item["url"],
        "source": item.get("source", "unknown"),
        "summary": item.get("summary"),
        "score": item.get("score"),
        "tags": item.get("tags"),
        "author": item.get("author"),
    } for item in all_items])
    logger.info(f"💾 Saved {saved_count} new items (deduplicated).")

    # ---- Step 3: AI Analysis ----
    logger.info("🧠 Step 3/5: Running AI analysis via DeepSeek...")
    analysis = await analyze_trends(all_items, date_str)

    # ---- Step 4: Generate Report ----
    logger.info("📝 Step 4/5: Generating report...")
    report_data = generate_report(
        trends=all_items,
        ai_highlights=analysis["ai_highlights"],
        sources_summary=analysis["sources_summary"],
        report_date=target_date,
    )

    # ---- Step 5: Save report & Push ----
    logger.info("📤 Step 5/5: Saving report & pushing...")
    saved_report = await save_report(report_data)

    push_results = await push_report(
        title=f"HawkFeedAI 日报 — {date_str}",
        markdown_content=report_data["markdown_content"],
        html_content=report_data["html_content"],
    )

    logger.info(f"{'='*60}")
    logger.info(f"🦅 Pipeline Complete! Report ID: {saved_report.id}")
    logger.info(f"{'='*60}")

    return {
        "status": "success",
        "date": date_str,
        "total_items": len(all_items),
        "saved_items": saved_count,
        "report_id": saved_report.id,
        "scrape_results": scrape_results,
        "push_results": push_results,
    }
