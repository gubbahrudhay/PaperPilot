"""ChromaDB vector store adapter.
Forwards all calls to app.database.chroma to follow Part 3 production structure.
"""

from app.database.chroma import (
    get_client,
    get_paper_collection,
    index_paper_chunks,
    query_paper,
    chunk_text,
    index_structured_paper,
    delete_paper_collection,
)
