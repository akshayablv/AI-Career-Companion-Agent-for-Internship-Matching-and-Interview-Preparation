"""Skill Gap Analysis Agent — identifies missing skills and generates learning roadmaps."""

from __future__ import annotations

import logging
from typing import Any, Dict, List

from app.agents.llm_client import extract_json, llm_generate

logger = logging.getLogger(__name__)


async def analyze_skill_gaps(
    current_skills: List[str],
    target_role: str,
) -> Dict[str, Any]:
    """Analyze the gap between current skills and target role requirements."""
    prompt = f"""Analyze the skill gap for a student targeting the role: "{target_role}".

Current skills: {', '.join(current_skills) if current_skills else 'None specified'}

Return a JSON object with:
- "skill_gaps": list of objects with "skill", "importance" (critical/important/nice-to-have), "resources" (list of learning resource suggestions)
- "milestones": list of objects with "week", "title", "tasks" (list), "skills_covered" (list)
- "estimated_weeks": integer
- "summary": string overview of the roadmap

Return ONLY valid JSON."""

    response = await llm_generate(
        prompt, system="You are a career development advisor specializing in tech internships."
    )
    parsed = extract_json(response)

    if parsed and isinstance(parsed, dict):
        return parsed

    # Fallback: deterministic gap analysis
    logger.info("Using rule-based skill gap analysis")
    return _fallback_gap_analysis(current_skills, target_role)


def _fallback_gap_analysis(
    current_skills: List[str], target_role: str
) -> Dict[str, Any]:
    """Rule-based skill gap analysis."""
    role_lower = target_role.lower()
    current_lower = {s.lower() for s in current_skills}

    # Role → expected skills mapping
    role_skill_map = {
        "software": ["Data Structures", "Algorithms", "Git", "System Design", "Testing"],
        "backend": ["REST APIs", "SQL", "Docker", "System Design", "Authentication"],
        "frontend": ["React", "TypeScript", "CSS", "Responsive Design", "Performance"],
        "full stack": ["React", "Node.js", "SQL", "REST APIs", "Docker", "Git"],
        "data science": ["Python", "Pandas", "Machine Learning", "Statistics", "SQL", "Data Visualization"],
        "machine learning": ["Python", "PyTorch", "Deep Learning", "Linear Algebra", "Statistics"],
        "devops": ["Docker", "Kubernetes", "CI/CD", "AWS", "Linux", "Terraform"],
        "mobile": ["Flutter", "React Native", "Mobile Development", "REST APIs"],
        "cloud": ["AWS", "Docker", "Kubernetes", "Terraform", "Linux"],
        "data engineer": ["Python", "SQL", "Spark", "Kafka", "Airflow", "Data Warehousing"],
    }

    target_skills = ["Python", "Git", "Problem Solving", "Communication", "System Design"]
    for key, skills in role_skill_map.items():
        if key in role_lower:
            target_skills = skills
            break

    gaps = []
    for i, skill in enumerate(target_skills):
        if skill.lower() not in current_lower:
            importance = "critical" if i < 2 else ("important" if i < 4 else "nice-to-have")
            gaps.append({
                "skill": skill,
                "importance": importance,
                "resources": [
                    f"Online course: '{skill} Fundamentals'",
                    f"Practice projects using {skill}",
                    f"Documentation: official {skill} guides",
                ],
            })

    weeks = max(4, len(gaps) * 2)
    milestones = []
    for i in range(0, len(gaps), 2):
        batch = gaps[i: i + 2]
        milestones.append({
            "week": f"Week {i + 1}-{i + 2}",
            "title": f"Learn {' & '.join(g['skill'] for g in batch)}",
            "tasks": [
                f"Complete {g['skill']} tutorial or course" for g in batch
            ] + [
                "Build a mini-project applying the new skills",
                "Document learnings and add to portfolio",
            ],
            "skills_covered": [g["skill"] for g in batch],
        })

    return {
        "skill_gaps": gaps,
        "milestones": milestones,
        "estimated_weeks": weeks,
        "summary": (
            f"To become competitive for {target_role} roles, focus on "
            f"building {len(gaps)} key skills over {weeks} weeks. "
            f"Prioritize the critical gaps first."
        ),
    }
