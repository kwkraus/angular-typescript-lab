---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "api-performance-common", "opt_in": "tfo-standards/04-development-architecture/performance/api-performance-common.opt-in.md", "phases": ["inception", "plan"], "triggers": ["API latency, throughput, rate limits, or scalability"]}}
---
# API Performance — Common Rules (All Languages)

## Overview

Cross-cutting performance rules applicable to all backend API code regardless of language or framework. These rules detect common performance anti-patterns during code generation and code review, providing concrete detection patterns and fixes.

**Enforcement**: Applied during Code Generation and Code Review stages when backend API code is being written or reviewed. Findings are classified by severity (High/Medium/Low). High severity findings are blocking.

**Guardrails**:
- Prefer safe, minimal-risk fixes first
- Never change API behavior/contracts unless explicitly requested
- Never weaken security for performance
- Always document cache invalidation strategies
- Any architectural suggestion must include a minimal rollout plan
- Recommend feature flags for risky performance changes in production
- Include rollback steps for any change that modifies data access patterns
- Never optimize without measurement — **at Code Review and on existing code**, all performance changes MUST be backed by profiling data, load test results, or APM metrics. No "it should be faster" assumptions without evidence. **At Code Generation on new code**, no measurements exist yet; apply the rules below as preventive defaults and record the NFR-defined targets as the basis for later validation. This guardrail prohibits speculative *re-optimization* of working code — it does not defer application of these standards
- Never sacrifice readability for micro-optimization — code clarity takes precedence over marginal performance gains. Optimize only proven bottlenecks, not speculative hot paths
- Never remove data validation for speed — input validation, schema checks, and business rule enforcement MUST NOT be bypassed for performance. An invalid state is worse than a slow response
- Performance fixes MUST NOT break existing tests — any optimization that causes test failures indicates a behavior change, not just a speed improvement. Fix the optimization, not the test
- Cache poisoning awareness — never cache error responses, partial data, or user-specific data in shared caches. Always verify cache contents represent valid, complete, correct-scope data

---

## Performance Targets — Source of Truth

This extension does **not** define your project's performance targets. Numeric values are sourced from the NFR artifacts produced earlier in the workflow:

| Value needed | Source artifact | Consumed by |
|---|---|---|
| Response time target (`< X ms for Y% of requests`) | `aidlc-docs/construction/{unit-name}/nfr-requirements/nfr-requirements.md` | PERF-07, PERF-17 |
| Throughput (requests/second) | same | PERF-06 |
| Concurrent users | same | PERF-06 |
| Latency / optimization strategy | `aidlc-docs/construction/{unit-name}/nfr-design/nfr-design-patterns.md` | PERF-02, PERF-07 |

**Precedence**: where an NFR artifact defines a value, it governs. The baseline tables in PERF-02 (TTLs), PERF-05 (page sizes), and PERF-07 (timeouts) are **fallback defaults**, for use only when no NFR value exists. Any deviation from an NFR-defined target MUST be documented with measured justification.

**If NFR artifacts do not yet exist** (e.g. this extension is applied during Code Review of an existing codebase), use the baseline tables and flag the absent targets as a finding — do not invent targets.

---

## Rule PERF-01: Asynchronous Programming

**Rule**: All I/O-bound operations in API handlers MUST use asynchronous programming. Blocking calls in async contexts are a critical performance defect.

**Detection Patterns**:
- `.Result`, `.Wait()`, `time.sleep()`, sync file I/O inside async handlers
- Sync HTTP clients (`requests.get()`) inside async endpoints
- Blocking database calls in async context
- Mixed sync/async in the same call chain

**Rules**:
- Convert to async end-to-end — never mix sync and async in the same request path
- All I/O operations (DB, HTTP, file, message queue) MUST use async variants
- CPU-bound work MUST be offloaded to a thread/process pool (not run on the event loop)
- No blocking call is permitted inside an `async def` handler

**Verification**:
- No `time.sleep()`, `requests.get()`, or sync file I/O inside async handlers
- All DB operations use async drivers/sessions
- All outbound HTTP calls use async clients
- CPU-bound operations are offloaded via `run_in_executor` or equivalent

---

## Rule PERF-02: Distributed Cache for Stable Data

**Rule**: Frequently accessed, slowly-changing data MUST be cached using Redis or equivalent distributed cache. Repeated database calls for reference/master/configuration data are a performance defect.

