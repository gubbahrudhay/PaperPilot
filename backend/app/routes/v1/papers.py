"""Papers router for version 1 REST API.
Handles document uploads, library management, reader annotating/highlights, and AI pass analyses.
"""

import logging
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, BackgroundTasks, Depends
from pydantic import BaseModel

from app.models.paper import StructuredPaper, PaperSummary
from app.models.requests import PaperUploadResponse, PaperURLRequest, PaperLibraryResponse, GapAnalysisRequest, AnalysisRequest
from app.models.v1_models import HighlightRequest, HighlightResponse, BookmarkRequest, BookmarkResponse, NoteRequest, NoteResponse
from app.services.paper_service import paper_service
from app.database.postgres import SessionLocal, current_user_id
from app.database.models import Highlight as DBHighlight, Bookmark as DBBookmark, Note as DBNote, Paper as DBPaper
from app.memory.manager import memory_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/papers", tags=["v1 Papers"])


# ──────────────────────────────────────────────
# Paper Core CRUD
# ──────────────────────────────────────────────

@router.post("/upload", response_model=PaperUploadResponse)
async def upload_paper(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    provider: str = Form(default="gemini"),
):
    """Upload a PDF paper file to process (layout parsing and skimming)."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    content = await file.read()
    
    paper_id = await paper_service.create_paper_from_upload(
        filename=file.filename,
        content=content,
        provider=provider
    )

    # Set initial processing status
    db = SessionLocal()
    try:
        db_paper = db.query(DBPaper).filter(DBPaper.paper_id == paper_id).first()
        if db_paper:
            db_paper.processing_status = "processing"
            db.commit()
    finally:
        db.close()

    # Run the initial workflow in the background
    background_tasks.add_task(paper_service.run_initial_workflow, paper_id, current_user_id.get())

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
    """Process a paper from a URL (arXiv, DOI, or PDF link)."""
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

    # Set initial processing status
    db = SessionLocal()
    try:
        db_paper = db.query(DBPaper).filter(DBPaper.paper_id == paper_id).first()
        if db_paper:
            db_paper.processing_status = "processing"
            db.commit()
    finally:
        db.close()

    # Run initial workflow in background
    background_tasks.add_task(paper_service.run_initial_workflow, paper_id, current_user_id.get())

    return PaperUploadResponse(
        paper_id=paper_id,
        status="processing",
        message="Paper from URL processing started.",
    )


@router.get("", response_model=PaperLibraryResponse)
@router.get("/", response_model=PaperLibraryResponse)
async def list_papers():
    """List all papers currently in the user's library."""
    papers_list = await paper_service.list_papers()
    return PaperLibraryResponse(papers=papers_list, total=len(papers_list))


@router.get("/{paper_id}")
async def get_paper(paper_id: str):
    """Get full paper data with structural extraction and analysis outputs."""
    db = SessionLocal()
    try:
        db_paper = db.query(DBPaper).filter(DBPaper.paper_id == paper_id).first()
        if not db_paper:
            raise HTTPException(status_code=404, detail="Paper not found.")
        
        state = paper_service.get_paper_state(paper_id)
        if not state:
            # Paper exists but LangGraph hasn't saved state yet
            return {
                "status": db_paper.processing_status or "processing",
                "paper": None,
                "current_agent": "Initializing",
            }
    finally:
        db.close()
    paper = state.get("structured_paper")

    # Serialize the structured paper
    paper_data = None
    if paper and isinstance(paper, StructuredPaper):
        paper_data = paper.model_dump()
        for fig in paper_data.get("figures", []):
            fig["image_base64"] = ""  # Strip large base64 data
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
        "provider": state.get("provider", "gemini"),
    }


