"""Project Service — Manages research projects grouping papers and notes."""

import uuid
import logging
from typing import List, Optional
from datetime import datetime

from app.database.postgres import SessionLocal
from app.database.models import Project as DBProject
from app.models.v1_models import ProjectResponse, ProjectCreateRequest

logger = logging.getLogger(__name__)


class ProjectService:
    """Service to handle CRUD operations on research projects."""

    @staticmethod
    def create_project(request: ProjectCreateRequest) -> ProjectResponse:
        """Create a new research project."""
        project_id = str(uuid.uuid4())
        db = SessionLocal()
        try:
            db_project = DBProject(
                project_id=project_id,
                title=request.title,
                description=request.description,
                papers=request.papers,
                created_at=datetime.utcnow()
            )
            db.add(db_project)
            db.commit()
            db.refresh(db_project)
            
            return ProjectResponse(
                project_id=db_project.project_id,
                title=db_project.title,
                description=db_project.description,
                papers=db_project.papers or [],
                created_at=db_project.created_at
            )
        finally:
            db.close()

    @staticmethod
    def get_projects() -> List[ProjectResponse]:
        """List all research projects."""
        db = SessionLocal()
        try:
            db_projects = db.query(DBProject).all()
            return [
                ProjectResponse(
                    project_id=p.project_id,
                    title=p.title,
                    description=p.description,
                    papers=p.papers or [],
                    created_at=p.created_at
                )
                for p in db_projects
            ]
        finally:
            db.close()

    @staticmethod
    def get_project(project_id: str) -> Optional[ProjectResponse]:
        """Retrieve a specific research project by its ID."""
        db = SessionLocal()
        try:
            p = db.query(DBProject).filter(DBProject.project_id == project_id).first()
            if not p:
                return None
            return ProjectResponse(
                project_id=p.project_id,
                title=p.title,
                description=p.description,
                papers=p.papers or [],
                created_at=p.created_at
            )
        finally:
            db.close()

    @staticmethod
    def delete_project(project_id: str) -> bool:
        """Delete a research project."""
        db = SessionLocal()
        try:
            p = db.query(DBProject).filter(DBProject.project_id == project_id).first()
            if not p:
                return False
            db.delete(p)
            db.commit()
            return True
        finally:
            db.close()


project_service = ProjectService()
