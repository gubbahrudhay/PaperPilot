"""Chat Service — Manages RAG-grounded conversational assistant and memory linkages."""

import logging
from typing import List, Dict, Tuple
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from app.models.paper import StructuredPaper
from app.utils.llm_factory import get_llm
from app.utils.prompts import CHAT_SYSTEM, CHAT_USER
from app.database.chroma import query_paper
from app.services.paper_service import paper_service
from app.memory.manager import memory_manager

logger = logging.getLogger(__name__)


class ChatService:
    """Service layer managing conversational logic and context retrieval."""

    async def get_response(self, paper_id: str, message: str, history: List[Dict[str, str]], provider: str) -> Tuple[str, List[str]]:
        """
        Processes a chat request, runs RAG retrieval, invokes LLM, and logs memory event.
        Returns:
            Tuple of (response_text, source_sections_list)
        """
        state = paper_service.get_paper_state(paper_id)
        if not state:
            raise ValueError("Paper not found.")

        paper = state.get("structured_paper")
        if not paper:
            raise ValueError("Paper not yet processed.")

        title = paper.title if isinstance(paper, StructuredPaper) else "Untitled"

        # 1. Retrieve context chunks from vector DB
        relevant_chunks = query_paper(paper_id, message, n_results=5)
        context = "\n\n---\n\n".join([
            f"[{chunk['metadata'].get('section', 'unknown')}]: {chunk['text']}"
            for chunk in relevant_chunks
        ])

        if not context:
            if isinstance(paper, StructuredPaper):
                context = f"Abstract: {paper.abstract}\n\nConclusion: {paper.conclusion}"
            else:
                context = "No context available."

        # Recall semantic context from Cognee (Knowledge Graph memory)
        cognee_memories = await memory_manager.recall_context(query=message)
        cognee_context = "\n".join([str(m) for m in cognee_memories]) if cognee_memories else "No related graph memories found."
        
        # Combine local vector chunks with global knowledge graph nodes
        full_context = f"{context}\n\n=== Long-Term Knowledge Graph Context ===\n{cognee_context}"

        # 2. Build system and user prompt with context
        user_prompt = CHAT_USER.format(
            title=title,
            context=full_context[:4000],
            question=message,
        )

        messages = [SystemMessage(content=CHAT_SYSTEM)]
        
        # Include dialogue history limit to last 10 messages
        for msg in history[-10:]:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "user":
                messages.append(HumanMessage(content=content))
            else:
                messages.append(AIMessage(content=content))
                
        messages.append(HumanMessage(content=user_prompt))

        # 3. Generate response using LLM Provider Factory
        llm = get_llm(provider=provider, temperature=0.5, max_tokens=2048)
        response = await llm.ainvoke(messages)
        response_text = response.content

        # 4. Extract distinct source sections
        sources = list(set([
            chunk["metadata"].get("section", "unknown")
            for chunk in relevant_chunks
        ]))

        # 5. Persist interaction inside Cognee long-term memory
        try:
            await memory_manager.remember_question(
                question=message,
                answer=response_text,
                paper_id=paper_id
            )
        except Exception as e:
            logger.warning(f"Failed to record chat memory event: {e}")

        return response_text, sources


# Singleton instance
chat_service = ChatService()
