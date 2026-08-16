"""Job Retrieval Agent — semantic search against the RAG knowledge base."""

from __future__ import annotations

import logging
from typing import Any, Dict, List

from app.rag.retriever import InternshipRetriever

logger = logging.getLogger(__name__)


async def retrieve_matching_jobs(
    skills: List[str],
    interests: List[str] | None = None,
    top_k: int = 15,
) -> List[Dict[str, Any]]:
    """Retrieve internships most relevant to the student's profile."""
    query_parts = []
    if skills:
        query_parts.append(f"Skills: {', '.join(skills)}")
    if interests:
        query_parts.append(f"Interests: {', '.join(interests)}")

    query = " | ".join(query_parts) if query_parts else "software engineering internship"

    retriever = InternshipRetriever()
    results = await retriever.search(query, top_k=top_k)

    logger.info(
        "Job retrieval returned %d results for query: %s",
        len(results),
        query[:100],
    )
    return results
