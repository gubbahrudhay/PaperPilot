"""Pass-3 Agent — Deep Dive: Methodology understanding."""

import json
import logging

from langchain_core.messages import SystemMessage, HumanMessage

from app.models.paper import StructuredPaper
from app.models.agent_outputs import Pass3Output
from app.utils.llm_factory import get_llm
from app.utils.prompts import PASS3_SYSTEM, PASS3_USER

logger = logging.getLogger(__name__)


async def run_pass3(paper: StructuredPaper, provider: str = "gemini") -> Pass3Output:
    """
    Run the Deep Dive Agent on a paper.

    Reads: Methods, Discussion, and full text for context.
    Goal: Understand methodology well enough to replicate.

    Args:
        paper: The structured paper to analyze.
        provider: LLM provider to use.

    Returns:
        Pass3Output with methodology steps, assumptions, and replication guide.
    """
    logger.info(f"Running Pass-3 (Deep Dive) on paper: {paper.id}")

    llm = get_llm(provider=provider, temperature=0.3, max_tokens=4096)

    # Truncate raw text to fit context window
    raw_text_truncated = (paper.raw_text or "")[:6000]

    user_prompt = PASS3_USER.format(
        title=paper.title or "Untitled",
        methods=(paper.methods or "No methods section found.")[:4000],
        discussion=(paper.discussion or "No discussion section found.")[:3000],
        raw_text_truncated=raw_text_truncated,
    )

    messages = [
        SystemMessage(content=PASS3_SYSTEM),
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
        output = Pass3Output(**result_data)

        logger.info(
            f"Pass-3 complete for {paper.id}: "
            f"{len(output.methodology_steps)} steps, "
            f"{len(output.novel_techniques)} novel techniques"
        )
        return output

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse Pass-3 JSON output: {e}")
        return Pass3Output(
            replication_guide="Failed to parse analysis output. Please retry.",
            technical_depth="Unable to assess",
        )
    except Exception as e:
        logger.error(f"Pass-3 failed for {paper.id}: {e}")
        raise
