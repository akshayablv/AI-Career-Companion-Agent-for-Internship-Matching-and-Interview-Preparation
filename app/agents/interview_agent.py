"""Interview Preparation Agent — generates role-specific questions and evaluates answers."""

from __future__ import annotations

import logging
from typing import Any, Dict, List

from app.agents.llm_client import extract_json, llm_generate

logger = logging.getLogger(__name__)


async def generate_interview_questions(
    role_title: str,
    job_skills: List[str] | None = None,
    count: int = 5,
) -> List[Dict[str, Any]]:
    """Generate role-specific interview questions."""
    skills_text = ", ".join(job_skills) if job_skills else "general software engineering"

    prompt = f"""Generate {count} interview questions for a "{role_title}" internship.
Required skills: {skills_text}

Return a JSON array of objects with:
- "id": sequential integer starting at 1
- "category": one of "technical", "behavioral", "situational"
- "question": the interview question
- "tips": brief preparation tips for answering

Mix question categories. Return ONLY valid JSON array."""

    response = await llm_generate(
        prompt,
        system="You are a senior technical interviewer at a top tech company.",
    )
    parsed = extract_json(response)

    if parsed and isinstance(parsed, list):
        return parsed[:count]

    # Fallback questions
    logger.info("Using fallback interview questions")
    return _fallback_questions(role_title, count)


async def evaluate_answers(
    role_title: str,
    questions: List[Dict],
    answers: Dict[int, str],
) -> Dict[str, Any]:
    """Evaluate the student's interview answers."""
    qa_text = ""
    for q in questions:
        qid = q.get("id", 0)
        answer = answers.get(qid, answers.get(str(qid), "No answer provided"))
        qa_text += f"\nQ{qid} [{q.get('category', 'general')}]: {q['question']}\nA{qid}: {answer}\n"

    prompt = f"""Evaluate these interview answers for a "{role_title}" internship position.

{qa_text}

Return JSON with:
- "overall_score": number 0-100
- "question_scores": list of {{"id": <int>, "score": <0-100>, "feedback": "<brief>"}}
- "strengths": list of 2-3 strengths
- "improvements": list of 2-3 areas for improvement
- "feedback": overall paragraph of feedback

Return ONLY valid JSON."""

    response = await llm_generate(
        prompt,
        system="You are a senior interviewer providing constructive feedback.",
    )
    parsed = extract_json(response)

    if parsed and isinstance(parsed, dict):
        return parsed

    # Fallback evaluation
    total = len(answers)
    return {
        "overall_score": 65.0,
        "question_scores": [
            {"id": qid, "score": 65, "feedback": "Adequate response."} for qid in answers
        ],
        "strengths": ["Shows understanding of core concepts", "Clear communication"],
        "improvements": ["Provide more specific examples", "Quantify your achievements"],
        "feedback": f"Evaluated {total} answers. Focus on using the STAR method and providing concrete examples from your experience.",
    }


def _fallback_questions(role_title: str, count: int) -> List[Dict[str, Any]]:
    """Deterministic fallback interview questions."""
    base_questions = [
        {"id": 1, "category": "technical", "question": f"What are the key technical skills required for a {role_title} and how have you developed them?", "tips": "List specific skills and relate them to projects."},
        {"id": 2, "category": "technical", "question": "Explain a technical concept from your coursework that you found challenging and how you mastered it.", "tips": "Show growth mindset and problem-solving ability."},
        {"id": 3, "category": "behavioral", "question": "Describe a time you worked on a team project. What was your role and contribution?", "tips": "Use STAR method: Situation, Task, Action, Result."},
        {"id": 4, "category": "behavioral", "question": "Tell me about a time you had to learn a new technology quickly. How did you approach it?", "tips": "Emphasize self-learning strategy and adaptability."},
        {"id": 5, "category": "situational", "question": "If you were assigned a task with an unclear specification, how would you proceed?", "tips": "Show initiative in seeking clarity and proposing solutions."},
        {"id": 6, "category": "technical", "question": "Walk me through how you would design a simple REST API for a task management application.", "tips": "Cover endpoints, HTTP methods, data models, and error handling."},
        {"id": 7, "category": "situational", "question": "How would you handle receiving critical feedback on your code during a review?", "tips": "Show openness to feedback and focus on learning."},
    ]
    return base_questions[:count]
