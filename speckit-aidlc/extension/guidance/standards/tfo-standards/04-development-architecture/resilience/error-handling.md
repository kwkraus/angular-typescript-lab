---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "error-handling", "opt_in": "tfo-standards/04-development-architecture/resilience/error-handling.opt-in.md", "phases": ["inception", "plan"], "triggers": ["production error handling or application resilience"]}}
---
# Error Handling & Resilience Extension

## Overview

Unified error handling and resilience patterns for production services. Covers transient failure recovery, structured error responses, circuit breaking, graceful degradation, idempotency guarantees, and recovery objectives.

**Enforcement**: Applied during NFR Design, Infrastructure Design, and Code Generation stages when service resilience patterns are being designed or implemented. Findings are classified by severity. High severity findings are blocking.

---

## Rule RESILIENCE-01: Retry Logic with Exponential Backoff

> **Cross-reference**: APIDESIGN-08 in `01-application-architecture/api/api-design-standards.md` independently enforces retry and circuit breaker requirements. Both are maintained for opt-in coverage.

**Rule**: Services MUST handle transient failures with bounded retries using exponential backoff and jitter:

**Requirements**:
- All calls to external dependencies (databases, APIs, message brokers, cloud services) MUST implement retry logic for transient failures
- Retries MUST use exponential backoff (not fixed intervals) to avoid overwhelming recovering services
- Jitter MUST be added to backoff delays to prevent thundering herd effects across multiple clients
- Retries MUST have a maximum count (never infinite) — typically 3-5 attempts
- Maximum backoff delay MUST be capped (e.g., 30-60 seconds) to prevent unreasonable wait times
- Retry logic MUST distinguish transient errors (retryable) from permanent errors (non-retryable) — never retry authentication failures, validation errors, or 4xx responses

**Retryable vs Non-Retryable Classification**:

| Retryable (Transient) | Non-Retryable (Permanent) |
|---|---|
| Network timeout | Authentication failure (401) |
| Connection refused (service restarting) | Authorization denied (403) |
| HTTP 429 (rate limited) | Validation error (400) |
| HTTP 502/503/504 (gateway/service unavailable) | Resource not found (404) |
| Database connection pool exhausted | Business rule violation |
| Deadlock detected | Schema/contract mismatch |
| LLM service timeout at configured limit | LLM content policy rejection (400/422) |
| LLM HTTP 429 (rate limited / token quota) | LLM context length exceeded (400) |
| LLM HTTP 502/503 (provider momentary failure) | LLM invalid API key / model not found (401/403/404) |
| LLM response parsing failure (malformed JSON) | LLM unsupported operation (405) |

**Example Pattern** (language-agnostic pseudocode):
```
function retry_with_backoff(operation, max_retries=3, base_delay=1.0, max_delay=30.0):
    for attempt in range(max_retries):
        try:
            return operation()
        except TransientError as e:
            if attempt == max_retries - 1:
                raise  // exhausted retries
            delay = min(base_delay * (2 ^ attempt), max_delay)
            jitter = random(0, delay * 0.1)
            sleep(delay + jitter)
    raise MaxRetriesExceeded()
```

**AI/LLM-Specific Retry Pattern** (adjusted parameters — cross-reference: PERF-07 AI tier, AGENTIC-FW-08):
```
function retry_llm_call(operation, max_retries=2, base_delay=5.0, max_delay=30.0):
    for attempt in range(max_retries):
        try:
            return operation()
        except LLMTransientError as e:
            if attempt == max_retries - 1:
                raise  // exhausted retries — escalate to fallback (AGENTIC-FW-08)
            if e.retry_after:
                delay = e.retry_after  // respect Retry-After header from LLM service
            else:
                delay = min(base_delay * (2 ^ attempt), max_delay)
            jitter = random(0, delay * 0.2)
            async_sleep(delay + jitter)  // MUST be async — never block event loop
    raise LLMRetriesExhausted(attempts=max_retries)
```

**AI/LLM Retry Guidance** (when TECH-PY-05 / TFO LLM As A Service is in use):
- LLM services recover from overload MORE SLOWLY than traditional APIs — use a longer base delay (5s, not 1s)
- Max retries for LLM calls: 2-3 (not the typical 3-5), because each retry consumes 30-120s of elapsed time
- Total retry budget = max_retries × max_timeout. For LLM: 2 retries × 120s = 240s maximum elapsed time
- If total retry budget exceeds the user-facing response SLA, the call MUST be wrapped in an async pattern (return 202, poll for result) per PERF-17
- LLM HTTP 429 responses often include a `Retry-After` header — respect it (do not use standard backoff if the header specifies a longer wait)
- LLM streaming failures (connection drop mid-stream) are retryable but MUST restart from the beginning (no partial-response resume)
- On retry exhaustion, invoke the Workflow Node's fallback policy (AGENTIC-FW-08): route to simpler model, return cached response, or escalate to human

