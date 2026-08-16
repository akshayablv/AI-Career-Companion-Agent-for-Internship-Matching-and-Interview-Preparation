"""Matching Agent — scores job-resume compatibility with reasoning."""

from __future__ import annotations

import logging
from typing import Any, Dict, List

from app.agents.llm_client import extract_json, llm_generate

logger = logging.getLogger(__name__)


async def score_compatibility(
    student_skills: List[str],
    job: Dict[str, Any],
) -> Dict[str, Any]:
    """Score how well a student matches a given job and provide reasoning."""
    job_skills = job.get("skills", "").split(", ") if isinstance(job.get("skills"), str) else job.get("skills_required", [])
    title = job.get("title", "Unknown Role")
    company = job.get("company", "Unknown Company")

    # Quick skill overlap calculation (always works)
    student_lower = {s.lower() for s in student_skills}
    job_lower = {s.lower() for s in job_skills}

    matched = student_lower & job_lower
    missing = job_lower - student_lower

    if job_lower:
        base_score = (len(matched) / len(job_lower)) * 100
    else:
        base_score = 50.0

    # Try LLM for richer reasoning
    reasoning = ""
    try:
        prompt = f"""Score how well this student matches this internship (0-100).

Student skills: {', '.join(student_skills)}
Job: {title} at {company}
Required skills: {', '.join(job_skills)}

Return JSON: {{"score": <number>, "reasoning": "<1-2 sentences>"}}"""

        response = await llm_generate(prompt, system="You are a career matching expert.")
        parsed = extract_json(response)
        if parsed and isinstance(parsed, dict):
            llm_score = parsed.get("score", base_score)
            reasoning = parsed.get("reasoning", "")
            # Blend LLM score with deterministic score
            base_score = (base_score * 0.4) + (float(llm_score) * 0.6)
    except Exception as exc:
        logger.debug("LLM scoring failed, using skill overlap: %s", exc)

    if not reasoning:
        if base_score >= 70:
            reasoning = f"Strong match — {len(matched)} of {len(job_lower)} required skills align with your profile."
        elif base_score >= 40:
            reasoning = f"Moderate match — you have {len(matched)} of {len(job_lower)} required skills. Consider building: {', '.join(list(missing)[:3])}."
        else:
            reasoning = f"Low match — only {len(matched)} of {len(job_lower)} skills overlap. Significant upskilling needed."

    matched_original = [s for s in job_skills if s.lower() in student_lower]
    missing_original = [s for s in job_skills if s.lower() not in student_lower]

    return {
        "match_score": round(min(max(base_score, 0), 100), 1),
        "matched_skills": matched_original,
        "missing_skills": missing_original,
        "reasoning": reasoning,
    }
