"""Output schemas for all analysis agents."""

from pydantic import BaseModel, Field
from typing import Optional, Union


# ──────────────────────────────────────────────
# Pass-1: Skim Agent Output
# ──────────────────────────────────────────────

class Pass1Output(BaseModel):
    """Output from the Skim Agent — quick paper assessment."""
    problem: str = Field(description="What problem does this paper address?")
    importance: str = Field(description="Why does this problem matter?")
    main_contribution: str = Field(description="What is the main contribution?")
    key_findings: list[str] = Field(
        default_factory=list,
        description="Key findings as bullet points"
    )
    relevance_score: int = Field(
        default=50,
        ge=0, le=100,
        description="How relevant is this paper? (0-100)"
    )
    recommended: bool = Field(
        default=True,
        description="Should the researcher continue reading?"
    )
    recommendation_rationale: str = Field(
        default="",
        description="Why the recommendation was made"
    )
    paper_type: str = Field(
        default="",
        description="Type of paper (empirical, theoretical, survey, etc.)"
    )


# ──────────────────────────────────────────────
# Pass-2: Core Agent Output
# ──────────────────────────────────────────────

class FigureAnalysis(BaseModel):
    """Analysis of a single figure."""
    figure_id: str
    description: str = Field(description="What the figure shows")
    key_trend: str = Field(default="", description="Main trend or pattern observed")
    conclusion: str = Field(default="", description="Conclusion to draw from this figure")
    importance: str = Field(default="medium", description="low/medium/high importance")


class TableAnalysis(BaseModel):
    """Analysis of a single table."""
    table_id: str
    description: str = Field(description="What the table presents")
    best_result: Optional[str] = Field(default="", description="Best model/approach from the table")
    key_metrics: dict[str, str] = Field(default_factory=dict, description="Key metric names to values")
    notable_findings: Union[str, list[str]] = Field(default="", description="Noteworthy findings from the table")


class Pass2Output(BaseModel):
    """Output from the Core Agent — deep results analysis."""
    major_results: list[str] = Field(
        default_factory=list,
        description="Major results and findings"
    )
    figure_analyses: list[FigureAnalysis] = Field(
        default_factory=list,
        description="Analysis of each figure"
    )
    table_analyses: list[TableAnalysis] = Field(
        default_factory=list,
        description="Analysis of each table"
    )
    best_model_or_approach: str = Field(
        default="",
        description="The best-performing model or approach"
    )
    dataset_details: str = Field(
        default="",
        description="Dataset characteristics and size"
    )
    key_metrics: dict[str, str] = Field(
        default_factory=dict,
        description="Key performance metrics"
    )
    confidence_assessment: str = Field(
        default="",
        description="Overall confidence in the results"
    )
    results_summary: str = Field(
        default="",
        description="Synthesized summary of all results"
    )


# ──────────────────────────────────────────────
# Pass-3: Deep Dive Agent Output
# ──────────────────────────────────────────────

class MethodStep(BaseModel):
    """A single step in the methodology."""
    step_number: int
    title: str
    description: str
    details: str = ""


class Pass3Output(BaseModel):
    """Output from the Deep Dive Agent — methodology understanding."""
    methodology_steps: list[MethodStep] = Field(
        default_factory=list,
        description="Step-by-step methodology breakdown"
    )
    assumptions: list[str] = Field(
        default_factory=list,
        description="Key assumptions made by the authors"
    )
    limitations_acknowledged: list[str] = Field(
        default_factory=list,
        description="Limitations the authors acknowledge"
    )
    novel_techniques: list[str] = Field(
        default_factory=list,
        description="Novel techniques introduced in this paper"
    )
    replication_guide: str = Field(
        default="",
        description="Step-by-step guide to replicate this study"
    )
    future_work_suggested: list[str] = Field(
        default_factory=list,
        description="Future work directions suggested by the authors"
    )
    technical_depth: str = Field(
        default="",
        description="Assessment of the paper's technical depth"
    )


# ──────────────────────────────────────────────
# Critique Agent Output
# ──────────────────────────────────────────────

