"""ChromaDB vector store for paper chunk storage and RAG retrieval.
Moved from app.tools.vector_store to follow Part 3 production structure.
"""

import logging
from typing import Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import settings

logger = logging.getLogger(__name__)

# Local client caches per user
_chroma_clients = {}


def get_client() -> chromadb.PersistentClient:
    """Get or create the ChromaDB persistent client per user context."""
    from app.database.postgres import current_user_id
    user_id = current_user_id.get()
    
    if user_id not in _chroma_clients:
        user_chroma_dir = settings.chroma_persist_dir / user_id
        user_chroma_dir.mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(
            path=str(user_chroma_dir),
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        _chroma_clients[user_id] = client
        logger.info(f"ChromaDB client initialized for user '{user_id}' at {user_chroma_dir}")
    return _chroma_clients[user_id]


def get_paper_collection(paper_id: str) -> chromadb.Collection:
    """
    Get or create a ChromaDB collection for a specific paper.

    Each paper gets its own collection for isolated RAG retrieval.
    """
    client = get_client()
    collection_name = f"paper_{paper_id.replace('-', '_')}"
    return client.get_or_create_collection(
        name=collection_name,
        metadata={"paper_id": paper_id},
    )


def index_paper_chunks(
    paper_id: str,
    chunks: list[str],
    metadatas: list[dict] = None,
    ids: list[str] = None,
) -> None:
    """
    Index paper text chunks into ChromaDB for RAG retrieval.

    Args:
        paper_id: Paper identifier.
        chunks: List of text chunks to index.
        metadatas: Optional metadata for each chunk (e.g., section name).
        ids: Optional custom IDs for each chunk.
    """
    if not chunks:
        logger.warning(f"No chunks to index for paper {paper_id}")
        return

    collection = get_paper_collection(paper_id)

    if ids is None:
        ids = [f"{paper_id}_chunk_{i}" for i in range(len(chunks))]
    if metadatas is None:
        metadatas = [{"paper_id": paper_id, "chunk_idx": i} for i in range(len(chunks))]

    collection.add(
        documents=chunks,
        metadatas=metadatas,
        ids=ids,
    )
    logger.info(f"Indexed {len(chunks)} chunks for paper {paper_id}")


def query_paper(paper_id: str, query: str, n_results: int = 5) -> list[dict]:
    """
    Query a paper's vector store for relevant chunks.

    Args:
        paper_id: Paper identifier.
        query: User's question or search query.
        n_results: Number of results to return.

    Returns:
        List of dicts with 'text', 'metadata', and 'distance' keys.
    """
    collection = get_paper_collection(paper_id)

    results = collection.query(
        query_texts=[query],
        n_results=n_results,
    )

    chunks = []
    if results and results["documents"]:
        for i, doc in enumerate(results["documents"][0]):
            chunks.append({
                "text": doc,
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                "distance": results["distances"][0][i] if results["distances"] else 0,
            })

    return chunks


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    """
    Split text into overlapping chunks for vector indexing.

    Args:
        text: Full text to split.
        chunk_size: Maximum characters per chunk.
        overlap: Number of overlapping characters between chunks.

    Returns:
        List of text chunks.
    """
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size

        # Try to break at a sentence boundary
        if end < len(text):
            # Look for the last period within the chunk
            last_period = text.rfind(".", start, end)
            if last_period > start + chunk_size // 2:
                end = last_period + 1

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        start = end - overlap

    return chunks


def index_structured_paper(paper_id: str, paper_dict: dict) -> None:
    """
    Index all sections of a structured paper into ChromaDB.

    Creates chunks from each section with section metadata for better retrieval.
    """
    sections = [
        ("abstract", paper_dict.get("abstract", "")),
        ("introduction", paper_dict.get("introduction", "")),
        ("methods", paper_dict.get("methods", "")),
        ("results", paper_dict.get("results", "")),
        ("discussion", paper_dict.get("discussion", "")),
        ("conclusion", paper_dict.get("conclusion", "")),
    ]

    all_chunks = []
    all_metadatas = []
    all_ids = []

    for section_name, section_text in sections:
        if not section_text:
            continue
        chunks = chunk_text(section_text)
        for i, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            all_metadatas.append({
                "paper_id": paper_id,
                "section": section_name,
                "chunk_idx": i,
            })
            all_ids.append(f"{paper_id}_{section_name}_{i}")

    # Also index table raw text
    tables = paper_dict.get("tables", [])
    for table in tables:
        raw = table.get("raw_text", "")
        if raw:
            all_chunks.append(raw)
            all_metadatas.append({
                "paper_id": paper_id,
                "section": "table",
                "table_id": table.get("table_id", ""),
            })
            all_ids.append(f"{paper_id}_table_{table.get('table_id', '')}")

    index_paper_chunks(paper_id, all_chunks, all_metadatas, all_ids)


def delete_paper_collection(paper_id: str) -> None:
    """Delete a paper's vector store collection."""
    client = get_client()
    collection_name = f"paper_{paper_id.replace('-', '_')}"
    try:
        client.delete_collection(collection_name)
        logger.info(f"Deleted collection for paper {paper_id}")
    except Exception as e:
        logger.warning(f"Failed to delete collection for paper {paper_id}: {e}")
