---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "api-performance-python", "opt_in": "tfo-standards/04-development-architecture/performance/api-performance-python.opt-in.md", "phases": ["inception", "plan"], "triggers": ["Python backend APIs using FastAPI or related tooling"]}}
---
# API Performance — Python Rules (FastAPI / SQLAlchemy / asyncpg)

## Overview

Python-specific performance rules for FastAPI, SQLAlchemy async, asyncpg, httpx, and Redis backends. Covers async patterns, ORM optimization, connection management, caching, and memory efficiency. These complement the common API performance rules (PERF-01 to PERF-11) with Python/FastAPI-specific detection patterns and code examples.

**Enforcement**: Applied during Code Generation and Code Review stages when Python API code is being written or reviewed. Applied automatically to all `*.py` files.

---

## Rule PERF-PY-01: Use Async Frameworks for I/O-Bound APIs

**Rule**: All API endpoints performing I/O operations MUST use `async def` with async libraries. Sync frameworks (Flask, Django without ASGI) blocking on I/O are a critical performance defect.

**Detection Patterns**:
- `requests.get()`, `requests.post()` inside async handlers
- Flask/Django sync views making external calls
- `def` (not `async def`) route handlers that perform I/O

**Fix**:
```python
# ❌ Sync — blocks thread during I/O
@app.route("/users/<int:user_id>")
def get_user(user_id):
    user = requests.get(f"{USER_SERVICE}/users/{user_id}").json()
    return user

# ✅ Async — non-blocking (uses shared client per PERF-PY-07)
@app.get("/users/{user_id}")
async def get_user(user_id: int, request: Request):
    client = request.app.state.http_client
    response = await client.get(f"{USER_SERVICE}/users/{user_id}")
    return response.json()
```

**Verification**:
- All FastAPI route handlers use `async def` (not `def`) for I/O operations
- `requests` library is not used — replaced with `httpx` (async)
- No sync database calls in async handlers

---

## Rule PERF-PY-02: Parallelize Independent Async Calls

**Rule**: Sequential `await` calls with no data dependency MUST be parallelized using `asyncio.gather()`. Sequential awaits are a latency defect.

**Detection Patterns**:
- Multiple `await` statements in sequence where the second doesn't depend on the first
- Independent data fetching done sequentially

**Fix**:
```python
import asyncio

# ❌ Sequential — total time = A + B
user = await get_user(user_id)
orders = await get_orders(user_id)

# ✅ Parallel — total time = max(A, B)
user, orders = await asyncio.gather(
    get_user(user_id),
    get_orders(user_id),
)
```

**Controlled Concurrency** (for many parallel calls):
```python
semaphore = asyncio.Semaphore(5)

async def limited_fetch(url):
    async with semaphore:
        return await client.get(url)

results = await asyncio.gather(*[limited_fetch(url) for url in urls])
```

**Verification**:
- No sequential awaits where parallelization is possible
- `asyncio.gather()` used for independent async operations
- Semaphore used when parallelizing many calls (prevent resource exhaustion)

---

## Rule PERF-PY-03: Never Use Blocking Calls in Async Context

**Rule**: Synchronous blocking calls inside `async def` functions are PROHIBITED. They block the entire event loop, stalling all concurrent requests.

**Detection Patterns**:
- `time.sleep()` inside `async def`
- `requests.get()` / `requests.post()` inside `async def`
- Sync file I/O (`open()`, `read()`, `write()`) inside `async def`
- CPU-bound computation directly on event loop

**Fix**:
```python
# ❌ Bad — blocks event loop
async def handler():
    time.sleep(5)
    data = requests.get(url)

# ✅ Good — non-blocking (uses shared client per PERF-PY-07)
async def handler(request: Request):
    await asyncio.sleep(5)
    client = request.app.state.http_client
    data = await client.get(url)

# ✅ CPU-bound — offload to process pool (bypasses GIL)
import asyncio
from concurrent.futures import ProcessPoolExecutor

process_pool = ProcessPoolExecutor(max_workers=4)  # Create at app startup

async def handler():
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(process_pool, cpu_heavy_function, args)

# Note: ThreadPoolExecutor (None) is for blocking I/O only, not CPU-bound work.
```

