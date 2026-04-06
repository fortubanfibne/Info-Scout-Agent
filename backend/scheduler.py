"""
HawkFeedAI — Scheduler
APScheduler-based job scheduler for automatic daily scraping.
"""

import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from .config import get_settings
from .pipeline import run_full_pipeline

logger = logging.getLogger(__name__)
settings = get_settings()

scheduler = AsyncIOScheduler()


def setup_scheduler():
    """Configure and start the APScheduler."""
    scheduler.add_job(
        run_full_pipeline,
        trigger=CronTrigger(
            hour=settings.schedule_hour,
            minute=settings.schedule_minute,
        ),
        id="daily_scrape",
        name="Daily HawkFeedAI Scrape & Report",
        replace_existing=True,
    )
    scheduler.start()
    logger.info(
        f"⏰ Scheduler started. Daily job at "
        f"{settings.schedule_hour:02d}:{settings.schedule_minute:02d}"
    )


def shutdown_scheduler():
    """Gracefully shut down the scheduler."""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("⏰ Scheduler shut down.")
