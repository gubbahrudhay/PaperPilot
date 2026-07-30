"""Projects router for version 1 REST API."""

import logging
from fastapi import APIRouter, HTTPException, status
from typing import List

from app.models.v1_models import ProjectResponse, ProjectCreateRequest
from app.services.project_service import project_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/projects", tags=["v1 Projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(request: ProjectCreateRequest):
    """Create a new research project grouping papers and notes."""
    try:
        project = project_service.create_project(request)
        return project
    except Exception as e:
        logger.error(f"Error creating project: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to create project.")


@router.get("", response_model=List[ProjectResponse])
async def list_projects():
    """List all research projects."""
    try:
        return project_service.get_projects()
    except Exception as e:
        logger.error(f"Error listing projects: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch projects.")


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str):
    """Get details of a specific research project."""
    project = project_service.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    return project


@router.delete("/{project_id}")
async def delete_project(project_id: str):
    """Delete a research project."""
    success = project_service.delete_project(project_id)
    if not success:
        raise HTTPException(status_code=404, detail="Project not found.")
    return {"status": "success", "message": f"Project {project_id} deleted."}
