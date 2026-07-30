"""Cognee Client — configures and initializes the Cognee memory client."""

import logging
import os
import asyncio
from app.config import settings

logger = logging.getLogger(__name__)

# Flag to check if cognee is initialized
_initialized = False


def configure_cognee():
    """Ensure environment variables are populated for Cognee."""
    # Cognee reads config from environment variables.
    # We populate the env variables from settings.
    if settings.openai_api_key:
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key
    if settings.google_api_key:
        os.environ["GEMINI_API_KEY"] = settings.google_api_key

    # Configure provider
    provider = settings.default_llm_provider.lower()
    if provider == "openai":
        os.environ["LLM_PROVIDER"] = "openai"
        os.environ["LLM_MODEL"] = settings.openai_model
        if settings.openai_api_key:
            os.environ["LLM_API_KEY"] = settings.openai_api_key
            os.environ["EMBEDDING_API_KEY"] = settings.openai_api_key
    else:
        # Configure LLM via Cognee's "openai" provider
        os.environ["LLM_PROVIDER"] = "openai"
        os.environ["LLM_MODEL"] = f"openai/{settings.gemini_model}" if settings.gemini_model else "openai/gemini-2.5-flash"
        os.environ["LLM_API_KEY"] = settings.google_api_key
        os.environ["LLM_ENDPOINT"] = "https://generativelanguage.googleapis.com/v1beta/openai/"
        
        # Configure Gemini embeddings natively
        os.environ["EMBEDDING_MODEL"] = "gemini/gemini-embedding-001"
        os.environ["EMBEDDING_DIMENSIONS"] = "3072"
        os.environ["EMBEDDING_ENDPOINT"] = ""
        os.environ["EMBEDDING_API_KEY"] = settings.google_api_key

    # Configure local storage paths for cognee
    os.environ["COGNEE_PERSIST_DIR"] = str(settings.cognee_persist_dir)


async def init_cognee():
    """Initialize cognee database schemas and configurations."""
    global _initialized
    if _initialized:
        return

    configure_cognee()

    # Clear lru_cache of LLM, Embedding, and VectorDB configs to ensure they read the updated env vars
    try:
        from cognee.infrastructure.llm.config import get_llm_config
        from cognee.infrastructure.databases.vector.embeddings.config import get_embedding_config
        from cognee.infrastructure.databases.vector.config import get_vectordb_config
        get_llm_config.cache_clear()
        get_embedding_config.cache_clear()
        get_vectordb_config.cache_clear()
    except Exception as ce:
        logger.debug(f"Failed to clear cognee config cache: {ce}")

    try:
        # Import cognee dynamically so backend doesn't crash if install isn't complete yet
        import cognee
        from cognee.shared.data_models import MonitoringTool

        # Disable Langfuse/Langsmith tracking to prevent ModuleNotFoundError on missing optional packages
        cognee.config.monitoring_tool(MonitoringTool.LLMLITE)

        # Setup standard Cognee database directory
        cognee_dir = settings.cognee_persist_dir
        cognee_dir.mkdir(parents=True, exist_ok=True)

        logger.info("Initializing Cognee schemas and ontology...")
        _initialized = True
        logger.info("Cognee memory client initialized successfully")
    except ImportError:
        logger.warning("cognee library not found. Running in mock memory mode.")
    except Exception as e:
        logger.error(f"Failed to initialize Cognee: {e}", exc_info=True)