**Verification**:
- All external calls have retry logic for transient failures
- Retries use exponential backoff (not fixed delay)
- Jitter is applied to backoff calculations
- Maximum retry count is configured and bounded (no infinite retries)
- Maximum delay is capped
- Permanent errors (4xx, validation, auth) are NOT retried
- Retry attempts are logged with correlation ID and attempt number

---

## Rule RESILIENCE-02: Structured Error Responses

**Rule**: All services MUST return structured, consistent error responses that are machine-parseable and human-readable:

**Error Schema Ownership**: The error response body structure is defined once by **APIDESIGN-04 (RFC 7807 Problem Details)** — a flat `ProblemDetails` object with a mandatory `traceId` extension member. This rule does NOT define a competing schema; it defines resilience-level requirements and the error-code catalogue that populates that schema. Custom/nested error envelopes are prohibited.

**Requirements**:
- Error responses MUST conform to the RFC 7807 ProblemDetails schema defined in APIDESIGN-04 (including the mandatory `traceId` for traceability)
- Internal implementation details (stack traces, internal paths, dependency names) MUST NOT leak in production error responses
- Error codes MUST be stable and documented — clients depend on them for programmatic handling
- HTTP status codes MUST accurately reflect the error category (not generic 500 for all errors)

**Error Code Categories**:

| HTTP Status | Error Category | Example Codes |
|---|---|---|
| 400 | Client input errors | `INVALID_PARAMETER`, `MISSING_REQUIRED_FIELD`, `VALIDATION_FAILED` |
| 401 | Authentication errors | `TOKEN_EXPIRED`, `INVALID_CREDENTIALS` |
| 403 | Authorization errors | `INSUFFICIENT_PERMISSIONS`, `RESOURCE_ACCESS_DENIED` |
| 404 | Resource errors | `RESOURCE_NOT_FOUND`, `ENDPOINT_NOT_FOUND` |
| 409 | Conflict errors | `RESOURCE_CONFLICT`, `DUPLICATE_ENTRY`, `CONCURRENCY_CONFLICT` |
| 422 | Business rule errors | `BUSINESS_RULE_VIOLATION`, `INVALID_STATE_TRANSITION` |
| 429 | Rate limiting | `RATE_LIMIT_EXCEEDED` *(see PERF-12)* |
| 500 | Internal errors | `INTERNAL_ERROR`, `UNEXPECTED_FAILURE` |
| 502 | Upstream errors | `UPSTREAM_SERVICE_ERROR`, `DEPENDENCY_UNAVAILABLE` |
| 503 | Availability errors | `SERVICE_UNAVAILABLE`, `MAINTENANCE_MODE` |
| 504 | Timeout errors | `UPSTREAM_TIMEOUT`, `GATEWAY_TIMEOUT` |

**Verification**:
- All error responses conform to the APIDESIGN-04 ProblemDetails schema (including `traceId`)
- No raw exceptions or stack traces leak to clients in production
- HTTP status codes accurately reflect error categories
- Error codes are documented in the API specification
- `traceId` is included in all error responses for traceability

**Python Implementation**: For the concrete Python/FastAPI implementation of this schema (exception hierarchy + RFC 7807 serialization), see TECH-PY-08 in the Python Backend Stack extension. TECH-PY-08 defines the internal exception class structure; this rule (RESILIENCE-02) and APIDESIGN-04 own the external response format.

---

## Rule RESILIENCE-03: Circuit Breaker Pattern

**Rule**: Services calling external dependencies MUST implement circuit breaker patterns to prevent cascading failures and allow failing dependencies to recover:

**Requirements**:
- Circuit breakers MUST wrap all calls to external services (APIs, databases, message brokers, third-party integrations)
- Three states MUST be implemented: **Closed** (normal operation), **Open** (failing fast), **Half-Open** (testing recovery)
- Failure threshold MUST be configurable (e.g., 5 failures within 60 seconds triggers open state)
- Recovery timeout MUST be configurable (e.g., 30 seconds before transitioning to half-open)
- When circuit is open, calls MUST fail immediately with a descriptive error (not timeout after full wait)
- State transitions MUST be logged and emit metrics for operational visibility
- Circuit breakers SHOULD be configured per-dependency (not one global breaker for all external calls)

