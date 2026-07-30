"""Pass-2 Agent — The Core: Deep results and figure analysis."""

import json
import logging
import base64

from langchain_core.messages import SystemMessage, HumanMessage

from app.models.paper import StructuredPaper
from app.models.agent_outputs import Pass2Output, FigureAnalysis
from app.utils.llm_factory import get_llm, get_vision_llm
from app.utils.prompts import PASS2_SYSTEM, PASS2_USER, PASS2_FIGURE_ANALYSIS

logger = logging.getLogger(__name__)


async def run_pass2(paper: StructuredPaper, provider: str = "gemini") -> Pass2Output:
    """
    Run the Core Agent on a paper.

    Analyzes: Results section, Figures, Tables.
    This is the most important pass — understanding what the paper actually found.

    Args:
        paper: The structured paper to analyze.
        provider: LLM provider to use.

    Returns:
        Pass2Output with major results, figure analyses, and metrics.
    """
    logger.info(f"Running Pass-2 (Core) on paper: {paper.id}")

    llm = get_llm(provider=provider, temperature=0.3, max_tokens=4096)

    # Prepare table summaries
    tables_text = ""
    for table in paper.tables:
        headers = " | ".join(table.headers) if table.headers else "No headers"
        rows_preview = "\n".join(
            [" | ".join(row) for row in table.rows[:5]]
        )
        tables_text += f"\nTable {table.table_id} (page {table.page_number}):\n"
        tables_text += f"Headers: {headers}\n"
        tables_text += f"Data (first 5 rows):\n{rows_preview}\n"

    # Prepare figure captions
    figure_captions = ""
    for fig in paper.figures:
        figure_captions += f"\nFigure {fig.figure_id} (page {fig.page_number}): {fig.caption}\n"

    if not figure_captions:
        figure_captions = "No figure captions available."

    # Main text analysis
    user_prompt = PASS2_USER.format(
        title=paper.title or "Untitled",
        results=(paper.results or "No results section found.")[:5000],
        tables=tables_text or "No tables found.",
        figure_captions=figure_captions,
    )

    messages = [
        SystemMessage(content=PASS2_SYSTEM),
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
        output = Pass2Output(**result_data)

        # Analyze individual figures with vision model (if figures exist)
        if paper.figures:
            figure_analyses = await _analyze_figures(paper, provider)
            if figure_analyses:
                output.figure_analyses = figure_analyses

        logger.info(
            f"Pass-2 complete for {paper.id}: "
            f"{len(output.major_results)} results, "
            f"{len(output.figure_analyses)} figures analyzed"
        )
        return output

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse Pass-2 JSON output: {e}")
        return Pass2Output(
            major_results=["Failed to parse analysis output"],
            results_summary="Analysis could not be completed. Please retry.",
        )
    except Exception as e:
        logger.error(f"Pass-2 failed for {paper.id}: {e}")
        raise


async def _analyze_figures(
    paper: StructuredPaper,
    provider: str,
    max_figures: int = 5,
) -> list[FigureAnalysis]:
    """
    Analyze individual figures using a multimodal vision model.

    Args:
        paper: Paper with extracted figures.
        provider: LLM provider to use.
        max_figures: Maximum figures to analyze (to control costs).

    Returns:
        List of FigureAnalysis objects.
    """
    analyses = []

    # Limit to the largest/most important figures
    figures_to_analyze = sorted(
        paper.figures,
        key=lambda f: f.width * f.height,
        reverse=True,
    )[:max_figures]

    try:
        vision_llm = get_vision_llm(provider=provider)
    except Exception as e:
        logger.warning(f"Vision model not available: {e}")
        return analyses

    for fig in figures_to_analyze:
        try:
            if not fig.image_base64:
                continue

            prompt = PASS2_FIGURE_ANALYSIS.format(
                title=paper.title or "Untitled",
                caption=fig.caption or "No caption available",
            )

            # Build multimodal message
            message_content = [
                {"type": "text", "text": prompt},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/png;base64,{fig.image_base64}",
                    },
                },
            ]

            messages = [HumanMessage(content=message_content)]
            response = await vision_llm.ainvoke(messages)

            analyses.append(FigureAnalysis(
                figure_id=fig.figure_id,
                description=response.content,
                key_trend="",
                conclusion="",
                importance="medium",
            ))

        except Exception as e:
            logger.warning(f"Failed to analyze figure {fig.figure_id}: {e}")

    return analyses
