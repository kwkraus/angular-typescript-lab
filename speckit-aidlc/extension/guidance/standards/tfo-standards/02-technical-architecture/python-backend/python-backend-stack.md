---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "python-backend-stack", "opt_in": "tfo-standards/02-technical-architecture/python-backend/python-backend-stack.opt-in.md", "phases": ["inception", "plan"], "triggers": ["Python confirmed as the backend language"]}}
---
# Python Backend Tech Stack Rules

## Overview

These rules define the **mandatory technology choices** for Python-based backend applications. When Python is selected as the backend language, these technology constraints are enforced as blocking rules across all applicable AI-DLC stages.

**Enforcement**: These rules apply from the Design stage onward. The model MUST verify compliance with these technology choices before presenting the stage completion message to the user.

### Topology Applicability

| Rule Group | Topology A (AI/Agentic) | Topology B (Standard Web App) | Topology C (Backend Only) |
|---|:---:|:---:|:---:|
| Core Rules (TECH-PY-01 to TECH-PY-03) | ✓ | ✓ | ✓ |
| AI/Agentic Rules (TECH-PY-04 to TECH-PY-06) | ✓ | N/A | N/A |

- **Core Rules** (TECH-PY-01 through TECH-PY-03) apply to ALL topologies when Python is the backend language
- **AI/Agentic Rules** (TECH-PY-04 through TECH-PY-06) apply ONLY when Topology A (AI/Agentic) is selected

### Blocking Tech Stack Finding Behavior

A **blocking tech stack finding** means:
1. The finding MUST be listed in the stage completion message under a "Tech Stack Findings" section with the TECH-PY rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the TECH-PY rule ID, description, and stage context

---

## Core Rules (All Topologies)

These rules apply whenever Python is selected as the backend language, regardless of whether the project is an AI/Agentic product or a standard web application.

---

## Rule TECH-PY-01: REST API Framework — FastAPI

**Rule**: All REST API endpoints SHALL be implemented using **FastAPI**. No alternative REST framework (Flask, Django REST, Bottle, Falcon, etc.) SHALL be used for API development.

Mandatory FastAPI conventions:
- Use Pydantic models for request/response validation
- Use dependency injection for shared services (database connections, auth, config)
- Use async route handlers where applicable
- Use APIRouter for route grouping and modularization
- Use FastAPI's built-in OpenAPI documentation generation
- Follow RESTful resource naming conventions

Anti-patterns prohibited:
- Using Flask, Django REST Framework, or other REST frameworks
- Raw ASGI/WSGI handlers without FastAPI routing
- Synchronous-only handlers where async is beneficial
- Monolithic route files without APIRouter modularization

**Verification**:
- All API endpoints are defined using FastAPI router decorators
- Pydantic models are used for input validation and response serialization
- No alternative REST framework imports or configurations exist in the codebase
- APIRouter is used for modular route organization
- OpenAPI schema is auto-generated from FastAPI definitions

---

## Rule TECH-PY-02: Database — PostgreSQL with SQLAlchemy + Alembic

**Rule**: The primary relational database SHALL be **PostgreSQL**. All data persistence requiring relational storage SHALL use PostgreSQL as the backing store, accessed via SQLAlchemy with Alembic for migrations.

Mandatory conventions:
- Use SQLAlchemy as the ORM (async support via `asyncpg` or `databases` library)
- Use Alembic for database migrations (versioned, stored in the repository)
- Use connection pooling (via SQLAlchemy pool or PgBouncer) *(configuration requirements: see PERF-06 and PERF-PY-06)*
- Use parameterized queries — no raw string interpolation in SQL
- Define explicit schemas and constraints at the database level
- Data access methods SHOULD be async; bulk writes SHOULD use explicit transactions

Anti-patterns prohibited:
- Using MySQL, SQLite (except for testing), MongoDB, or other databases as primary relational store
- Raw SQL string concatenation without parameterization
- Missing migration scripts for schema changes
- Direct database connections without pooling in production configurations

