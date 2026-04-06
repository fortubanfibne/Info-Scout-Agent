"""
HawkFeedAI — API Routes: Trends
REST endpoints for querying scraped trend items.
"""

import datetime
from typing import Optional
from fastapi import APIRouter, Query

from ..database import get_trends_by_date

router = APIRouter(prefix="/api/trends", tags=["Trends"])


@router.get("/")
async def list_trends(
    date: Optional[str] = Query(default=None, description="Date filter (YYYY-MM-DD)"),
    source: Optional[str] = Query(default=None, description="Source filter"),
):
    """Get trend items, optionally filtered by date and source."""
    target_date = (
        datetime.date.fromisoformat(date) if date else datetime.date.today()
    )

    items = await get_trends_by_date(target_date, source=source)
    return {
        "date": target_date.isoformat(),
        "source": source,
        "count": len(items),
        "items": [item.to_dict() for item in items],
    }


@router.get("/sources")
async def list_sources():
    """Get all available data sources."""
    return {
        "sources": [
            {"name": "hackernews", "label": "Hacker News", "type": "api"},
            {"name": "github", "label": "GitHub Trending", "type": "html"},
            {"name": "techcrunch", "label": "TechCrunch", "type": "rss"},
            {"name": "36kr", "label": "36氪", "type": "html"},
            {"name": "producthunt", "label": "Product Hunt", "type": "html"},
        ]
    }
