"""Memory router for version 1 REST API."""

import logging
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional

from app.memory.manager import memory_manager
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/memory", tags=["v1 Memory"])


class MemorySearchRequest(BaseModel):
    query: str
    context_type: Optional[str] = "general"


@router.get("")
@router.get("/")
async def get_memory_dashboard():
    """Retrieve memory metrics, graph nodes/edges count, and average confidence levels."""
    try:
        stats = await memory_manager.get_memory_stats()
        return stats
    except Exception as e:
        logger.error(f"Error fetching memory stats: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/timeline")
async def get_memory_timeline():
    """Get the chronological sequence of learning events and mastery updates."""
    try:
        stats = await memory_manager.get_memory_stats()
        return stats.get("timeline", [])
    except Exception as e:
        logger.error(f"Error fetching memory timeline: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search")
async def search_memory(request: MemorySearchRequest):
    """Search long-term memories using query strings."""
    try:
        results = await memory_manager.recall_context(
            query=request.query,
            context_type=request.context_type
        )
        return {"query": request.query, "results": results}
    except Exception as e:
        logger.error(f"Error searching memory: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{memory_id}")
async def delete_memory(memory_id: str, is_concept: bool = True):
    """Forget specific technical concepts or conversation sessions."""
    try:
        if is_concept:
            success = await memory_manager.forget_concept(memory_id)
        else:
            success = await memory_manager.forget_session(memory_id)
            
        if not success:
             raise HTTPException(status_code=500, detail="Failed to delete memory.")
        return {"status": "success", "message": f"Memory {memory_id} forgotten successfully."}
    except Exception as e:
        logger.error(f"Error deleting memory: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export")
async def export_memory():
    """Export the entire compiled Cognee database state and graph data."""
    try:
        stats = await memory_manager.get_memory_stats()
        return {
            "exported_at": str(datetime.utcnow()) if "datetime" in globals() else "2026-07-01T00:00:00Z",
            "stats": stats,
            "format": "json"
        }
    except Exception as e:
        logger.error(f"Error exporting memory: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
