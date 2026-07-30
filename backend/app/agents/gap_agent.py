"""Research Gap Agent — Cross-paper analysis to find gaps and opportunities."""

import json
import logging

from langchain_core.messages import SystemMessage, HumanMessage

from app.models.agent_outputs import GapOutput, Pass1Output
from app.utils.llm_factory import get_llm
from app.utils.prompts import GAP_SYSTEM, GAP_USER

logger = logging.getLogger(__name__)


async def run_gap_analysis(
    papers_data: list[dict],
    provider: str = "gemini",
) -> GapOutput:
    """
    Run the Research Gap Agent across multiple papers.

    Analyzes multiple papers to identify:
    - Common themes
    - Unanswered questions
    - Contradictions between papers
    - Emerging trends
    - Research opportunities

    Args:
        papers_data: List of dicts with paper title, abstract, and Pass-1 output.
        provider: LLM provider to use.

    Returns:
        GapOutput with cross-paper analysis.
    """
    logger.info(f"Running Research Gap Agent on {len(papers_data)} papers")

    llm = get_llm(provider=provider, temperature=0.4, max_tokens=4096)

    # Build papers summary for the prompt
    papers_summary = ""
    for i, pd in enumerate(papers_data, 1):
        papers_summary += f"\n--- Paper {i}: {pd.get('title', 'Untitled')} ---\n"
        papers_summary += f"Abstract: {pd.get('abstract', 'N/A')[:500]}\n"

        pass1 = pd.get("pass1")
        if pass1:
            papers_summary += f"Problem: {pass1.get('problem', 'N/A')}\n"
            papers_summary += f"Contribution: {pass1.get('main_contribution', 'N/A')}\n"
            findings = pass1.get("key_findings", [])
            if findings:
                papers_summary += f"Findings: {'; '.join(findings[:3])}\n"

    user_prompt = GAP_USER.format(papers_summary=papers_summary)

    messages = [
        SystemMessage(content=GAP_SYSTEM),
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
        output = GapOutput(**result_data)

        logger.info(
            f"Gap analysis complete: "
            f"{len(output.research_opportunities)} opportunities, "
            f"{len(output.contradictions)} contradictions"
        )
        return output

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse Gap Analysis JSON output: {e}")
        return GapOutput(
            synthesis="Failed to parse analysis output. Please retry.",
        )
    except Exception as e:
        logger.error(f"Gap analysis failed: {e}")
        raise