**Detection Patterns**:
- Same DB query executed on every request for data that changes infrequently (config, feature flags, reference data, user roles)
- Secrets or configuration fetched from external service per request

**Cache-Aside Pattern** (MANDATORY):
```
cached = cache.get(key)
if cached: return cached
data = db.query(...)
cache.set(key, data, ttl=appropriate_ttl)
return data
```

**TTL Guidelines**:
| Data Type | TTL | Invalidation |
|-----------|-----|-------------|
| Feature flags | 60s | Event-driven or short TTL |
| Reference data (countries, categories) | 3600s | On admin update |
| User configuration | 300s | On user settings change |
| Secrets/credentials | In-memory, 3600s | Periodic refresh |

**Rules**:
- Every cache entry MUST have a defined TTL (no infinite caching without explicit justification)
- Cache invalidation strategy MUST be documented for each cached data type
- Secrets cached in memory MUST NEVER be logged
- Cache miss metrics MUST be tracked (high miss rate indicates bad TTL or key design)

**Verification**:
- Reference/config data is cached (not re-queried per request)
- Cache entries have defined TTLs
- Cache invalidation strategy is documented
- No secrets are fetched from external stores on every request (cached in memory)
- Cache metrics (hit/miss rate) are emitted

---

## Rule PERF-03: Response Compression

**Rule**: All text-based API responses MUST be compressed using Gzip or Brotli middleware. Missing compression is a performance defect for any response exceeding 500 bytes.

**Detection Patterns**:
- No compression middleware configured in the application
- Missing `Content-Encoding` header on JSON/HTML/XML responses
- Large JSON responses (>1KB) sent uncompressed

