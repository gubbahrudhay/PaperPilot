"""Analysis trigger API routes — run specific agents on demand."""

import logging
from fastapi import APIRouter, HTTPException, BackgroundTasks

from app.models.requests import AnalysisRequest, GapAnalysisRequest
from app.services.paper_service import paper_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/{paper_id}/analyze")
async def trigger_analysis(
    paper_id: str,
    request: AnalysisRequest,
    background_tasks: BackgroundTasks,
):
    """
    Trigger a specific agent analysis on a paper.

    Agents: pass3, critique, explain, citations
    """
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
    valid_agents = ["pass3", "critique", "explain", "citations"]

    if agent not in valid_agents:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid agent: {agent}. Use one of: {valid_agents}",
        )

    # Compile options for run
    options = {}
    if agent == "explain":
        level = request.params.get("level", "undergraduate")
        options["explain_level"] = level
        state["explain_level"] = level

    # Set active status
    state["provider"] = request.provider
    state["status"] = "processing"
    state["current_agent"] = agent
    paper_service.set_paper_state(paper_id, state)

    # Run in background
    background_tasks.add_task(paper_service.run_on_demand_agent, paper_id, agent, options)

    return {
        "paper_id": paper_id,
        "agent": agent,
        "status": "processing",
        "message": f"Agent '{agent}' started for paper {paper_id}.",
    }


@router.post("/gap-analysis")
async def trigger_gap_analysis(
    request: GapAnalysisRequest,
    background_tasks: BackgroundTasks,
):
    """
    Run gap analysis across multiple papers.

    Requires at least 2 papers with Pass-1 analysis complete.
    """
    if len(request.paper_ids) < 2:
        raise HTTPException(
            status_code=400,
            detail="Gap analysis requires at least 2 papers.",
        )

    # Validate papers exist
    for pid in request.paper_ids:
        state = paper_service.get_paper_state(pid)
        if not state:
            raise HTTPException(status_code=404, detail=f"Paper {pid} not found.")

    # Run gap analysis in background
    background_tasks.add_task(
        paper_service.run_gap_analysis,
        request.paper_ids,
        request.provider,
    )

    return {
        "status": "processing",
        "message": f"Gap analysis started across {len(request.paper_ids)} papers.",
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
