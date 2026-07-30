"""Pass-1 Agent — The Skim: Quick paper assessment."""

import json
import logging

from langchain_core.messages import SystemMessage, HumanMessage

from app.models.paper import StructuredPaper
from app.models.agent_outputs import Pass1Output
from app.utils.llm_factory import get_llm
from app.utils.prompts import PASS1_SYSTEM, PASS1_USER
from app.memory.manager import memory_manager

logger = logging.getLogger(__name__)


async def run_pass1(paper: StructuredPaper, provider: str = "gemini") -> Pass1Output:
    """
    Run the Skim Agent on a paper.

    Reads only: Title, Abstract, Introduction, Conclusion.
    Determines whether the paper is worth reading in depth.

    Args:
        paper: The structured paper to analyze.
        provider: LLM provider to use.

    Returns:
        Pass1Output with problem, importance, findings, and recommendation.
    """
    logger.info(f"Running Pass-1 (Skim) on paper: {paper.id}")

    # Recall prior knowledge context about this paper's title or related topics
    recalled_memories = await memory_manager.recall_context(
        query=paper.title or "Research Topic",
        context_type="general"
    )
    context_str = "\n".join([str(m) for m in recalled_memories]) if recalled_memories else "No prior memories found."

    llm = get_llm(provider=provider, temperature=0.3, max_tokens=2048)

    # Prepare the prompt with paper content
    user_prompt = PASS1_USER.format(
        title=paper.title or "Untitled",
        abstract=paper.abstract or "No abstract available.",
        introduction=(paper.introduction or "No introduction available.")[:3000],
        conclusion=(paper.conclusion or "No conclusion available.")[:2000],
    )
    # Inject recalled background context to prevent duplicate explanations
    user_prompt += f"\n\nRecalled prior knowledge context:\n{context_str}"

    messages = [
        SystemMessage(content=PASS1_SYSTEM),
        HumanMessage(content=user_prompt),
    ]

    try:
        response = await llm.ainvoke(messages)
        result_text = response.content.strip()

        # Clean up markdown code blocks if present
        if result_text.startswith("```"):
            result_text = result_text.split("```")[1]
            if result_text.startswith("json"):
                result_text = result_text[4:]
            result_text = result_text.strip()

        result_data = json.loads(result_text)
        output = Pass1Output(**result_data)

        # Store paper relevance parameters as memory concepts/preferences
        try:
            await memory_manager.remember_concept(
                concept_name=f"Problem statement of {paper.title or 'Paper'}",
                definition=output.problem,
                confidence=float(output.relevance_score) / 100.0,
                source_paper_id=paper.id
            )
            await memory_manager.remember_preference("last_skimmed_paper", paper.id)
        except Exception as me:
            logger.warning(f"Failed to record skim output to memory: {me}")

        logger.info(
            f"Pass-1 complete for {paper.id}: "
            f"relevance={output.relevance_score}, recommended={output.recommended}"
        )
        return output

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse Pass-1 JSON output: {e}")
        # Return a basic output if parsing fails
        return Pass1Output(
            problem="Failed to parse LLM output",
            importance="Analysis could not be completed",
            main_contribution="Please retry the analysis",
            relevance_score=50,
            recommended=True,
            recommendation_rationale="Unable to assess — defaulting to continue reading",
        )
    except Exception as e:
        logger.error(f"Pass-1 failed for {paper.id}: {e}")
        raise
