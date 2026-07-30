"""Setup API for first-run initialization."""

import logging
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List

from app.services.profile_service import profile_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/setup", tags=["v1 Setup"])

class SetupCompleteRequest(BaseModel):
    profile_name: str
    research_interests: List[str]
    default_model: str
    theme: str

@router.get("/status")
async def get_setup_status():
    """Check if the local application is fully configured."""
    try:
        settings = profile_service.get_settings()
        
        # Determine if setup is complete by checking if a default model is set
        default_model = settings.get("default_model")
        
        if default_model and default_model.strip():
            return {"completed": True}
            
        return {
            "completed": False,
            "missing": ["ollama_model"]
        }
    except Exception as e:
        logger.error(f"Failed to check setup status: {e}")
        return {"completed": False, "missing": ["profile", "ollama_model"], "error": str(e)}

@router.post("/complete")
async def complete_setup(request: SetupCompleteRequest):
    """Save user choices from the setup wizard."""
    try:
        # Update Profile
        profile = profile_service.get_profile()
        profile["name"] = request.profile_name
        profile["research_interests"] = request.research_interests
        profile_service.save_profile(profile)
        
        # Update Settings
        settings = profile_service.get_settings()
        settings["default_model"] = request.default_model
        settings["theme"] = request.theme
        profile_service.save_settings(settings)
        
        return {"status": "success", "message": "Setup completed"}
    except Exception as e:
        logger.error(f"Failed to save setup: {e}")
        return {"status": "error", "message": str(e)}
