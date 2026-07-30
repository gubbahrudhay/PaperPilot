"""Semantic Scholar API client for citation network building."""

import logging
from typing import Optional

import httpx

from app.models.agent_outputs import CitedPaper

logger = logging.getLogger(__name__)

BASE_URL = "https://api.semanticscholar.org/graph/v1"

# Fields to request from the API
PAPER_FIELDS = "title,authors,year,citationCount,abstract,url,externalIds"
CITATION_FIELDS = "title,authors,year,citationCount,abstract,url"


async def search_paper(query: str, limit: int = 5) -> list[dict]:
    """
    Search for papers by title or keywords.

    Args:
        query: Search query string.
        limit: Maximum results to return.

    Returns:
        List of paper data dicts.
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(
                f"{BASE_URL}/paper/search",
                params={"query": query, "limit": limit, "fields": PAPER_FIELDS},
            )
            response.raise_for_status()
            data = response.json()
            return data.get("data", [])
        except Exception as e:
            logger.error(f"Semantic Scholar search failed: {e}")
            return []


async def get_paper_by_id(paper_id: str) -> Optional[dict]:
    """
    Get paper details by Semantic Scholar paper ID, DOI, or arXiv ID.

    Args:
        paper_id: Semantic Scholar ID, DOI (e.g., 'DOI:10.xxx'), or arXiv ID (e.g., 'ARXIV:2301.xxx').

    Returns:
        Paper data dict or None.
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(
                f"{BASE_URL}/paper/{paper_id}",
                params={"fields": PAPER_FIELDS},
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get paper {paper_id}: {e}")
            return None


async def get_references(paper_id: str, limit: int = 20) -> list[CitedPaper]:
    """
    Get papers referenced by the given paper.

    Args:
        paper_id: Semantic Scholar paper ID or DOI.
        limit: Maximum references to return.

    Returns:
        List of CitedPaper objects.
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(
                f"{BASE_URL}/paper/{paper_id}/references",
                params={"fields": CITATION_FIELDS, "limit": limit},
            )
            response.raise_for_status()
            data = response.json()

            papers = []
            for item in data.get("data", []):
                cited = item.get("citedPaper", {})
                if cited and cited.get("title"):
                    papers.append(_to_cited_paper(cited))
            return papers

        except Exception as e:
            logger.error(f"Failed to get references for {paper_id}: {e}")
            return []


async def get_citations(paper_id: str, limit: int = 20) -> list[CitedPaper]:
    """
    Get papers that cite the given paper.

    Args:
        paper_id: Semantic Scholar paper ID or DOI.
        limit: Maximum citations to return.

    Returns:
        List of CitedPaper objects.
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(
                f"{BASE_URL}/paper/{paper_id}/citations",
                params={"fields": CITATION_FIELDS, "limit": limit},
            )
            response.raise_for_status()
            data = response.json()

            papers = []
            for item in data.get("data", []):
                citing = item.get("citingPaper", {})
                if citing and citing.get("title"):
                    papers.append(_to_cited_paper(citing))
            return papers

        except Exception as e:
            logger.error(f"Failed to get citations for {paper_id}: {e}")
            return []


async def find_paper_id(title: str, authors: list[str] = None) -> Optional[str]:
    """
    Find a paper's Semantic Scholar ID by title (and optionally authors).

    Args:
        title: Paper title.
        authors: Optional list of author names for disambiguation.

    Returns:
        Semantic Scholar paper ID or None.
    """
    results = await search_paper(title, limit=3)

    if not results:
        return None

    # If we have authors, try to match
    if authors:
        author_set = {a.lower().split()[-1] for a in authors}  # Last names
        for result in results:
            result_authors = {
                a.get("name", "").lower().split()[-1]
                for a in result.get("authors", [])
            }
            if author_set & result_authors:
                return result.get("paperId")

    # Return the first (most relevant) result
    return results[0].get("paperId") if results else None


async def build_citation_network(
    paper_id: str,
    ref_limit: int = 15,
    cite_limit: int = 15,
) -> dict:
    """
    Build a citation network around a paper.

    Returns:
        Dict with references, citations, most_influential, and graph adjacency list.
    """
    references = await get_references(paper_id, limit=ref_limit)
    citations = await get_citations(paper_id, limit=cite_limit)

    # Get the original paper info
    original = await get_paper_by_id(paper_id)
    original_title = original.get("title", "Current Paper") if original else "Current Paper"

    # Sort by citation count to find most influential
    all_papers = references + citations
    most_influential = sorted(all_papers, key=lambda p: p.citation_count, reverse=True)[:10]

    # Build adjacency list for graph visualization
    graph = {"nodes": [], "edges": []}

    # Add the current paper as center node
    graph["nodes"].append({
        "id": paper_id,
        "title": original_title,
        "type": "current",
        "citation_count": original.get("citationCount", 0) if original else 0,
    })

    # Add references (papers this paper cites)
    for ref in references:
        graph["nodes"].append({
            "id": ref.paper_id,
            "title": ref.title,
            "type": "reference",
            "citation_count": ref.citation_count,
        })
        graph["edges"].append({
            "source": paper_id,
            "target": ref.paper_id,
            "type": "cites",
        })

    # Add citations (papers that cite this paper)
    for cit in citations:
        graph["nodes"].append({
            "id": cit.paper_id,
            "title": cit.title,
            "type": "citation",
            "citation_count": cit.citation_count,
        })
        graph["edges"].append({
            "source": cit.paper_id,
            "target": paper_id,
            "type": "cited_by",
        })

    return {
        "references": references,
        "citations": citations,
        "most_influential": most_influential,
        "graph": graph,
    }


def _to_cited_paper(data: dict) -> CitedPaper:
    """Convert a Semantic Scholar API response to a CitedPaper model."""
    authors = [a.get("name", "") for a in data.get("authors", [])]
    return CitedPaper(
        paper_id=data.get("paperId", ""),
        title=data.get("title", ""),
        authors=authors,
        year=data.get("year"),
        citation_count=data.get("citationCount", 0),
        abstract=data.get("abstract", "") or "",
        url=data.get("url", ""),
    )
