"""Mentor Service — Handles mentor-grounded chat and custom learning roadmaps."""

import logging
from typing import List, Dict, Any, Tuple
import uuid

from app.memory.manager import memory_manager
from app.utils.llm_factory import get_llm
from app.models.v1_models import RoadmapStep, LearningRoadmapResponse
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

logger = logging.getLogger(__name__)


class MentorService:
    """Service to handle Research Mentor operations grounded on Cognee's graph memory."""

    @staticmethod
    async def mentor_chat(message: str, history: List[Dict[str, str]], provider: str = "gemini") -> Tuple[str, List[str]]:
        """
        Chat with Research Mentor using context recalled from entire Cognee memory graph.
        """
        # Recall broad context from Cognee
        memories = await memory_manager.recall_context(query=message, context_type="general")
        context_str = "\n".join([str(m) for m in memories]) if memories else "No related graph memories found."

        system_prompt = (
            "You are a Research Mentor. You help the user understand complex academic concepts, "
            "synthesize papers, and guide their learning journey. You have access to their long-term "
            "knowledge memory graph. Answer questions clearly, providing explanations, analogies, and code if relevant. "
            "Base your answers on the recalled context below when appropriate.\n\n"
            f"=== Recalled Knowledge Graph Context ===\n{context_str}"
        )

        messages = [SystemMessage(content=system_prompt)]
        
        # Include history (up to last 10 messages)
        for msg in history[-10:]:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "user":
                messages.append(HumanMessage(content=content))
            else:
                messages.append(AIMessage(content=content))

        messages.append(HumanMessage(content=message))

        llm = get_llm(provider=provider, temperature=0.6, max_tokens=2048)
        response = await llm.ainvoke(messages)
        
        # Extract sources from graph memories
        sources = []
        for m in memories:
            if isinstance(m, dict) and "name" in m:
                sources.append(m["name"])
            elif hasattr(m, "name"):
                sources.append(m.name)
            else:
                sources.append(str(m)[:30])

        return response.content, list(set(sources))

    @staticmethod
    async def get_learning_roadmap() -> LearningRoadmapResponse:
        """
        Generate a learning roadmap based on user's weak and strong concepts.
        """
        stats = await memory_manager.get_memory_stats()
        weak = stats.get("weak_concepts", [])
        strong = stats.get("strong_concepts", [])

        steps = []
        
        # Add mastered topics first
        for i, concept in enumerate(strong[:5]):
            steps.append(
                RoadmapStep(
                    concept=concept,
                    description=f"You have already mastered this concept. Ready to build advanced relationships.",
                    status="mastered",
                    prerequisites=[]
                )
            )

        # Add weak/pending topics as active learning targets
        for i, concept in enumerate(weak[:5]):
            prereq = [strong[0]] if strong else []
            steps.append(
                RoadmapStep(
                    concept=concept,
                    description=f"Recommended focus topic. Requires review and understanding confirmation.",
                    status="pending",
                    prerequisites=prereq
                )
            )

        # Fallback if graph is empty
        if not steps:
            steps = [
                RoadmapStep(
                    concept="Introduction to Research Lens",
                    description="Upload your first research paper to populate your memory graph and generate a roadmap.",
                    status="in_progress",
                    prerequisites=[]
                )
            ]

        return LearningRoadmapResponse(
            roadmap_id=str(uuid.uuid4()),
            title="Personalized Research Learning Roadmap",
            steps=steps
        )

    @staticmethod
    async def get_weak_topics() -> List[str]:
        """Get list of weak topics (low confidence score)."""
        stats = await memory_manager.get_memory_stats()
        return stats.get("weak_concepts", [])

    @staticmethod
    async def get_strong_topics() -> List[str]:
        """Get list of mastered topics (high confidence score)."""
        stats = await memory_manager.get_memory_stats()
        return stats.get("strong_concepts", [])

    @staticmethod
    async def get_revision_suggestions() -> List[Dict[str, Any]]:
        """Get specific revision recommendations for topics needing reinforcement."""
        stats = await memory_manager.get_memory_stats()
        weak = stats.get("weak_concepts", [])
        
        suggestions = []
        for concept in weak:
            suggestions.append({
                "concept": concept,
                "reason": "Confidence level is below 0.6. Reinforce explanation or review related papers.",
                "suggestion": f"Click 'Explain Concept' for {concept} to review definitions, analogies, and equations."
            })

        if not suggestions:
            suggestions.append({
                "concept": "General Revision",
                "reason": "You have no outstanding weak topics! Keep uploading papers to expand your graph.",
                "suggestion": "Review your mastered concepts in the Knowledge Graph view."
            })
            
        return suggestions


mentor_service = MentorService()
