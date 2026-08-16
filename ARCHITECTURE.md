# 🏗️ Architecture & Multi-Agent Design Document

## 1. System Overview

The **AI Internship Application Agent** is designed around a decoupled, service-oriented architecture with asynchronous execution, layered abstraction, and a multi-agent orchestration pattern.

---

## 2. Multi-Agent Orchestration

The application contains 8 specialized agents coordinated by the `MultiAgentOrchestrator`:

1. **Resume Parser Agent (`ResumeParserAgent`)**:
   - Parses unstructured PDF/DOCX binary documents into structured schemas: skills, work experience, education, projects, contact info.
   - Leverages regex and keyword heuristics with optional LLM entity extraction.

2. **ATS Compatibility Scorer (`ATSScorerAgent`)**:
   - Evaluates resume formatting, section structure, keyword density against industry standard benchmarks.
   - Emits an ATS Score (0–100%) alongside positive strengths and actionable improvement tips.

3. **RAG Vector Ingestion & Retrieval Agent (`InternshipRetriever`)**:
   - Manages vector embeddings across 250+ curated internship listings.
   - Performs cosine similarity search with TF-IDF fallback for zero-dependency local vector retrieval.

4. **Multi-Agent Compatibility & Reasoning Agent (`MatchingAgent`)**:
   - Computes weighted compatibility scores:
     - Hard technical skill overlap (60%)
     - Semantic vector similarity (30%)
     - Experience/education level fit (10%)
   - Generates natural language reasoning explaining why the candidate matches each role.

5. **Application Tailoring Agent (`CustomizationAgent`)**:
   - Re-synthesizes resume bullet points to emphasize relevant skills required by the selected job.
   - Drafts bespoke cover letters addressing the specific role, company, and student strengths.

6. **AI Mock Interview Simulator (`InterviewAgent`)**:
   - Generates dynamic technical and behavioral interview question sets based on the internship role.
   - Evaluates user answers against criteria: technical depth, problem-solving structure (STAR method), and communication clarity.

7. **Skill Gap & Learning Roadmap Agent (`SkillGapAgent`)**:
   - Contrasts the candidate's existing skill repertoire against target role requirements.
   - Generates weekly milestone roadmaps with curated online learning resources and actionable goals.

8. **Autonomous Career Copilot (`CareerCopilotAgent`)**:
   - Conversational assistant with profile, resume, and RAG knowledge-base context injection.

---

## 3. Data Persistence Layer

- **SQLAlchemy Async Session**: Connects to SQLite (for immediate standalone use) or PostgreSQL (for multi-user production deployments).
- **ChromaDB**:
  - `embedded` mode: Uses local DuckDB/SQLite storage in `./chroma_data`.
  - `server` mode: Connects to a standalone ChromaDB container over HTTP.
- **Repository Pattern**: Clean separation between database queries and business services.

---

## 4. Resilience & Fallback Guarantees

Every agent implements a **Dual-Path Strategy**:
```text
Primary Path (LLM: Ollama / Gemini / OpenAI)
       │
       ▼ (if offline or timeout)
Fallback Path (Deterministic rule-based heuristics & regex)
       │
       ▼
Guaranteed Valid Response (Zero crashes, 100% operational uptime)
```