**Verification**:
- No `time.sleep()` in async handlers (use `asyncio.sleep()`)
- No `requests` library in async code (use `httpx`)
- No sync file I/O in async handlers (use `aiofiles`)
- CPU-bound work uses `ProcessPoolExecutor` with `run_in_executor()` (not `ThreadPoolExecutor`/`None`)
- `ThreadPoolExecutor` (or `None`) used only for blocking I/O with no async alternative

---

## Rule PERF-PY-04: SQLAlchemy Eager Loading (N+1 Prevention)

**Rule**: Accessing relationship attributes in loops without eager loading is a critical N+1 query defect. Use `selectinload` or `joinedload` for all relationships accessed after the initial query.

**Detection Patterns**:
- Accessing `model.relationship` attribute inside a loop
- Lazy-loaded relationships triggering separate queries per iteration
- ORM relationship access without `.options()` in the query

**Fix**:
```python
from sqlalchemy.orm import selectinload, joinedload

# ❌ N+1 — lazy load per iteration
orders = (await session.execute(select(Order))).scalars().all()
for order in orders:
    print(order.customer.name)

# ✅ Eager load
orders = (await session.execute(
    select(Order).options(selectinload(Order.customer))
)).scalars().all()
```

**When to use which**:
- `selectinload`: For one-to-many relationships (emits SELECT ... WHERE id IN (...))
- `joinedload`: For many-to-one or one-to-one relationships (emits JOIN)
- `subqueryload`: For complex relationships with filters

**Verification**:
- No relationship attribute access in loops without eager loading configured
- All queries with iterated relationship access use `.options(selectinload/joinedload)`
- Query count is proportional to number of relationship types, not number of rows

---

## Rule PERF-PY-05: SQLAlchemy Projections (Avoid Full Model Loads)

**Rule**: Queries MUST select only the columns needed. Fetching full ORM models when only 2-3 fields are used is a memory and bandwidth defect.

**Detection Patterns**:
- `select(Model)` when only `Model.id` and `Model.name` are needed
- `.all()` followed by accessing only a subset of attributes
- Full model serialization for list endpoints

**Fix**:
```python
from sqlalchemy import select

# ❌ Bad — loads all columns
users = (await session.execute(select(User).filter(User.is_active))).scalars().all()

# ✅ Good — projection
stmt = select(User.id, User.name, User.email).where(User.is_active == True)
results = (await session.execute(stmt)).all()
```

**Verification**:
- List/collection queries select specific columns (not full models)
- Only detail endpoints (single resource by ID) use full model loads
- Projections match the response DTO fields (no over-fetching)

---

## Rule PERF-PY-06: Database Connection Pooling and Session Lifecycle

**Rule**: SQLAlchemy engine MUST have explicit connection pool configuration tuned for expected concurrency. Sessions MUST be managed with context managers to guarantee connection return to the pool. Default pool settings are insufficient for production.

**Required Pool Configuration**:
```python
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=1800,
    pool_pre_ping=True,
    echo=False,
)

async_session_factory = async_sessionmaker(engine, expire_on_commit=False)
```

**Pool Guidelines**:
- `pool_size`: Set to expected concurrent DB operations (not total users)
- `max_overflow`: 50% of pool_size (burst capacity)
- `pool_recycle`: Less than database connection timeout (PostgreSQL default: 0 = no timeout). Critical when running behind PgBouncer or connection proxies that may have shorter idle timeouts
- `pool_pre_ping`: Always True (prevents "connection already closed" errors)

**Session Lifecycle Management**:

Improper session handling leads to connection leaks, stale data, and pool exhaustion — symptoms that only manifest under load.

```python
# ❌ Bad — connection leak on exception
session = async_session_factory()
result = await session.execute(stmt)
await session.close()

# ✅ Good — context manager guarantees cleanup
async with async_session_factory() as session:
    result = await session.execute(stmt)
```

