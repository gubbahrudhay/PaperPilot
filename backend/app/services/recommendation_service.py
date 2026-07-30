"""Recommendation Service — Personalizes reading/learning recommendations using the graph profile."""

import logging
from typing import List

from app.memory.manager import memory_manager
from app.models.v1_models import RecommendationItem, RecommendationResponse

logger = logging.getLogger(__name__)


class RecommendationService:
    """Service to recommend materials based on user's conceptual profile."""

    @staticmethod
    async def get_paper_recommendations() -> RecommendationResponse:
        """Recommend research papers relevant to active topics."""
        stats = await memory_manager.get_memory_stats()
        weak = stats.get("weak_concepts", [])
        strong = stats.get("strong_concepts", [])

        # Default standard recommendations
        recommendations = [
            RecommendationItem(
                type="paper",
                title="Attention Is All You Need",
                subtitle="Vaswani et al. (2017)",
                url="https://arxiv.org/abs/1706.03762",
                relevance_reason="Foundational paper for Transformer architectures and self-attention mechanism."
            ),
            RecommendationItem(
                type="paper",
                title="Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
                subtitle="Lewis et al. (2020)",
                url="https://arxiv.org/abs/2005.11401",
                relevance_reason="Essential reading for understanding standard and graph-based RAG pipelines."
            )
        ]

        # Customize based on active concept keywords if found
        active_concepts = weak + strong
        for concept in active_concepts:
            if "graph" in concept.lower():
                recommendations.insert(
                    0,
                    RecommendationItem(
                        type="paper",
                        title="Graph Retrieval-Augmented Generation: A Survey",
                        subtitle="Sheng et al. (2024)",
                        url="https://arxiv.org/abs/2408.08921",
                        relevance_reason="Highly relevant to your active interest in graph database queries and vector indexes."
                    )
                )
                break

        return RecommendationResponse(recommendations=recommendations)

    @staticmethod
    async def get_author_recommendations() -> RecommendationResponse:
        """Recommend authors/researchers to follow."""
        recommendations = [
            RecommendationItem(
                type="author",
                title="Yann LeCun",
                subtitle="New York University / Meta AI",
                url="https://scholar.google.com/citations?user=WLN3QrAAAAAJ",
                relevance_reason="Pioneer in Deep Learning, Convolutional Networks, and Joint Embedding Architectures."
            ),
            RecommendationItem(
                type="author",
                title="Andrew Ng",
                subtitle="Stanford University / DeepLearning.AI",
                url="https://scholar.google.com/citations?user=ch17t38AAAAJ",
                relevance_reason="Leading educator and researcher in machine learning accessibility, agentic workflows, and AI systems."
            )
        ]
        return RecommendationResponse(recommendations=recommendations)

    @staticmethod
    async def get_dataset_recommendations() -> RecommendationResponse:
        """Recommend benchmark datasets for active fields."""
        recommendations = [
            RecommendationItem(
                type="dataset",
                title="MMLU (Massive Multitask Language Understanding)",
                subtitle="57 subjects across STEM, humanities, and social sciences",
                url="https://github.com/hendrycks/test",
                relevance_reason="The standard benchmark to evaluate multi-task capability and factual knowledge of LLMs."
            ),
            RecommendationItem(
                type="dataset",
                title="HotpotQA",
                subtitle="Multi-hop Question Answering Dataset",
                url="https://hotpotqa.github.io/",
                relevance_reason="Ideal dataset for testing complex reasoning and multi-document retrieval algorithms."
            )
        ]
        return RecommendationResponse(recommendations=recommendations)

    @staticmethod
    async def get_book_recommendations() -> RecommendationResponse:
        """Recommend textbooks or guides."""
        recommendations = [
            RecommendationItem(
                type="book",
                title="Speech and Language Processing (3rd ed. draft)",
                subtitle="Dan Jurafsky and James H. Martin",
                url="https://web.stanford.edu/~jurafsky/slp3/",
                relevance_reason="The definitive guide for NLP, computational linguistics, and transformer structures."
            ),
            RecommendationItem(
                type="book",
                title="Designing Data-Intensive Applications",
                subtitle="Martin Kleppmann",
                url="https://dataintensive.net/",
                relevance_reason="Crucial textbook for understanding storage engines, databases, SQL, and polyglot architecture patterns."
            )
        ]
        return RecommendationResponse(recommendations=recommendations)

    @staticmethod
    async def get_course_recommendations() -> RecommendationResponse:
        """Recommend courses."""
        recommendations = [
            RecommendationItem(
                type="course",
                title="CS224N: Natural Language Processing with Deep Learning",
                subtitle="Stanford University",
                url="https://web.stanford.edu/class/cs224n/",
                relevance_reason="Comprehensive introduction to NLP, word embeddings, transformers, and generation models."
            ),
            RecommendationItem(
                type="course",
                title="AI Agentic Design Patterns with LangGraph",
                subtitle="DeepLearning.AI",
                url="https://www.deeplearning.ai/short-courses/ai-agentic-design-patterns-with-langgraph/",
                relevance_reason="Practical course on building stateful multi-agent systems, loops, and human-in-the-loop interactions."
            )
        ]
        return RecommendationResponse(recommendations=recommendations)


recommendation_service = RecommendationService()
