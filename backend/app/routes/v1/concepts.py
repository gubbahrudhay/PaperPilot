"""Concepts router for version 1 REST API."""

import logging
import json
from fastapi import APIRouter, HTTPException, Depends
from typing import Optional

from app.models.v1_models import ConceptExplainRequest, ConceptExplainResponse
from app.memory.manager import memory_manager
from app.utils.llm_factory import get_llm
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/concepts", tags=["v1 Concepts"])


@router.post("/explain", response_model=ConceptExplainResponse)
async def explain_concept(request: ConceptExplainRequest):
    """
    Explain a technical concept at a user-specified complexity level.
    Returns: definition, analogy, mathematical representations, and code example.
    """
    try:
        provider = "gemini" # Default provider
        
        system_prompt = (
            "You are a world-class academic mentor. Your goal is to explain the requested technical concept "
            f"clearly for an audience at the '{request.level}' level.\n"
            "Format the response strictly in JSON format matching the schema:\n"
            "{\n"
            "  \"concept\": \"name of concept\",\n"
            "  \"definition\": \"clear, easy-to-understand definition\",\n"
            "  \"analogy\": \"an intuitive analogy\",\n"
            "  \"math\": \"mathematical formulas or LaTeX block (if applicable, else null)\",\n"
            "  \"code\": \"code implementation block (if applicable, else null)\",\n"
            "  \"related_concepts\": [\"list of related concept strings\"],\n"
            "  \"confidence\": 0.8\n"
            "}"
        )
        
        context_str = f" Context: {request.context}" if request.context else ""
        user_prompt = f"Explain the concept: '{request.concept}' at audience level: '{request.level}'.{context_str}"
        
        llm = get_llm(provider=provider, temperature=0.3, max_tokens=1500)
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = await llm.ainvoke(messages)
        result_text = response.content.strip()
        
        if result_text.startswith("```json"):
            result_text = result_text[7:]
        if result_text.endswith("```"):
            result_text = result_text[:-3]
        result_text = result_text.strip()
        
        data = json.loads(result_text)
        
        # Save this explanation event to memory manager
        await memory_manager.remember_explanation(
            concept=data.get("concept", request.concept),
            explanation=data.get("definition", ""),
            audience_level=request.level
        )
        
        return ConceptExplainResponse(
            concept=data.get("concept", request.concept),
            definition=data.get("definition", ""),
            analogy=data.get("analogy"),
            math=data.get("math"),
            code=data.get("code"),
            related_concepts=data.get("related_concepts", []),
            confidence=data.get("confidence", 0.5)
        )
    except Exception as e:
        logger.error(f"Error explaining concept {request.concept}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to explain concept: {e}")


@router.post("/mastered")
async def mark_concept_mastered(concept_name: str):
    """Mark a concept as mastered to elevate its confidence in the graph."""
    success = await memory_manager.understand_concept(concept_name)
    if not success:
         raise HTTPException(status_code=500, detail="Failed to update concept mastery.")
    return {"status": "success", "message": f"Concept '{concept_name}' marked as mastered."}


@router.post("/confused")
async def mark_concept_confused(concept_name: str):
    """Mark a concept as confused to trigger need-reinforcement cycles."""
    success = await memory_manager.remember_concept(
        concept_name=concept_name,
        definition="User requested reinforcement for this concept",
        confidence=0.2
    )
    if not success:
         raise HTTPException(status_code=500, detail="Failed to mark concept as confused.")
    return {"status": "success", "message": f"Concept '{concept_name}' marked as confused."}


@router.post("/review")
async def review_concept(concept_name: str):
    """Log a concept review event to update learning history."""
    await memory_manager.remember_concept(
        concept_name=concept_name,
        definition="Reviewed concept by user",
        confidence=0.7
    )
    return {"status": "success", "message": f"Review logged for concept: {concept_name}"}
