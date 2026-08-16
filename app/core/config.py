"""Application settings loaded from environment variables."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration sourced from ``.env``."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── App ────────────────────────────────────────────────────
    app_name: str = "AI Internship Application Agent"
    secret_key: str = "dev-secret-change-me"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # ── Database ───────────────────────────────────────────────
    database_url: str = "sqlite+aiosqlite:///./internship_agent.db"

    # ── CORS ───────────────────────────────────────────────────
    cors_origins: str = '["http://localhost:5173","http://localhost:3000"]'

    @property
    def cors_origin_list(self) -> List[str]:
        try:
            return json.loads(self.cors_origins)
        except (json.JSONDecodeError, TypeError):
            return ["http://localhost:5173"]

    # ── ChromaDB ───────────────────────────────────────────────
    chroma_mode: str = "embedded"
    chroma_host: str = "localhost"
    chroma_port: int = 6333
    chroma_collection: str = "internships"

    # ── Ollama ─────────────────────────────────────────────────
    ollama_base_url: str = "http://localhost:11434"
    ollama_embed_model: str = "mxbai-embed-large"
    ollama_llm_model: str = "llama3.2:1b"

    # ── Optional external LLM keys ────────────────────────────
    gemini_api_key: str | None = None
    openai_api_key: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