**State Machine**:
```
CLOSED ──(failure threshold exceeded)──► OPEN
  ▲                                        │
  │                                        │ (recovery timeout elapsed)
  │                                        ▼
  └──────(success in half-open)────── HALF-OPEN
                                           │
                               (failure in half-open)
                                           │
                                           ▼
                                         OPEN
```

**Configuration Guidelines**:

| Parameter | Default | Notes |
|---|---|---|
| Failure threshold | 5 failures | Number of failures before opening |
| Failure window | 60 seconds | Time window for counting failures |
| Recovery timeout | 30 seconds | Time before testing recovery (half-open) |
| Half-open max attempts | 1-3 | Requests allowed in half-open before deciding |
| Excluded exceptions | Validation, Auth | Errors that don't count toward threshold |

**Verification**:
- All external dependency calls are wrapped with circuit breakers
- Circuit breaker has configurable thresholds (not hardcoded)
- Three states (closed, open, half-open) are implemented
- Open circuit returns immediate failure (not delayed timeout)
- State transitions are logged with correlation ID
- Metrics are emitted for circuit state changes (open/close events, failure counts)
- Non-transient errors (4xx) do not count toward the failure threshold

---

## Rule RESILIENCE-04: Graceful Degradation

**Rule**: When a dependency fails, the system MUST degrade gracefully rather than fail entirely. Users should receive a reduced-quality response rather than no response:

**Requirements**:
- Every external dependency MUST have a documented degradation strategy
- Degradation strategies MUST be designed per-feature based on business criticality
- Degraded responses MUST be clearly identifiable (e.g., metadata indicating partial results, stale data, or fallback values)
- The system MUST NOT crash, hang, or return blank/empty responses when non-critical dependencies are unavailable
- Critical path failures (where no degradation is possible) MUST return meaningful error responses with actionable guidance

**Degradation Strategy Matrix** (define per dependency):

| Dependency Failure | Degradation Strategy | User Impact |
|---|---|---|
| Cache unavailable | Bypass cache, query source directly (slower) | Increased latency, no data loss |
| Search service down | Return empty results with "search unavailable" message | Feature temporarily limited |
| Notification service down | Queue notifications for later delivery | Delayed notifications |
| Analytics/telemetry backend down | Drop telemetry silently, continue serving | No user impact |
| Primary database down (read replica available) | Serve from read replica (eventual consistency) | Slightly stale data |
| External enrichment API down | Return core data without enrichment | Reduced data quality |
| Authentication provider down | Serve cached sessions (if valid), reject new logins | Existing users unaffected, new logins blocked |

**Verification**:
- Every external dependency has a documented degradation strategy
- No unhandled exceptions crash the service process
- No unhandled promise/task rejections exist (Node.js, Python asyncio, etc.)
- UI/API consumers receive meaningful error states (not blank screens or empty responses)
- Degraded responses include metadata indicating the degradation (e.g., `"degraded": true`, `"source": "cache"`)
- All failures are logged with correlation ID and context
- Critical vs. non-critical dependencies are classified and documented

---

## Rule RESILIENCE-05: Business Impact Analysis (BIA) and Recovery Objectives

**Rule**: Every production service MUST have a documented Business Impact Analysis defining recovery objectives and availability requirements.

**Requirements**:
- **RPO (Recovery Point Objective)**: Define the maximum acceptable data loss measured in time for each data store — this determines backup frequency
- **RTO (Recovery Time Objective)**: Define the maximum acceptable downtime for each service — this determines failover and recovery strategy
- **Service classification**: Each service MUST be classified by criticality (Critical, High, Medium, Low) which determines the RPO/RTO targets
- **Backup strategy**: Data stores MUST have backup configurations aligned to the defined RPO — automated backups with tested restoration procedures
- **Recovery procedures**: Documented runbooks MUST exist for recovering each Critical and High service within its RTO
- **Testing**: Recovery procedures MUST be tested at least annually (disaster recovery drill) to validate RTO/RPO adherence

**Default Recovery Targets** (override with project-specific values):

| Service Classification | RPO | RTO |
|---|---|---|
| Critical | ≤ 1 hour | ≤ 15 minutes |
| High | ≤ 4 hours | ≤ 1 hour |
| Medium | ≤ 24 hours | ≤ 4 hours |
| Low | ≤ 72 hours | ≤ 24 hours |

