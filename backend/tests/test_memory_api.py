import pytest
import httpx
from httpx import AsyncClient
from app.main import app
from app.memory.manager import memory_manager

@pytest.mark.anyio
async def test_memory_api_lifecycle():
    """Verify that all memory system endpoints function correctly under FastAPI."""
    transport = httpx.ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Initialize Memory Manager
        await memory_manager.initialize()

        # 2. Add some test memories
        await memory_manager.remember_concept(
            concept_name="Transformer",
            definition="A self-attention based neural network model.",
            confidence=0.5
        )
        await memory_manager.remember_concept(
            concept_name="Self-Attention Mechanism",
            definition="An attention mechanism relating different positions of a single sequence.",
            confidence=0.6
        )

        # 3. Test stats endpoint
        response = await client.get("/api/memory/stats")
        assert response.status_code == 200
        stats = response.json()
        assert "total_memories" in stats
        assert "concept_memories" in stats
        assert "average_confidence" in stats
        assert "weak_concepts" in stats

        # 4. Test concept understanding endpoint
        response = await client.post("/api/memory/concepts/Transformer/understand")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"

        # 5. Test profile endpoint
        response = await client.get("/api/memory/profile")
        assert response.status_code == 200
        profile = response.json()
        assert "weak_concepts" in profile
        assert "strong_concepts" in profile
        assert "average_confidence" in profile

        # 6. Test reflection endpoint
        response = await client.post("/api/memory/reflect")
        assert response.status_code == 200
        reflect = response.json()
        assert "status" in reflect
        assert "merges" in reflect
        assert "prerequisites" in reflect
