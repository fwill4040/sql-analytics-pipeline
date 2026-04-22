from fastapi import FastAPI, HTTPException
from app.database import init_db, get_db_stats
from app.queries import (
    get_overview_stats,
    get_spam_trends,
    get_accuracy_report,
    get_pipeline_run_history,
    get_confidence_distribution,
    get_top_spam_indicators,
    refresh_daily_summary
)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="SMS Analytics Pipeline",
    description="SQL analytics API for SMS spam classification data",
    version="1.0.0"
)

logger.info("Initializing database...")
init_db()


@app.get("/")
def root():
    return {
        "message": "SMS Analytics Pipeline",
        "docs": "/docs",
        "endpoints": [
            "GET /health",
            "GET /analytics/overview",
            "GET /analytics/spam-trends",
            "GET /analytics/accuracy",
            "GET /analytics/pipeline-runs",
            "GET /analytics/confidence-distribution",
            "GET /analytics/top-spam",
            "POST /analytics/refresh"
        ]
    }


@app.get("/health")
def health():
    stats = get_db_stats()
    return {
        "status": "healthy",
        "database": "connected",
        "table_counts": stats
    }


@app.get("/analytics/overview")
def overview():
    stats = get_overview_stats()
    if not stats or stats.get("total_messages") == 0:
        raise HTTPException(
            status_code=404,
            detail="No data found. Run: python scripts/seed_data.py"
        )
    return stats


@app.get("/analytics/spam-trends")
def spam_trends():
    return {"trends": get_spam_trends()}


@app.get("/analytics/accuracy")
def accuracy_report():
    return {"confusion_matrix": get_accuracy_report()}


@app.get("/analytics/pipeline-runs")
def pipeline_runs():
    return {"runs": get_pipeline_run_history()}


@app.get("/analytics/confidence-distribution")
def confidence_distribution():
    return {"distribution": get_confidence_distribution()}


@app.get("/analytics/top-spam")
def top_spam():
    return {"top_spam_messages": get_top_spam_indicators()}


@app.post("/analytics/refresh")
def refresh():
    refresh_daily_summary()
    return {"status": "daily summary refreshed"}