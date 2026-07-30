"""Configuration settings for the Research Paper Study Helper backend."""

from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # --- LLM Provider Keys ---
    google_api_key: Optional[str] = Field(default=None, alias="GOOGLE_API_KEY")
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")

    # --- Cognee Memory config ---
    cognee_api_key: Optional[str] = Field(default=None, alias="COGNEE_API_KEY")
    cognee_persist_dir: Path = Field(default=Path("./data/cognee"), alias="COGNEE_PERSIST_DIR")

    # --- Default LLM Provider ---
    default_llm_provider: str = Field(default="gemini", alias="DEFAULT_LLM_PROVIDER")

    # --- Model Names ---
    gemini_model: str = Field(default="gemini-2.0-flash", alias="GEMINI_MODEL")
    openai_model: str = Field(default="gpt-4o", alias="OPENAI_MODEL")

    # --- Multimodal Models (for figure analysis) ---
    gemini_vision_model: str = Field(default="gemini-2.0-flash", alias="GEMINI_VISION_MODEL")
    openai_vision_model: str = Field(default="gpt-4o", alias="OPENAI_VISION_MODEL")

    # --- Storage & Environment ---
    researchlens_dir: Path = Field(default=Path("./ResearchLens"), alias="RESEARCHLENS_DIR")
    auth_mode: str = Field(default="none", alias="AUTH_MODE")
    ollama_base_url: str = Field(default="http://host.docker.internal:11434", alias="OLLAMA_BASE_URL")
    database_url: Optional[str] = Field(default=None, alias="DATABASE_URL")

    @property
    def profiles_dir(self) -> Path:
        """Directory for user profiles."""
        path = self.researchlens_dir / "profiles"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def data_dir(self) -> Path:
        """Directory for app databases (Chroma, Cognee)."""
        path = self.researchlens_dir / "data"
        path.mkdir(parents=True, exist_ok=True)
        return path
        
    @property
    def logs_dir(self) -> Path:
        """Directory for log files."""
        path = self.researchlens_dir / "logs"
        path.mkdir(parents=True, exist_ok=True)
        return path
        
    @property
    def backups_dir(self) -> Path:
        """Directory for zip backups."""
        path = self.researchlens_dir / "backups"
        path.mkdir(parents=True, exist_ok=True)
        return path

    # Helper properties for default profile
    @property
    def default_profile_dir(self) -> Path:
        path = self.profiles_dir / "default"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def papers_dir(self) -> Path:
        """Directory for storing uploaded PDFs in default profile."""
        path = self.default_profile_dir / "uploads"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def figures_dir(self) -> Path:
        """Directory for storing extracted figures in default profile."""
        path = self.default_profile_dir / "uploads" / "figures"
        path.mkdir(parents=True, exist_ok=True)
        return path

    # --- Server ---
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    cors_origins: str = Field(default="http://localhost:3000", alias="CORS_ORIGINS")

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse comma-separated CORS origins into a list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    def validate_llm_keys(self) -> None:
        """Ensure at least one LLM provider is usable."""
        if self.default_llm_provider == "ollama":
            # Local Ollama doesn't require API key validation here.
            return
            
        if not self.google_api_key and not self.openai_api_key:
            raise ValueError(
                "At least one LLM API key is required if not using Ollama. "
                "Set GOOGLE_API_KEY or OPENAI_API_KEY in your .env file."
            )

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


# Singleton instance
settings = Settings()