**Verification**:
- Database connection strings reference PostgreSQL (`postgresql://` or `postgresql+asyncpg://`)
- SQLAlchemy models define the data layer with proper relationships and constraints
- Alembic migration directory exists with versioned migration scripts
- Connection pooling is configured in production database settings
- No SQL injection vectors exist (parameterized queries only)

---

## Rule TECH-PY-03: Authentication — OAuth2 with IdP Abstraction

**Rule**: All authentication and authorization SHALL be implemented using **OAuth2/OIDC**. The application SHALL validate tokens issued by the configured Identity Provider and MUST support multiple IdPs via an abstraction layer.

Mandatory conventions:
- Implement an **authentication abstraction layer** that isolates IdP-specific logic behind a generic interface (consistent with ARCH-11)
- Use JWT token validation for stateless authentication (`PyJWT` with `PyJWKClient` for JWKS-based signature verification — Microsoft-recommended pattern)
- Token validation MUST verify: signature (via JWKS), issuer, audience, expiration, and scopes
- For SPA/web clients: the API MUST validate tokens issued via **Authorization Code Flow with PKCE** — implicit flow is prohibited
- For service-to-service calls: use **client credentials flow** via `msal` (Microsoft Authentication Library for Python)
- Implement token refresh mechanisms where applicable
- Define scopes for authorization granularity
- Secure all protected endpoints with dependency-injected auth checks
- Claim mapping MUST be configurable (not hardcoded to a specific IdP's claim names)

Anti-patterns prohibited:
- Custom session-based authentication without OAuth2
- API key-only authentication for user-facing endpoints
- Hardcoded credentials or tokens
- Missing token expiration or refresh policies
- Unprotected endpoints that handle sensitive data
- Tight coupling to a single IdP SDK (e.g., MSAL only) in business logic — IdP-specific code belongs in the auth adapter layer only
- Accepting tokens without validating issuer, audience, or signature

**Verification**:
- An authentication abstraction layer exists separating IdP-specific logic from business code
- JWT token validation checks signature, issuer, audience, expiration, and scopes
- Protected endpoints use dependency injection for auth verification
- Token validation rejects implicit flow tokens (`response_type=token`)
- Service-to-service calls use client credentials flow (not user tokens)
- Claim mapping is configuration-driven (supports Entra ID, Okta, Ping Identity, etc. without code changes)
- No IdP-specific SDK imports exist in business logic — only in the auth adapter module

---

## AI/Agentic Rules (Topology A Only)

These rules apply ONLY when the project uses Topology A (AI/Agentic: Agent + MCP + UI). They are marked N/A for Topology B and C.

---

## Rule TECH-PY-04: Agentic AI Framework — LangGraph

**Rule**: All agentic AI orchestration, multi-agent workflows, and agent graph execution SHALL be implemented using **LangGraph**. No alternative agentic orchestration framework SHALL be used.

Mandatory LangGraph conventions:
- Use StateGraph for defining agent workflow graphs
- Define explicit graph nodes for each agent or processing step
- Use conditional edges for routing and decision logic
- Implement checkpointing for workflow state persistence
- Use typed state definitions for graph state management
- Define clear entry and exit points for all graphs

Anti-patterns prohibited:
- Using CrewAI, AutoGen, or other agentic frameworks for orchestration
- Custom orchestration loops without LangGraph graph structures
- Untyped or unstructured state passing between agents
- Missing checkpointing for long-running workflows
- Hardcoded routing logic outside graph conditional edges

**Verification**:
- Agent workflows are defined as LangGraph StateGraph instances
- Graph nodes represent individual agents or processing steps
- Conditional edges implement routing and decision logic
- State is typed using TypedDict or Pydantic models
- Checkpointing is configured for stateful workflows
- No alternative agentic framework is imported or used

---

## Rule TECH-PY-05: LLM Service — TFO LLM As A Service

**Rule**: All LLM interactions (text generation, completion, embedding, etc.) SHALL use the in-house **"TFO LLM As A Service"** Python wrapper. Direct calls to external LLM APIs (OpenAI, Anthropic, Bedrock, etc.) are prohibited unless routed through TFO LLM As A Service.

Mandatory conventions:
- Import and use the TFO LLM As A Service wrapper module for all LLM calls
- Configure model selection, temperature, and parameters through the TFO service interface
- Handle TFO service errors with appropriate retry and fallback policies
- Use the TFO service's built-in token tracking and cost management features where available
- Follow TFO service versioning and compatibility guidelines

Anti-patterns prohibited:
- Direct API calls to OpenAI, Anthropic, Google, AWS Bedrock, or other LLM providers bypassing TFO
- Hardcoded API keys for external LLM services
- Custom LLM client implementations that duplicate TFO service functionality
- Missing error handling for TFO service unavailability

**Verification**:
- All LLM invocations route through TFO LLM As A Service wrapper
- No direct external LLM API client libraries are used for production calls
- TFO service configuration (endpoint, credentials, model selection) is externalized
- Error handling and retry logic is implemented for TFO service calls
- Token usage and cost tracking leverage TFO service capabilities

---

## Rule TECH-PY-06: Vector Database — TFO KB As A Service or pgvector

**Rule**: All vector storage, similarity search, and knowledge base operations SHALL use either the in-house **TFO KB As A Service** (recommended default) or **pgvector** on managed PostgreSQL (accepted alternative). Direct use of third-party vector databases (Pinecone, Weaviate, Milvus, ChromaDB, Qdrant, etc.) is prohibited.

### Choosing a backend

- **TFO KB As A Service** — the default. Use for multi-tenant knowledge bases, large embedding volumes, or where platform-managed chunking, indexing, and tenant isolation are wanted.
- **pgvector** — use where the embedding corpus is small enough to co-locate with transactional data, the scope is single-tenant, or an additional managed service is not justified. The project assumes responsibility for chunking strategy, index selection and tuning, and tenant isolation.

> **Note for app teams**: pgvector is an approved alternative, so no exception is required to use it. Raise the choice with the **Agentic AI ARB** for review so the platform team has visibility on vector backends in use and the team gets guidance on index tuning and tenant isolation.

Mandatory conventions (TFO KB As A Service):
- Use TFO KB As A Service for all embedding storage and retrieval operations
- Configure collection/index management through the TFO KB service interface
- Use the service's built-in chunking and indexing strategies where applicable
- Handle TFO KB service errors with appropriate retry and fallback policies
- Follow TFO KB service API versioning and compatibility guidelines

Mandatory conventions (pgvector):
- The `vector` extension MUST be enabled on a managed PostgreSQL instance (no self-managed)
- Embedding dimensions MUST be declared explicitly and pinned to the embedding model in use; model changes require re-indexing (see ENCRYPT-11 embedding model provenance)
- An explicit HNSW or IVFFlat index MUST be created — sequential scan over embeddings is not acceptable for production similarity search (see PGSQL-05)
- Index names MUST follow the `idx_<tablename>_<columnname>` convention (see PGSQL-05)
- Under multi-tenancy Variant B (Logical Separation): the vector table MUST carry the tenant discriminator column (NOT NULL, indexed — `clientid` under PGSQL-02), every similarity query MUST be tenant-filtered at the ORM/repository layer, and RLS MUST be enabled as defence-in-depth (see MT-01, MT-04)
- Under multi-tenancy Variant A (Physical Separation): the vector table resides in the client's dedicated physical database — no vector data in the shared common database (see MT-01)
- Similarity queries MUST be bounded (`ORDER BY ... LIMIT k`) — unbounded result sets are prohibited (see PGSQL-06)
- Vector columns MUST carry the same encryption-at-rest and access-control posture as other PII-bearing columns (see SECURITY-01, PII-MEM-10)

Anti-patterns prohibited:
- Direct use of Pinecone, Weaviate, Milvus, ChromaDB, Qdrant, or other third-party vector databases
- Custom vector storage implementations that bypass both approved backends
- Hardcoded vector DB connection strings to external providers
- Missing error handling for vector backend unavailability
- pgvector without an HNSW/IVFFlat index, or without mandatory tenant discriminator filtering in a multi-tenant Variant B deployment

**Verification**:
- All vector storage and retrieval operations route through TFO KB As A Service or pgvector on managed PostgreSQL
- No third-party vector database client libraries are used for production operations
- Vector backend configuration (endpoint/connection, credentials, collection or table settings) is externalized
- Error handling and retry logic is implemented for vector backend calls
- Knowledge base indexing and retrieval patterns follow the selected backend's conventions
- If pgvector: a vector index exists, embedding dimensions are pinned, and every similarity query carries a tenant predicate (Variant B) or targets the client's dedicated database (Variant A)

---

## Rule TECH-PY-07: Dependency Pinning & Lock Files

**Rule**: All Python dependencies MUST be pinned to exact versions with a reproducible lock mechanism. No open-ended version ranges in production.

Mandatory conventions:
- Use `requirements.txt` with exact pinned versions (via `pip-compile`) OR `poetry.lock` / `uv.lock` for reproducible installs
- All transitive dependencies MUST be captured in the lock file
- `pip install` in CI/CD and Dockerfiles MUST use the locked file (not unpinned `requirements.in` or `pyproject.toml` directly)
- Dependency updates MUST be explicit (via `pip-compile --upgrade-package` or equivalent) — never auto-upgraded silently

Anti-patterns prohibited:
- Open-ended version ranges in production (`>=`, `~=`, `*`) without a lock file
- Installing from `pyproject.toml` directly without a locked resolution
- Missing lock file in the repository
- Unpinned transitive dependencies that can change between builds

**Verification**:
- A lock file exists in the repository (`requirements.txt` with exact pins, `poetry.lock`, or `uv.lock`)
- CI/CD and Dockerfile install commands reference the lock file
- No open-ended version specifiers exist in production dependency files
- Builds are reproducible — same commit produces same installed packages

---

## Rule TECH-PY-08: Exception Handling & Custom Error Hierarchy

**Rule**: Applications MUST define a structured exception hierarchy and handle errors consistently. Exception classes define the internal code structure; the external response format MUST conform to RFC 7807 Problem Details (as mandated by APIDESIGN-04 and RESILIENCE-02). No bare exception catches or unstructured error responses.

Mandatory conventions:
- Define a base `AppException` class with subclasses for domain-specific errors (e.g., `NotFoundError`, `ValidationError`, `AuthorizationError`, `ExternalServiceError`)
- Each exception MUST carry: an error type identifier (URI-safe slug), HTTP status code, human-readable title, and detail message
- FastAPI exception handlers MUST serialize custom exceptions to **RFC 7807 Problem Details** JSON (cross-reference: APIDESIGN-04, RESILIENCE-02) — custom/nested envelopes are prohibited
- Every error response MUST include a `traceId` extension member (from OBS-02 correlation context)
- Unhandled exceptions MUST return a generic 500 response with `traceId` — never expose stack traces, internal paths, or dependency names to clients in production
- Use structured logger (`logging.exception()` or structlog) to capture full stack traces server-side for all unhandled errors

**Error Response Format** (RFC 7807 — schema owned by APIDESIGN-04/RESILIENCE-02):
```json
{
  "type": "https://api.example.com/problems/{error-type}",
  "title": "Human-readable error title",
  "status": 404,
  "detail": "Specific details about this occurrence of the problem",
  "instance": "/api/v1/users/123",
  "traceId": "correlation-id-from-OBS-02"
}
```

**Exception Hierarchy Implementation**:
```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

class AppException(Exception):
    """Base application exception. All domain errors inherit from this.
    
    Subclasses define the error_type (URI slug), status_code, and title.
    The 'detail' is instance-specific and provided at raise time.
    """
    error_type: str = "internal-error"
    status_code: int = 500
    title: str = "Internal Error"

    def __init__(self, detail: str):
        self.detail = detail
        super().__init__(detail)


class NotFoundError(AppException):
    error_type = "resource-not-found"
    status_code = 404
    title = "Resource Not Found"

    def __init__(self, resource: str, resource_id: str):
        super().__init__(detail=f"{resource} with ID '{resource_id}' not found")


class ValidationError(AppException):
    error_type = "validation-failed"
    status_code = 422
    title = "Validation Failed"


class AuthorizationError(AppException):
    error_type = "insufficient-permissions"
    status_code = 403
    title = "Insufficient Permissions"


class ExternalServiceError(AppException):
    error_type = "upstream-service-error"
    status_code = 502
    title = "Upstream Service Error"


class RateLimitError(AppException):
    error_type = "rate-limit-exceeded"
    status_code = 429
    title = "Rate Limit Exceeded"

    def __init__(self, detail: str, retry_after: int | None = None):
        super().__init__(detail=detail)
        self.retry_after = retry_after
```

**FastAPI Exception Handler** (serializes to RFC 7807):
```python
from starlette.responses import JSONResponse

BASE_PROBLEM_URI = "https://api.example.com/problems"


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """Map AppException hierarchy to RFC 7807 Problem Details response."""
    headers = {}
    if hasattr(exc, "retry_after") and exc.retry_after:
        headers["Retry-After"] = str(exc.retry_after)

    return JSONResponse(
        status_code=exc.status_code,
        headers=headers,
        content={
            "type": f"{BASE_PROBLEM_URI}/{exc.error_type}",
            "title": exc.title,
            "status": exc.status_code,
            "detail": exc.detail,
            "instance": str(request.url.path),
            "traceId": getattr(request.state, "trace_id", "unknown"),
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all for unhandled exceptions. Never expose internals."""
    import structlog
    logger = structlog.get_logger()
    logger.exception("unhandled_exception",
        trace_id=getattr(request.state, "trace_id", "unknown"),
        path=str(request.url.path),
        method=request.method,
    )
    return JSONResponse(
        status_code=500,
        content={
            "type": f"{BASE_PROBLEM_URI}/internal-error",
            "title": "Internal Error",
            "status": 500,
            "detail": "An unexpected error occurred. Please contact support with the traceId.",
            "instance": str(request.url.path),
            "traceId": getattr(request.state, "trace_id", "unknown"),
        },
    )
```

**Usage**:
```python
@app.get("/api/v1/users/{user_id}")
async def get_user(user_id: str):
    user = await user_service.get_by_id(user_id)
    if not user:
        raise NotFoundError(resource="User", resource_id=user_id)
    return user
```

Anti-patterns prohibited:
- Bare `except:` or `except Exception:` that swallows errors without logging
- Returning raw stack traces or Python exception messages to API consumers
- Custom error response formats that do not conform to RFC 7807 (e.g., `{"code": "...", "message": "..."}` without `type`, `status`, `traceId`)
- Raising generic `HTTPException` without a domain-specific error type
- Silent failure (catching and ignoring exceptions without logging)
- Inconsistent error response shapes across endpoints

**Verification**:
- A custom exception hierarchy exists with `AppException` base class
- FastAPI exception handlers serialize to RFC 7807 ProblemDetails format
- Every error response includes: `type`, `title`, `status`, `detail`, `instance`, `traceId`
- No stack traces are exposed in production API responses
- All caught exceptions are logged with full context (stack trace server-side, trace_id)
- Error `type` URIs use the error code catalog from RESILIENCE-02
- `traceId` in error responses matches the OBS-02 correlation context
- Unhandled exceptions produce a generic 500 with `traceId` (not raw exception text)

---

## Rule TECH-PY-09: Code Formatting & Linting

**Rule**: All Python code MUST pass automated formatting and linting with zero violations in CI. Configuration MUST be centralized in `pyproject.toml`.

Mandatory conventions:
- Use `ruff` as the primary linter and formatter (combines `black`, `isort`, `flake8`, and many more)
- Formatting and linting configuration MUST be defined in `pyproject.toml` (not separate `.flake8`, `.isort.cfg`, etc.)
- CI pipeline MUST run `ruff check` and `ruff format --check` — build fails on any violation
- Line length MUST be configured (recommend 88 or 100 characters)
- Import sorting MUST be enforced automatically

Anti-patterns prohibited:
- Committing code that fails linting
- Using `# noqa` or `# type: ignore` without a justification comment explaining why
- Multiple conflicting formatting tools (e.g., both `black` and `autopep8`)
- Missing linter configuration in the repository (relying on developer IDE defaults)

**Verification**:
- `ruff` is configured in `pyproject.toml` with explicit rule selection
- CI pipeline includes a linting step that fails on violations
- No unformatted code exists in the repository
- Any lint suppression (`# noqa`) has an accompanying justification comment

---

## Rule TECH-PY-10: Async Discipline

**Rule**: Async and sync code MUST NOT be mixed inappropriately. Blocking operations inside async functions will stall the event loop and degrade performance for all concurrent requests.

Mandatory conventions:
- All I/O operations (database, HTTP, file reads) in async code paths MUST use async libraries (`asyncpg`, `httpx`, `aiofiles`)
- Blocking calls (`time.sleep`, synchronous `requests`, synchronous file I/O) MUST NOT appear inside `async def` functions
- If a blocking library must be used (no async alternative), wrap it in `asyncio.to_thread()` or `run_in_executor()`
- CPU-intensive operations that block the event loop SHOULD be offloaded to a thread pool or background task
- Database sessions MUST use async context managers (`async with session:`) — not synchronous session patterns

For detailed async patterns, prohibited operations, and code examples, see PERF-PY-01 through PERF-PY-03.

Anti-patterns prohibited:
- `time.sleep()` inside an async function (use `asyncio.sleep()`)
- `requests.get()` inside an async function (use `httpx` async client)
- Synchronous file I/O inside async handlers (use `aiofiles` or `asyncio.to_thread()`)
- Opening synchronous database sessions in async route handlers
- Mixing `asyncio` with threading without proper coordination

**Verification**:
- No synchronous blocking calls exist inside `async def` functions
- All HTTP calls in async code use an async client (`httpx.AsyncClient`)
- All database operations in async code use async sessions/connections
- Any necessary sync-in-async wrapping uses `asyncio.to_thread()` or `run_in_executor()`
- No `time.sleep()` calls exist in async code paths

---

## Rule TECH-PY-11: Python Version Pinning

**Rule**: The project MUST specify and enforce the Python version to ensure consistent behavior across development, CI, and production environments.

Mandatory conventions:
- `pyproject.toml` MUST specify `requires-python` targeting the latest stable Python version (e.g., `requires-python = ">=3.12"`)
- Dockerfiles MUST pin the exact Python minor version (e.g., `python:3.12-slim`) — never use `python:3-slim` or `python:latest`
- The pinned version MUST NOT be EOL or approaching EOL within 6 months — check against the Python release schedule
- All developers, CI runners, and production containers MUST use the same Python minor version
- A `.python-version` file SHOULD exist in the repository root for tools like `pyenv` to pick up automatically

Anti-patterns prohibited:
- Using `python:latest` or `python:3-slim` in Dockerfiles (unpredictable version)
- No `requires-python` in `pyproject.toml` (allows accidental use of incompatible versions)
- Running different Python versions in dev vs. CI vs. production
- Using an EOL Python version without a documented migration plan

**Verification**:
- `pyproject.toml` includes `requires-python` with a specific minimum version
- Dockerfile uses an exact pinned Python version (e.g., `3.12-slim`)
- The pinned version is not EOL or approaching EOL within 6 months
- CI pipeline uses the same Python version as the production Dockerfile
- A `.python-version` file exists in the repository root

### Topology Applicability (Updated)

| Rule Group | Topology A (AI/Agentic) | Topology B (Standard Web App) | Topology C (Backend Only) |
|---|:---:|:---:|:---:|
| Core Rules (TECH-PY-01 to TECH-PY-03) | ✓ | ✓ | ✓ |
| AI/Agentic Rules (TECH-PY-04 to TECH-PY-06) | ✓ | N/A | N/A |
| Coding Standards (TECH-PY-07 to TECH-PY-11) | ✓ | ✓ | ✓ |

### Stage Applicability

| Stage | Core Rules (All Topologies) | AI/Agentic Rules (Topology A Only) | Coding Standards (All Topologies) |
|---|---|---|---|
| Application Design | TECH-PY-01, TECH-PY-02, TECH-PY-03 | TECH-PY-04, TECH-PY-05, TECH-PY-06 | TECH-PY-11 |
| Functional Design | TECH-PY-01, TECH-PY-03 | TECH-PY-04, TECH-PY-05, TECH-PY-06 | — |
| NFR Design | TECH-PY-02, TECH-PY-03 | TECH-PY-05, TECH-PY-06 | TECH-PY-10 |
| Infrastructure Design | TECH-PY-01, TECH-PY-02 | TECH-PY-05, TECH-PY-06 | TECH-PY-07, TECH-PY-11 |
| Code Generation | TECH-PY-01, TECH-PY-02, TECH-PY-03 | TECH-PY-04, TECH-PY-05, TECH-PY-06 | TECH-PY-07 through TECH-PY-11 |
| Build and Test | TECH-PY-01, TECH-PY-02, TECH-PY-03 | TECH-PY-04, TECH-PY-05, TECH-PY-06 | TECH-PY-07, TECH-PY-09, TECH-PY-11 |

### Dependency Summary

| Component | Technology | Applies to |
|---|---|---|
| REST API | FastAPI + Pydantic + APIRouter | All topologies |
| Database | PostgreSQL (via SQLAlchemy + Alembic) | All topologies |
| Authentication | OAuth2/OIDC (JWT validation + IdP abstraction) | All topologies |
| Agentic AI | LangGraph (StateGraph + checkpointing) | Topology A only |
| LLM Service | TFO LLM As A Service | Topology A only |
| Vector Database | TFO KB As A Service (recommended) or pgvector (accepted) | Topology A only |

### Python Libraries Reference

All libraries listed below are MIT-licensed unless noted otherwise. Libraries with non-MIT licenses MUST undergo a Black Duck OSS scan before use to verify license compliance.

| Purpose | Library | License | Notes |
|---|---|---|---|
| REST framework | `fastapi` + `uvicorn` | MIT | ASGI server |
| Data validation | `pydantic` | MIT | Request/response models |
| ORM | `sqlalchemy` + `asyncpg` | MIT | Async PostgreSQL access |
| Migrations | `alembic` | MIT | Version-controlled schema changes |
| JWT validation | `PyJWT` + `PyJWKClient` | MIT | Token verification using JWKS endpoint (Microsoft-recommended pattern) |
| OAuth2 / token acquisition | `msal` | MIT | Microsoft Authentication Library — client credentials, on-behalf-of, token refresh |
| Azure service auth | `azure-identity` | MIT | DefaultAzureCredential for managed identity access to Azure services |
| Structured logging | `structlog` or `python-json-logger` | MIT / BSD | JSON log output |
| HTTP client | `httpx` | BSD-3 | Async HTTP for inter-service calls |

> **OSS Compliance Note**: All third-party libraries used in production MUST be scanned via **Black Duck** to confirm license compliance before deployment. Libraries with copyleft licenses (GPL, LGPL, AGPL, SSPL) are prohibited unless an explicit EA/ARB exception is granted. Prefer MIT, BSD, or Apache 2.0 licensed libraries.

---

## Appendix: Anti-Pattern Quick Reference

| Anti-Pattern | Violated Rule | Applies to |
|---|---|---|
| Flask REST API | TECH-PY-01 | All topologies |
| MySQL/MongoDB Primary | TECH-PY-02 | All topologies |
| Custom session auth without OAuth2 | TECH-PY-03 | All topologies |
| MSAL imported in business logic (not abstracted) | TECH-PY-03 | All topologies |
| Accepting tokens without PKCE validation | TECH-PY-03 | All topologies |
| CrewAI Orchestration | TECH-PY-04 | Topology A only |
| Direct OpenAI Calls | TECH-PY-05 | Topology A only |
| Third-party vector DB direct use (Pinecone, Weaviate, Milvus, ChromaDB, Qdrant) | TECH-PY-06 | Topology A only |
