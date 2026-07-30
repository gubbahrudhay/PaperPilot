"""Critique Agent — Simulates a peer reviewer."""

import json
import logging

from langchain_core.messages import SystemMessage, HumanMessage

from app.models.paper import StructuredPaper
from app.models.agent_outputs import CritiqueOutput
from app.utils.llm_factory import get_llm
from app.utils.prompts import CRITIQUE_SYSTEM, CRITIQUE_USER

logger = logging.getLogger(__name__)


async def run_critique(paper: StructuredPaper, provider: str = "gemini") -> CritiqueOutput:
    """
    Run the Critique Agent on a paper.

    Acts as a rigorous peer reviewer checking for biases, statistical
    concerns, reproducibility issues, and overall quality.

    Args:
        paper: The structured paper to critique.
        provider: LLM provider to use.

    Returns:
        CritiqueOutput with strengths, weaknesses, biases, and scores.
    """
    logger.info(f"Running Critique Agent on paper: {paper.id}")

    llm = get_llm(provider=provider, temperature=0.4, max_tokens=4096)

    user_prompt = CRITIQUE_USER.format(
        title=paper.title or "Untitled",
        abstract=(paper.abstract or "No abstract.")[:1000],
        methods=(paper.methods or "No methods section.")[:3000],
        results=(paper.results or "No results section.")[:3000],
        discussion=(paper.discussion or "No discussion section.")[:2000],
    )

    messages = [
        SystemMessage(content=CRITIQUE_SYSTEM),
        HumanMessage(content=user_prompt),
    ]

    try:
        response = await llm.ainvoke(messages)
        result_text = response.content.strip()

        # Clean up markdown code blocks
        if result_text.startswith("```"):
            result_text = result_text.split("```")[1]
            if result_text.startswith("json"):
                result_text = result_text[4:]
            result_text = result_text.strip()

        result_data = json.loads(result_text)
        output = CritiqueOutput(**result_data)

        logger.info(
            f"Critique complete for {paper.id}: "
            f"trust={output.trust_score}, decision={output.review_decision}"
        )
        return output

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse Critique JSON output: {e}")
        return CritiqueOutput(
            strengths=["Analysis could not be completed"],
            weaknesses=["Please retry the analysis"],
            overall_verdict="Unable to complete critique analysis.",
        )
    except Exception as e:
        logger.error(f"Critique failed for {paper.id}: {e}")
        raise
