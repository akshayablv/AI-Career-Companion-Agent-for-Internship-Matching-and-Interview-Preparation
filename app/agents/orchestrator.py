"""Multi-agent orchestrator — coordinates the agent workflow for matching."""

from __future__ import annotations

import logging
from typing import Any, Dict, List

from app.agents.job_retrieval_agent import retrieve_matching_jobs
from app.agents.matching_agent import score_compatibility

logger = logging.getLogger(__name__)


async def run_matching_pipeline(
    student_skills: List[str],
    interests: List[str] | None = None,
    top_k: int = 10,
) -> Dict[str, Any]:
    """End-to-end matching pipeline: retrieve → score → rank."""
    # Step 1: Retrieve relevant jobs from RAG
    raw_matches = await retrieve_matching_jobs(
        skills=student_skills, interests=interests, top_k=top_k * 2
    )

    # Step 2: Score each retrieved job
    scored: List[Dict[str, Any]] = []
    for match in raw_matches:
        meta = match.get("metadata", {})
        score_result = await score_compatibility(
            student_skills=student_skills,
            job=meta,
        )
        scored.append(
            {
                "internship_id": match.get("id", ""),
                "title": meta.get("title", ""),
                "company": meta.get("company", ""),
                "match_score": score_result["match_score"],
                "matched_skills": score_result["matched_skills"],
                "missing_skills": score_result["missing_skills"],
                "reasoning": score_result["reasoning"],
                "location": meta.get("location", ""),
                "stipend": meta.get("stipend", ""),
                "duration": meta.get("duration", ""),
                "apply_url": meta.get("apply_url", ""),
            }
        )

    # Step 3: Rank by score descending
    scored.sort(key=lambda x: x["match_score"], reverse=True)
    top_results = scored[:top_k]

    return {
        "student_skills": student_skills,
        "total_matches": len(top_results),
        "matches": top_results,
    }