**Rules**:
- Enable Gzip/Brotli compression middleware at the application level
- Set minimum size threshold (default: 500 bytes — don't compress tiny responses)
- Exclude already-compressed content types (images, video, pre-compressed files)
- Verify compression is active in response headers

**Verification**:
- Compression middleware is configured in the application setup
- API responses include `Content-Encoding: gzip` (or `br`) header for text-based responses >500 bytes
- Minimum size threshold is configured (not compressing tiny responses)

---

## Rule PERF-04: No Sleep or Artificial Delays

**Rule**: Using `sleep()` or equivalent blocking delays to wait for state changes is PROHIBITED. Replace with async signaling, event-driven patterns, or exponential backoff with proper async waits.

**Detection Patterns**:
- `time.sleep()`, `Thread.Sleep()`, `setTimeout` (as polling mechanism)
- `asyncio.sleep()` used as polling loop (acceptable only with bounded retries and backoff)
- Busy-wait loops checking a condition repeatedly

**Rules**:
- Replace polling with event-driven patterns (callbacks, pub/sub, webhooks)
- If polling is unavoidable, use exponential backoff with maximum retry count
- Never use synchronous sleep in async contexts (blocks entire event loop)
- Async sleep is acceptable only for: rate limiting, bounded retry backoff, or test fixtures

**Verification**:
- No `time.sleep()` or equivalent blocking sleep in production API code
- Polling patterns use async sleep with exponential backoff and bounded retries
- Event-driven alternatives are used where feasible

---

## Rule PERF-05: Pagination for Large Result Sets

**Rule**: All collection/list endpoints MUST enforce server-side pagination. Unbounded queries that return all records are a critical performance defect.

**Detection Patterns**:
- Queries without `LIMIT`/`TOP`/`Take()` on collection endpoints
- Unbounded `.all()` or `.fetchall()` without result limiting
- List endpoints missing `page`/`pageSize` or `cursor`/`limit` parameters

**Rules**:
- Default page size: 20 items (configurable per endpoint)
- Maximum page size: 100 items (hard limit — reject requests exceeding this)
- Use offset-based pagination for standard CRUD views
- Use cursor-based pagination for high-volume or append-only data
- Include total count only when feasible (skip for expensive COUNT queries on large tables)

**Verification**:
- No collection endpoint returns unbounded results
- Page size has a maximum limit enforced server-side (not just client-suggested)
- Default page size is reasonable (20-50, not 1000)
- Pagination parameters are validated and constrained

---

## Rule PERF-06: Connection Pooling

**Rule**: All database and HTTP client connections MUST use connection pools. Creating new connections per request is a critical performance defect.

**Detection Patterns**:
- New database connection created per request (not using pool)
- New HTTP client instantiated per request (not shared)
- Missing pool configuration (using framework defaults without tuning)
- Pool exhaustion errors in logs (indicates under-sized pool)

**Rules**:
- Database connections MUST use a pool with configured: pool_size, max_overflow, pool_timeout, pool_recycle
- HTTP clients MUST be shared across requests (created at app startup, closed at shutdown)
- Pool size MUST be configured based on expected concurrency (not left at framework default)
- Pool health checks MUST be enabled (pre-ping or equivalent)
- Connection recycling MUST be configured to prevent stale connections

**Verification**:
- Database engine/session uses connection pooling with explicit configuration
- HTTP clients are shared (singleton or app-lifespan scoped)
- Pool size is explicitly configured (not relying on defaults)
- Pool health checks are enabled

---

## Rule PERF-07: Optimized Timeouts

**Rule**: Every external call (HTTP, database, message queue) MUST have an explicit timeout configured. Infinite waits are a critical performance defect — they lead to thread/connection exhaustion and cascading failures.

**Detection Patterns**:
- HTTP calls without timeout parameter
- Database queries without statement timeout
- Missing connection timeout on outbound calls
- Default framework timeouts used without review

**Baseline Thresholds**:
| Call Type | Connect Timeout | Read/Response Timeout |
|-----------|:-:|:-:|
| Internal service calls | 3s | 5s |
| External/third-party APIs | 5s | 15s |
| Database queries | 5s | 10s |
| Background jobs / long-running | 5s | 60s |
| AI/LLM service calls (synchronous) | 5s | 120s |
| AI/LLM service calls (streaming — first token) | 5s | 10s |
| AI/LLM service calls (streaming — total) | 5s | 180s |

**AI/LLM Service Call Guidance** (applicable when TECH-PY-05 or equivalent LLM service is in use):
- LLM calls have fundamentally different latency profiles than traditional APIs (30-120s typical for complex reasoning tasks)
- For streaming LLM responses, configure TWO timeouts: a short first-token timeout (10s — detects connection/auth failures fast) and a longer total stream timeout (180s — allows full generation to complete)
- Circuit breaker thresholds (RESILIENCE-03) for LLM calls MUST use a separate failure window from traditional API calls — do not combine LLM timeouts with general API timeouts in the same breaker instance
- If an LLM call's total retry budget (max_retries × read_timeout) exceeds the **synchronous response SLA** (as defined in PERF-17), the operation MUST be offloaded to an asynchronous workflow with status polling
- These timeouts apply to the application's call to TFO LLM As A Service; the TFO service may impose its own internal timeout to downstream LLM providers
- Values are baselines — adjust based on measured p99 latency for your specific model/prompt complexity. Document any deviation with measured justification per PERF-07 guardrails

**Rules**:
- Every outbound call MUST have both connect and read timeouts set
- Timeouts MUST be configured per call type (not one global default for everything)
- Timeout values MUST be documented with rationale
- Any call without an explicit timeout is a defect

**Verification**:
- All HTTP client calls have explicit timeout configuration
- Database connections have connect_timeout and statement_timeout set
- No external call uses infinite/default timeout
- Timeout values are reasonable for the call type (per baseline table)

---

## Rule PERF-08: Avoid Returning Unnecessary Data

**Rule**: API responses MUST include only the fields the consumer needs. Returning full database entities or over-fetching nested objects is a performance defect.

**Detection Patterns**:
- ORM entities returned directly from API endpoints (all columns exposed)
- Nested relationships serialized without depth limits
- Fields included in response that no consumer uses
- Large text/blob fields included when only metadata is needed

**Rules**:
- Use dedicated DTOs/response models — never return ORM entities directly
- Select only required columns from database (projections)
- Limit nested object depth (max 2 levels unless explicitly required)
- Implement field selection (sparse fieldsets) where appropriate for data-heavy endpoints
- Exclude internal/infrastructure fields from responses

**Verification**:
- No ORM/database model is returned directly from an API endpoint
- Dedicated response DTOs exist for each endpoint
- Database queries select only needed columns (not `SELECT *`)
- No internal fields (etags, partition keys, audit columns) leak into responses

---

## Rule PERF-09: Structured Logging (Performance Angle)

**Rule**: Logging MUST NOT degrade API performance. String-concatenated logs, full payload logging, and logging inside tight loops are performance defects.

**Detection Patterns**:
- String concatenation in log statements (f-strings evaluated even when log level is disabled)
- Full request/response payloads logged (>1KB)
- Logging inside loops (per-iteration log statements)
- Synchronous log flushes on critical path

**Rules**:
- Use structured logging with lazy evaluation (templates, not f-strings)
- Never log payloads larger than 1KB — log IDs or truncated previews
- Never log inside tight loops — aggregate and log summary after loop
- Use async/buffered log handlers on hot paths
- Redact PII/secrets from log output

**Verification**:
- No string-concatenated log statements (use structured templates)
- No payload logging >1KB in hot paths
- No per-iteration logging inside loops
- Log framework uses lazy evaluation (messages not constructed if level is disabled)

**Scope Clarification — Operational Logs vs. Audit Logs**:

PERF-09's size limits (≤1KB) and hot-path restrictions apply exclusively to the **operational log stream** — the primary log pipeline consumed by dashboards, real-time alerts, and live debugging. They do NOT apply to the **audit log stream** — the compliance pipeline consumed by governance, regulatory review, and post-incident forensics.

When AGENTIC-FW-13, AGENTIC-FW-21, or OBS-05 are enabled, the application MUST implement a **dual-stream logging architecture**:

| Stream | Purpose | Size Limit | Latency Impact | Storage Tier |
|--------|---------|-----------|----------------|-------------|
| **Operational** | Real-time monitoring, alerting, debugging | ≤1KB per entry (PERF-09) | Synchronous, low-latency | Hot (7-30 days) |
| **Audit** | Compliance, regulatory, forensic reconstruction | No fixed limit (bounded by event scope) | Asynchronous, buffered — MUST NOT block request hot path | Immutable cold (90+ days per OBS-03) |

**Rules for the operational stream** (PERF-09 applies fully):
- Structured key-value format (structlog per PERF-PY-11)
- Entries ≤1KB — log IDs, status, duration, error codes only
- No per-iteration logging in loops
- Lazy evaluation (no f-strings)
- Redact PII/secrets (SECURITY-03)
- Includes: `correlation_id`, `tenant_id`, `operation`, `duration_ms`, `status`, `error_code`

**Rules for the audit stream** (AGENTIC-FW-13, AGENTIC-FW-21, OBS-05 apply):
- Full decision context, reasoning traces, tool selection justification
- Source attribution for grounded claims (AGENTIC-FW-23)
- Confidence scores, retry/fallback outcomes
- Written asynchronously via buffered/batched writer — MUST NOT add latency to the request
- MUST still comply with SECURITY-03 (redact PII/tokens before writing — audit ≠ exempt from security)
- Routed to a separate append-only audit store (per OBS-03 immutability requirement)
- Each audit entry MUST include the `correlation_id` for join with operational logs

**Key principle**: A single Workflow Node execution produces BOTH:
1. A small operational log entry (≤1KB, synchronous, PERF-09 compliant)
2. A detailed audit log entry (unbounded, asynchronous, AGENTIC-FW-13 compliant)

Both entries share the same `correlation_id` / `trace_id` (OBS-02) for cross-stream correlation.

---

## Rule PERF-10: Secret and Configuration Caching

**Rule**: Secrets and application configuration MUST be cached in memory — never fetched from external stores on every request. Per-request secret fetching is a latency and cost defect.

**Detection Patterns**:
- Key Vault / Secrets Manager calls inside request handlers
- Configuration service calls on every request
- Environment variable parsing repeated per request

**Rules**:
- Load secrets at application startup and cache in memory
- Implement periodic refresh (background task every 5-60 minutes depending on rotation policy)
- Never log secret values (log only that refresh occurred)
- Fail fast on startup if required secrets are unavailable
- Invalidate cached secrets on rotation signal (if available from secrets manager)

**Verification**:
- No secrets manager calls exist inside request handlers
- Secrets are loaded at startup and cached
- Periodic refresh is implemented (not just startup-only with no refresh)
- Secret values are never logged

---

## Rule PERF-11: Parameterized Queries (Performance Angle)

**Rule**: All database queries MUST use parameterized queries — not just for security (SQL injection) but for performance (SQL plan reuse). String-concatenated SQL prevents query plan caching.

**Detection Patterns**:
- String concatenation or f-strings in SQL statements
- ORM raw queries without parameter binding
- Dynamic SQL built with `.format()` or `%` operator

**Rules**:
- Use parameterized/interpolated query APIs provided by the ORM or driver
- Use ORM query builders instead of raw SQL where possible
- For complex dynamic queries, use query builder patterns (not string concatenation)
- Cached execution plans improve performance significantly for repeated queries

**Verification**:
- No string concatenation in SQL queries
- All raw SQL uses parameter binding
- ORM query builder is preferred over raw SQL
- Dynamic filter building uses safe query builder patterns

---

## Rule PERF-12: Application-Level Rate Limiting

**Rule**: API endpoints MUST implement application-level rate limiting (per-user, per-IP, or per-tenant) as a defense-in-depth measure. Relying solely on gateway throttling is insufficient — it can be bypassed for internal traffic or when the gateway is not present.

**Detection Patterns**:
- No rate limiting middleware configured in the application
- Endpoints accepting unlimited requests per user/IP without throttling
- Only gateway-level throttling exists (no application-level enforcement)

**Rules**:
- Rate limiting MUST be applied at the application level (not just the API gateway)
- Limits MUST be configurable per endpoint or endpoint group (login endpoints need stricter limits than read-only endpoints)
- Rate-limited responses MUST return HTTP 429 with a `Retry-After` header
- Rate limit state SHOULD use a distributed store (Redis) for multi-instance deployments — not in-memory-only (which resets on restart and doesn't share across replicas)
- Differentiate limits by authentication state: authenticated users get higher limits than anonymous

**Verification**:
- Rate limiting middleware is configured in the application
- HTTP 429 responses include `Retry-After` header
- Rate limits are configurable (not hardcoded magic numbers)
- Multi-instance deployments share rate limit state (Redis or equivalent)

**Relationship to AUTH-11**: PERF-12 governs the *implementation mechanics* of rate limiting — middleware placement, distributed state, and per-endpoint-group configurability. AUTH-11 governs the *abuse-prevention posture* — quotas, concurrency limits, and brute-force protection on authentication endpoints. Where both are enabled, the requirements are cumulative, not alternatives. The shared obligations (HTTP 429 with `Retry-After`, stricter limits on authentication endpoints) are stated in both rules deliberately so that each stands alone when the other extension is disabled. Numeric tiers are set per project — see the *API Rate Limit Tiers* question in `api-performance-common.opt-in.md`.

---

## Rule PERF-13: HTTP Response Caching Headers

**Rule**: GET endpoints returning stable/cacheable resources MUST include appropriate HTTP caching headers (`Cache-Control`, `ETag`, or `Last-Modified`) so clients and CDNs can avoid unnecessary round-trips.

**Detection Patterns**:
- GET endpoints for reference/stable data returning no `Cache-Control` header
- Responses for unchanged data sending full payloads instead of 304 Not Modified
- Missing `ETag` or `Last-Modified` headers on resources that change infrequently

**Rules**:
- Reference/configuration data GET endpoints MUST include `Cache-Control` with appropriate `max-age` or `s-maxage`
- Resources with identifiable versions SHOULD use `ETag` headers and support `If-None-Match` conditional requests (returning 304 when unchanged)
- Endpoints MUST NOT set `Cache-Control: no-cache` on all responses by default — only for dynamic/personalized/sensitive data
- Private/user-specific data MUST use `Cache-Control: private` — never cached in shared CDN/proxy caches

| Data Type | Cache-Control Example |
|---|---|
| Reference/lookup data | `public, max-age=3600` |
| User-specific data | `private, max-age=60` |
| Real-time/dynamic data | `no-store` |
| Personalized but stable for session | `private, max-age=300` |

**Verification**:
- GET endpoints for stable data include `Cache-Control` headers
- ETag or Last-Modified is implemented for resources with versioning
- Sensitive/personalized responses use `private` or `no-store`
- No blanket `no-cache` on all responses without justification

---

## Rule PERF-14: N+1 Query Prevention

**Rule**: ORM/data access code MUST NOT produce N+1 query patterns (one query per item in a collection). Fetching a list of N items MUST NOT trigger N additional queries for related data.

**Detection Patterns**:
- Loop iterating over a collection and executing a database query per iteration
- ORM lazy-loading related entities during serialization (each access triggers a query)
- Query count scaling linearly with result set size (10 items = 11 queries, 100 items = 101 queries)

**Rules**:
- Use eager loading (`joinedload`, `Include()`, `prefetch_related`) for relationships needed in the response
- Use batch fetching (`selectinload`, `IN` clause) when eager join produces cartesian explosion
- Query count for a collection endpoint MUST be O(1) or O(number of relationship types) — never O(N) where N = result count
- Monitoring: log query count per request in development — alert if >10 queries per request

**Verification**:
- No loop-per-item database queries exist in collection endpoint code paths
- ORM relationships used in responses have explicit loading strategy (not relying on default lazy)
- Query count per list endpoint is bounded (not proportional to result count)
- Development logging shows query count per request

---

## Rule PERF-15: Batch/Bulk Operations

**Rule**: Endpoints accepting multiple items MUST process them in batch (minimal DB round-trips) rather than looping with one-at-a-time operations. Per-item processing in a loop is a performance defect for collections.

**Detection Patterns**:
- `for item in items: db.insert(item)` pattern (N inserts instead of one bulk insert)
- Individual UPDATE statements inside a loop
- Sequential external API calls for each item in a batch (no parallel/batch API)

**Rules**:
- Bulk inserts MUST use batch insert (executemany, bulk_save_objects, COPY, or equivalent)
- Bulk updates SHOULD use batch update patterns (update with IN clause, or CASE/WHEN)
- For external API calls on collections, use parallel execution (async gather) or batch API if available
- Batch size SHOULD be configurable (default 500-1000) to balance memory vs. round-trips
- Batch endpoints MUST validate all items before processing any (fail-fast on validation, not partial processing)

**Verification**:
- No per-item DB insert/update inside loops for batch operations
- Bulk insert uses the ORM/driver's batch mechanism
- External API calls on collections are parallelized or batched
- Batch size is bounded and configurable

---

## Rule PERF-16: ORM Loading Strategy Declaration

**Rule**: ORM relationships MUST have an explicit loading strategy defined (eager, lazy, select-in, or subquery). Default lazy loading that triggers unexpected queries during serialization is a performance defect.

**Detection Patterns**:
- ORM relationships with no explicit loading strategy (relying on framework defaults)
- Lazy-loaded relationships accessed during JSON serialization (triggers query per object)
- Response models including nested relationships without explicit join/prefetch in the query

**Rules**:
- Every ORM relationship MUST declare its loading strategy where used in queries (not rely on model-level defaults for all cases)
- Relationships included in API responses MUST use eager or select-in loading in the query
- Lazy loading is acceptable ONLY for relationships not accessed in the current code path
- For read-heavy endpoints: prefer `joinedload` (single query) or `selectinload` (two queries) over lazy (N queries)
- For write endpoints: lazy loading is acceptable (relationships not typically accessed during writes)

**Verification**:
- ORM queries for API responses specify loading strategy for included relationships
- No lazy-loaded relationships are accessed during response serialization
- Loading strategy is appropriate for the access pattern (read vs write)

---

## Rule PERF-17: Background Task Offloading

**Rule**: Long-running operations triggered by API requests MUST be offloaded to background workers or task queues when their expected duration exceeds the synchronous response SLA. The API endpoint MUST return immediately with a task ID and provide a status-check endpoint.

**Synchronous Response SLA**: The maximum acceptable end-to-end duration for a synchronous API response. This value is the p95/p99 response time target defined in the project's NFR requirements (see "Performance Targets — Source of Truth"). Where no NFR target exists, the default SLA is **5 seconds**. References to "the SLA" elsewhere in this document resolve to this value.

**Detection Patterns**:
- API handlers performing operations synchronously that exceed the SLA (large file processing, batch email sending, report generation, data imports)
- Request timeout errors caused by long-running inline operations
- Client-facing endpoints with response times exceeding 2× the SLA

**Rules**:
- Operations expected to exceed the synchronous response SLA MUST be offloaded to a background task queue or worker (see `approved-tech-stack.md` — Messaging & Background Processing — for approved options)
- The API endpoint MUST return HTTP 202 Accepted with a task/job ID immediately
- A separate status endpoint (`GET /api/v1/tasks/{taskId}`) MUST allow clients to poll or subscribe to task completion
- Background tasks MUST include: timeout, retry policy, dead-letter handling, and progress tracking
- Results MUST be retrievable after completion (stored in a result backend or emitted as events)

**Async Task Response Pattern**:
```
POST /api/v1/reports/generate → 202 Accepted { "taskId": "abc-123", "statusUrl": "/api/v1/tasks/abc-123" }
GET /api/v1/tasks/abc-123 → 200 { "status": "processing", "progress": 45 }
GET /api/v1/tasks/abc-123 → 200 { "status": "completed", "resultUrl": "/api/v1/reports/abc-123" }
```

**Verification**:
- No synchronous operations exceeding the SLA exist in API handlers
- Long-running operations return 202 with task ID
- A task status endpoint exists
- Background tasks have timeout, retry, and dead-letter configuration

---

## Rule PERF-18: Streaming Responses for Large Payloads

**Rule**: Endpoints returning large data (file downloads, CSV exports, large JSON arrays) MUST use streaming responses rather than buffering the entire payload in memory before sending.

**Detection Patterns**:
- Entire file/export loaded into memory before response (e.g., `return FileResponse(entire_file_bytes)`)
- Large lists serialized to a single JSON string in memory before streaming
- Memory spikes on export/download endpoints (proportional to export size)
- OOM errors on large export requests

**Rules**:
- File downloads MUST stream from storage directly to the HTTP response (not buffer in memory)
- CSV/data exports MUST use streaming response (write row-by-row to response stream)
- Large JSON array responses SHOULD use JSON streaming (NDJSON or chunked arrays) rather than serializing the full array
- Set `Content-Length` header when known; use `Transfer-Encoding: chunked` when total size is unknown
- Memory usage of an export endpoint MUST be O(1) with respect to export size (constant memory, not proportional)

**Verification**:
- Export/download endpoints use streaming response objects (StreamingResponse, chunk generators)
- No entire-file-in-memory buffering exists before sending responses
- Memory usage is constant regardless of export size
- Large responses use chunked transfer encoding or Content-Length

---

## Performance Review Response Format

When reviewing code for performance, findings MUST be structured as:

1. **Findings by Rule** — Location (file + line), Severity (High/Medium/Low), Issue, Fix, Validation steps
2. **Quick Wins (≤30 min)** — Changes that can be made immediately
3. **Refactors (½–2 days)** — Larger improvements requiring planning
4. **Tech-Debt Tickets** — Title, Description, Acceptance Criteria for backlog

---

## Stage Applicability Matrix

| PERF Rule | App Design | NFR Design | Code Gen | Code Review |
|-----------|:---:|:---:|:---:|:---:|
| PERF-01 (Async Programming) | ✓ | ✓ | ✓ | ✓ |
| PERF-02 (Distributed Cache) | ✓ | ✓ | ✓ | ✓ |
| PERF-03 (Response Compression) | N/A | ✓ | ✓ | ✓ |
| PERF-04 (No Sleep/Delays) | N/A | N/A | ✓ | ✓ |
| PERF-05 (Pagination) | ✓ | N/A | ✓ | ✓ |
| PERF-06 (Connection Pooling) | ✓ | ✓ | ✓ | ✓ |
| PERF-07 (Optimized Timeouts) | N/A | ✓ | ✓ | ✓ |
| PERF-08 (Avoid Unnecessary Data) | ✓ | N/A | ✓ | ✓ |
| PERF-09 (Structured Logging Perf) | N/A | N/A | ✓ | ✓ |
| PERF-10 (Secret/Config Caching) | N/A | ✓ | ✓ | ✓ |
| PERF-11 (Parameterized Queries) | N/A | N/A | ✓ | ✓ |
| PERF-12 (Rate Limiting) | ✓ | ✓ | ✓ | ✓ |
| PERF-13 (HTTP Caching Headers) | N/A | ✓ | ✓ | ✓ |
| PERF-14 (N+1 Query Prevention) | N/A | N/A | ✓ | ✓ |
| PERF-15 (Batch/Bulk Operations) | ✓ | N/A | ✓ | ✓ |
| PERF-16 (ORM Loading Strategy) | N/A | N/A | ✓ | ✓ |
| PERF-17 (Background Task Offloading) | ✓ | ✓ | ✓ | ✓ |
| PERF-18 (Streaming Responses) | N/A | ✓ | ✓ | ✓ |
