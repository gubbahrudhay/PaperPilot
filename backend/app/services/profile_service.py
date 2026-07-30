"""Service for managing the user profile and settings when in local mode."""

import json
import logging
from pathlib import Path
from typing import Dict, Any

from app.config import settings

logger = logging.getLogger(__name__)

class ProfileService:
    def __init__(self):
        self.profile_file = settings.default_profile_dir / "profile.json"
        self.settings_file = settings.default_profile_dir / "settings.json"
        self._ensure_files()

    def _ensure_files(self):
        if not self.profile_file.exists():
            default_profile = {
                "name": "Local Researcher",
                "email": "local@researchlens.local",
                "research_interests": [],
                "knowledge_score": 0,
                "preferred_explanation_style": "undergraduate"
            }
            self.save_profile(default_profile)

        if not self.settings_file.exists():
            default_settings = {
                "llm_provider": "ollama",
                "default_model": "",
                "theme": "dark",
                "knowledge_graph_layout": "force-directed",
                "auto_reflection": "daily",
                "max_context": 4096,
                "auto_backup": "weekly"
            }
            self.save_settings(default_settings)

    def get_profile(self) -> Dict[str, Any]:
        try:
            with open(self.profile_file, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to read profile: {e}")
            return {}

    def save_profile(self, data: Dict[str, Any]) -> None:
        with open(self.profile_file, "w") as f:
            json.dump(data, f, indent=2)

    def get_settings(self) -> Dict[str, Any]:
        try:
            with open(self.settings_file, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to read settings: {e}")
            return {}

    def save_settings(self, data: Dict[str, Any]) -> None:
        with open(self.settings_file, "w") as f:
            json.dump(data, f, indent=2)

profile_service = ProfileService()
