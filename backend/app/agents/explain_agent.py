"""Explain Agent — Multi-level paper explanation."""

import json
import logging

from langchain_core.messages import SystemMessage, HumanMessage

from app.models.paper import StructuredPaper
from app.models.agent_outputs import Pass1Output, Pass2Output, ExplainOutput
from app.utils.llm_factory import get_llm
from app.utils.prompts import EXPLAIN_SYSTEM, EXPLAIN_USER
from app.memory.manager import memory_manager

logger = logging.getLogger(__name__)

VALID_LEVELS = ["eli5", "highschool", "undergraduate", "masters", "phd", "industry"]


async def run_explain(
    paper: StructuredPaper,
    level: str = "undergraduate",
    pass1: Pass1Output = None,
    pass2: Pass2Output = None,
    provider: str = "gemini",
) -> ExplainOutput:
    """
    Run the Explain Agent to re-explain a paper at a specific comprehension level.

    Args:
        paper: The structured paper.
        level: Comprehension level (eli5, highschool, undergraduate, masters, phd, industry).
        pass1: Optional Pass-1 output for context.
        pass2: Optional Pass-2 output for context.
        provider: LLM provider to use.

    Returns:
        ExplainOutput with the explanation at the requested level.
    """
    if level not in VALID_LEVELS:
        level = "undergraduate"

    logger.info(f"Running Explain Agent on paper {paper.id} at level: {level}")

    # Recall user's prior knowledge about concepts related to this paper
    recalled_knowledge = await memory_manager.recall_context(
        query=f"Concepts and mastery for {paper.title or 'Paper'}",
        context_type="user_profile"
    )
    knowledge_context_str = "\n".join([str(m) for m in recalled_knowledge]) if recalled_knowledge else "No prior concept mastery logged."

    llm = get_llm(provider=provider, temperature=0.5, max_tokens=3000)

    # Build context from previous agent outputs
    problem = pass1.problem if pass1 else "Not yet analyzed"
    main_contribution = pass1.main_contribution if pass1 else "Not yet analyzed"
    key_findings = ", ".join(pass1.key_findings) if pass1 and pass1.key_findings else "Not yet analyzed"
    results_summary = pass2.results_summary if pass2 else "Not yet analyzed"

    user_prompt = EXPLAIN_USER.format(
        level=level,
        title=paper.title or "Untitled",
        problem=problem,
        main_contribution=main_contribution,
        key_findings=key_findings,
        results_summary=results_summary,
        methods=(paper.methods or "Not available")[:2000],
    )
    # Inject personalization parameters from Cognee
    user_prompt += f"\n\nRecalled user's prior mastery context to customize explanations:\n{knowledge_context_str}"

    messages = [
        SystemMessage(content=EXPLAIN_SYSTEM),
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
        output = ExplainOutput(**result_data)

        # Store generated explanation in memory for future recall personalization
        try:
            for concept in output.key_concepts:
                await memory_manager.remember_explanation(
                    concept=concept,
                    explanation=output.explanation,
                    audience_level=level
                )
        except Exception as me:
            logger.warning(f"Failed to record concept explanations: {me}")

        logger.info(f"Explain complete for {paper.id} at level {level}")
        return output

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse Explain JSON output: {e}")
        return ExplainOutput(
            level=level,
            explanation="Failed to generate explanation. Please retry.",
        )
    except Exception as e:
        logger.error(f"Explain failed for {paper.id}: {e}")
        raise
