"""Paper upload and management API routes."""

import logging
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks

from app.models.paper import StructuredPaper
from app.models.agent_outputs import Pass1Output
from app.models.requests import PaperUploadResponse, PaperURLRequest, PaperLibraryResponse
from app.services.paper_service import paper_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/upload", response_model=PaperUploadResponse)
async def upload_paper(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    provider: str = Form(default="gemini"),
):
    """
    Upload a PDF file for analysis.

    The paper is processed in the background:
    1. Document Processing (text/figure/table extraction)
    2. Pass-1 Skim Analysis
    3. Pass-2 Core Analysis
    """
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    content = await file.read()
    
    paper_id = await paper_service.create_paper_from_upload(
        filename=file.filename,
        content=content,
        provider=provider
    )

    # Run the initial workflow in the background
    background_tasks.add_task(paper_service.run_initial_workflow, paper_id)

    return PaperUploadResponse(
        paper_id=paper_id,
        status="processing",
        message=f"Paper '{file.filename}' uploaded. Processing started.",
    )


@router.post("/upload-url", response_model=PaperUploadResponse)
async def upload_paper_url(
    background_tasks: BackgroundTasks,
    request: PaperURLRequest,
):
    """
    Process a paper from a URL (arXiv, DOI, or direct PDF link).
    """
    try:
        paper_id = await paper_service.create_paper_from_url(
            url=request.url,
            provider=request.provider
        )
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to download PDF from URL: {str(e)}",
        )

    # Run initial workflow in background
    background_tasks.add_task(paper_service.run_initial_workflow, paper_id)

    return PaperUploadResponse(
        paper_id=paper_id,
        status="processing",
        message="Paper from URL processing started.",
    )


@router.get("/{paper_id}")
async def get_paper(paper_id: str):
    """Get full paper data with all analysis results."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")

    paper = state.get("structured_paper")

    # Serialize the structured paper
    paper_data = None
    if paper and isinstance(paper, StructuredPaper):
        paper_data = paper.model_dump()
        # Don't send base64 images in the full response (too large)
        for fig in paper_data.get("figures", []):
            fig["image_base64"] = ""  # Clear for API response
    elif paper and isinstance(paper, dict):
        paper_data = paper

    # Serialize agent outputs
    pass1 = state.get("pass1_output")
    pass2 = state.get("pass2_output")
    pass3 = state.get("pass3_output")
    critique = state.get("critique_output")
    explain = state.get("explain_outputs", {})
    citations = state.get("citation_output")
    gap = state.get("gap_output")

    return {
        "paper": paper_data,
        "pass1": pass1.model_dump() if hasattr(pass1, "model_dump") else pass1,
        "pass2": pass2.model_dump() if hasattr(pass2, "model_dump") else pass2,
        "pass3": pass3.model_dump() if hasattr(pass3, "model_dump") else pass3,
        "critique": critique.model_dump() if hasattr(critique, "model_dump") else critique,
        "explain": {
            k: v.model_dump() if hasattr(v, "model_dump") else v
            for k, v in explain.items()
        },
        "citations": citations.model_dump() if hasattr(citations, "model_dump") else citations,
        "gap": gap.model_dump() if hasattr(gap, "model_dump") else gap,
        "status": state.get("status", "unknown"),
        "current_agent": state.get("current_agent"),
        "error": state.get("error"),
    }


@router.get("/{paper_id}/figures/{figure_id}")
async def get_figure(paper_id: str, figure_id: str):
    """Get a specific figure's base64 image data."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")

    paper = state.get("structured_paper")
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not yet processed.")

    figures = paper.figures if isinstance(paper, StructuredPaper) else []
    for fig in figures:
        if fig.figure_id == figure_id:
            return {
                "figure_id": fig.figure_id,
                "image_base64": fig.image_base64,
                "caption": fig.caption,
                "page_number": fig.page_number,
                "width": fig.width,
                "height": fig.height,
            }

    raise HTTPException(status_code=404, detail="Figure not found.")


@router.get("/", response_model=PaperLibraryResponse)
async def list_papers():
    """List all uploaded papers."""
    papers_list = await paper_service.list_papers()
    return PaperLibraryResponse(papers=papers_list, total=len(papers_list))


@router.delete("/{paper_id}")
async def delete_paper(paper_id: str):
    """Delete a paper and its data."""
    deleted = await paper_service.delete_paper(paper_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Paper not found.")
    return {"message": f"Paper {paper_id} deleted."}
