"""Settings router for version 1 REST API."""

import logging
import httpx
from fastapi import APIRouter, HTTPException

from app.config import settings
from app.models.v1_models import UserSettingsResponse, UserSettingsUpdateRequest
from app.services.profile_service import profile_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/settings", tags=["v1 Settings"])


@router.get("", response_model=UserSettingsResponse)
@router.get("/", response_model=UserSettingsResponse)
async def get_settings():
    """Retrieve the user's current configuration preferences."""
    try:
        data = profile_service.get_settings()
        return UserSettingsResponse(**data)
    except Exception as e:
        logger.error(f"Error fetching settings: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch settings.")


@router.put("", response_model=UserSettingsResponse)
@router.put("/", response_model=UserSettingsResponse)
async def update_settings(request: UserSettingsUpdateRequest):
    """Update settings parameters."""
    try:
        data = profile_service.get_settings()
        
        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None:
                data[key] = value
                
        profile_service.save_settings(data)
        
        return UserSettingsResponse(**data)
    except Exception as e:
        logger.error(f"Error updating settings: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to update settings.")


@router.get("/ollama/models")
async def get_ollama_models():
    """Proxy request to local Ollama instance to list available models."""
    try:
        ollama_url = f"{settings.ollama_base_url}/api/tags"
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(ollama_url)
            response.raise_for_status()
            
            data = response.json()
            models = [m.get("name") for m in data.get("models", [])]
            return {"status": "connected", "models": models}
    except Exception as e:
        logger.error(f"Error connecting to Ollama at {settings.ollama_base_url}: {e}")
        return {"status": "disconnected", "models": [], "error": str(e)}
