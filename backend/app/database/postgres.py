"""PostgreSQL database engine and session configuration using SQLAlchemy."""

import logging
import os
import contextvars
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

logger = logging.getLogger(__name__)

# Context variable to hold current user context (kept for backward compatibility, defaults to 'default')
current_user_id = contextvars.ContextVar("current_user_id", default="default")

DATABASE_URL = settings.database_url or "postgresql://researchlens:researchlens@localhost:5432/researchlens"

# Create global engine for authenticated accounts / default profile
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
GlobalSessionLocal = SessionLocal

Base = declarative_base()


def init_db():
    """Ensure operational database tables exist."""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.warning(f"Database migration check encountered an error: {e}")


def get_db() -> Generator:
    """Dependency injector for database session."""
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session encountered an error: {e}")
        raise
    finally:
        db.close()


def get_global_db() -> Generator:
    """Dependency injector for global accounts database session (same as get_db)."""
    db = GlobalSessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Global database session encountered an error: {e}")
        raise
    finally:
        db.close()
