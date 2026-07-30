"""Citation Agent — Builds citation networks using Semantic Scholar."""

import logging

from app.models.paper import StructuredPaper
from app.models.agent_outputs import CitationOutput
from app.tools.semantic_scholar import find_paper_id, build_citation_network

logger = logging.getLogger(__name__)


async def run_citation_analysis(paper: StructuredPaper) -> CitationOutput:
    """
    Run the Citation Agent on a paper.

    Queries Semantic Scholar to find:
    - Papers referenced by this work
    - Papers citing this work
    - Most influential related papers
    - A citation graph for visualization

    Args:
        paper: The structured paper to analyze.

    Returns:
        CitationOutput with references, citations, and graph data.
    """
    logger.info(f"Running Citation Agent on paper: {paper.id}")

    # Step 1: Find the paper's Semantic Scholar ID
    ss_paper_id = None

    # Try DOI first
    if paper.metadata.doi:
        ss_paper_id = f"DOI:{paper.metadata.doi}"
        logger.info(f"Using DOI for lookup: {ss_paper_id}")

    # Try arXiv ID
    if not ss_paper_id and paper.metadata.arxiv_id:
        ss_paper_id = f"ARXIV:{paper.metadata.arxiv_id}"
        logger.info(f"Using arXiv ID for lookup: {ss_paper_id}")

    # Fall back to title search
    if not ss_paper_id and paper.title:
        logger.info(f"Searching by title: {paper.title[:60]}...")
        ss_paper_id = await find_paper_id(paper.title, paper.authors)

    if not ss_paper_id:
        logger.warning(f"Could not find paper {paper.id} in Semantic Scholar")
        return CitationOutput(
            reading_order=[f"Could not find '{paper.title}' in Semantic Scholar. "
                          "Try providing a DOI or arXiv URL."],
        )

    # Step 2: Build the citation network
    try:
        network = await build_citation_network(ss_paper_id)

        # Step 3: Compute reading order (most cited references first)
        references = network["references"]
        reading_order = []

        # Start with highest-cited references (foundational papers)
        sorted_refs = sorted(references, key=lambda p: p.citation_count, reverse=True)
        for ref in sorted_refs[:5]:
            reading_order.append(f"📖 {ref.title} ({ref.year or 'n.d.'}) — {ref.citation_count} citations")

        reading_order.append(f"📄 → {paper.title} (Current Paper)")

        # Then most influential follow-ups
        citations = network["citations"]
        sorted_cits = sorted(citations, key=lambda p: p.citation_count, reverse=True)
        for cit in sorted_cits[:5]:
            reading_order.append(f"📝 {cit.title} ({cit.year or 'n.d.'}) — {cit.citation_count} citations")

        output = CitationOutput(
            references=network["references"],
            cited_by=network["citations"],
            most_influential=network["most_influential"],
            reading_order=reading_order,
            citation_graph=network["graph"],
        )

        logger.info(
            f"Citation analysis complete for {paper.id}: "
            f"{len(output.references)} refs, {len(output.cited_by)} citations"
        )
        return output

    except Exception as e:
        logger.error(f"Citation analysis failed for {paper.id}: {e}")
        return CitationOutput(
            reading_order=[f"Error building citation network: {str(e)}"],
        )
