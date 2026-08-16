"""LLM client abstraction with multi-provider support.

Provider priority:
  1. Ollama (local)
  2. Google Gemini (if API key set)
  3. Rule-based fallback (always available)
"""

from __future__ import annotations

import json
import logging
import re
from typing import Optional

import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)


async def llm_generate(prompt: str, system: str = "") -> str:
    """Send a prompt to the best available LLM and return the response text."""
    settings = get_settings()

    # ── 1. Try Ollama ──────────────────────────────────────────
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            payload = {
                "model": settings.ollama_llm_model,
                "prompt": prompt,
                "system": system,
                "stream": False,
            }
            r = await client.post(
                f"{settings.ollama_base_url}/api/generate", json=payload
            )
            r.raise_for_status()
            return r.json().get("response", "")
    except Exception as exc:
        logger.debug("Ollama unavailable: %s", exc)

    # ── 2. Try Gemini ──────────────────────────────────────────
    if settings.gemini_api_key:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = (
                    "https://generativelanguage.googleapis.com/v1beta/models/"
                    "gemini-2.0-flash:generateContent"
                    f"?key={settings.gemini_api_key}"
                )
                body = {
                    "contents": [{"parts": [{"text": f"{system}\n\n{prompt}"}]}]
                }
                r = await client.post(url, json=body)
                r.raise_for_status()
                data = r.json()
                text = (
                    data.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                )
                if text:
                    return text
        except Exception as exc:
            logger.debug("Gemini unavailable: %s", exc)

    # ── 3. Fallback ────────────────────────────────────────────
    logger.info("Using rule-based fallback for LLM generation")
    return _fallback_generate(prompt)


def _fallback_generate(prompt: str) -> str:
    """Simple deterministic fallback when no LLM is available."""
    lower = prompt.lower()

    if "cover letter" in lower:
        return (
            "Dear Hiring Manager,\n\n"
            "I am writing to express my interest in this internship position. "
            "With my background in software development and relevant technical skills, "
            "I am confident I can contribute meaningfully to your team.\n\n"
            "I am eager to apply my knowledge in a real-world setting and grow as a professional. "
            "Thank you for considering my application.\n\n"
            "Sincerely,\n[Your Name]"
        )

    if "interview" in lower and "question" in lower:
        return json.dumps([
            {"category": "technical", "question": "Explain the concept of RESTful APIs and their key principles.", "tips": "Cover HTTP methods, statelessness, and resource-based URLs."},
            {"category": "technical", "question": "What is the difference between SQL and NoSQL databases? When would you use each?", "tips": "Discuss ACID vs BASE, schema flexibility, and scalability patterns."},
            {"category": "behavioral", "question": "Tell me about a challenging project you worked on and how you overcame obstacles.", "tips": "Use the STAR method: Situation, Task, Action, Result."},
            {"category": "behavioral", "question": "How do you prioritize tasks when working on multiple deadlines?", "tips": "Mention time management frameworks and real examples."},
            {"category": "situational", "question": "If you disagree with a senior developer's approach, how would you handle it?", "tips": "Emphasize respectful communication and data-driven reasoning."},
        ])

    if "skill gap" in lower or "roadmap" in lower:
        return json.dumps({
            "skill_gaps": [
                {"skill": "System Design", "importance": "critical", "resources": ["Grokking System Design", "System Design Primer on GitHub"]},
                {"skill": "Cloud Computing", "importance": "important", "resources": ["AWS Free Tier tutorials", "Cloud Computing Coursera"]},
                {"skill": "Testing", "importance": "nice-to-have", "resources": ["Python Testing with pytest book", "Testing JavaScript by Kent C. Dodds"]},
            ],
            "milestones": [
                {"week": "Week 1-2", "title": "Foundation", "tasks": ["Complete online courses", "Set up development environment"], "skills_covered": ["System Design"]},
                {"week": "Week 3-4", "title": "Practice", "tasks": ["Build sample projects", "Practice coding problems"], "skills_covered": ["Cloud Computing"]},
                {"week": "Week 5-6", "title": "Polish", "tasks": ["Write tests", "Review and refactor code"], "skills_covered": ["Testing"]},
            ],
            "estimated_weeks": 6,
            "summary": "Focus on building strong fundamentals in system design and cloud computing while maintaining consistent practice."
        })

    if "resume" in lower and ("tailor" in lower or "customiz" in lower):
        return (
            "## Tailored Resume Summary\n\n"
            "Results-driven software engineering student with hands-on experience "
            "in full-stack development, data structures, and algorithms. "
            "Passionate about building scalable solutions and contributing to "
            "impactful products.\n\n"
            "### Key Highlights\n"
            "- Developed multiple full-stack applications using modern frameworks\n"
            "- Strong foundation in computer science fundamentals\n"
            "- Active contributor to open-source projects\n"
            "- Excellent problem-solving and teamwork skills"
        )

    if "evaluate" in lower or "score" in lower:
        return json.dumps({
            "overall_score": 72.0,
            "question_scores": [],
            "strengths": ["Good technical knowledge", "Clear communication"],
            "improvements": ["Add more specific examples", "Quantify achievements"],
            "feedback": "Overall solid performance. Focus on providing concrete examples and metrics to strengthen your answers."
        })

    return "I can help you with your internship application journey. Please provide more details about what you need assistance with."


def extract_json(text: str) -> Optional[dict | list]:
    """Try to extract JSON from an LLM response that may contain markdown fences."""
    # Try direct parse
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        pass

    # Try extracting from code fences
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if match:
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # Try finding first { or [
    for start_char, end_char in [("{", "}"), ("[", "]")]:
        start = text.find(start_char)
        end = text.rfind(end_char)
        if start != -1 and end > start:
            try:
                return json.loads(text[start: end + 1])
            except json.JSONDecodeError:
                pass

    return None
