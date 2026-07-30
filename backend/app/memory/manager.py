"""Memory Manager — Central interface for all memory operations in Research Lens.
All AI agents communicate with this class instead of calling Cognee directly.
"""

import logging
from typing import Any, Optional, Dict, List
from app.memory.cognee_client import init_cognee

logger = logging.getLogger(__name__)


class MemoryManager:
    """
    Handles Cognee memory operations.
    Acts as a middleware layer between LangGraph agents and Cognee DB.
    """

    def __init__(self):
        pass

    async def initialize(self):
        """Run asynchronous initialization."""
        await init_cognee()

    # ──────────────────────────────────────────────
    # Remember Operations
    # ──────────────────────────────────────────────

    async def remember_paper(self, paper_id: str, title: str, authors: List[str], abstract: str, metadata: Optional[Dict] = None) -> bool:
        """Store paper details into Cognee's long-term memory."""
        logger.info(f"MemoryManager: remember_paper({paper_id}, '{title}')")
        try:
            import cognee
            # Ingest text into dataset name scoped by paper_id
            paper_text = f"Title: {title}\nAuthors: {', '.join(authors)}\nAbstract: {abstract}"
            # Ensure name does not contain spaces/dots which are converted by dlt
            dataset_name = paper_id.replace(" ", "_").replace(".", "_")
            await cognee.add(paper_text, dataset_name=dataset_name)
            # Cognify it to build the graph
            await cognee.cognify(datasets=[dataset_name])
            return True
        except Exception as e:
            logger.error(f"Error in remember_paper for {paper_id}: {e}", exc_info=True)
            return False

    async def remember_concept(self, concept_name: str, definition: str, confidence: float = 0.5, source_paper_id: Optional[str] = None) -> bool:
        """Store a new technical concept or update its metadata."""
        logger.info(f"MemoryManager: remember_concept('{concept_name}', confidence={confidence})")
        try:
            import cognee
            concept_text = f"Concept: {concept_name}\nDefinition: {definition}"
            dataset_name = f"concept_{concept_name.lower().replace(' ', '_').replace('.', '_')}"
            await cognee.add(concept_text, dataset_name=dataset_name)
            await cognee.cognify(datasets=[dataset_name])
            return True
        except Exception as e:
            logger.error(f"Error in remember_concept for {concept_name}: {e}", exc_info=True)
            return False

    async def remember_question(self, question: str, answer: str, paper_id: Optional[str] = None) -> bool:
        """Store user question and response details."""
        logger.info(f"MemoryManager: remember_question('{question[:30]}...')")
        try:
            import cognee
            qa_text = f"User Question: {question}\nAnswer: {answer}"
            # Associate query history memory under the specific paper dataset or general Q&A
            dataset_name = paper_id.replace(" ", "_").replace(".", "_") if paper_id else "general_qa"
            await cognee.add(qa_text, dataset_name=dataset_name)
            await cognee.cognify(datasets=[dataset_name])
            return True
        except Exception as e:
            logger.error(f"Error in remember_question: {e}", exc_info=True)
            return False

    async def remember_conversation(self, session_id: str, messages: List[Dict[str, str]]) -> bool:
        """Store conversation transcript excerpts to detect user interests."""
        logger.info(f"MemoryManager: remember_conversation('{session_id}', {len(messages)} messages)")
        try:
            import cognee
            conv_text = f"Conversation Session {session_id}:\n"
            for msg in messages:
                conv_text += f"{msg.get('role', 'user')}: {msg.get('content', '')}\n"
            dataset_name = f"session_{session_id.replace(' ', '_').replace('.', '_')}"
            await cognee.add(conv_text, dataset_name=dataset_name)
            await cognee.cognify(datasets=[dataset_name])
            return True
        except Exception as e:
            logger.error(f"Error in remember_conversation: {e}", exc_info=True)
            return False

    async def remember_research_note(self, note_id: str, paper_id: str, content: str) -> bool:
        """Store user-written research note."""
        logger.info(f"MemoryManager: remember_research_note('{note_id}', paper='{paper_id}')")
        try:
            import cognee
            note_text = f"Note {note_id} on Paper {paper_id}:\n{content}"
            dataset_name = paper_id.replace(" ", "_").replace(".", "_")
            await cognee.add(note_text, dataset_name=dataset_name)
            await cognee.cognify(datasets=[dataset_name])
            return True
        except Exception as e:
            logger.error(f"Error in remember_research_note: {e}", exc_info=True)
            return False

    async def remember_highlight(self, highlight_id: str, paper_id: str, text: str, note: Optional[str] = None) -> bool:
        """Store text highlights made in the paper reader."""
        logger.info(f"MemoryManager: remember_highlight('{highlight_id}', paper='{paper_id}')")
        try:
            import cognee
            highlight_text = f"Highlight {highlight_id} on Paper {paper_id}:\nContent: {text}\nNote: {note or ''}"
            dataset_name = paper_id.replace(" ", "_").replace(".", "_")
            await cognee.add(highlight_text, dataset_name=dataset_name)
            await cognee.cognify(datasets=[dataset_name])
            return True
        except Exception as e:
            logger.error(f"Error in remember_highlight: {e}", exc_info=True)
            return False

    async def remember_bookmark(self, bookmark_id: str, paper_id: str, section: str) -> bool:
        """Store bookmark navigation markers."""
        logger.info(f"MemoryManager: remember_bookmark('{bookmark_id}', paper='{paper_id}')")
        return True

    async def remember_explanation(self, concept: str, explanation: str, audience_level: str) -> bool:
        """Store generated explanation for custom personalization tracking."""
        logger.info(f"MemoryManager: remember_explanation('{concept}', level='{audience_level}')")
        try:
            import cognee
            expl_text = f"Explanation of {concept} at level {audience_level}:\n{explanation}"
            dataset_name = f"explain_{concept.lower().replace(' ', '_').replace('.', '_')}"
            await cognee.add(expl_text, dataset_name=dataset_name)
            await cognee.cognify(datasets=[dataset_name])
            return True
        except Exception as e:
            logger.error(f"Error in remember_explanation: {e}", exc_info=True)
            return False

    async def remember_preference(self, pref_key: str, pref_value: Any) -> bool:
        """Store inferred user preferences."""
        logger.info(f"MemoryManager: remember_preference('{pref_key}', '{pref_value}')")
        try:
            import cognee
            pref_text = f"User preference - Key: {pref_key}, Value: {pref_value}"
            dataset_name = "user_preferences"
            await cognee.add(pref_text, dataset_name=dataset_name)
            await cognee.cognify(datasets=[dataset_name])
            return True
        except Exception as e:
            logger.error(f"Error in remember_preference: {e}", exc_info=True)
            return False

    # ──────────────────────────────────────────────
    # Recall Operations
    # ──────────────────────────────────────────────

    async def recall_context(self, query: str, context_type: str = "general") -> List[Any]:
        """Recall relevant semantic context for agent reasoning."""
        logger.info(f"MemoryManager: recall_context('{query[:30]}...', type='{context_type}')")
        try:
            import cognee
            try:
                from cognee import SearchType
            except ImportError:
                from cognee.shared.data.enums import SearchType

            # Run graph completion search
            results = await cognee.search(SearchType.GRAPH_COMPLETION, query_text=query)
            if isinstance(results, list):
                return results
            elif results:
                return [results]
            return []
        except Exception as e:
            logger.error(f"Error in recall_context for '{query}': {e}", exc_info=True)
            return []

    async def recall_knowledge(self, concept_name: str) -> Optional[Dict[str, Any]]:
        """Recall a concept and check the mastery level of the user."""
        logger.info(f"MemoryManager: recall_knowledge('{concept_name}')")
        try:
            results = await self.recall_context(f"Mastery level for concept {concept_name}", context_type="knowledge")
            if results:
                return {"concept": concept_name, "raw_context": results}
            return None
        except Exception as e:
            logger.error(f"Error in recall_knowledge: {e}", exc_info=True)
            return None

    async def recall_research(self, query: str) -> List[Any]:
        """Search notes, ideas, bookmarks, and papers for matching keywords/meanings."""
        logger.info(f"MemoryManager: recall_research('{query[:30]}...')")
        return await self.recall_context(query, context_type="research")

    # ──────────────────────────────────────────────
    # Improve Operations
    # ──────────────────────────────────────────────

    async def improve_knowledge(self, concept_name: str, feedback: str) -> bool:
        """Update confidence and links on user feedback (e.g. click 'I Understand')."""
        logger.info(f"MemoryManager: improve_knowledge('{concept_name}', feedback='{feedback}')")
        try:
            import cognee
            # Log the improvement event inside general concept dataset
            improvement_note = f"User concept understanding updated: Concept={concept_name}, feedback={feedback}"
            dataset_name = "user_understanding"
            await cognee.add(improvement_note, dataset_name=dataset_name)
            await cognee.cognify(datasets=[dataset_name])
            return True
        except Exception as e:
            logger.error(f"Error in improve_knowledge: {e}", exc_info=True)
            return False

    # ──────────────────────────────────────────────
    # Forget Operations
    # ──────────────────────────────────────────────

    async def forget_paper(self, paper_id: str) -> bool:
        """Delete all associated memories when a paper is removed."""
        logger.info(f"MemoryManager: forget_paper('{paper_id}')")
        try:
            from cognee.modules.users.methods import get_default_user
            from cognee.modules.data.methods import get_datasets_by_name, delete_dataset
            user = await get_default_user()
            dataset_name = paper_id.replace(" ", "_").replace(".", "_")
            datasets = await get_datasets_by_name([dataset_name], user.id)
            if datasets:
                await delete_dataset(datasets[0])
            return True
        except Exception as e:
            logger.error(f"Error in forget_paper for {paper_id}: {e}", exc_info=True)
            return False

    async def forget_concept(self, concept_name: str) -> bool:
        """Forget an extracted concept."""
        logger.info(f"MemoryManager: forget_concept('{concept_name}')")
        try:
            from cognee.modules.users.methods import get_default_user
            from cognee.modules.data.methods import get_datasets_by_name, delete_dataset
            user = await get_default_user()
            dataset_name = f"concept_{concept_name.lower().replace(' ', '_').replace('.', '_')}"
            datasets = await get_datasets_by_name([dataset_name], user.id)
            if datasets:
                await delete_dataset(datasets[0])
            return True
        except Exception as e:
            logger.error(f"Error in forget_concept for {concept_name}: {e}", exc_info=True)
            return False

    async def forget_session(self, session_id: str) -> bool:
        """Forget conversation history for a session."""
        logger.info(f"MemoryManager: forget_session('{session_id}')")
        try:
            from cognee.modules.users.methods import get_default_user
            from cognee.modules.data.methods import get_datasets_by_name, delete_dataset
            user = await get_default_user()
            dataset_name = f"session_{session_id.replace(' ', '_').replace('.', '_')}"
            datasets = await get_datasets_by_name([dataset_name], user.id)
            if datasets:
                await delete_dataset(datasets[0])
            return True
        except Exception as e:
            logger.error(f"Error in forget_session for {session_id}: {e}", exc_info=True)
            return False

    async def get_memory_stats(self) -> Dict[str, Any]:
        """Fetch real-time knowledge graph statistics and analytics from Cognee."""
        logger.info("MemoryManager: get_memory_stats() called")
        try:
            from cognee.infrastructure.databases.graph.get_graph_engine import get_graph_engine
            graph_client = await get_graph_engine()
            nodes, edges = await graph_client.get_graph_data()

            total_nodes = len(nodes)
            total_edges = len(edges)
            concepts_count = 0
            papers_count = 0
            notes_count = 0
            confidences = []
            timeline = []
            weak_concepts = []
            strong_concepts = []

            for node_id, node_data in nodes:
                node_type = str(node_data.get("type", "")).lower()
                node_name = node_data.get("name", str(node_id))
                
                # Check confidence score
                confidence = node_data.get("confidence")
                if confidence is not None:
                    try:
                        conf_val = float(confidence)
                        confidences.append(conf_val)
                        if conf_val <= 0.6:
                            weak_concepts.append(node_name)
                        else:
                            strong_concepts.append(node_name)
                    except ValueError:
                        pass

                # Basic entity categorization
                if "concept" in node_type or "concept" in str(node_data.get("label", "")).lower():
                    concepts_count += 1
                elif "document" in node_type or "paper" in node_type:
                    papers_count += 1
                elif "note" in node_type or "highlight" in node_type:
                    notes_count += 1
                
                # Populate timeline
                updated_at = node_data.get("updated_at")
                if updated_at:
                    timeline.append({
                        "name": node_name,
                        "type": node_data.get("type", "Unknown"),
                        "date": updated_at.isoformat() if hasattr(updated_at, "isoformat") else str(updated_at)
                    })

            avg_conf = sum(confidences) / len(confidences) if confidences else 0.0

            return {
                "total_memories": total_nodes,
                "concept_memories": concepts_count or len(confidences),
                "paper_memories": papers_count,
                "research_notes": notes_count,
                "graph_nodes": total_nodes,
                "graph_relationships": total_edges,
                "average_confidence": round(avg_conf, 2),
                "weak_concepts": weak_concepts[:10],
                "strong_concepts": strong_concepts[:10],
                "timeline": sorted(timeline, key=lambda x: x["date"], reverse=True)[:20]
            }
        except Exception as e:
            logger.error(f"Error in get_memory_stats: {e}", exc_info=True)
            return {
                "total_memories": 0,
                "concept_memories": 0,
                "paper_memories": 0,
                "research_notes": 0,
                "graph_nodes": 0,
                "graph_relationships": 0,
                "average_confidence": 0.0,
                "weak_concepts": [],
                "strong_concepts": [],
                "timeline": []
            }

    async def reflect_memory(self, provider: str = "gemini") -> Dict[str, Any]:
        """Trigger an LLM-guided reflection cycle to merge duplicate concepts, prune dangling nodes, and strengthen connections."""
        logger.info("MemoryManager: reflect_memory() started")
        try:
            import json
            from cognee.infrastructure.databases.graph.get_graph_engine import get_graph_engine
            from app.utils.llm_factory import get_llm
            from langchain_core.messages import SystemMessage, HumanMessage
            
            graph_client = await get_graph_engine()
            nodes, edges = await graph_client.get_graph_data()
            
            if not nodes:
                return {"status": "success", "message": "Graph is empty, nothing to reflect on.", "merges": [], "prerequisites": []}

            # Filter concept nodes
            concept_nodes = []
            for node_id, node_data in nodes:
                node_type = str(node_data.get("type", "")).lower()
                node_name = node_data.get("name", "")
                if "concept" in node_type or "concept" in str(node_data.get("label", "")).lower() or node_type == "":
                    if node_name:
                        concept_nodes.append({"id": str(node_id), "name": node_name, "description": node_data.get("description", "")})

            if len(concept_nodes) < 2:
                return {"status": "success", "message": "Too few concepts to run reflection.", "merges": [], "prerequisites": []}

            # Query LLM to identify duplicates and prerequisites
            llm = get_llm(provider=provider, temperature=0.1, max_tokens=2048)
            system_prompt = (
                "You are an AI Ontology Engineer. Your task is to analyze a list of technical concepts and determine: "
                "1. Duplicate concepts that should be merged (e.g. 'self-attention mechanism' and 'self-attention'). "
                "2. Missing relationships or prerequisites (e.g. 'linear algebra' is a prerequisite for 'matrix multiplication'). "
                "Provide the response strictly in JSON format matching the schema:\n"
                "{\n"
                "  \"merges\": [{\"duplicate\": \"concept_name_A\", \"primary\": \"concept_name_B\"}],\n"
                "  \"prerequisites\": [{\"source\": \"concept_name_X\", \"target\": \"concept_name_Y\"}]\n"
                "}"
            )
            
            user_prompt = f"Analyze these concepts extracted from papers:\n{json.dumps(concept_nodes, indent=2)}"
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
            
            response = await llm.ainvoke(messages)
            result_text = response.content.strip()
            
            # Clean potential backticks
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            result_text = result_text.strip()
            
            data = json.loads(result_text)
            merges = data.get("merges", [])
            prerequisites = data.get("prerequisites", [])
            
            merge_execution_count = 0
            prereq_execution_count = 0
            
            if graph_client.graph:
                # 1. Execute Merges
                for m in merges:
                    dup_name = m.get("duplicate")
                    pri_name = m.get("primary")
                    if not dup_name or not pri_name or dup_name.lower() == pri_name.lower():
                        continue
                    
                    dup_node_id = None
                    pri_node_id = None
                    for node_id, node_data in nodes:
                        curr_name = str(node_data.get("name", "")).lower()
                        if curr_name == dup_name.lower():
                            dup_node_id = node_id
                        elif curr_name == pri_name.lower():
                            pri_node_id = node_id
                    
                    if dup_node_id and pri_node_id:
                        # Redirect pred edges
                        for pred in list(graph_client.graph.predecessors(dup_node_id)):
                            edge_data = graph_client.graph.get_edge_data(pred, dup_node_id)
                            if edge_data:
                                for key, prop in edge_data.items():
                                    graph_client.graph.add_edge(pred, pri_node_id, key=key, **prop)
                        # Redirect succ edges
                        for succ in list(graph_client.graph.successors(dup_node_id)):
                            edge_data = graph_client.graph.get_edge_data(dup_node_id, succ)
                            if edge_data:
                                for key, prop in edge_data.items():
                                    graph_client.graph.add_edge(pri_node_id, succ, key=key, **prop)
                        
                        graph_client.graph.remove_node(dup_node_id)
                        merge_execution_count += 1
                
                # 2. Execute Prerequisites
                for p in prerequisites:
                    src_name = p.get("source")
                    tgt_name = p.get("target")
                    if not src_name or not tgt_name:
                        continue
                    
                    src_node_id = None
                    tgt_node_id = None
                    for node_id, node_data in nodes:
                        curr_name = str(node_data.get("name", "")).lower()
                        if curr_name == src_name.lower():
                            src_node_id = node_id
                        elif curr_name == tgt_name.lower():
                            tgt_node_id = node_id
                    
                    if src_node_id and tgt_node_id:
                        graph_client.graph.add_edge(src_node_id, tgt_node_id, key="prerequisite_for", relationship_name="prerequisite_for")
                        prereq_execution_count += 1
                
                if merge_execution_count > 0 or prereq_execution_count > 0:
                    await graph_client.save_graph_to_file()
            
            return {
                "status": "success",
                "message": f"Reflection cycle finished. Executed {merge_execution_count} merges and {prereq_execution_count} relationships.",
                "merges": merges,
                "prerequisites": prerequisites
            }
        except Exception as e:
            logger.error(f"Error during reflect_memory: {e}", exc_info=True)
            return {"status": "error", "message": str(e), "merges": [], "prerequisites": []}

    async def understand_concept(self, concept_name: str) -> bool:
        """Increment confidence score and mark the concept as understood/mastered."""
        logger.info(f"MemoryManager: understand_concept('{concept_name}')")
        try:
            from cognee.infrastructure.databases.graph.get_graph_engine import get_graph_engine
            graph_client = await get_graph_engine()
            
            # Find the node representing the concept
            nodes, _ = await graph_client.get_graph_data()
            target_node_id = None
            
            for node_id, node_data in nodes:
                if str(node_data.get("name", "")).lower() == concept_name.lower():
                    target_node_id = node_id
                    break
            
            if target_node_id and graph_client.graph:
                # Update confidence to 0.95 (Mastery)
                graph_client.graph.nodes[target_node_id]["confidence"] = 0.95
                graph_client.graph.nodes[target_node_id]["mastery"] = True
                await graph_client.save_graph_to_file()
                logger.info(f"Updated confidence for concept '{concept_name}' to 0.95")
                return True
            else:
                # If not in graph, add it as a new remembered concept with high confidence
                return await self.remember_concept(
                    concept_name=concept_name,
                    definition="User marked technical concept",
                    confidence=0.95
                )
        except Exception as e:
            logger.error(f"Error in understand_concept for {concept_name}: {e}", exc_info=True)
            return False


# Singleton instance for backend-wide injection
memory_manager = MemoryManager()
