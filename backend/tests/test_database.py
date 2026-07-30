import pytest
from app.database.postgres import init_db, SessionLocal
from app.database.models import Paper
from app.services.paper_service import paper_service
from app.models.paper import StructuredPaper, PaperMetadata
from app.models.agent_outputs import Pass1Output

def test_database_initialization():
    """Verify tables can be initialized successfully."""
    try:
        init_db()
        assert True
    except Exception as e:
        pytest.fail(f"Failed to initialize database: {e}")

@pytest.mark.anyio
async def test_paper_state_persistence():
    """Verify that paper state can be set, loaded, and deleted with correct deserialization."""
    init_db()
    
    # Create mock paper and pass1 outputs
    mock_paper_id = "test-paper-persistence-id"
    mock_structured_paper = StructuredPaper(
        id=mock_paper_id,
        title="Test Database Persistence Paper",
        authors=["Author One", "Author Two"],
        abstract="This is a test abstract.",
        metadata=PaperMetadata(year=2026, doi="10.1234/test")
    )
    mock_pass1 = Pass1Output(
        problem="Test problem definition",
        importance="This problem matters significantly.",
        main_contribution="Proposes a persistent operational database layer.",
        relevance_score=85
    )
    
    mock_state = {
        "paper_id": mock_paper_id,
        "file_path": "/mock/path/test.pdf",
        "structured_paper": mock_structured_paper,
        "pass1_output": mock_pass1,
        "status": "completed",
        "filename": "test.pdf"
    }

    # 1. Save state
    paper_service.set_paper_state(mock_paper_id, mock_state)
    
    # Verify in DB directly
    db = SessionLocal()
    try:
        db_paper = db.query(Paper).filter(Paper.paper_id == mock_paper_id).first()
        assert db_paper is not None
        assert db_paper.title == "Test Database Persistence Paper"
        assert db_paper.relevance_score == 85
        assert db_paper.status == "completed"
    finally:
        db.close()

    # 2. Get state
    retrieved_state = paper_service.get_paper_state(mock_paper_id)
    assert retrieved_state is not None
    assert retrieved_state["paper_id"] == mock_paper_id
    assert isinstance(retrieved_state["structured_paper"], StructuredPaper)
    assert retrieved_state["structured_paper"].title == "Test Database Persistence Paper"
    assert isinstance(retrieved_state["pass1_output"], Pass1Output)
    assert retrieved_state["pass1_output"].relevance_score == 85

    # 3. List papers
    summaries = await paper_service.list_papers()
    target = next((s for s in summaries if s.id == mock_paper_id), None)
    assert target is not None
    assert target.title == "Test Database Persistence Paper"
    assert target.has_pass1 is True

    # 4. Delete paper
    deleted = await paper_service.delete_paper(mock_paper_id)
    assert deleted is True

    # Verify gone
    retrieved_after_delete = paper_service.get_paper_state(mock_paper_id)
    assert retrieved_after_delete is None
