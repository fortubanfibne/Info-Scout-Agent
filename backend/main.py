"""
HawkFeedAI — FastAPI Main Entry Point
Starts the web server with all routes, scheduler, and CORS.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import get_settings
from .database import init_db
from .scheduler import setup_scheduler, shutdown_scheduler
from .pipeline import run_full_pipeline
from .api.reports import router as reports_router
from .api.trends import router as trends_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle events."""
    # Startup
    logger.info("🦅 HawkFeedAI starting up...")
    await init_db()
    logger.info("✅ Database initialized.")
    setup_scheduler()
    yield
    # Shutdown
    shutdown_scheduler()
    logger.info("🦅 HawkFeedAI shut down.")


app = FastAPI(
    title="🦅 HawkFeedAI",
    description=(
        "AI-powered multi-source tech trend aggregator. "
        "Automatically scrapes Hacker News, GitHub Trending, TechCrunch, 36kr, "
        "and Product Hunt daily, then generates AI analysis reports."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow Vue3 frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes
app.include_router(reports_router)
app.include_router(trends_router)


@app.get("/", tags=["Root"])
async def root():
    """Health check / welcome endpoint."""
    return {
        "app": "HawkFeedAI",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "description": "AI-powered tech trend aggregator & daily report generator",
    }


@app.post("/api/trigger", tags=["Pipeline"])
async def trigger_pipeline():
    """
    Manually trigger the full scrape → analyze → report pipeline.
    Useful for testing and on-demand report generation.
    """
    logger.info("🚀 Manual pipeline trigger received!")
    result = await run_full_pipeline()
    return result


@app.get("/api/health", tags=["Root"])
async def health_check():
    """System health check endpoint."""
    return {
        "status": "healthy",
        "scheduler_running": True,
        "database": "connected",
    }
