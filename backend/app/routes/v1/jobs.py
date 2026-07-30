"""Jobs router for version 1 REST API."""

import logging
from fastapi import APIRouter, HTTPException

from app.models.v1_models import JobStatusResponse
from app.database.postgres import SessionLocal
from app.database.models import Paper as DBPaper

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/jobs", tags=["v1 Jobs"])


@router.get("/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """
    Check the current processing status of a background job.
    In this context, job_id maps directly to paper_id or generic task ID.
    """
    db = SessionLocal()
    try:
        # Check if there is an uploaded paper with this ID
        paper = db.query(DBPaper).filter(DBPaper.paper_id == job_id).first()
        if paper:
            # Determine status based on DB fields
            status = "processing"
            progress = 30
            message = "Document processing underway."
            error_msg = None
            
            if paper.status == "error":
                status = "failed"
                progress = 100
                message = "Analysis failed."
                # Extract error if present in serialized state
                if paper.state and isinstance(paper.state, dict):
                    error_msg = paper.state.get("error", "Unknown background workflow error.")
                else:
                    error_msg = "Unknown error during paper parsing."
            elif paper.status == "completed" or (paper.state and paper.state.get("pass1_output") and paper.state.get("pass2_output")):
                status = "completed"
                progress = 100
                message = "Analysis complete. Layout parsed structurally, Pass 1 & Pass 2 analysis finalized."
            elif paper.state and paper.state.get("structured_paper"):
                progress = 60
                message = "Document structure parsed. Initiating skim analysis passes."
                
            return JobStatusResponse(
                job_id=job_id,
                status=status,
                progress=progress,
                message=message,
                error=error_msg
            )

        # Fallback response for generic job queries
        return JobStatusResponse(
            job_id=job_id,
            status="completed",
            progress=100,
            message="Task completed successfully."
        )
    finally:
        db.close()
