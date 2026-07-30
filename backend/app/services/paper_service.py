"""Paper Service — Manages paper operations, state, background workflows, and memory links."""

import uuid
import logging
from typing import Optional, Dict, List
import httpx

from app.config import settings
from app.models.paper import StructuredPaper, PaperSummary
from app.agents.orchestrator import initial_graph, build_analysis_workflow
from app.tools.vector_store import delete_paper_collection
from app.memory.manager import memory_manager

logger = logging.getLogger(__name__)

# Database-backed paper store helpers
def serialize_state(state: dict) -> dict:
    import copy
    from pydantic import BaseModel
    from datetime import datetime
    if not state:
        return {}
    serialized = copy.deepcopy(state)
    for key, value in list(serialized.items()):
        if isinstance(value, datetime):
            serialized[key] = value.isoformat()
        elif isinstance(value, BaseModel):
            serialized[key] = value.model_dump(mode="json")
        elif isinstance(value, dict):
            for subkey, subval in list(value.items()):
                if isinstance(subval, datetime):
                    value[subkey] = subval.isoformat()
                elif isinstance(subval, BaseModel):
                    value[subkey] = subval.model_dump(mode="json")
    return serialized

def deserialize_state(state: dict) -> dict:
    if not state:
        return {}
    
    from app.models.paper import StructuredPaper
    from app.models.agent_outputs import (
        Pass1Output, Pass2Output, Pass3Output, CritiqueOutput, ExplainOutput, CitationOutput, GapOutput
    )
    
    if state.get("structured_paper") and isinstance(state["structured_paper"], dict):
        state["structured_paper"] = StructuredPaper.model_validate(state["structured_paper"])
        
    if state.get("pass1_output") and isinstance(state["pass1_output"], dict):
        state["pass1_output"] = Pass1Output.model_validate(state["pass1_output"])
        
    if state.get("pass2_output") and isinstance(state["pass2_output"], dict):
        state["pass2_output"] = Pass2Output.model_validate(state["pass2_output"])
        
    if state.get("pass3_output") and isinstance(state["pass3_output"], dict):
        state["pass3_output"] = Pass3Output.model_validate(state["pass3_output"])
        
    if state.get("critique_output") and isinstance(state["critique_output"], dict):
        state["critique_output"] = CritiqueOutput.model_validate(state["critique_output"])
        
    if state.get("explain_outputs") and isinstance(state["explain_outputs"], dict):
        for level, data in list(state["explain_outputs"].items()):
            if isinstance(data, dict):
                state["explain_outputs"][level] = ExplainOutput.model_validate(data)
                
    if state.get("citation_output") and isinstance(state["citation_output"], dict):
        state["citation_output"] = CitationOutput.model_validate(state["citation_output"])
        
    if state.get("gap_output") and isinstance(state["gap_output"], dict):
        state["gap_output"] = GapOutput.model_validate(state["gap_output"])
        
    return state


