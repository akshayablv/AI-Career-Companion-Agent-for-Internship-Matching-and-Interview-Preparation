"""Customization Agent — generates tailored resumes and cover letters."""

from __future__ import annotations

import logging
from typing import Dict, List

from app.agents.llm_client import llm_generate

logger = logging.getLogger(__name__)


async def generate_tailored_resume(
    student_name: str,
    skills: List[str],
    experience_summary: str,
    job_title: str,
    company: str,
    job_skills: List[str],
) -> str:
    """Generate a role-specific tailored resume summary."""
    prompt = f"""Generate a tailored resume for a student applying to "{job_title}" at {company}.

Student name: {student_name}
Student skills: {', '.join(skills)}
Experience: {experience_summary[:1000]}
Job required skills: {', '.join(job_skills)}

Create a professional resume with:
1. A compelling professional summary tailored to this specific role
2. Highlighted relevant skills and experience
3. Key achievements that align with the job requirements

Format it in clean Markdown."""

    return await llm_generate(
        prompt,
        system="You are a professional resume writer specializing in tech internships.",
    )


async def generate_cover_letter(
    student_name: str,
    skills: List[str],
    job_title: str,
    company: str,
    job_description: str,
) -> str:
    """Generate a personalized cover letter for the given internship."""
    prompt = f"""Write a professional cover letter for {student_name} applying to the "{job_title}" internship at {company}.

Student skills: {', '.join(skills)}
Job description: {job_description[:1000]}

The cover letter should:
1. Open with genuine enthusiasm for the company and role
2. Highlight 2-3 specific skills that match the requirements
3. Include a brief example of a relevant project or achievement
4. Close with a clear call to action

Keep it concise (250-350 words). Format in plain text with proper paragraphs."""

    return await llm_generate(
        prompt,
        system="You are a career coach who writes compelling, personalized cover letters.",
    )
