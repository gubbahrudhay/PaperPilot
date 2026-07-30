"""Analytics router for version 1 REST API."""

import logging
from fastapi import APIRouter, HTTPException
from datetime import datetime

from app.models.v1_models import AnalyticsDashboardResponse, StreakResponse
from app.database.postgres import SessionLocal
from app.database.models import Paper as DBPaper
from app.memory.manager import memory_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analytics", tags=["v1 Analytics"])


@router.get("/dashboard", response_model=AnalyticsDashboardResponse)
async def get_dashboard_analytics():
    """Retrieve summarized user metrics for the dashboard view."""
    try:
        db = SessionLocal()
        total_papers = 0
        try:
            total_papers = db.query(DBPaper).count()
        finally:
            db.close()

        stats = await memory_manager.get_memory_stats()
        weak_count = len(stats.get("weak_concepts", []))
        strong_count = len(stats.get("strong_concepts", []))
        total_concepts = weak_count + strong_count

        return AnalyticsDashboardResponse(
            total_papers=total_papers,
            total_concepts=total_concepts,
            mastered_concepts=strong_count,
            weak_concepts=weak_count,
            streak=3 # Local dummy streak
        )
    except Exception as e:
        logger.error(f"Error fetching dashboard analytics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch dashboard metrics.")


@router.get("/streak", response_model=StreakResponse)
async def get_streak():
    """Retrieve consecutive active days count."""
    return StreakResponse(
        current_streak=3,
        longest_streak=7,
        active_days=[
            datetime.utcnow().strftime("%Y-%m-%d"),
            "2026-06-29",
            "2026-06-28"
        ]
    )


@router.get("/concepts")
async def get_concepts_analytics():
    """Detailed category breakdown for technical concepts in graph."""
    stats = await memory_manager.get_memory_stats()
    return {
        "weak_concepts": stats.get("weak_concepts", []),
        "strong_concepts": stats.get("strong_concepts", []),
        "average_confidence": stats.get("average_confidence", 0.0),
        "total_concepts": len(stats.get("weak_concepts", [])) + len(stats.get("strong_concepts", []))
    }


@router.get("/memory")
async def get_memory_analytics():
    """Retrieve direct metrics on memory graph sizes, entities, and connections."""
    stats = await memory_manager.get_memory_stats()
    return {
        "graph_nodes": stats.get("graph_nodes", 0),
        "graph_relationships": stats.get("graph_relationships", 0),
        "total_memories": stats.get("total_memories", 0),
        "research_notes_count": stats.get("research_notes", 0)
    }


@router.get("/papers")
async def get_papers_analytics():
    """Metrics related to papers uploaded, read statuses, and relevance distributions."""
    db = SessionLocal()
    try:
        papers = db.query(DBPaper).all()
        status_counts = {}
        relevance_scores = []
        for p in papers:
            status_counts[p.status] = status_counts.get(p.status, 0) + 1
            if p.relevance_score is not None:
                relevance_scores.append(p.relevance_score)
        
        avg_relevance = sum(relevance_scores) / len(relevance_scores) if relevance_scores else 0.0
        
        return {
            "total_papers": len(papers),
            "status_distribution": status_counts,
            "average_relevance_score": round(avg_relevance, 2)
        }
    finally:
        db.close()
