# API Performance (Python/FastAPI) — Opt-In

**Extension**: API Performance — Python Rules (FastAPI/SQLAlchemy/asyncpg)

## Opt-In Prompt

Would you like to enable **API Performance (Python)** rules for this project?

This extension enforces Python-specific performance rules for FastAPI, SQLAlchemy, and async Python backends:
- Async framework enforcement (FastAPI async def, httpx over requests)
- Parallel async calls with asyncio.gather() and semaphore concurrency control
- Blocking call detection in async context (time.sleep, requests.get, sync file I/O)
- SQLAlchemy N+1 prevention (eager loading with selectinload/joinedload)
- SQLAlchemy projections (select only needed columns, not full models)
- Database connection pooling and session lifecycle (pool configuration, context manager enforcement, expire_on_commit, session scoping in FastAPI dependencies)
- HTTP client reuse (shared httpx.AsyncClient via app lifespan)
- Explicit per-library timeout configuration (httpx, SQLAlchemy, Redis, LLM streaming dual-timeout)
- Deferred imports for heavy modules (lazy load pandas/boto3/numpy only when code path is reached)
- Redis + in-memory caching patterns (implements PERF-02 with aioredis, lru_cache, TTLCache)
- Structured logging with structlog (key-value, not f-strings; dual-stream audit pattern)
- Cursor-based pagination for FastAPI endpoints
- Response compression (GZipMiddleware/BrotliMiddleware, streaming interaction handling, binary exclusion)
- Memory-heavy pattern avoidance (generators over lists, server-side cursors, streaming)

**Enable if**: Your project uses Python (FastAPI, SQLAlchemy, asyncpg, httpx) for backend API development.

**Skip if**: Your project does not use Python for backend APIs.

---

**Options**:
- **A)** Yes — Enable Python Performance rules
- **B)** No — Skip this extension

