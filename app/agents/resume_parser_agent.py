"""Resume Parser Agent — extracts structured data from resume text.

Uses LLM when available; falls back to keyword/heuristic extraction.
"""

from __future__ import annotations

import logging
import re
from typing import Any, Dict, List

from app.agents.llm_client import extract_json, llm_generate

logger = logging.getLogger(__name__)

# ── Common skill keywords for heuristic extraction ─────────────
SKILL_KEYWORDS = [
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Rust",
    "Ruby", "PHP", "Swift", "Kotlin", "Dart", "Scala", "R", "MATLAB",
    "React", "Angular", "Vue", "Next.js", "Node.js", "Express", "Django",
    "Flask", "FastAPI", "Spring Boot", "Rails", "Laravel", "Flutter",
    "React Native", "TensorFlow", "PyTorch", "Keras", "Scikit-learn",
    "Pandas", "NumPy", "OpenCV", "HuggingFace", "Transformers",
    "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch",
    "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Terraform",
    "Git", "GitHub", "CI/CD", "Jenkins", "Linux", "Bash",
    "REST APIs", "GraphQL", "Microservices", "Agile", "Scrum",
    "Machine Learning", "Deep Learning", "NLP", "Computer Vision",
    "Data Structures", "Algorithms", "System Design",
    "HTML", "CSS", "Tailwind", "Bootstrap", "Figma",
    "Selenium", "Cypress", "Playwright", "Pytest", "JUnit",
    "Apache Spark", "Kafka", "Airflow", "Hadoop",
    "Solidity", "Ethereum", "Web3", "Blockchain",
    "Power BI", "Tableau", "Excel", "Google Analytics",
]


async def parse_resume(text: str) -> Dict[str, Any]:
    """Parse resume text and return structured data."""
    prompt = f"""Analyze the following resume text and extract structured information.
Return a JSON object with these keys:
- "skills": list of technical and soft skills found
- "experience": list of objects with "title", "company", "duration", "description"
- "education": list of objects with "degree", "institution", "year"
- "projects": list of objects with "name", "description", "technologies"
- "summary": a 2-3 sentence professional summary

Resume text:
---
{text[:4000]}
---

Return ONLY valid JSON, no extra text."""

    response = await llm_generate(prompt, system="You are a resume parsing expert.")
    parsed = extract_json(response)

    if parsed and isinstance(parsed, dict):
        # Merge heuristic skills with LLM-detected skills
        heuristic_skills = _extract_skills_heuristic(text)
        llm_skills = parsed.get("skills", [])
        all_skills = list(set(llm_skills + heuristic_skills))
        parsed["skills"] = all_skills
        return parsed

    # Full heuristic fallback
    logger.info("Using heuristic resume parser")
    return _heuristic_parse(text)


def _extract_skills_heuristic(text: str) -> List[str]:
    """Extract skills by keyword matching."""
    found = []
    text_lower = text.lower()
    for skill in SKILL_KEYWORDS:
        if skill.lower() in text_lower:
            found.append(skill)
    return found


def _heuristic_parse(text: str) -> Dict[str, Any]:
    """Rule-based resume parser as fallback."""
    skills = _extract_skills_heuristic(text)

    # Simple experience extraction
    experience = []
    exp_patterns = re.findall(
        r"(?:intern|developer|engineer|analyst|associate)[^\n]*",
        text, re.IGNORECASE
    )
    for match in exp_patterns[:5]:
        experience.append({
            "title": match.strip()[:100],
            "company": "",
            "duration": "",
            "description": "",
        })

    # Simple education extraction
    education = []
    edu_patterns = re.findall(
        r"(?:B\.?Tech|M\.?Tech|B\.?E|M\.?E|B\.?Sc|M\.?Sc|MBA|Ph\.?D|Bachelor|Master)[^\n]*",
        text, re.IGNORECASE
    )
    for match in edu_patterns[:3]:
        education.append({
            "degree": match.strip()[:150],
            "institution": "",
            "year": "",
        })

    # Simple project extraction
    projects = []
    proj_patterns = re.findall(
        r"(?:project|built|developed|created|designed)[^\n]*",
        text, re.IGNORECASE
    )
    for match in proj_patterns[:5]:
        projects.append({
            "name": match.strip()[:100],
            "description": "",
            "technologies": [],
        })

    return {
        "skills": skills,
        "experience": experience,
        "education": education,
        "projects": projects,
        "summary": f"Candidate with {len(skills)} identified skills across {len(experience)} experiences and {len(education)} educational qualifications.",
    }


def compute_ats_score(parsed: Dict[str, Any]) -> float:
    """Compute a simple ATS compatibility score (0–100)."""
    score = 0.0

    skills = parsed.get("skills", [])
    score += min(len(skills) * 3, 30)  # Up to 30 pts for skills

    experience = parsed.get("experience", [])
    score += min(len(experience) * 8, 24)  # Up to 24 pts

    education = parsed.get("education", [])
    score += min(len(education) * 8, 16)  # Up to 16 pts

    projects = parsed.get("projects", [])
    score += min(len(projects) * 5, 15)  # Up to 15 pts

    summary = parsed.get("summary", "")
    if len(summary) > 50:
        score += 10  # Summary quality
    if len(summary) > 100:
        score += 5

    return min(round(score, 1), 100.0)
