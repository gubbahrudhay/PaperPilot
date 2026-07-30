import pytest
import httpx
from httpx import AsyncClient
from app.main import app


@pytest.mark.anyio
async def test_health_check():
    """Verify that the health check endpoint returns 200 and correct status."""
    transport = httpx.ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "providers" in data
