import pytest
import httpx
from httpx import AsyncClient
from app.main import app


@pytest.mark.anyio
async def test_v1_auth_endpoints():
    """Test v1 Auth endpoints."""
    transport = httpx.ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test GET /me
        response = await client.get("/api/v1/auth/me")
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "email" in data
        assert "name" in data
        
        # Test POST /login
        login_payload = {"email": "assistant@researchlens.org", "password": "password123"}
        response = await client.post("/api/v1/auth/login", json=login_payload)
        assert response.status_code == 200
        assert response.json()["id"] == data["id"]
        
        # Test POST /logout
        response = await client.post("/api/v1/auth/logout")
        assert response.status_code == 200
        assert response.json()["status"] == "success"


@pytest.mark.anyio
async def test_v1_user_profile():
    """Test v1 User profile endpoints."""
    transport = httpx.ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test GET /profile
        response = await client.get("/api/v1/users/profile")
        assert response.status_code == 200
        profile = response.json()
        assert "id" in profile
        
        # Test PUT /profile
        update_payload = {"email": "updated@researchlens.org", "name": "New Name", "password": "newpassword"}
        response = await client.put("/api/v1/users/profile", json=update_payload)
        assert response.status_code == 200
        updated = response.json()
        assert updated["name"] == "New Name"
        assert updated["email"] == "updated@researchlens.org"


@pytest.mark.anyio
async def test_v1_settings():
    """Test v1 Settings endpoints."""
    transport = httpx.ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test GET /settings
        response = await client.get("/api/v1/settings")
        assert response.status_code == 200
        settings = response.json()
        assert "theme" in settings
        assert "preferred_llm" in settings
        
        # Test PUT /settings
        update_payload = {"theme": "light", "preferred_llm": "openai"}
        response = await client.put("/api/v1/settings", json=update_payload)
        assert response.status_code == 200
        updated = response.json()
        assert updated["theme"] == "light"
        assert updated["preferred_llm"] == "openai"


@pytest.mark.anyio
async def test_v1_projects():
    """Test v1 Projects endpoints CRUD."""
    transport = httpx.ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Create Project
        create_payload = {"title": "Test Project", "description": "Testing projects API", "papers": []}
        response = await client.post("/api/v1/projects", json=create_payload)
        assert response.status_code == 201
        project = response.json()
        assert "project_id" in project
        assert project["title"] == "Test Project"
        
        project_id = project["project_id"]
        
        # Get Project
        response = await client.get(f"/api/v1/projects/{project_id}")
        assert response.status_code == 200
        assert response.json()["title"] == "Test Project"
        
        # List Projects
        response = await client.get("/api/v1/projects")
        assert response.status_code == 200
        projects_list = response.json()
        assert len(projects_list) >= 1
        
        # Delete Project
        response = await client.delete(f"/api/v1/projects/{project_id}")
        assert response.status_code == 200
        
        # Get Project (404)
        response = await client.get(f"/api/v1/projects/{project_id}")
        assert response.status_code == 404


@pytest.mark.anyio
async def test_v1_mentor_and_recommendations():
    """Test v1 Mentor and Recommendations endpoints."""
    transport = httpx.ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test Mentor weak/mastered/roadmap
        response = await client.get("/api/v1/mentor/weak-topics")
        assert response.status_code == 200
        
        response = await client.get("/api/v1/mentor/roadmap")
        assert response.status_code == 200
        roadmap = response.json()
        assert "steps" in roadmap
        
        # Test Recommendations
        response = await client.get("/api/v1/recommendations/papers")
        assert response.status_code == 200
        assert "recommendations" in response.json()


@pytest.mark.anyio
async def test_v1_timeline_and_jobs():
    """Test v1 Timeline and Jobs endpoints."""
    transport = httpx.ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test Timeline
        response = await client.get("/api/v1/timeline")
        assert response.status_code == 200
        
        # Test Jobs
        response = await client.get("/api/v1/jobs/test_job_123")
        assert response.status_code == 200
        job_data = response.json()
        assert job_data["job_id"] == "test_job_123"
        assert "status" in job_data
