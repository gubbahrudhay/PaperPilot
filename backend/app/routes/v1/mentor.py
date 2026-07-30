"""Mentor router for version 1 REST API."""

import logging
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

from app.models.v1_models import MentorChatRequest, MentorChatResponse, LearningRoadmapResponse
from app.services.mentor_service import mentor_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/mentor", tags=["v1 Mentor"])


@router.post("/chat", response_model=MentorChatResponse)
async def chat_with_mentor(request: MentorChatRequest):
    """
    Chat with personal Research Mentor grounded on all memories in Cognee knowledge graph.
    """
    try:
        response_text, sources = await mentor_service.mentor_chat(
            message=request.message,
            history=request.history,
            provider=request.provider
        )
        return MentorChatResponse(response=response_text, sources=sources)
    except Exception as e:
        logger.error(f"Error in mentor chat endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal mentor chat error")


@router.get("/roadmap", response_model=LearningRoadmapResponse)
async def get_learning_roadmap():
    """Retrieve custom-tailored step-by-step concept learning roadmap."""
    try:
        return await mentor_service.get_learning_roadmap()
    except Exception as e:
        logger.error(f"Error generating learning roadmap: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to generate roadmap.")


@router.get("/weak-topics", response_model=List[str])
async def get_weak_topics():
    """List topics requiring review or reinforcement (confidence <= 0.6)."""
    try:
        return await mentor_service.get_weak_topics()
    except Exception as e:
        logger.error(f"Error fetching weak topics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch weak topics.")


@router.get("/mastered", response_model=List[str])
async def get_mastered_topics():
    """List topics mastered (confidence > 0.6)."""
    try:
        return await mentor_service.get_strong_topics()
    except Exception as e:
        logger.error(f"Error fetching mastered topics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch mastered topics.")


@router.get("/revision")
async def get_revision_suggestions():
    """Get customized revision suggestions based on learning timelines."""
    try:
        return await mentor_service.get_revision_suggestions()
    except Exception as e:
        logger.error(f"Error fetching revision suggestions: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch revision suggestions.")
