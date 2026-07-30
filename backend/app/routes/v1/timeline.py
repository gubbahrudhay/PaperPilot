"""Timeline router for version 1 REST API."""

import logging
from fastapi import APIRouter, HTTPException
from typing import List

from app.models.v1_models import TimelineEvent
from app.database.postgres import SessionLocal
from app.database.models import Paper as DBPaper
from app.memory.manager import memory_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/timeline", tags=["v1 Timeline"])


@router.get("", response_model=List[TimelineEvent])
@router.get("/", response_model=List[TimelineEvent])
async def get_timeline():
    """Retrieve chronological events (paper reads, milestones, concept mastery)."""
    try:
        events = []
        
        # 1. Fetch papers chronological events
        db = SessionLocal()
        try:
            papers = db.query(DBPaper).order_by(DBPaper.created_at.desc()).all()
            for p in papers:
                events.append(
                    TimelineEvent(
                        event_id=f"paper_{p.paper_id}",
                        name=p.title or "Untitled Paper",
                        event_type="paper_read",
                        date=p.created_at,
                        description=f"Uploaded and analyzed paper. Authors: {', '.join(p.authors or [])}"
                    )
                )
        finally:
            db.close()

        # 2. Fetch Cognee graph memory timeline
        stats = await memory_manager.get_memory_stats()
        cognee_timeline = stats.get("timeline", [])
        
        for idx, item in enumerate(cognee_timeline):
            import dateutil.parser
            try:
                date_val = dateutil.parser.isoparse(item["date"])
            except Exception:
                from datetime import datetime
                date_val = datetime.utcnow()
                
            events.append(
                TimelineEvent(
                    event_id=f"graph_{idx}",
                    name=item.get("name", "Concept Learned"),
                    event_type="concept_mastery",
                    date=date_val,
                    description=f"Long-term memory consolidated for concept: {item.get('name')}"
                )
            )

        # Sort combined timeline descending
        events.sort(key=lambda x: x.date, reverse=True)
        return events
    except Exception as e:
        logger.error(f"Error fetching unified timeline: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch timeline events.")