**FastAPI Dependency Pattern** (recommended):
```python
# ❌ Bad — creates engine per request
async def get_db():
    engine = create_async_engine(DATABASE_URL)
    async with AsyncSession(engine) as session:
        yield session

# ✅ Good — reuses app-level factory
async def get_db():
    async with async_session_factory() as session:
        yield session
```

**Do Not Hold Sessions Across Unrelated I/O**:
```python
# ❌ Bad — holds pool connection during external call
async with async_session_factory() as session:
    users = (await session.execute(select(User))).scalars().all()
    external_data = await external_api_call()
    orders = (await session.execute(select(Order))).scalars().all()

# ✅ Good — release session between unrelated operations
async with async_session_factory() as session:
    users = (await session.execute(select(User))).scalars().all()

external_data = await external_api_call()

async with async_session_factory() as session:
    orders = (await session.execute(select(Order))).scalars().all()
```

**Why `expire_on_commit=False`**:
- After `session.commit()`, SQLAlchemy expires all loaded attributes by default
- Accessing any attribute on a committed object triggers an implicit lazy load (I/O)
- In async context, this implicit I/O raises `MissingGreenlet` errors or blocks the event loop
- `expire_on_commit=False` prevents this by keeping attribute values in memory after commit

**Verification**:
- `create_async_engine` has explicit pool configuration (not defaults)
- `pool_pre_ping=True` is set
- `pool_recycle` is configured (prevents stale connections)
- `echo=False` in production (no SQL logging on every query)
- All session usage wrapped in `async with` context managers (no manual `.close()` calls)
- Session factory is an app-level singleton (not created per request)
- `expire_on_commit=False` is set on the session factory
- Sessions are not held open during non-database I/O (external API calls, file operations)
- No engine creation inside request-scoped dependencies

---

## Rule PERF-PY-07: HTTP Client Reuse (Shared httpx.AsyncClient)

**Rule**: HTTP clients MUST be shared across requests. Creating a new `httpx.AsyncClient()` per request wastes connection setup time and prevents HTTP/2 multiplexing.

**Detection Patterns**:
- `async with httpx.AsyncClient() as client:` inside a route handler (creates per request)
- `httpx.AsyncClient()` instantiated in service method (not shared)

**Fix**:
```python
from contextlib import asynccontextmanager
import httpx

@asynccontextmanager
async def lifespan(app):
    app.state.http_client = httpx.AsyncClient(
        timeout=httpx.Timeout(10.0, connect=5.0),
        limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
    )
    yield
    await app.state.http_client.aclose()

app = FastAPI(lifespan=lifespan)

@app.get("/users/{user_id}")
async def get_user(user_id: int, request: Request):
    client = request.app.state.http_client
    response = await client.get(f"{USER_SERVICE}/users/{user_id}")
    return response.json()
```

**Verification**:
- No `httpx.AsyncClient()` created per request
- Shared client created at app startup (via lifespan or equivalent)
- Client configured with explicit timeout and connection limits
- Client properly closed at app shutdown

---

## Rule PERF-PY-08: Explicit Per-Library Timeout Configuration

**Rule**: Every outbound call MUST have explicit timeouts configured using the library's timeout API. Python's default of no timeout is a production hazard.

**Configuration by Library**:
```python
# httpx — standard API calls
client = httpx.AsyncClient(
    timeout=httpx.Timeout(connect=5.0, read=10.0, write=5.0, pool=5.0)
)

# httpx — AI/LLM service client (per PERF-07 AI tier)
llm_client = httpx.AsyncClient(
    timeout=httpx.Timeout(connect=5.0, read=120.0, write=10.0, pool=10.0),
    limits=httpx.Limits(max_connections=50, max_keepalive_connections=10),
)

# httpx — AI/LLM streaming (short read timeout for first-token detection)
llm_streaming_client = httpx.AsyncClient(
    timeout=httpx.Timeout(connect=5.0, read=10.0, write=10.0, pool=10.0),
    limits=httpx.Limits(max_connections=50, max_keepalive_connections=10),
)

# requests (sync — background workers only)
response = requests.get(url, timeout=(3.05, 10))

# SQLAlchemy — statement timeout
engine = create_async_engine(
    url,
    connect_args={"server_settings": {"statement_timeout": "10000"}}
)

# Redis
redis_client = redis.asyncio.from_url(
    "redis://localhost", socket_timeout=5.0, socket_connect_timeout=3.0
)
```

