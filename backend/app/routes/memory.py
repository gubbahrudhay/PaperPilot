from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any
from app.memory.manager import memory_manager

router = APIRouter(prefix="/memory", tags=["Memory & Knowledge Graph"])

@router.get("/stats", response_model=Dict[str, Any])
async def get_stats():
    """Retrieve database-wide metrics, analytics, and timeline states from Cognee."""
    try:
        stats = await memory_manager.get_memory_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch stats: {e}")

@router.post("/reflect", response_model=Dict[str, Any])
async def trigger_reflection():
    """Manually trigger the LLM consolidation loop to prune duplicate concepts and rebuild relationships."""
    try:
        reflection_result = await memory_manager.reflect_memory()
        return reflection_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to run reflection cycle: {e}")

@router.get("/profile", response_model=Dict[str, Any])
async def get_learning_profile():
    """Get the user's automatically compiled conceptual learning profile and mastery levels."""
    try:
        stats = await memory_manager.get_memory_stats()
        # Shape a dedicated learning profile response based on stats data
        profile = {
            "weak_concepts": stats.get("weak_concepts", []),
            "strong_concepts": stats.get("strong_concepts", []),
            "average_confidence": stats.get("average_confidence", 0.0),
            "total_mastered": len(stats.get("strong_concepts", [])),
            "timeline": stats.get("timeline", [])
        }
        return profile
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate learning profile: {e}")

@router.post("/concepts/{concept_name}/understand")
async def mark_concept_understood(concept_name: str):
    """Mark a concept as understood to boost its confidence score in the knowledge graph."""
    success = await memory_manager.understand_concept(concept_name)
    if not success:
        raise HTTPException(status_code=500, detail=f"Failed to update understanding for concept: {concept_name}")
    return {"status": "success", "message": f"Mastery updated for concept: {concept_name}"}
