"""Pydantic data models for structured paper representation."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PaperMetadata(BaseModel):
    """Metadata extracted from a paper."""
    doi: Optional[str] = None
    journal: Optional[str] = None
    year: Optional[int] = None
    arxiv_id: Optional[str] = None
    url: Optional[str] = None
    keywords: list[str] = Field(default_factory=list)
    num_pages: int = 0


class Figure(BaseModel):
    """An extracted figure from a paper."""
    figure_id: str
    page_number: int
    caption: str = ""
    image_base64: str = ""
    image_path: str = ""
    width: int = 0
    height: int = 0


class Table(BaseModel):
    """An extracted table from a paper."""
    table_id: str
    page_number: int
    caption: str = ""
    headers: list[str] = Field(default_factory=list)
    rows: list[list[str]] = Field(default_factory=list)
    raw_text: str = ""


class StructuredPaper(BaseModel):
    """Fully structured representation of a research paper."""
    id: str
    title: str = ""
    authors: list[str] = Field(default_factory=list)
    abstract: str = ""
    introduction: str = ""
    methods: str = ""
    results: str = ""
    discussion: str = ""
    conclusion: str = ""
    references: list[str] = Field(default_factory=list)
    figures: list[Figure] = Field(default_factory=list)
    tables: list[Table] = Field(default_factory=list)
    raw_text: str = ""
    metadata: PaperMetadata = Field(default_factory=PaperMetadata)
    created_at: datetime = Field(default_factory=datetime.now)
    filename: str = ""
    file_path: str = ""


class PaperSummary(BaseModel):
    """Lightweight paper summary for library listings."""
    id: str
    title: str
    authors: list[str] = Field(default_factory=list)
    abstract_preview: str = ""
    created_at: datetime = Field(default_factory=datetime.now)
    status: str = "processing"
    has_pass1: bool = False
    has_pass2: bool = False
    has_pass3: bool = False
    has_critique: bool = False
    has_citations: bool = False
    relevance_score: Optional[int] = None