**LLM Streaming Total Timeout Pattern**:
```python
import asyncio

async def stream_llm_response(prompt: str, max_stream_duration: float = 180.0):
    """Dual timeout: httpx read (10s) for first-token, asyncio.timeout for total stream."""
    async with asyncio.timeout(max_stream_duration):
        async with llm_streaming_client.stream(
            "POST", LLM_SERVICE_URL, json={"prompt": prompt}
        ) as response:
            response.raise_for_status()
            async for chunk in response.aiter_text():
                yield chunk
```

**Verification**:
- All httpx clients have explicit `Timeout` configuration
- AI/LLM service clients use extended timeout per PERF-07 AI tier (read=120s, not 10s)
- LLM streaming uses dual-timeout pattern (httpx read for first-token + asyncio.timeout for total stream)
- SQLAlchemy has `statement_timeout` configured
- Redis has `socket_timeout` and `socket_connect_timeout`
- No outbound call uses default/infinite timeout

---

## Rule PERF-PY-09: Deferred Imports for Heavy Modules

**Rule**: Heavy libraries used only in rare code paths MUST use deferred (lazy) imports inside the function, not at module top-level. Reduces cold-start time and memory footprint in containerized deployments. Note: `from X import Y` does NOT save memory vs `import X` — CPython loads the full module into `sys.modules` regardless of syntax.

**Detection Patterns**:
- Top-level imports of heavy libraries (pandas, numpy, boto3, scipy) used only in rare code paths
- Cold-start time exceeding targets due to eager loading of unused dependencies
- Large modules imported at top level but used only in optional/infrequent operations

**Fix**:
```python
# ❌ Bad — pandas loaded even if generate_report() is never called
import pandas as pd

def generate_report(data: list[dict]):
    df = pd.DataFrame(data)
    return df.to_csv()

# ✅ Good — deferred import
def generate_report(data: list[dict]):
    from pandas import DataFrame
    df = DataFrame(data)
    return df.to_csv()

# ❌ Bad — boto3 loaded at startup for a rare operation
import boto3

def upload_to_s3(file_path: str):
    s3 = boto3.client("s3")
    s3.upload_file(file_path, "bucket", "key")

# ✅ Good — deferred
def upload_to_s3(file_path: str):
    from boto3 import client as boto3_client
    s3 = boto3_client("s3")
    s3.upload_file(file_path, "bucket", "key")
```

**Verification**:
- Heavy libraries used only in rare code paths are imported inside the function (not top-level)
- Top-level imports are acceptable for lightweight or always-used libraries (standard library, httpx, pydantic, FastAPI, SQLAlchemy)
- No assumption that `from X import Y` saves memory vs `import X` — only deferred imports avoid module loading

---

## Rule PERF-PY-10: Redis and In-Memory Caching

**Rule**: Implement tiered caching: Redis for distributed cache, in-memory for hot/local data. Both MUST have explicit TTLs. Implements PERF-02 (Distributed Cache for Stable Data) with Python-specific libraries.

**Redis Cache-Aside (async)**:
```python
import redis.asyncio as aioredis
import json

redis_client = aioredis.from_url("redis://localhost")

async def get_cached_user(user_id: int) -> dict:
    key = f"user:{user_id}"
    cached = await redis_client.get(key)
    if cached:
        return json.loads(cached)
    user = await db.get_user(user_id)
    await redis_client.set(key, json.dumps(user), ex=3600)
    return user
```

**In-Memory Cache (single instance)**:
```python
from functools import lru_cache
from cachetools import TTLCache

# Static config
@lru_cache(maxsize=256)
def get_config_value(key: str) -> str:
    return load_from_file(key)

# Data with TTL
cache = TTLCache(maxsize=1000, ttl=300)

async def get_feature_flags(tenant_id: str) -> dict:
    if tenant_id in cache:
        return cache[tenant_id]
    flags = await db.get_flags(tenant_id)
    cache[tenant_id] = flags
    return flags
```