@router.delete("/{paper_id}")
async def delete_paper(paper_id: str):
    """Delete a paper, its local files, vectors, and Cognee memories."""
    deleted = await paper_service.delete_paper(paper_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Paper not found.")
    return {"status": "success", "message": f"Paper {paper_id} deleted successfully."}


# ──────────────────────────────────────────────
# Reader & Annotation Endpoints
# ──────────────────────────────────────────────

@router.get("/{paper_id}/sections")
async def get_sections(paper_id: str):
    """Get the parsed sections list from structural document processing."""
    state = paper_service.get_paper_state(paper_id)
    if not state or not state.get("structured_paper"):
        raise HTTPException(status_code=404, detail="Paper not found or not yet processed.")
    
    paper = state["structured_paper"]
    if isinstance(paper, StructuredPaper):
        return paper.sections
    elif isinstance(paper, dict):
        return paper.get("sections", [])
    return []


@router.get("/{paper_id}/figures")
async def get_figures(paper_id: str):
    """Get the visual figures extracted from the paper."""
    state = paper_service.get_paper_state(paper_id)
    if not state or not state.get("structured_paper"):
        raise HTTPException(status_code=404, detail="Paper not found or not yet processed.")
    
    paper = state["structured_paper"]
    figures_list = []
    if isinstance(paper, StructuredPaper):
        figures_list = [
            {
                "figure_id": fig.figure_id,
                "caption": fig.caption,
                "page_number": fig.page_number,
                "width": fig.width,
                "height": fig.height
            }
            for fig in paper.figures
        ]
    elif isinstance(paper, dict):
        for fig in paper.get("figures", []):
            figures_list.append({
                "figure_id": fig.get("figure_id"),
                "caption": fig.get("caption"),
                "page_number": fig.get("page_number"),
                "width": fig.get("width"),
                "height": fig.get("height")
            })
    return figures_list


@router.get("/{paper_id}/tables")
async def get_tables(paper_id: str):
    """Get the parsed text tables extracted from the paper."""
    state = paper_service.get_paper_state(paper_id)
    if not state or not state.get("structured_paper"):
        raise HTTPException(status_code=404, detail="Paper not found or not yet processed.")
    
    paper = state["structured_paper"]
    if isinstance(paper, StructuredPaper):
        return paper.tables
    elif isinstance(paper, dict):
        return paper.get("tables", [])
    return []


@router.post("/{paper_id}/highlight", response_model=HighlightResponse)
async def create_highlight(paper_id: str, request: HighlightRequest):
    """Save a text highlight and record it in long-term memory."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")

    highlight_id = str(uuid.uuid4())
    db = SessionLocal()
    try:
        db_highlight = DBHighlight(
            highlight_id=highlight_id,
            paper_id=paper_id,
            page=request.page,
            text=request.text,
            color=request.color,
            note_id=request.note_id
        )
        db.add(db_highlight)
        db.commit()
        db.refresh(db_highlight)
        
        # Link in Cognee memory
        await memory_manager.remember_highlight(
            highlight_id=highlight_id,
            paper_id=paper_id,
            text=request.text,
            note=request.note_id
        )

        return HighlightResponse(
            highlight_id=db_highlight.highlight_id,
            paper_id=db_highlight.paper_id,
            page=db_highlight.page,
            text=db_highlight.text,
            color=db_highlight.color,
            note_id=db_highlight.note_id
        )
    finally:
        db.close()


@router.post("/{paper_id}/bookmark", response_model=BookmarkResponse)
async def create_bookmark(paper_id: str, request: BookmarkRequest):
    """Save a reader bookmark marker."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")

    bookmark_id = str(uuid.uuid4())
    db = SessionLocal()
    try:
        db_bookmark = DBBookmark(
            bookmark_id=bookmark_id,
            paper_id=paper_id,
            page=request.page,
            label=request.label
        )
        db.add(db_bookmark)
        db.commit()
        db.refresh(db_bookmark)
        
        # Link in Cognee memory
        await memory_manager.remember_bookmark(
            bookmark_id=bookmark_id,
            paper_id=paper_id,
            section=request.label
        )

        return BookmarkResponse(
            bookmark_id=db_bookmark.bookmark_id,
            paper_id=db_bookmark.paper_id,
            page=db_bookmark.page,
            label=db_bookmark.label
        )
    finally:
        db.close()


