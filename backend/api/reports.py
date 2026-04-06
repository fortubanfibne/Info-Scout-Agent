"""
HawkFeedAI — API Routes: Reports
REST endpoints for viewing and managing reports.
"""

import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from ..database import get_report_by_date, get_recent_reports, get_trends_by_date

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/")
async def list_reports(limit: int = Query(default=30, le=100)):
    """Get the most recent daily reports."""
    reports = await get_recent_reports(limit=limit)
    return {
        "count": len(reports),
        "reports": [
            {
                "report_date": r.report_date.isoformat(),
                "total_items": r.total_items,
                "sources_summary": r.sources_summary,
                "is_pushed": r.is_pushed,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in reports
        ],
    }


@router.get("/{date}")
async def get_report(date: str):
    """Get a specific daily report by date (YYYY-MM-DD)."""
    try:
        report_date = datetime.date.fromisoformat(date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")

    report = await get_report_by_date(report_date)
    if not report:
        raise HTTPException(status_code=404, detail=f"No report found for {date}")

    return report.to_dict()


@router.get("/{date}/html")
async def get_report_html(date: str):
    """Get the HTML version of a daily report."""
    try:
        report_date = datetime.date.fromisoformat(date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format.")

    report = await get_report_by_date(report_date)
    if not report or not report.html_content:
        raise HTTPException(status_code=404, detail=f"No HTML report for {date}")

    from fastapi.responses import HTMLResponse
    return HTMLResponse(content=report.html_content)
