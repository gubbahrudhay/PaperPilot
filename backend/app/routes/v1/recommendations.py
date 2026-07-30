"""Recommendations router for version 1 REST API."""

import logging
from fastapi import APIRouter, HTTPException

from app.models.v1_models import RecommendationResponse
from app.services.recommendation_service import recommendation_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/recommendations", tags=["v1 Recommendations"])


@router.get("/papers", response_model=RecommendationResponse)
async def recommend_papers():
    """Recommend papers to read based on active concepts profile."""
    try:
        return await recommendation_service.get_paper_recommendations()
    except Exception as e:
        logger.error(f"Error recommending papers: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch paper recommendations.")


@router.get("/authors", response_model=RecommendationResponse)
async def recommend_authors():
    """Recommend key authors/researchers to follow."""
    try:
        return await recommendation_service.get_author_recommendations()
    except Exception as e:
        logger.error(f"Error recommending authors: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch author recommendations.")


@router.get("/datasets", response_model=RecommendationResponse)
async def recommend_datasets():
    """Recommend benchmark datasets corresponding to learning goals."""
    try:
        return await recommendation_service.get_dataset_recommendations()
    except Exception as e:
        logger.error(f"Error recommending datasets: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch dataset recommendations.")


@router.get("/books", response_model=RecommendationResponse)
async def recommend_books():
    """Recommend textbooks or references corresponding to learning profile."""
    try:
        return await recommendation_service.get_book_recommendations()
    except Exception as e:
        logger.error(f"Error recommending books: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch book recommendations.")


@router.get("/courses", response_model=RecommendationResponse)
async def recommend_courses():
    """Recommend online lectures/courses corresponding to learning goals."""
    try:
        return await recommendation_service.get_course_recommendations()
    except Exception as e:
        logger.error(f"Error recommending courses: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch course recommendations.")
