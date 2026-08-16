"""Career Copilot Agent — conversational assistant for career guidance."""

from __future__ import annotations

import logging
from typing import List, Optional

from app.agents.llm_client import llm_generate
from app.schemas.assistant import ChatMessage

logger = logging.getLogger(__name__)


async def chat(
    message: str,
    history: Optional[List[ChatMessage]] = None,
    student_context: str = "",
) -> dict:
    """Process a conversational message and return a reply with suggestions."""
    history_text = ""
    if history:
        for msg in history[-10:]:  # Last 10 messages for context
            history_text += f"{msg.role}: {msg.content}\n"

    prompt = f"""You are an AI career assistant for students seeking internships.

{f"Student context: {student_context}" if student_context else ""}

Conversation history:
{history_text}

User: {message}

Provide helpful, actionable career guidance. After your reply, suggest 2-3 follow-up questions the student might ask.

Format your response as:
REPLY: <your detailed response>
SUGGESTIONS:
- <suggestion 1>
- <suggestion 2>
- <suggestion 3>"""

    response = await llm_generate(
        prompt,
        system="You are a supportive AI career counselor specializing in tech internships for students.",
    )

    # Parse reply and suggestions
    reply = response
    suggestions = []

    if "SUGGESTIONS:" in response:
        parts = response.split("SUGGESTIONS:")
        reply = parts[0].replace("REPLY:", "").strip()
        suggestion_text = parts[1].strip()
        suggestions = [
            line.strip().lstrip("- ").strip()
            for line in suggestion_text.split("\n")
            if line.strip() and line.strip() != "-"
        ]
    elif "REPLY:" in response:
        reply = response.replace("REPLY:", "").strip()

    if not suggestions:
        suggestions = [
            "What skills should I focus on for my target role?",
            "Can you review my resume and suggest improvements?",
            "What internships match my profile best?",
        ]

    return {
        "reply": reply,
        "suggestions": suggestions[:3],
    }