@router.post("/{paper_id}/note", response_model=NoteResponse)
async def create_note(paper_id: str, request: NoteRequest):
    """Create a research note associated with a paper and record in long-term memory."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")

    note_id = str(uuid.uuid4())
    db = SessionLocal()
    try:
        db_note = DBNote(
            note_id=note_id,
            user_id="user_1",
            paper_id=paper_id,
            section_id=request.section_id,
            content=request.content,
            markdown=request.markdown,
            created_at=datetime.utcnow()
        )
        db.add(db_note)
        db.commit()
        db.refresh(db_note)

        # Link in Cognee memory
        await memory_manager.remember_research_note(
            note_id=note_id,
            paper_id=paper_id,
            content=request.content
        )

        return NoteResponse(
            note_id=db_note.note_id,
            user_id=db_note.user_id,
            paper_id=db_note.paper_id,
            section_id=db_note.section_id,
            content=db_note.content,
            markdown=db_note.markdown,
            created_at=db_note.created_at
        )
    finally:
        db.close()


# ──────────────────────────────────────────────
# AI Analysis Pass triggers
# ──────────────────────────────────────────────

class PassParams(BaseModel):
    provider: Optional[str] = "gemini"
    level: Optional[str] = "undergraduate"  # Only for explain


@router.post("/{paper_id}/pass1")
async def run_pass1(paper_id: str, background_tasks: BackgroundTasks, params: PassParams = PassParams()):
    """Run Pass 1 Skim Analysis (Title, Abstract, Intro, Conclusions)."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")
    
    state["provider"] = params.provider
    state["status"] = "processing"
    state["current_agent"] = "pass1"
    paper_service.set_paper_state(paper_id, state)
    
    background_tasks.add_task(paper_service.run_on_demand_agent, paper_id, "pass1", {}, current_user_id.get())
    return {"status": "processing", "message": "Pass 1 analysis started."}


@router.post("/{paper_id}/pass2")
async def run_pass2(paper_id: str, background_tasks: BackgroundTasks, params: PassParams = PassParams()):
    """Run Pass 2 Core Analysis (Results, Figures, Tables)."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")
    
    state["provider"] = params.provider
    state["status"] = "processing"
    state["current_agent"] = "pass2"
    paper_service.set_paper_state(paper_id, state)
    
    background_tasks.add_task(paper_service.run_on_demand_agent, paper_id, "pass2", {}, current_user_id.get())
    return {"status": "processing", "message": "Pass 2 analysis started."}


@router.post("/{paper_id}/pass3")
async def run_pass3(paper_id: str, background_tasks: BackgroundTasks, params: PassParams = PassParams()):
    """Run Pass 3 Deep Dive Analysis (Math formulas and experimental setups)."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")
    
    state["provider"] = params.provider
    state["status"] = "processing"
    state["current_agent"] = "pass3"
    paper_service.set_paper_state(paper_id, state)
    
    background_tasks.add_task(paper_service.run_on_demand_agent, paper_id, "pass3", {}, current_user_id.get())
    return {"status": "processing", "message": "Pass 3 analysis started."}


@router.post("/{paper_id}/critique")
async def run_critique(paper_id: str, background_tasks: BackgroundTasks, params: PassParams = PassParams()):
    """Run peer review critique agent to compute bias/trust metrics."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")
    
    state["provider"] = params.provider
    state["status"] = "processing"
    state["current_agent"] = "critique"
    paper_service.set_paper_state(paper_id, state)
    
    background_tasks.add_task(paper_service.run_on_demand_agent, paper_id, "critique", {}, current_user_id.get())
    return {"status": "processing", "message": "Critique analysis started."}


@router.post("/{paper_id}/citations")
async def trigger_citations(paper_id: str, background_tasks: BackgroundTasks, params: PassParams = PassParams()):
    """Trigger Semantic Scholar citation network mapping."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")
    
    state["provider"] = params.provider
    state["status"] = "processing"
    state["current_agent"] = "citations"
    paper_service.set_paper_state(paper_id, state)
    
    background_tasks.add_task(paper_service.run_on_demand_agent, paper_id, "citations", {}, current_user_id.get())
    return {"status": "processing", "message": "Citation network analysis started."}