class BiasAssessment(BaseModel):
    """Assessment of a specific type of bias."""
    bias_type: str = Field(description="Type of bias (selection, survivorship, etc.)")
    severity: str = Field(default="low", description="low/medium/high severity")
    description: str = Field(default="", description="How this bias manifests in the paper")
    mitigation: str = Field(default="", description="How the authors mitigated (if at all)")


class CritiqueOutput(BaseModel):
    """Output from the Critique Agent — peer review simulation."""
    strengths: list[str] = Field(
        default_factory=list,
        description="Paper's strengths"
    )
    weaknesses: list[str] = Field(
        default_factory=list,
        description="Paper's weaknesses"
    )
    potential_biases: list[BiasAssessment] = Field(
        default_factory=list,
        description="Identified potential biases"
    )
    statistical_concerns: list[str] = Field(
        default_factory=list,
        description="Statistical methodology concerns"
    )
    reproducibility_score: int = Field(
        default=5, ge=0, le=10,
        description="How reproducible is this work? (0-10)"
    )
    trust_score: float = Field(
        default=5.0, ge=0.0, le=10.0,
        description="Overall trust/quality score (0-10)"
    )
    overall_verdict: str = Field(
        default="",
        description="Overall critique verdict"
    )
    review_decision: str = Field(
        default="",
        description="Accept/Minor Revision/Major Revision/Reject"
    )


# ──────────────────────────────────────────────
# Explain Agent Output
# ──────────────────────────────────────────────

class ExplainOutput(BaseModel):
    """Output from the Explain Agent — multi-level explanation."""
    level: str = Field(description="Explanation level: eli5/highschool/undergrad/masters/phd/industry")
    explanation: str = Field(description="The explanation at the requested level")
    key_concepts: list[str] = Field(
        default_factory=list,
        description="Key concepts explained"
    )
    analogies: list[str] = Field(
        default_factory=list,
        description="Analogies used to explain concepts"
    )


# ──────────────────────────────────────────────
# Citation Agent Output
# ──────────────────────────────────────────────

class CitedPaper(BaseModel):
    """A paper in the citation network."""
    paper_id: str = ""
    title: str = ""
    authors: list[str] = Field(default_factory=list)
    year: Optional[int] = None
    citation_count: int = 0
    abstract: str = ""
    url: str = ""
    influence_score: float = 0.0


class CitationOutput(BaseModel):
    """Output from the Citation Agent — citation network."""
    references: list[CitedPaper] = Field(
        default_factory=list,
        description="Papers referenced by this work"
    )
    cited_by: list[CitedPaper] = Field(
        default_factory=list,
        description="Papers citing this work"
    )
    most_influential: list[CitedPaper] = Field(
        default_factory=list,
        description="Most influential related papers"
    )
    reading_order: list[str] = Field(
        default_factory=list,
        description="Suggested reading order"
    )
    citation_graph: dict = Field(
        default_factory=dict,
        description="Adjacency list for citation graph visualization"
    )


# ──────────────────────────────────────────────
# Research Gap Agent Output
# ──────────────────────────────────────────────

class Contradiction(BaseModel):
    """A contradiction found between papers."""
    paper_a: str
    paper_b: str
    topic: str
    description: str


class GapOutput(BaseModel):
    """Output from the Research Gap Agent — cross-paper analysis."""
    common_themes: list[str] = Field(
        default_factory=list,
        description="Themes common across analyzed papers"
    )
    unanswered_questions: list[str] = Field(
        default_factory=list,
        description="Questions not yet addressed in the literature"
    )
    contradictions: list[Contradiction] = Field(
        default_factory=list,
        description="Contradictions found between papers"
    )
    emerging_trends: list[str] = Field(
        default_factory=list,
        description="Emerging trends in the field"
    )
    research_opportunities: list[str] = Field(
        default_factory=list,
        description="Promising research opportunities identified"
    )
    synthesis: str = Field(
        default="",
        description="Overall synthesis across all analyzed papers"
    )