**Note**: These are illustrative defaults. Actual RPO/RTO targets are defined by the user during Requirements Analysis via RESILIENCY-01/02 (Resiliency Baseline extension). Use the user-selected values; the defaults above apply only when no project-specific targets have been established.

**Verification**:
- BIA document exists with RPO/RTO defined for each production service
- Services are classified by criticality level
- Backup configurations align with defined RPO (backup frequency ≤ RPO)
- Recovery runbooks exist for Critical and High services
- Recovery procedures have been tested (drill date documented)
- Infrastructure-as-code provisions backup and replication aligned to targets

---

## Rule RESILIENCE-06: Idempotency for Retried Operations

**Rule**: Any state-mutating operation subject to retry MUST be idempotent or use idempotency keys to prevent duplicate side-effects (double writes, double charges, duplicate notifications):

**Requirements**:
- State-mutating API endpoints (POST, PUT, PATCH, DELETE with side-effects) MUST accept an idempotency key (client-generated UUID) for operations that are not naturally idempotent
- Server MUST detect duplicate requests by idempotency key and return the original response without re-executing the operation
- Idempotency key storage MUST have a TTL (recommended: 24-48 hours) to prevent unbounded storage growth
- Naturally idempotent operations (PUT with full replacement, DELETE by ID) do not require idempotency keys but MUST still behave idempotently
- Non-idempotent operations that cannot be made idempotent MUST NOT be retried automatically — they require explicit user/caller intervention
- Idempotency checks MUST occur before any side-effects (database writes, external calls, event publishing)

**Idempotency Key Flow**:
```
Client → POST /orders (Idempotency-Key: "uuid-abc-123", body: {...})

Server:
  1. Check idempotency store for key "uuid-abc-123"
  2a. If found → return cached response (200, original result)
  2b. If not found → execute operation, store result with key, return response

On network failure:
  Client retries → POST /orders (Idempotency-Key: "uuid-abc-123", body: {...})
  Server finds key → returns original response (no duplicate order created)
```

**Implementation Patterns**:

| Pattern | Use Case | Mechanism |
|---|---|---|
| Idempotency key header | API endpoints with side-effects | `Idempotency-Key` header + server-side key store (Redis/DB) |
| Database unique constraint | Preventing duplicate records | Unique index on business key (e.g., transaction reference) |
| Conditional write (optimistic locking) | Concurrent updates | ETag / version column + `If-Match` header |
| Event deduplication | Message/event consumers | Message ID tracking with idempotent consumer pattern |

**Verification**:
- All retried write operations include an idempotency mechanism (key, unique constraint, or conditional write)
- Idempotency key duplicate detection returns the cached response without re-execution
- Idempotency key storage has TTL-based cleanup configured
- API documentation clearly marks which operations are idempotent and which require an idempotency key
- Non-idempotent operations are explicitly documented and excluded from automatic retry
- Event/message consumers implement deduplication for at-least-once delivery scenarios

---

## Enforcement Integration

These rules are cross-cutting constraints that apply to error handling and resilience design. At each applicable stage:
- Evaluate all RESILIENCE rule verification criteria against the artifacts produced
- Include a "Resilience & Error Handling Compliance" section in the stage completion summary listing each rule as compliant, non-compliant, or N/A
- If any rule is non-compliant, this is a blocking finding — the stage MUST NOT present the "Continue to Next Stage" option until resolved
- Include resilience rule references in design documentation, infrastructure templates, and test instructions

---

## Stage Applicability Matrix

| RESILIENCE Rule | App Design | NFR Design | Infra Design | Code Gen | Code Review |
|---|:---:|:---:|:---:|:---:|:---:|
| RESILIENCE-01 (Retry Logic) | ✓ | ✓ | N/A | ✓ | ✓ |
| RESILIENCE-02 (Structured Errors) | ✓ | N/A | N/A | ✓ | ✓ |
| RESILIENCE-03 (Circuit Breaker) | ✓ | ✓ | ✓ | ✓ | ✓ |
| RESILIENCE-04 (Graceful Degradation) | ✓ | ✓ | ✓ | ✓ | ✓ |
| RESILIENCE-05 (BIA & Recovery) | N/A | ✓ | ✓ | N/A | N/A |
| RESILIENCE-06 (Idempotency) | ✓ | ✓ | N/A | ✓ | ✓ |
