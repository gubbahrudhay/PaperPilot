"""LangGraph Orchestrator — connects all agents into a stateful workflow.

This is the brain of the system. It defines the Three-Pass workflow as a
LangGraph StateGraph with conditional routing based on relevance scores
and user choices.
"""

import logging
from typing import Optional, Annotated

from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage

from app.models.paper import StructuredPaper
from app.models.agent_outputs import (
    Pass1Output, Pass2Output, Pass3Output,
    CritiqueOutput, ExplainOutput, CitationOutput, GapOutput,
)
from app.agents.document_agent import process_document
from app.agents.pass1_agent import run_pass1
from app.agents.pass2_agent import run_pass2
from app.agents.pass3_agent import run_pass3
from app.agents.critique_agent import run_critique
from app.agents.explain_agent import run_explain
from app.agents.citation_agent import run_citation_analysis

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────
# State Schema
# ──────────────────────────────────────────────

class ResearchState(dict):
    """
    State object for the LangGraph research workflow.

    Keys:
        paper_id: str
        file_path: str
        source_url: str | None
        provider: str
        structured_paper: StructuredPaper | None
        pass1_output: Pass1Output | None
        pass2_output: Pass2Output | None
        pass3_output: Pass3Output | None
        critique_output: CritiqueOutput | None
        explain_outputs: dict[str, ExplainOutput]
        citation_output: CitationOutput | None
        user_choice: str
        status: str
        current_agent: str
        error: str | None
    """
    pass


# ──────────────────────────────────────────────
# Node Functions
# ──────────────────────────────────────────────

async def document_processing_node(state: dict) -> dict:
    """Process the uploaded PDF into a structured paper."""
    try:
        state["current_agent"] = "document_processing"
        state["status"] = "processing"

        paper = await process_document(
            file_path=state["file_path"],
            paper_id=state["paper_id"],
            source_url=state.get("source_url"),
        )
        state["structured_paper"] = paper
        return state

    except Exception as e:
        logger.error(f"Document processing failed: {e}")
        state["error"] = str(e)
        state["status"] = "error"
        return state


async def pass1_node(state: dict) -> dict:
    """Run the Skim Agent (Pass-1)."""
    try:
        state["current_agent"] = "pass1"
        paper = state["structured_paper"]

        output = await run_pass1(paper, provider=state.get("provider", "gemini"))
        state["pass1_output"] = output
        return state

    except Exception as e:
        logger.error(f"Pass-1 failed: {e}")
        state["error"] = str(e)
        state["status"] = "error"
        return state


async def pass2_node(state: dict) -> dict:
    """Run the Core Agent (Pass-2)."""
    try:
        state["current_agent"] = "pass2"
        paper = state["structured_paper"]

        output = await run_pass2(paper, provider=state.get("provider", "gemini"))
        state["pass2_output"] = output
        return state

    except Exception as e:
        logger.error(f"Pass-2 failed: {e}")
        state["error"] = str(e)
        state["status"] = "error"
        return state


async def pass3_node(state: dict) -> dict:
    """Run the Deep Dive Agent (Pass-3)."""
    try:
        state["current_agent"] = "pass3"
        paper = state["structured_paper"]

        output = await run_pass3(paper, provider=state.get("provider", "gemini"))
        state["pass3_output"] = output
        return state

    except Exception as e:
        logger.error(f"Pass-3 failed: {e}")
        state["error"] = str(e)
        state["status"] = "error"
        return state


async def critique_node(state: dict) -> dict:
    """Run the Critique Agent."""
    try:
        state["current_agent"] = "critique"
        paper = state["structured_paper"]

        output = await run_critique(paper, provider=state.get("provider", "gemini"))
        state["critique_output"] = output
        return state

    except Exception as e:
        logger.error(f"Critique failed: {e}")
        state["error"] = str(e)
        state["status"] = "error"
        return state


