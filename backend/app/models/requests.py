"""API request and response models."""

from pydantic import BaseModel, Field
from typing import Optional
from app.models.paper import StructuredPaper, PaperSummary
from app.models.agent_outputs import (
    Pass1Output, Pass2Output, Pass3Output,
    CritiqueOutput, ExplainOutput, CitationOutput, GapOutput
)


# ──────────────────────────────────────────────
# Paper Upload
# ──────────────────────────────────────────────

class PaperUploadResponse(BaseModel):
    """Response after uploading a paper."""
    paper_id: str
    status: str = "processing"
    message: str = "Paper uploaded successfully. Processing started."


class PaperURLRequest(BaseModel):
    """Request to process a paper from URL."""
    url: str = Field(description="arXiv URL, DOI, or direct PDF link")
    provider: str = Field(default="gemini", description="LLM provider: gemini or openai")


# ──────────────────────────────────────────────
# Analysis Requests
# ──────────────────────────────────────────────

class AnalysisRequest(BaseModel):
    """Request to run a specific agent on a paper."""
    agent: str = Field(description="Agent to run: pass1, pass2, pass3, critique, explain, citations")
    provider: str = Field(default="gemini", description="LLM provider to use")
    params: dict = Field(default_factory=dict, description="Additional parameters (e.g., level for explain)")


class GapAnalysisRequest(BaseModel):
    """Request to run gap analysis across multiple papers."""
    paper_ids: list[str] = Field(description="List of paper IDs to analyze")
    provider: str = Field(default="gemini", description="LLM provider to use")


# ──────────────────────────────────────────────
# Chat
# ──────────────────────────────────────────────

class ChatMessage(BaseModel):
    """A single chat message."""
    role: str = Field(description="user or assistant")
    content: str = Field(description="Message content")


class ChatRequest(BaseModel):
    """Request to chat with a paper."""
    message: str = Field(description="User message")
    provider: str = Field(default="gemini", description="LLM provider to use")
    history: list[ChatMessage] = Field(default_factory=list, description="Chat history")


class ChatResponse(BaseModel):
    """Response from the chat agent."""
    response: str
    sources: list[str] = Field(default_factory=list, description="Relevant sections cited")


# ──────────────────────────────────────────────
# Full Paper Response
# ──────────────────────────────────────────────

class PaperFullResponse(BaseModel):
    """Complete paper data including all analysis results."""
    paper: StructuredPaper
    pass1: Optional[Pass1Output] = None
    pass2: Optional[Pass2Output] = None
    pass3: Optional[Pass3Output] = None
    critique: Optional[CritiqueOutput] = None
    explain: dict[str, ExplainOutput] = Field(default_factory=dict)
    citations: Optional[CitationOutput] = None
    gap: Optional[GapOutput] = None
    status: str = "processing"
    current_agent: Optional[str] = None


# ──────────────────────────────────────────────
# Library
# ──────────────────────────────────────────────

class PaperLibraryResponse(BaseModel):
    """Response for the paper library page."""
    papers: list[PaperSummary] = Field(default_factory=list)
    total: int = 0
