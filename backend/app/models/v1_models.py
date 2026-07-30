"""Pydantic schemas for version 1 REST API models."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ──────────────────────────────────────────────
# Auth & User Profiles
# ──────────────────────────────────────────────

class UserRegisterRequest(BaseModel):
    email: str
    password: str
    name: Optional[str] = None


class UserLoginRequest(BaseModel):
    email: str
    password: str


class UserProfileResponse(BaseModel):
    id: str
    email: Optional[str] = None
    name: Optional[str] = None
    avatar: Optional[str] = None
    created_at: datetime
    updated_at: datetime


# ──────────────────────────────────────────────
# Reader & Notes / Highlights / Bookmarks
# ──────────────────────────────────────────────

class HighlightRequest(BaseModel):
    page: Optional[int] = None
    text: str
    color: Optional[str] = "yellow"
    note_id: Optional[str] = None


class HighlightResponse(BaseModel):
    highlight_id: str
    paper_id: str
    page: Optional[int] = None
    text: str
    color: Optional[str] = None
    note_id: Optional[str] = None


class BookmarkRequest(BaseModel):
    page: Optional[int] = None
    label: str


class BookmarkResponse(BaseModel):
    bookmark_id: str
    paper_id: str
    page: Optional[int] = None
    label: str


class NoteRequest(BaseModel):
    section_id: Optional[str] = None
    content: str
    markdown: Optional[str] = None


class NoteResponse(BaseModel):
    note_id: str
    user_id: Optional[str] = None
    paper_id: str
    section_id: Optional[str] = None
    content: str
    markdown: Optional[str] = None
    created_at: datetime


# ──────────────────────────────────────────────
# Concepts
# ──────────────────────────────────────────────

class ConceptExplainRequest(BaseModel):
    concept: str
    paper_id: Optional[str] = None
    context: Optional[str] = None
    level: Optional[str] = "undergraduate"


class ConceptExplainResponse(BaseModel):
    concept: str
    definition: str
    analogy: Optional[str] = None
    math: Optional[str] = None
    code: Optional[str] = None
    related_concepts: List[str] = Field(default_factory=list)
    confidence: float = 0.5


# ──────────────────────────────────────────────
# Projects
# ──────────────────────────────────────────────

class ProjectCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None
    papers: List[str] = Field(default_factory=list)


class ProjectResponse(BaseModel):
    project_id: str
    title: str
    description: Optional[str] = None
    papers: List[str] = Field(default_factory=list)
    created_at: datetime


# ──────────────────────────────────────────────
# Mentor & Roadmaps
# ──────────────────────────────────────────────

class MentorChatRequest(BaseModel):
    message: str
    history: List[Dict[str, str]] = Field(default_factory=list)
    provider: Optional[str] = "gemini"


class MentorChatResponse(BaseModel):
    response: str
    sources: List[str] = Field(default_factory=list)


class RoadmapStep(BaseModel):
    concept: str
    description: str
    status: str = "pending"  # pending, in_progress, mastered
    prerequisites: List[str] = Field(default_factory=list)


class LearningRoadmapResponse(BaseModel):
    roadmap_id: str
    title: str
    steps: List[RoadmapStep] = Field(default_factory=list)


# ──────────────────────────────────────────────
# Recommendations
# ──────────────────────────────────────────────

class RecommendationItem(BaseModel):
    type: str  # paper, author, dataset, book, course
    title: str
    subtitle: Optional[str] = None
    url: Optional[str] = None
    relevance_reason: Optional[str] = None


class RecommendationResponse(BaseModel):
    recommendations: List[RecommendationItem] = Field(default_factory=list)


# ──────────────────────────────────────────────
# Timeline & Analytics
# ──────────────────────────────────────────────

class TimelineEvent(BaseModel):
    event_id: str
    name: str
    event_type: str  # paper_read, concept_mastery, milestone
    date: datetime
    description: Optional[str] = None


class AnalyticsDashboardResponse(BaseModel):
    total_papers: int
    total_concepts: int
    mastered_concepts: int
    weak_concepts: int
    streak: int


class StreakResponse(BaseModel):
    current_streak: int
    longest_streak: int
    active_days: List[str] = Field(default_factory=list)


# ──────────────────────────────────────────────
# Settings
# ──────────────────────────────────────────────

class UserSettingsResponse(BaseModel):
    llm_provider: str = "ollama"
    default_model: str = ""
    theme: str = "dark"
    knowledge_graph_layout: str = "force-directed"
    auto_reflection: str = "daily"
    max_context: int = 4096
    auto_backup: str = "weekly"

class UserSettingsUpdateRequest(BaseModel):
    llm_provider: Optional[str] = None
    default_model: Optional[str] = None
    theme: Optional[str] = None
    knowledge_graph_layout: Optional[str] = None
    auto_reflection: Optional[str] = None
    max_context: Optional[int] = None
    auto_backup: Optional[str] = None



# ──────────────────────────────────────────────
# Background Jobs
# ──────────────────────────────────────────────

class JobStatusResponse(BaseModel):
    job_id: str
    status: str  # pending, processing, completed, failed
    progress: int = 0  # 0 to 100
    message: Optional[str] = None
    error: Optional[str] = None
