# Python Backend Tech Stack — Opt-In

**Extension**: Python Backend Tech Stack

## Opt-In Prompt

The following question is presented during the **Application Design stage** (NOT during Requirements Analysis). This extension is triggered ONLY when Python has been identified as the backend language.

### Trigger Condition

This opt-in question SHALL be presented when:
- The project has been confirmed to use **Python** as the backend language
- The current stage is **Application Design** (first design stage)

### Technology Choice Question

```markdown
## Question: Python Backend Technology Choices

Python has been identified as the backend language. The following technologies are available for your project. Please confirm which components are needed:

### Mandatory (enforced automatically when Python backend is selected):
- **REST API**: FastAPI
- **Database**: PostgreSQL (via SQLAlchemy + Alembic)
- **Authentication**: OAuth2/OIDC (JWT validation via PyJWT + MSAL, with IdP abstraction layer)
- **Coding Standards**: Dependency pinning, exception handling, code formatting (ruff), async discipline, Python version pinning

### Agentic AI Components (select what applies):
1) **Agentic AI Orchestration**: LangGraph
   - Required if building agentic AI workflows or multi-agent systems

2) **LLM Service**: TFO LLM As A Service (in-house wrapper)
   - Required if the application interacts with any LLM

3) **Vector Database / Knowledge Base**: TFO KB As A Service (in-house service)
   - Required if the application needs vector storage, similarity search, or RAG

Which agentic AI components does your project need?

A) All three — LangGraph + TFO LLM As A Service + TFO KB As A Service (recommended for full agentic AI applications)
B) LangGraph + TFO LLM As A Service only (agentic workflows without vector/knowledge base)
C) TFO LLM As A Service + TFO KB As A Service only (LLM + RAG without agentic orchestration)
D) TFO LLM As A Service only (simple LLM integration without agents or vector DB)
E) None — only FastAPI + PostgreSQL + OAuth2 (non-AI backend service)

[Answer]: 
```

### Enforcement Behavior

Based on the user's answer:
- **Options A, B, C, D**: The selected AI/Agentic TECH-PY rules become blocking constraints from this stage onward
- **Option E**: Only TECH-PY-01 through TECH-PY-03 (core) and TECH-PY-07 through TECH-PY-11 (coding standards) are enforced
- TECH-PY-01 (FastAPI), TECH-PY-02 (PostgreSQL), TECH-PY-03 (OAuth2/OIDC), and TECH-PY-07 through TECH-PY-11 (coding standards) are **always enforced** regardless of answer when Python backend is selected
