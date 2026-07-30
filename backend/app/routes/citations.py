"""Citation network API routes."""

import logging

from fastapi import APIRouter, HTTPException

from app.models.paper import StructuredPaper
from app.services.paper_service import paper_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/{paper_id}/citations")
async def get_citation_data(paper_id: str):
    """
    Get citation network data for visualization.

    Returns the citation graph with nodes and edges for D3.js rendering.
    """
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")

    citation_output = state.get("citation_output")
    if not citation_output:
        raise HTTPException(
            status_code=400,
            detail="Citation analysis has not been run yet. Trigger it first via /analyze.",
        )

    # Serialize the output
    if hasattr(citation_output, "model_dump"):
        return citation_output.model_dump()
    return citation_output


@router.get("/{paper_id}/citations/graph")
async def get_citation_graph(paper_id: str):
    """
    Get only the citation graph data for D3.js visualization.

    Returns nodes and edges in a format ready for force-directed graph rendering.
    """
    state = paper_service.get_paper_state(paper_id)
    if not state:
        raise HTTPException(status_code=404, detail="Paper not found.")

    citation_output = state.get("citation_output")
    if not citation_output:
        raise HTTPException(
            status_code=400,
            detail="Citation analysis has not been run yet.",
        )

    if hasattr(citation_output, "citation_graph"):
        return citation_output.citation_graph
    elif isinstance(citation_output, dict):
        return citation_output.get("citation_graph", {})

    return {}
