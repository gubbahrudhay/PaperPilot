"""Backup and Restore API for Research Lens."""

import os
import glob
import shutil
import logging
import subprocess
from datetime import datetime
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List

from app.config import settings
from app.database.postgres import engine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/backup", tags=["v1 Backup"])

class BackupItem(BaseModel):
    filename: str
    size_mb: float
    created_at: str
    version: str


@router.get("/list", response_model=List[BackupItem])
async def list_backups():
    """List all available backup zip files."""
    backups = []
    try:
        if not settings.backups_dir.exists():
            return backups
            
        for file_path in glob.glob(f"{settings.backups_dir}/*.zip"):
            stat = os.stat(file_path)
            backups.append(
                BackupItem(
                    filename=os.path.basename(file_path),
                    size_mb=round(stat.st_size / (1024 * 1024), 2),
                    created_at=datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    version="2.0.0"
                )
            )
        return sorted(backups, key=lambda x: x.created_at, reverse=True)
    except Exception as e:
        logger.error(f"Error listing backups: {e}")
        raise HTTPException(status_code=500, detail="Failed to list backups")


@router.post("/export")
async def create_backup():
    """Create a complete backup of the application state."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    backup_name = f"researchlens-backup-{timestamp}"
    backup_dir = settings.backups_dir / backup_name
    
    try:
        # Create temporary directory for assembling backup
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        # 1. Backup Postgres via pg_dump
        pg_dump_path = backup_dir / "database.sql"
        # We parse the database URL from settings or use default
        db_url = str(engine.url)
        try:
            # Requires pg_dump installed in the container
            subprocess.run(
                ["pg_dump", db_url, "-f", str(pg_dump_path)],
                check=True, capture_output=True
            )
        except subprocess.CalledProcessError as e:
            logger.error(f"pg_dump failed: {e.stderr}")
            # If pg_dump fails, we continue but warn (maybe no pg_dump in slim image?)
        except FileNotFoundError:
            logger.warning("pg_dump not found in system path, skipping DB dump.")

        # 2. Copy Profiles
        if settings.profiles_dir.exists():
            shutil.copytree(settings.profiles_dir, backup_dir / "profiles", dirs_exist_ok=True)
            
        # 3. Copy Data (Chroma & Cognee)
        if settings.data_dir.exists():
            # Exclude postgres data dir from direct copy to avoid corruption, we have the sql dump
            def ignore_postgres(dir, files):
                return [f for f in files if f == 'postgres']
            shutil.copytree(settings.data_dir, backup_dir / "data", ignore=ignore_postgres, dirs_exist_ok=True)
            
        # 4. Write Backup Metadata
        import json
        with open(backup_dir / "backup.json", "w") as f:
            json.dump({
                "version": "2.0.0",
                "created": timestamp,
                "app_version": "2.0.0"
            }, f)
            
        # 5. Zip it up
        zip_path = settings.backups_dir / f"{backup_name}.zip"
        shutil.make_archive(str(settings.backups_dir / backup_name), 'zip', backup_dir)
        
        return {"status": "success", "file": f"{backup_name}.zip"}
        
    except Exception as e:
        logger.error(f"Backup failed: {e}")
        raise HTTPException(status_code=500, detail="Backup failed")
    finally:
        # Cleanup temp directory
        if backup_dir.exists():
            shutil.rmtree(backup_dir, ignore_errors=True)


@router.post("/import/{filename}")
async def import_backup(filename: str):
    """Restore from a backup file."""
    # Note: Full restore is complex while app is running, usually involves:
    # 1. Unzipping
    # 2. Restoring pg_dump (psql)
    # 3. Overwriting data dirs
    # 4. Restarting services
    # For now, we stub this out as it requires a restart script in Docker
    return {"status": "info", "message": "Import requires application restart. Feature in development."}