class PaperService:
    """Service to handle paper processing, analysis workflows, and memory integration."""

    @staticmethod
    def get_paper_state(paper_id: str) -> Optional[dict]:
        """Get the current state of a paper analysis from the database."""
        from app.database.postgres import SessionLocal
        from app.database.models import Paper
        db = SessionLocal()
        try:
            db_paper = db.query(Paper).filter(Paper.paper_id == paper_id).first()
            if db_paper and db_paper.state:
                return deserialize_state(db_paper.state)
            return None
        finally:
            db.close()

    @staticmethod
    def set_paper_state(paper_id: str, state: dict) -> None:
        """Update the state of a paper analysis in the database."""
        from app.database.postgres import SessionLocal
        from app.database.models import Paper
        db = SessionLocal()
        try:
            db_paper = db.query(Paper).filter(Paper.paper_id == paper_id).first()
            
            # Serialize the state
            serialized = serialize_state(state)
            
            # Extract metadata
            title = state.get("structured_paper").title if (state.get("structured_paper") and hasattr(state.get("structured_paper"), "title")) else state.get("filename", "Untitled")
            authors = state.get("structured_paper").authors if (state.get("structured_paper") and hasattr(state.get("structured_paper"), "authors")) else []
            relevance = state.get("pass1_output").relevance_score if (state.get("pass1_output") and hasattr(state.get("pass1_output"), "relevance_score")) else None
            status = state.get("status", "processing")
            pdf_path = state.get("file_path")
            
            if db_paper:
                db_paper.state = serialized
                db_paper.title = title
                db_paper.authors = authors
                db_paper.relevance_score = relevance
                db_paper.status = status
                db_paper.pdf_path = pdf_path
            else:
                db_paper = Paper(
                    paper_id=paper_id,
                    title=title,
                    authors=authors,
                    pdf_path=pdf_path,
                    status=status,
                    relevance_score=relevance,
                    state=serialized
                )
                db.add(db_paper)
            db.commit()
        finally:
            db.close()

    async def create_paper_from_upload(self, filename: str, content: bytes, provider: str) -> str:
        """Saves uploaded paper file and initializes state."""
        paper_id = str(uuid.uuid4())
        file_path = settings.papers_dir / f"{paper_id}.pdf"
        
        with open(file_path, "wb") as f:
            f.write(content)
            
        logger.info(f"PaperService: File saved for {paper_id}")
        
        state = self._initialize_state(paper_id, str(file_path), filename, provider)
        self.set_paper_state(paper_id, state)
        return paper_id

    async def create_paper_from_url(self, url: str, provider: str) -> str:
        """Downloads a paper PDF from arXiv or web URL and initializes state."""
        paper_id = str(uuid.uuid4())
        pdf_url = url
        
        if "arxiv.org/abs/" in url:
            pdf_url = url.replace("/abs/", "/pdf/") + ".pdf"

        async with httpx.AsyncClient(follow_redirects=True, timeout=60.0) as client:
            response = await client.get(pdf_url)
            response.raise_for_status()

        file_path = settings.papers_dir / f"{paper_id}.pdf"
        with open(file_path, "wb") as f:
            f.write(response.content)

        logger.info(f"PaperService: Downloaded {url} -> {paper_id}")
        
        filename = url.split("/")[-1] or "Downloaded PDF"
        state = self._initialize_state(paper_id, str(file_path), filename, provider, source_url=url)
        self.set_paper_state(paper_id, state)
        return paper_id

    def _initialize_state(self, paper_id: str, file_path: str, filename: str, provider: str, source_url: Optional[str] = None) -> dict:
        """Initialize structured state dictionary for a paper."""
        return {
            "paper_id": paper_id,
            "file_path": file_path,
            "source_url": source_url,
            "provider": provider,
            "structured_paper": None,
            "pass1_output": None,
            "pass2_output": None,
            "pass3_output": None,
            "critique_output": None,
            "explain_outputs": {},
            "citation_output": None,
            "status": "processing",
            "current_agent": "document_processing",
            "error": None,
            "filename": filename,
        }

    async def run_initial_workflow(self, paper_id: str, user_id: str = "default") -> None:
        """Run standard initial processing workflow (Document Extraction -> Pass 1 -> Pass 2)."""
        import os
        from app.database.postgres import current_user_id
        
        # Bind the user context for the background task thread
        token = current_user_id.set(user_id)
        user_dir = settings.cognee_persist_dir / user_id
        user_dir.mkdir(parents=True, exist_ok=True)
        os.environ["COGNEE_PERSIST_DIR"] = str(user_dir)
        try:
            from cognee.infrastructure.llm.config import get_llm_config
            from cognee.infrastructure.databases.vector.embeddings.config import get_embedding_config
            from cognee.infrastructure.databases.vector.config import get_vectordb_config
            get_llm_config.cache_clear()
            get_embedding_config.cache_clear()
            get_vectordb_config.cache_clear()
        except Exception:
            pass

        try:
            state = self.get_paper_state(paper_id)
            if not state:
                logger.error(f"PaperState not found for workflow run: {paper_id}")
                return

            result = await initial_graph.ainvoke(state)
            self.set_paper_state(paper_id, result)
            
            # --- Remember Paper in Cognee ---
            paper = result.get("structured_paper")
            if paper and isinstance(paper, StructuredPaper):
                await memory_manager.remember_paper(
                    paper_id=paper_id,
                    title=paper.title or state.get("filename", "Untitled"),
                    authors=paper.authors,
                    abstract=paper.abstract or "",
                )
            logger.info(f"PaperService: Initial workflow complete for {paper_id}")
        except Exception as e:
            logger.error(f"PaperService: Workflow failed for {paper_id}: {e}", exc_info=True)
            try:
                # Reload state in case it was modified inside standard workflow steps
                state = self.get_paper_state(paper_id) or {}
                state["status"] = "error"
                state["error"] = str(e)
                self.set_paper_state(paper_id, state)
            except Exception:
                pass
        finally:
            current_user_id.reset(token)

    async def run_on_demand_agent(self, paper_id: str, agent_name: str, options: Optional[dict] = None, user_id: str = "default") -> dict:
        """Trigger an on-demand agent run (e.g. Pass 3, Critique, Explain, Citations)."""
        import os
        from app.database.postgres import current_user_id
        
        # Bind the user context for the background task thread
        token = current_user_id.set(user_id)
        user_dir = settings.cognee_persist_dir / user_id
        user_dir.mkdir(parents=True, exist_ok=True)
        os.environ["COGNEE_PERSIST_DIR"] = str(user_dir)
        try:
            from cognee.infrastructure.llm.config import get_llm_config
            from cognee.infrastructure.databases.vector.embeddings.config import get_embedding_config
            from cognee.infrastructure.databases.vector.config import get_vectordb_config
            get_llm_config.cache_clear()
            get_embedding_config.cache_clear()
            get_vectordb_config.cache_clear()
        except Exception:
            pass

        try:
            state = self.get_paper_state(paper_id)
            if not state:
                raise ValueError(f"Paper {paper_id} not found.")

            # Ensure correct params/levels are mapped
            options = options or {}
            if agent_name == "explain":
                state["explain_level"] = options.get("explain_level", "undergraduate")

            logger.info(f"PaperService: Launching on-demand workflow {agent_name} for {paper_id}")
            
            # Compile and run the selected branch workflow
            graph = build_analysis_workflow(agent_name).compile()
            updated_state = await graph.ainvoke(state)
            self.set_paper_state(paper_id, updated_state)

            # Store any newly generated outcomes in Cognee
            if agent_name == "explain":
                level = state["explain_level"]
                expl = updated_state.get("explain_outputs", {}).get(level)
                if expl:
                    for concept in expl.key_concepts:
                        await memory_manager.remember_explanation(
                            concept=concept,
                            explanation=expl.explanation,
                            audience_level=level
                        )

            return updated_state
        finally:
            current_user_id.reset(token)


    async def list_papers(self) -> List[PaperSummary]:
        """List all papers currently in the database."""
        from app.database.postgres import SessionLocal
        from app.database.models import Paper
        db = SessionLocal()
        summaries = []
        try:
            db_papers = db.query(Paper).all()
            for db_paper in db_papers:
                state = deserialize_state(db_paper.state or {})
                paper = state.get("structured_paper")
                pass1 = state.get("pass1_output")
                
                summary = PaperSummary(
                    id=db_paper.paper_id,
                    title=db_paper.title or state.get("filename", "Untitled"),
                    authors=db_paper.authors or [],
                    abstract_preview=(paper.abstract[:200] + "...") if (paper and hasattr(paper, "abstract") and paper.abstract) else "",
                    status=db_paper.status or "processing",
                    has_pass1=pass1 is not None,
                    has_pass2=state.get("pass2_output") is not None,
                    has_pass3=state.get("pass3_output") is not None,
                    has_critique=state.get("critique_output") is not None,
                    has_citations=state.get("citation_output") is not None,
                    relevance_score=db_paper.relevance_score,
                )
                summaries.append(summary)
            return summaries
        finally:
            db.close()

    async def run_gap_analysis(self, paper_ids: List[str], provider: str, user_id: str = "default") -> None:
        """Runs gap analysis across selected paper IDs."""
        import os
        from app.database.postgres import current_user_id
        
        # Bind the user context for the background task thread
        token = current_user_id.set(user_id)
        user_dir = settings.cognee_persist_dir / user_id
        user_dir.mkdir(parents=True, exist_ok=True)
        os.environ["COGNEE_PERSIST_DIR"] = str(user_dir)
        try:
            from cognee.infrastructure.llm.config import get_llm_config
            from cognee.infrastructure.databases.vector.embeddings.config import get_embedding_config
            from cognee.infrastructure.databases.vector.config import get_vectordb_config
            get_llm_config.cache_clear()
            get_embedding_config.cache_clear()
            get_vectordb_config.cache_clear()
        except Exception:
            pass

        try:
            # Collect paper data
            papers_data = []
            for pid in paper_ids:
                state = self.get_paper_state(pid)
                if not state:
                    logger.error(f"Paper {pid} not found for gap analysis.")
                    continue

                paper = state.get("structured_paper")
                pass1 = state.get("pass1_output")

                paper_info = {
                    "title": paper.title if isinstance(paper, StructuredPaper) else "Untitled",
                    "abstract": paper.abstract if isinstance(paper, StructuredPaper) else "",
                }
                if pass1:
                    paper_info["pass1"] = pass1.model_dump() if hasattr(pass1, "model_dump") else pass1

                papers_data.append(paper_info)

            if len(papers_data) < 2:
                logger.error("At least 2 valid papers required for gap analysis.")
                return

            from app.agents.gap_agent import run_gap_analysis as execute_gap_agent
            result = await execute_gap_agent(papers_data, provider=provider)

            # Store result in all papers
            for pid in paper_ids:
                state = self.get_paper_state(pid)
                if state:
                    state["gap_output"] = result
                    self.set_paper_state(pid, state)

            logger.info(f"PaperService: Gap analysis complete across {len(paper_ids)} papers")
        except Exception as e:
            logger.error(f"PaperService: Gap analysis failed: {e}", exc_info=True)
        finally:
            current_user_id.reset(token)

    async def delete_paper(self, paper_id: str) -> bool:
        """Delete a paper's files, collections, and Cognee memories."""
        from app.database.postgres import SessionLocal
        from app.database.models import Paper
        db = SessionLocal()
        try:
            db_paper = db.query(Paper).filter(Paper.paper_id == paper_id).first()
            if not db_paper:
                return False

            # 1. Delete PDF file
            pdf_path = settings.papers_dir / f"{paper_id}.pdf"
            if pdf_path.exists():
                pdf_path.unlink()

            # 2. Delete ChromaDB vector collection
            delete_paper_collection(paper_id)

            # 3. Request Cognee to forget paper memories
            await memory_manager.forget_paper(paper_id)

            # 4. Remove from DB
            db.delete(db_paper)
            db.commit()
            return True
        finally:
            db.close()


# Singleton instance
paper_service = PaperService()
