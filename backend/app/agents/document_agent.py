"""Document Processing Agent — extracts structured content from PDFs."""

import logging
import uuid

from app.models.paper import StructuredPaper
from app.tools.pdf_extractor import extract_paper
from app.tools.vector_store import index_structured_paper
from app.memory.manager import memory_manager

logger = logging.getLogger(__name__)


async def process_document(
    file_path: str,
    paper_id: str = None,
    source_url: str = None,
) -> StructuredPaper:
    """
    Process a PDF document into a structured paper representation.

    This is the entry point for the document processing pipeline:
    1. Extract text, figures, and tables from the PDF
    2. Parse sections (abstract, intro, methods, results, etc.)
    3. Index the paper into the vector store for chat RAG

    Args:
        file_path: Path to the uploaded PDF file.
        paper_id: Optional paper ID. Generated if not provided.
        source_url: Optional source URL (arXiv, DOI, etc.).

    Returns:
        StructuredPaper with all extracted content.
    """
    if paper_id is None:
        paper_id = str(uuid.uuid4())

    logger.info(f"Processing document: {file_path} (id: {paper_id})")

    # Step 1: Extract structured content
    source = source_url or file_path
    paper = await extract_paper(source=source, paper_id=paper_id, file_path=file_path)

    # Set filename
    paper.filename = file_path.split("/")[-1] if "/" in file_path else file_path

    # Step 2: Index into vector store for RAG
    try:
        index_structured_paper(paper_id, paper.model_dump())
        logger.info(f"Paper {paper_id} indexed in vector store")
    except Exception as e:
        logger.error(f"Failed to index paper {paper_id}: {e}")

    # Step 3: Remember paper structure in Cognee Memory Layer
    try:
        await memory_manager.remember_paper(
            paper_id=paper_id,
            title=paper.title or "Untitled",
            authors=paper.authors or [],
            abstract=paper.abstract or "",
        )
        logger.info(f"Paper {paper_id} remembered in Cognee memory")
    except Exception as e:
        logger.error(f"Failed to ingest paper {paper_id} into Cognee: {e}")

    # Log extraction quality
    sections_found = []
    if paper.abstract:
        sections_found.append("abstract")
    if paper.introduction:
        sections_found.append("introduction")
    if paper.methods:
        sections_found.append("methods")
    if paper.results:
        sections_found.append("results")
    if paper.discussion:
        sections_found.append("discussion")
    if paper.conclusion:
        sections_found.append("conclusion")

    logger.info(
        f"Paper {paper_id} processed: "
        f"sections={sections_found}, "
        f"figures={len(paper.figures)}, "
        f"tables={len(paper.tables)}, "
        f"refs={len(paper.references)}"
    )

    return paper
