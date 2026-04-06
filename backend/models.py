"""
HawkFeedAI — SQLAlchemy Database Models
Defines TrendItem and DailyReport tables.
"""

import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Date, Float, Boolean,
    create_engine
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from typing import Optional


class Base(DeclarativeBase):
    pass


class TrendItem(Base):
    """A single trending item scraped from a source platform."""
    __tablename__ = "trend_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    url: Mapped[str] = mapped_column(String(1000), nullable=False)
    source: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    tags: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    author: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    scraped_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.utcnow, index=True
    )
    scraped_date: Mapped[datetime.date] = mapped_column(
        Date, default=datetime.date.today, index=True
    )

    def __repr__(self) -> str:
        return f"<TrendItem(id={self.id}, source='{self.source}', title='{self.title[:40]}...')>"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "url": self.url,
            "source": self.source,
            "summary": self.summary,
            "score": self.score,
            "tags": self.tags,
            "author": self.author,
            "scraped_at": self.scraped_at.isoformat() if self.scraped_at else None,
            "scraped_date": self.scraped_date.isoformat() if self.scraped_date else None,
        }


class DailyReport(Base):
    """A daily aggregated AI analysis report."""
    __tablename__ = "daily_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_date: Mapped[datetime.date] = mapped_column(Date, unique=True, nullable=False, index=True)
    markdown_content: Mapped[str] = mapped_column(Text, nullable=False)
    html_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    total_items: Mapped[int] = mapped_column(Integer, default=0)
    sources_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ai_highlights: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.utcnow
    )
    is_pushed: Mapped[bool] = mapped_column(Boolean, default=False)

    def __repr__(self) -> str:
        return f"<DailyReport(date={self.report_date}, items={self.total_items})>"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "report_date": self.report_date.isoformat(),
            "markdown_content": self.markdown_content,
            "html_content": self.html_content,
            "total_items": self.total_items,
            "sources_summary": self.sources_summary,
            "ai_highlights": self.ai_highlights,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "is_pushed": self.is_pushed,
        }
