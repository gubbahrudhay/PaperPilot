import pytest
import asyncio
from app.memory.manager import memory_manager


@pytest.mark.anyio
async def test_memory_manager_lifecycle():
    """Verify standard Remember, Recall, and Forget lifecycle calls in MemoryManager."""
    # 1. Initialize Memory Manager
    await memory_manager.initialize()

    # 2. Add memory (remember paper)
    paper_id = "test_paper_123"
    title = "Attention Is All You Need"
    authors = ["Ashish Vaswani", "Noam Shazeer"]
    abstract = "The dominant sequence transduction models are based on complex recurrent or convolutional neural networks."
    
    success = await memory_manager.remember_paper(
        paper_id=paper_id,
        title=title,
        authors=authors,
        abstract=abstract
    )
    assert success is True

    # 3. Add memory (remember concept)
    success = await memory_manager.remember_concept(
        concept_name="Transformer",
        definition="A neural network architecture based on self-attention mechanisms.",
        confidence=0.9,
        source_paper_id=paper_id
    )
    assert success is True

    # 4. Search memory (recall context)
    results = await memory_manager.recall_context(query="What is Transformer?")
    assert isinstance(results, list)

    # 5. Clean up memory (forget paper)
    forget_success = await memory_manager.forget_paper(paper_id=paper_id)
    assert forget_success is True