async def explain_node(state: dict) -> dict:
    """Run the Explain Agent at the requested level."""
    try:
        state["current_agent"] = "explain"
        paper = state["structured_paper"]
        level = state.get("explain_level", "undergraduate")

        output = await run_explain(
            paper,
            level=level,
            pass1=state.get("pass1_output"),
            pass2=state.get("pass2_output"),
            provider=state.get("provider", "gemini"),
        )

        if "explain_outputs" not in state:
            state["explain_outputs"] = {}
        state["explain_outputs"][level] = output
        return state

    except Exception as e:
        logger.error(f"Explain failed: {e}")
        state["error"] = str(e)
        state["status"] = "error"
        return state


async def citation_node(state: dict) -> dict:
    """Run the Citation Agent."""
    try:
        state["current_agent"] = "citations"
        paper = state["structured_paper"]

        output = await run_citation_analysis(paper)
        state["citation_output"] = output
        return state

    except Exception as e:
        logger.error(f"Citation analysis failed: {e}")
        state["error"] = str(e)
        state["status"] = "error"
        return state


async def complete_node(state: dict) -> dict:
    """Mark the analysis as complete."""
    state["status"] = "complete"
    state["current_agent"] = None
    return state


# ──────────────────────────────────────────────
# Router Functions
# ──────────────────────────────────────────────

def relevance_router(state: dict) -> str:
    """Route based on Pass-1 relevance score."""
    # If there was an error, end
    if state.get("error"):
        return "complete"

    pass1 = state.get("pass1_output")
    if pass1 and isinstance(pass1, Pass1Output):
        if pass1.relevance_score < 40 and not pass1.recommended:
            logger.info(f"Paper not recommended (score={pass1.relevance_score}). Skipping Pass-2.")
            return "complete"

    return "pass2"


def user_choice_router(state: dict) -> str:
    """Route based on user's choice after Pass-2."""
    if state.get("error"):
        return "complete"

    choice = state.get("user_choice", "complete")

    if choice == "deep_dive":
        return "pass3"
    elif choice == "critique":
        return "critique"
    elif choice == "explain":
        return "explain"
    elif choice == "citations":
        return "citations"
    elif choice == "all":
        return "pass3"
    else:
        return "complete"


# ──────────────────────────────────────────────
# Graph Builder
# ──────────────────────────────────────────────

def build_initial_workflow() -> StateGraph:
    """
    Build the initial processing workflow (Document → Pass-1 → Pass-2).

    This runs automatically when a paper is uploaded.
    """
    workflow = StateGraph(dict)

    # Add nodes
    workflow.add_node("document_processing", document_processing_node)
    workflow.add_node("pass1", pass1_node)
    workflow.add_node("pass2", pass2_node)
    workflow.add_node("complete", complete_node)

    # Add edges
    workflow.add_edge(START, "document_processing")
    workflow.add_edge("document_processing", "pass1")

    # Conditional: continue to Pass-2 only if paper is relevant
    workflow.add_conditional_edges(
        "pass1",
        relevance_router,
        {
            "pass2": "pass2",
            "complete": "complete",
        }
    )

    workflow.add_edge("pass2", "complete")

    return workflow


def build_analysis_workflow(agent_name: str) -> StateGraph:
    """
    Build a workflow for running a specific agent on-demand.

    Args:
        agent_name: Name of the agent to run (pass3, critique, explain, citations).

    Returns:
        Compiled StateGraph for the requested agent.
    """
    workflow = StateGraph(dict)

    node_map = {
        "pass2": ("pass2", pass2_node),
        "pass3": ("pass3", pass3_node),
        "critique": ("critique", critique_node),
        "explain": ("explain", explain_node),
        "citations": ("citations", citation_node),
    }

    if agent_name not in node_map:
        raise ValueError(f"Unknown agent: {agent_name}. Use one of: {list(node_map.keys())}")

    node_name, node_fn = node_map[agent_name]
    workflow.add_node(node_name, node_fn)
    workflow.add_node("complete", complete_node)

    workflow.add_edge(START, node_name)
    workflow.add_edge(node_name, "complete")

    return workflow


# Compile the initial workflow
initial_graph = build_initial_workflow().compile()
