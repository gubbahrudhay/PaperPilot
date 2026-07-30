"""Storage API for querying application data sizes."""

import os
import logging
from pathlib import Path
from fastapi import APIRouter

from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/storage", tags=["v1 Storage"])

def get_directory_size(directory: Path) -> int:
    """Recursively calculate the total size of a directory in bytes."""
    total_size = 0
    if not directory.exists() or not directory.is_dir():
        return total_size
        
    try:
        for dirpath, _, filenames in os.walk(directory):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                if not os.path.islink(fp):
                    total_size += os.path.getsize(fp)
    except Exception as e:
        logger.warning(f"Failed to calculate size for {directory}: {e}")
        
    return total_size

def format_size(size_in_bytes: int) -> str:
    """Format bytes to human readable string (MB/GB)."""
    if size_in_bytes == 0:
        return "0 MB"
    
    size_mb = size_in_bytes / (1024 * 1024)
    if size_mb >= 1000:
        size_gb = size_mb / 1024
        return f"{size_gb:.1f} GB"
    return f"{size_mb:.0f} MB"

@router.get("")
@router.get("/")
async def get_storage_stats():
    """Retrieve the storage sizes of various application directories."""
    uploads_size = get_directory_size(settings.profiles_dir)
    postgres_size = get_directory_size(settings.data_dir / "postgres")
    chroma_size = get_directory_size(settings.data_dir / "chroma")
    cognee_size = get_directory_size(settings.data_dir / "cognee")
    logs_size = get_directory_size(settings.logs_dir)
    backups_size = get_directory_size(settings.backups_dir)
    
    total_size = sum([
        uploads_size, postgres_size, chroma_size, cognee_size, logs_size, backups_size
    ])
    
    return {
        "uploads": format_size(uploads_size),
        "postgres": format_size(postgres_size),
        "chroma": format_size(chroma_size),
        "cognee": format_size(cognee_size),
        "logs": format_size(logs_size),
        "backups": format_size(backups_size),
        "total": format_size(total_size)
    }