@router.get("/{paper_id}/citations")
async def get_citations(paper_id: str):
    """Retrieve already completed citation network graphs and ordering metrics."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")
    
    citation_output = state.get("citation_output")
    if not citation_output:
         raise HTTPException(status_code=400, detail="Citation analysis has not been run yet.")
         
    if hasattr(citation_output, "model_dump"):
        return citation_output.model_dump()
    return citation_output


@router.get("/{paper_id}/citations/graph")
async def get_citations_graph(paper_id: str):
    """Get optimized node/edge data ready for force-directed graphic renderings."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")
    
    citation_output = state.get("citation_output")
    if not citation_output:
         raise HTTPException(status_code=400, detail="Citation analysis has not been run yet.")
         
    if hasattr(citation_output, "citation_graph"):
        return citation_output.citation_graph
    elif isinstance(citation_output, dict):
        return citation_output.get("citation_graph", {})
    return {}


@router.post("/{paper_id}/analyze")
async def trigger_analysis(
    paper_id: str,
    request: AnalysisRequest,
    background_tasks: BackgroundTasks,
):
    """Trigger a specific agent analysis on a paper."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")

    paper = state.get("structured_paper")
    if not paper:
        raise HTTPException(
            status_code=400,
            detail="Paper has not been processed yet. Wait for initial processing to complete.",
        )

    agent = request.agent
    valid_agents = ["pass2", "pass3", "critique", "explain", "citations"]

    if agent not in valid_agents:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid agent: {agent}. Use one of: {valid_agents}",
        )

    options = {}
    if agent == "explain":
        level = request.params.get("level", "undergraduate")
        options["explain_level"] = level
        state["explain_level"] = level

    state["provider"] = request.provider
    state["status"] = "processing"
    state["current_agent"] = agent
    paper_service.set_paper_state(paper_id, state)

    background_tasks.add_task(paper_service.run_on_demand_agent, paper_id, agent, options, current_user_id.get())

    return {
        "paper_id": paper_id,
        "agent": agent,
        "status": "processing",
        "message": f"Agent '{agent}' started for paper {paper_id}.",
    }


@router.get("/{paper_id}/status")
async def get_analysis_status(paper_id: str):
    """Get the current analysis status for a paper."""
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")

    return {
        "paper_id": paper_id,
        "status": state.get("status", "unknown"),
        "current_agent": state.get("current_agent"),
        "error": state.get("error"),
        "completed_agents": {
            "document_processing": state.get("structured_paper") is not None,
            "pass1": state.get("pass1_output") is not None,
            "pass2": state.get("pass2_output") is not None,
            "pass3": state.get("pass3_output") is not None,
            "critique": state.get("critique_output") is not None,
            "explain": bool(state.get("explain_outputs", {})),
            "citations": state.get("citation_output") is not None,
        },
    }


@router.post("/gap-analysis")
async def trigger_gap_analysis(request: GapAnalysisRequest, background_tasks: BackgroundTasks):
    """Run Gap Analysis across multiple papers in library."""
    if len(request.paper_ids) < 2:
        raise HTTPException(status_code=400, detail="Gap analysis requires at least 2 papers.")
        
    for pid in request.paper_ids:
        state = paper_service.get_paper_state(pid)
        if not state:
            raise HTTPException(status_code=404, detail=f"Paper {pid} not found.")

    background_tasks.add_task(
        paper_service.run_gap_analysis,
        request.paper_ids,
        request.provider,
        current_user_id.get()
    )
    return {"status": "processing", "message": f"Gap analysis started across {len(request.paper_ids)} papers."}