**Verification**:
- Frequently accessed stable data uses Redis or in-memory cache
- All cache entries have explicit TTL (no unbounded caching)
- Cache invalidation strategy is documented
- Redis uses async client (`redis.asyncio`)
- `lru_cache` used only for truly static data (no TTL = never expires)

---

## Rule PERF-PY-11: Structured Logging with structlog

**Rule**: Use `structlog` with key-value pairs. Never use f-strings in log statements — they're evaluated even when the log level is disabled.

**Detection Patterns**:
- `logger.info(f"User {user_id} placed order {order_id}")`
- String concatenation in log calls
- `print()` statements in production code

**Fix**:
```python
import structlog

logger = structlog.get_logger()

# ❌ Bad — f-string evaluated even if log level is WARNING
logger.info(f"User {user_id} placed order {order_id}")

# ✅ Good — lazy evaluation, structured, searchable
logger.info("order_placed", user_id=user_id, order_id=order_id)
```

**Verification**:
- All log statements use structlog with key-value parameters
- No f-string or string concatenation in log calls
- No `print()` statements in production code
- Log levels are appropriate (DEBUG for development, INFO for operations)

**Dual-Stream Implementation** (when AGENTIC-FW-13 / OBS-05 are enabled):

When the agentic framework or observability extensions require full decision audit trails, implement a dual-stream pattern: an operational logger (PERF-09 compliant) and an audit logger (AGENTIC-FW-13 compliant). See PERF-09 "Scope Clarification" for the architecture.

```python
import structlog
import asyncio
import time
from datetime import datetime, timezone
from typing import Any

logger = structlog.get_logger()


class AuditLogger:
    """Async buffered audit logger. Does NOT block request hot path."""

    def __init__(self, buffer_size: int = 50, flush_interval: float = 2.0):
        self._buffer: list[dict[str, Any]] = []
        self._buffer_size = buffer_size
        self._flush_interval = flush_interval
        self._flush_task: asyncio.Task | None = None

    async def start(self):
        self._flush_task = asyncio.create_task(self._flush_loop())

    async def stop(self):
        await self._flush_buffer()
        if self._flush_task:
            self._flush_task.cancel()

    async def log_decision(self, trace_id: str, tenant_id: str, node_id: str, **kwargs):
        entry = {
            "trace_id": trace_id, "tenant_id": tenant_id, "node_id": node_id,
            "timestamp": datetime.now(timezone.utc).isoformat(), **kwargs,
        }
        self._buffer.append(entry)
        if len(self._buffer) >= self._buffer_size:
            asyncio.create_task(self._flush_buffer())

    async def _flush_loop(self):
        while True:
            await asyncio.sleep(self._flush_interval)
            await self._flush_buffer()

    async def _flush_buffer(self):
        if not self._buffer:
            return
        batch, self._buffer = self._buffer, []
        try:
            await self._write_to_audit_backend(batch)
        except Exception:
            self._buffer = batch + self._buffer
            logger.warning("audit_flush_failed", queued_entries=len(batch))

    async def _write_to_audit_backend(self, entries: list[dict]):
        ...  # Replace with audit store client (Kafka, S3, audit DB)


audit_logger = AuditLogger()


async def execute_workflow_node(ctx, node):
    start_time = time.monotonic()
    selected_tool = ...
    llm_reasoning_output = ...
    selection_reasoning = ...
    grounding_result = ...
    duration_ms = (time.monotonic() - start_time) * 1000

    # Operational log (≤1KB, PERF-09)
    logger.info("node_executed",
        trace_id=ctx.trace_id, tenant_id=ctx.tenant_id, node_id=node.id,
        tool_name=selected_tool.name, duration_ms=round(duration_ms, 1),
        status="success", confidence=0.92,
    )

    # Audit log (detailed, async, AGENTIC-FW-13)
    await audit_logger.log_decision(
        trace_id=ctx.trace_id, tenant_id=ctx.tenant_id, node_id=node.id,
        reasoning_summary=llm_reasoning_output,
        tool_selection_rationale=selection_reasoning,
        alternatives_considered=["tool_b", "tool_c"],
        confidence_score=0.92,
        sources_used=["workday_api_response", "leave_policy_v3"],
        input_context_hash="sha256:abc123",
        output_grounding_check=grounding_result,
    )
```

