"""
HawkFeedAI — Database Connection & Session Management
Async SQLAlchemy engine with session factory.
"""

import datetime
from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import (
    AsyncSession, async_sessionmaker, create_async_engine
)
from sqlalchemy import select, func
from .models import Base, TrendItem, DailyReport
from .config import get_settings


settings = get_settings()

engine = create_async_engine(
    settings.database_url,
    echo=False,
    future=True,
)

async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def init_db():
    """Create all tables on startup."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for FastAPI route injection."""
    async with async_session() as session:
        yield session


# --------------- CRUD Helpers ---------------

async def save_trend_items(items: list[dict]) -> int:
    """Bulk insert trend items. Returns count of saved items."""
    async with async_session() as session:
        count = 0
        for item_data in items:
            # Deduplicate by URL + date
            existing = await session.execute(
                select(TrendItem).where(
                    TrendItem.url == item_data["url"],
                    TrendItem.scraped_date == datetime.date.today(),
                )
            )
            if existing.scalar_one_or_none() is None:
                item = TrendItem(**item_data)
                session.add(item)
                count += 1
        await session.commit()
        return count


async def get_trends_by_date(
    date: datetime.date, source: Optional[str] = None
) -> list[TrendItem]:
    """Fetch trend items for a specific date, optionally filtered by source."""
    async with async_session() as session:
        query = select(TrendItem).where(TrendItem.scraped_date == date)
        if source:
            query = query.where(TrendItem.source == source)
        query = query.order_by(TrendItem.score.desc().nullslast())
        result = await session.execute(query)
        return list(result.scalars().all())


async def save_report(report_data: dict) -> DailyReport:
    """Save or update a daily report."""
    async with async_session() as session:
        existing = await session.execute(
            select(DailyReport).where(
                DailyReport.report_date == report_data["report_date"]
            )
        )
        report = existing.scalar_one_or_none()
        if report:
            for key, value in report_data.items():
                setattr(report, key, value)
        else:
            report = DailyReport(**report_data)
            session.add(report)
        await session.commit()
        await session.refresh(report)
        return report


async def get_report_by_date(date: datetime.date) -> Optional[DailyReport]:
    """Fetch a single daily report."""
    async with async_session() as session:
        result = await session.execute(
            select(DailyReport).where(DailyReport.report_date == date)
        )
        return result.scalar_one_or_none()


async def get_recent_reports(limit: int = 30) -> list[DailyReport]:
    """Fetch the most recent daily reports."""
    async with async_session() as session:
        result = await session.execute(
            select(DailyReport)
            .order_by(DailyReport.report_date.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
