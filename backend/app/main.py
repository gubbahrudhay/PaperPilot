"""FastAPI application entrypoint for Research Paper Study Helper."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.routes import papers, analysis, chat, citations, memory
from app.routes.v1 import (
    auth as v1_auth,
    users as v1_users,
    papers as v1_papers,
    chat as v1_chat,
    concepts as v1_concepts,
    memory as v1_memory,
    knowledge as v1_knowledge,
    projects as v1_projects,
    mentor as v1_mentor,
    recommendations as v1_recommendations,
    timeline as v1_timeline,
    analytics as v1_analytics,
    settings as v1_settings,
    jobs as v1_jobs,
    backup as v1_backup,
    setup as v1_setup,
    storage as v1_storage,
)
from app.memory.manager import memory_manager
import logging.handlers

# Configure logging
log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
formatter = logging.Formatter(log_format)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

# File handlers
backend_log_file = settings.logs_dir / "backend.log"
file_handler = logging.handlers.RotatingFileHandler(
    backend_log_file, maxBytes=10*1024*1024, backupCount=5
)
file_handler.setFormatter(formatter)

logging.basicConfig(
    level=logging.INFO,
    handlers=[console_handler, file_handler]
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    # --- Startup ---
    logger.info("🚀 Starting Research Paper Study Helper backend...")

    # Ensure storage directories exist
    settings.papers_dir.mkdir(parents=True, exist_ok=True)
    settings.figures_dir.mkdir(parents=True, exist_ok=True)

    settings.cognee_persist_dir.mkdir(parents=True, exist_ok=True)

    # Initialize SQL database tables
    from app.database.postgres import init_db
    try:
        init_db()
        logger.info("✅ Operational SQL Database initialized successfully")
    except Exception as e:
        logger.error(f"⚠️ Operational SQL Database failed to initialize: {e}")

    # Initialize long-term memory engine (Cognee)
    try:
        await memory_manager.initialize()
    except Exception as e:
        logger.error(f"⚠️ Memory Manager failed to initialize: {e}")

    # Validate at least one LLM key is available
    try:
        settings.validate_llm_keys()
        logger.info("✅ LLM API keys validated")
    except ValueError as e:
        logger.warning(f"⚠️  {e}")

    providers = []
    if settings.google_api_key:
        providers.append(f"Gemini ({settings.gemini_model})")
    if settings.openai_api_key:
        providers.append(f"OpenAI ({settings.openai_model})")
    logger.info(f"📡 Available LLM providers: {', '.join(providers) or 'None'}")

    yield

    # --- Shutdown ---
    logger.info("🛑 Shutting down Research Paper Study Helper backend...")


# Create the FastAPI application
app = FastAPI(
    title="Research Paper Study Helper",
    description=(
        "A multi-agent system that reads research papers using the "
        "Three-Pass Method with AI-powered analysis, critique, and chat."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.database.postgres import current_user_id
import os

class UserIsolationMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if settings.auth_mode == "none":
            # Bypass authentication entirely, bind to 'default' profile
            token_var = current_user_id.set("default")
            os.environ["COGNEE_PERSIST_DIR"] = str(settings.data_dir / "cognee")
            try:
                return await call_next(request)
            finally:
                current_user_id.reset(token_var)

        # Extract user ID from header: "Authorization: Bearer <user_id>"
        auth_header = request.headers.get("Authorization")
        user_id = "default"
        if auth_header and auth_header.startswith("Bearer "):
            parts = auth_header.split(" ")
            if len(parts) == 2:
                token = parts[1].strip()
                if token:
                    user_id = token
        
        # Set contextvar for dynamic SQLite/Chroma routing
        token_var = current_user_id.set(user_id)
        
        # Configure Cognee for this user request dynamically
        user_cognee_dir = settings.profiles_dir / user_id / "cognee"
        user_cognee_dir.mkdir(parents=True, exist_ok=True)
        os.environ["COGNEE_PERSIST_DIR"] = str(user_cognee_dir)
        
        # Clear Cognee configuration caches
        try:
            from cognee.infrastructure.llm.config import get_llm_config
            from cognee.infrastructure.databases.vector.embeddings.config import get_embedding_config
            from cognee.infrastructure.databases.vector.config import get_vectordb_config
            get_llm_config.cache_clear()
            get_embedding_config.cache_clear()
            get_vectordb_config.cache_clear()
        except Exception:
            pass
            
        try:
            response = await call_next(request)
            return response
        finally:
            current_user_id.reset(token_var)

# Add user isolation middleware
app.add_middleware(UserIsolationMiddleware)

# CORS middleware for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for serving extracted figures
app.mount(
    "/static/figures",
    StaticFiles(directory=str(settings.figures_dir), check_dir=False),
    name="figures",
)

# Include v1 API routes
app.include_router(v1_auth.router, prefix="/api/v1", tags=["v1 Auth"])
app.include_router(v1_users.router, prefix="/api/v1", tags=["v1 Users"])
app.include_router(v1_papers.router, prefix="/api/v1", tags=["v1 Papers"])
app.include_router(v1_chat.router, prefix="/api/v1", tags=["v1 Chat"])
app.include_router(v1_concepts.router, prefix="/api/v1", tags=["v1 Concepts"])
app.include_router(v1_memory.router, prefix="/api/v1", tags=["v1 Memory"])
app.include_router(v1_knowledge.router, prefix="/api/v1", tags=["v1 Knowledge Graph"])
app.include_router(v1_projects.router, prefix="/api/v1", tags=["v1 Projects"])
app.include_router(v1_mentor.router, prefix="/api/v1", tags=["v1 Mentor"])
app.include_router(v1_recommendations.router, prefix="/api/v1", tags=["v1 Recommendations"])
app.include_router(v1_timeline.router, prefix="/api/v1", tags=["v1 Timeline"])
app.include_router(v1_analytics.router, prefix="/api/v1", tags=["v1 Analytics"])
app.include_router(v1_settings.router, prefix="/api/v1", tags=["v1 Settings"])
app.include_router(v1_jobs.router, prefix="/api/v1", tags=["v1 Jobs"])
app.include_router(v1_backup.router, prefix="/api/v1", tags=["v1 Backup"])
app.include_router(v1_setup.router, prefix="/api/v1", tags=["v1 Setup"])
app.include_router(v1_storage.router, prefix="/api/v1", tags=["v1 Storage"])
# Include legacy API routes for backward compatibility
app.include_router(papers.router, prefix="/api/papers", tags=["Legacy Papers"])
app.include_router(analysis.router, prefix="/api/papers", tags=["Legacy Analysis"])
app.include_router(chat.router, prefix="/api/papers", tags=["Legacy Chat"])
app.include_router(citations.router, prefix="/api/papers", tags=["Legacy Citations"])
app.include_router(memory.router, prefix="/api", tags=["Legacy Memory"])


@app.get("/api/health")
@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint with detailed component diagnostics."""
    import httpx
    
    # Check Postgres
    postgres_status = "healthy"
    try:
        from app.database.postgres import SessionLocal
        from sqlalchemy import text
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
    except Exception:
        postgres_status = "unhealthy"

    # Check Ollama
    ollama_status = {"status": "disconnected", "models": []}
    try:
        ollama_url = f"{settings.ollama_base_url}/api/tags"
        async with httpx.AsyncClient(timeout=2.0) as client:
            resp = await client.get(ollama_url)
            if resp.status_code == 200:
                data = resp.json()
                models = [m.get("name") for m in data.get("models", [])]
                ollama_status = {"status": "connected", "models": models}
    except Exception:
        pass

    return {
        "backend": "healthy",
        "postgres": postgres_status,
        "chroma": "healthy", # Assuming healthy if backend is up
        "cognee": "healthy", # Assuming healthy if backend is up
        "ollama": ollama_status,
        "version": "2.0.0"
    }