**Verification** (updated for dual-stream):
- All operational log statements use structlog with key-value parameters
- No f-string or string concatenation in log calls
- No `print()` statements in production code
- Log levels are appropriate (DEBUG for development, INFO for operations)
- Audit logger is async/buffered and does NOT block request processing
- Both streams share the same `trace_id` for cross-correlation (OBS-02)
- Audit entries comply with SECURITY-03 (no raw PII/tokens — redact before audit write)
- Audit logger queues locally on backend failure (no silent data loss)

---

## Rule PERF-PY-12: Cursor-Based Pagination for FastAPI

**Rule**: List endpoints MUST implement server-side pagination with enforced maximum page size.

**Implementation Pattern**:
```python
@app.get("/api/v1/orders")
async def list_orders(
    cursor: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    limit = min(limit, 100)
    stmt = (
        select(Order).where(Order.id > cursor)
        .order_by(Order.id).limit(limit + 1)
    )
    results = (await session.execute(stmt)).scalars().all()
    has_next = len(results) > limit
    page_results = results[:limit]
    return {
        "data": [order.to_dict() for order in page_results],
        "pagination": {
            "next_cursor": page_results[-1].id if page_results else None,
            "page_size": limit,
            "has_next": has_next,
        },
    }
```

**Verification**:
- All collection endpoints have `limit` parameter with maximum cap (≤100)
- Server-side enforcement exists (not just client-side validation)
- Pagination response includes cursor/next page information
- No endpoint returns unbounded results

---

## Rule PERF-PY-13: Response Compression (FastAPI)

**Rule**: Enable GZip or Brotli compression for all text-based responses exceeding the minimum size threshold. Implements PERF-03 (Response Compression) for FastAPI/Starlette.

**Detection Patterns**:
- No compression middleware in the FastAPI application setup
- Latency-sensitive streaming endpoints where the `minimum_size` initial-chunk hold delays time-to-first-byte
- Binary file downloads routed through compression middleware unnecessarily

**GZip Implementation** (standard):
```python
from starlette.middleware.gzip import GZipMiddleware

app = FastAPI()
app.add_middleware(GZipMiddleware, minimum_size=500)  # Only compress responses >500 bytes
```

**Brotli Implementation** (better compression ratio for text):
```python
# pip install brotli-asgi
from brotli_asgi import BrotliMiddleware

app = FastAPI()
app.add_middleware(BrotliMiddleware, minimum_size=500)
```

**Interaction with StreamingResponse**:
```python
# GZipMiddleware uses zlib.compressobj (incremental), but the minimum_size check
# holds initial chunks to determine if compression applies — delays time-to-first-byte.
# For latency-sensitive streaming, bypass compression:
from starlette.responses import StreamingResponse

@app.get("/export/large-data")
async def export_data():
    async def generate():
        ...
    response = StreamingResponse(generate(), media_type="application/x-ndjson")
    response.headers["Content-Encoding"] = "identity"
    return response
```

**Excluding Already-Compressed Responses**:
- Binary downloads (images, PDFs, ZIPs) gain nothing from re-compression
- Verify custom endpoints returning binary data are not routed through compression

**Verification**:
- `GZipMiddleware` or `BrotliMiddleware` is configured in the FastAPI application
- Minimum size threshold is set (not compressing tiny responses)
- Responses include `Content-Encoding: gzip` (or `br`) header for large text payloads
- Streaming endpoints are not broken by compression middleware buffering
- Binary/already-compressed responses are excluded from compression

---

## Rule PERF-PY-14: Avoid Memory-Heavy Patterns

**Rule**: Code MUST avoid patterns that load large datasets entirely into memory. Use streaming, generators, and server-side cursors for large data processing.

**Detection Patterns**:
- `.fetchall()` on queries returning thousands of rows
- List comprehensions on large datasets that could be generators
- String concatenation in loops (quadratic memory)
- Loading entire file contents when streaming is possible

**Fix**:
```python
# ❌ Bad — all rows in memory
results = (await session.execute(stmt)).scalars().all()

# ✅ Good — server-side cursor
async with session.stream(stmt) as result:
    async for row in result.scalars():
        await process(row)

# ❌ Bad — full list in memory
data = [transform(x) for x in huge_list]

# ✅ Good — generator
data = (transform(x) for x in huge_list)

# ❌ Bad — O(n²) string concat
output = ""
for item in items:
    output += str(item) + "\n"

# ✅ Good — O(n)
output = "\n".join(str(item) for item in items)
```

**Verification**:
- No `.all()` or `.fetchall()` on queries expected to return >1000 rows (use streaming)
- Generators used instead of list comprehensions for large datasets
- No string concatenation in loops (use `"".join()`)
- File processing uses streaming (not `read()` entire file into memory)

---

## Rule PERF-PY-15: Parallelized Independent Async Calls (Advanced)

**Rule**: When multiple independent external calls are needed in a single handler, they MUST be parallelized. Additionally, implement controlled concurrency for fan-out patterns.

**Advanced Patterns**:
```python
async def fetch_all_with_fallback(urls: list[str]) -> list[dict]:
    async def safe_fetch(url: str) -> dict | None:
        try:
            response = await client.get(url, timeout=5.0)
            return response.json()
        except Exception:
            logger.warning("fetch_failed", url=url)
            return None

    results = await asyncio.gather(*[safe_fetch(url) for url in urls])
    return [r for r in results if r is not None]

async def batch_process(items: list, max_concurrent: int = 10):
    semaphore = asyncio.Semaphore(max_concurrent)

    async def limited(item):
        async with semaphore:
            return await process_item(item)

    return await asyncio.gather(*[limited(item) for item in items])
```

**Verification**:
- Multiple independent awaits are parallelized (not sequential)
- Fan-out patterns use semaphore for bounded concurrency
- Partial failures in parallel calls are handled (not all-or-nothing)
- Maximum concurrency is configured (not unbounded gather of 1000 calls)

---

## Stage Applicability Matrix

| PERF-PY Rule | App Design | NFR Design | Code Gen | Code Review |
|--------------|:---:|:---:|:---:|:---:|
| PERF-PY-01 (Async Frameworks) | ✓ | ✓ | ✓ | ✓ |
| PERF-PY-02 (Parallel Async) | N/A | N/A | ✓ | ✓ |
| PERF-PY-03 (No Blocking in Async) | N/A | N/A | ✓ | ✓ |
| PERF-PY-04 (SQLAlchemy N+1) | N/A | N/A | ✓ | ✓ |
| PERF-PY-05 (SQLAlchemy Projections) | N/A | N/A | ✓ | ✓ |
| PERF-PY-06 (DB Pool + Session Lifecycle) | ✓ | ✓ | ✓ | ✓ |
| PERF-PY-07 (HTTP Client Reuse) | N/A | ✓ | ✓ | ✓ |
| PERF-PY-08 (Explicit Timeouts) | N/A | ✓ | ✓ | ✓ |
| PERF-PY-09 (Deferred Imports) | N/A | N/A | ✓ | ✓ |
| PERF-PY-10 (Redis + In-Memory Cache) | ✓ | ✓ | ✓ | ✓ |
| PERF-PY-11 (Structured Logging) | N/A | N/A | ✓ | ✓ |
| PERF-PY-12 (Pagination) | ✓ | N/A | ✓ | ✓ |
| PERF-PY-13 (Response Compression) | N/A | N/A | ✓ | ✓ |
| PERF-PY-14 (Memory-Heavy Patterns) | N/A | N/A | ✓ | ✓ |
| PERF-PY-15 (Advanced Parallel Async) | N/A | N/A | ✓ | ✓ |
