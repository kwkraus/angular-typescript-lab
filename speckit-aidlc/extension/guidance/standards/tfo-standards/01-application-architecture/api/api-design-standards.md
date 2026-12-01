---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "api-design-standards", "opt_in": "tfo-standards/01-application-architecture/api/api-design-standards.opt-in.md", "phases": ["inception", "plan"], "triggers": ["API design or service interfaces"]}}
---
# API Design Standards Extension

## Overview

Practitioner-level API design rules governing RESTful resource naming, HTTP methods, status codes, error formats, pagination, contract-first development, integration patterns, and API-specific security. These complement the existing API contract governance rules (API-01 through API-06) with day-to-day design standards that developers follow when writing endpoints.

**Enforcement**: Applied during Application Design, Functional Design, and Code Generation stages when API endpoints are being designed or implemented.

---

## Rule APIDESIGN-01: RESTful Resource Naming

> **Cross-reference**: API-08 in `api-contracts.md` independently enforces the same naming conventions. Both are maintained for opt-in coverage.

**Rule**: All REST API URLs MUST follow consistent resource naming conventions:

- **Nouns, not verbs**: `/api/v1/orders` not `/api/v1/getOrders`
- **Plural nouns for collections**: `/orders`, `/users`, `/invoices`
- **Nested resources for clear ownership**: `/orders/{orderId}/items` — maximum 2 levels deep
- **kebab-case for multi-word resources**: `/payment-methods`, `/work-items`
- **Query parameters for filtering/sorting**: `/orders?status=active&sortBy=createdDate&order=desc`

**Anti-patterns (REJECT)**:
- `POST /getUser` — use `GET /users/{id}`
- `GET /deleteOrder?id=123` — use `DELETE /orders/123`
- Verbs in resource paths: `/processPayment`, `/validateUser`
- Single endpoint handling multiple unrelated operations based on a `type` field
- Nesting deeper than 2 levels: `/api/v1/companies/{id}/departments/{id}/employees/{id}/tasks` — flatten or use query params

**Verification**:
- All endpoint URLs use plural nouns as resource identifiers
- No verbs appear in URL paths (verbs belong in HTTP methods)
- Multi-word resource names use kebab-case consistently
- No endpoint nesting exceeds 2 levels
- Filtering, sorting, and searching use query parameters, not path segments

---

## Rule APIDESIGN-02: HTTP Method Standards

**Rule**: Each API operation MUST use the semantically correct HTTP method:

| Method | Usage | Idempotent | Safe | Response |
|--------|-------|:----------:|:----:|----------|
| GET | Read resource(s) | Yes | Yes | 200 with body |
| POST | Create new resource | No | No | 201 with Location header |
| PUT | Replace entire resource | Yes | No | 200 or 204 |
| PATCH | Partial update | No | No | 200 with updated resource |
| DELETE | Remove resource | Yes | No | 204 No Content |

**Rules**:
- GET requests MUST NOT have side effects (no writes, no state changes)
- POST is for creation — do not use POST for retrieval or deletion
- PUT replaces the entire resource — all fields must be provided; use PATCH for partial updates
- DELETE must be idempotent — deleting an already-deleted resource returns 204, not 404
- Idempotent methods (GET, PUT, DELETE) must produce the same result regardless of how many times they are called

**Verification**:
- No GET endpoint causes state mutation
- POST endpoints create resources and return 201 with Location header
- PUT endpoints require the full resource representation in the request body
- DELETE endpoints are idempotent and return 204
- No operation uses an incorrect HTTP method for its semantics

---

## Rule APIDESIGN-03: HTTP Status Code Standards

**Rule**: All API responses MUST use the appropriate standard HTTP status codes:

### Success Codes
| Code | Usage | Requirements |
|------|-------|--------------|
| 200 OK | GET, PUT, PATCH with response body | Include the resource or result |
| 201 Created | POST (resource created) | MUST include `Location` header with new resource URL |
| 204 No Content | DELETE, PUT/PATCH with no response body | Empty response body |

### Client Error Codes
| Code | Usage | Requirements |
|------|-------|--------------|
| 400 Bad Request | Validation failure | Include field-level errors in response |
| 401 Unauthorized | Authentication required or token invalid | Do not reveal whether resource exists |
| 403 Forbidden | Authenticated but lacks permission | User identity is known but access denied |
| 404 Not Found | Resource does not exist | Also use for "access denied" to prevent enumeration |
| 409 Conflict | Business rule violation | Duplicate resource, state conflict |
| 422 Unprocessable Entity | Semantic validation failure | Valid JSON but invalid business data |
| 429 Too Many Requests | Rate limit exceeded *(see PERF-12 for implementation requirements)* | MUST include `Retry-After` header |

### Server Error Codes
| Code | Usage | Requirements |
|------|-------|--------------|
| 500 Internal Server Error | Unhandled exception | NEVER expose stack traces or internal details |
| 502 Bad Gateway | Upstream dependency failure | Indicate the downstream service is unavailable |
| 503 Service Unavailable | Planned downtime or circuit breaker open | Include `Retry-After` when possible |

**Verification**:
- All endpoints return appropriate status codes per the table above
- 201 responses include a `Location` header
- 429 responses include a `Retry-After` header
- 500 responses never expose stack traces, internal paths, or implementation details
- No endpoint returns 200 for error conditions or 500 for client errors

---

## Rule APIDESIGN-04: Standardized Error Response Format

**Rule**: All error responses MUST follow the RFC 7807 Problem Details format:

```json
{
  "type": "https://tools.ietf.org/html/rfc7231#section-6.5.1",
  "title": "Validation Failed",
  "status": 400,
  "traceId": "00-abc123def456-789012-00",
  "errors": {
    "fieldName": ["Error message 1", "Error message 2"],
    "otherField": ["Must not be empty"]
  }
}
```

**Rules**:
- Use the platform's built-in ProblemDetails implementation (e.g., ASP.NET Core `ProblemDetails`, FastAPI `HTTPException` with structured detail)
- NEVER roll a custom error format — use the standard
- `traceId` is MANDATORY in every error response for distributed tracing correlation
- Field-level validation errors MUST include the field name as key and an array of error messages as value
- `type` SHOULD reference an RFC or internal error documentation URL
- `title` MUST be a human-readable summary of the error category
- `status` MUST match the HTTP response status code

**Verification**:
- All error responses conform to the ProblemDetails structure
- Every error response includes a `traceId` field
- Validation errors (400/422) include field-level error details
- No custom error envelope formats are used
- The `status` field in the body matches the HTTP status code header

---

## Rule APIDESIGN-05: Request/Response DTO Standards

**Rule**: APIs MUST use dedicated Data Transfer Objects for request and response payloads:

**Request DTOs**:
- Use separate DTOs for API boundaries — NEVER expose domain/database entities directly
- Validate at the API boundary using annotation-based validation (e.g., `[Required]`, `[MaxLength]`, `[Range]`) plus complex validation (e.g., FluentValidation, Pydantic validators)
- Use strongly-typed IDs where possible: `OrderId`, `UserId` — not raw `int` or `string`
- Request models should represent only what the client needs to send — no internal fields

**Response DTOs**:
- Use separate response DTOs — NEVER return ORM/EF entities (risk of circular references, data over-exposure)
- Date format: ISO 8601 (`yyyy-MM-ddTHH:mm:ssZ`) — always UTC
- Monetary values: Use `decimal` or `string` — NEVER `float` or `double`
- Null handling: Decide on omit-when-null vs explicit-null per project and apply consistently
- Response DTOs should include only fields the consumer needs — no internal IDs, metadata, or infrastructure fields

**Verification**:
- No domain entity or ORM model is returned directly from an API endpoint
- Separate request and response DTO classes/models exist for each endpoint
- All date fields use ISO 8601 format with UTC timezone
- No floating-point types are used for monetary or financial values
- Validation attributes/decorators are present on all request DTOs
- No internal infrastructure fields (e.g., `_etag`, `_partition`) leak into responses

---

## Rule APIDESIGN-06: Pagination Standard

**Rule**: All collection endpoints MUST support pagination — never return unbounded lists:

**Standard Pagination Response Envelope**:
```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "pageSize": 20,
    "totalItems": 150,
    "totalPages": 8,
    "hasNextPage": true,
    "hasPreviousPage": false
  }
}
```

**Rules**:
- All collection endpoints MUST be paginated — no unbounded list returns
- Default page size: 20 items (configurable per endpoint)
- Maximum page size: 100 items (hard limit to prevent abuse)
- Use **offset-based pagination** (`page` + `pageSize`) for standard CRUD views
- Use **cursor-based pagination** for high-volume, real-time, or append-only data (avoids offset drift at scale)
- Include `totalItems` and `totalPages` only when feasible (skip for very large datasets where COUNT is expensive)
- Sorting parameters: `sortBy` (field name) + `order` (`asc` or `desc`)

**Cursor-Based Pagination** (when applicable):
```json
{
  "data": [...],
  "pagination": {
    "nextCursor": "eyJpZCI6MTAwfQ==",
    "previousCursor": "eyJpZCI6NTB9",
    "hasNextPage": true,
    "hasPreviousPage": true,
    "pageSize": 20
  }
}
```

**Verification**:
- No collection endpoint returns an unbounded list of results
- Pagination envelope matches the standard format defined above
- Page size has a maximum limit enforced server-side
- Sorting parameters follow consistent naming (`sortBy`, `order`)
- High-volume endpoints use cursor-based pagination when offset becomes impractical

---

## Rule APIDESIGN-07: Contract-First Development

**Rule**: API development MUST follow a contract-first approach — define the specification before writing implementation:

**Process**:
1. Define the OpenAPI spec (YAML/JSON) BEFORE writing controller/handler code
2. Review the spec in PR — treat it as code
3. Generate server stubs/client SDKs from the spec where tooling supports it
4. Implement against the spec — the spec is the source of truth
5. CI validates that implementation matches spec (no drift)

**Documentation Requirements**:
- All endpoints MUST have: `summary`, `description`, `operationId`
- Request bodies MUST include example values
- All possible response codes MUST be documented with example responses
- Error responses MUST be documented with ProblemDetails examples
- Security requirements MUST be declared per-endpoint or globally

**Spec Location**: OpenAPI specification files committed to version control alongside source code (e.g., `docs/api/openapi.yaml` or `src/{service}/contracts/openapi.yaml`)

**Verification**:
- OpenAPI spec exists and is authored before or alongside controller implementation
- All endpoints in the spec have summary, description, and operationId
- Request and response examples are provided for each endpoint
- Error responses (400, 401, 403, 404, 500) are documented with ProblemDetails examples
- CI validates spec-to-implementation consistency (no undocumented endpoints, no missing fields)

---

## Rule APIDESIGN-08: Integration Architecture Patterns

> **Cross-reference**: Retry logic and circuit breaker requirements in this rule align with RESILIENCE-01 (retry with exponential backoff) and RESILIENCE-03 (circuit breaker pattern) in `04-development-architecture/resilience/error-handling.md` (canonical owner for resilience patterns). Both rules are independently enforced to ensure coverage regardless of extension opt-in combination.

**Rule**: API integrations with external services MUST implement appropriate patterns based on the interaction type:

### Synchronous Integration (Request-Response)
- **Use for**: Real-time data retrieval, immediate user feedback required
- **Timeout**: Always set explicit timeouts — default 30 seconds, long-running max 120 seconds
- **Retry**: Exponential backoff with jitter — max 3 retries for transient failures (5xx, timeout, network error)
- **Circuit breaker**: Open after 5 consecutive failures within 60 seconds; half-open after 30 seconds to test recovery
- **Bulkhead**: Isolate external call thread pools — failure in one dependency must not exhaust resources for others

### Asynchronous Integration (Event-Driven)
- **Use for**: Background processing, cross-service notifications, non-critical updates
- **Pattern**: API → Message Broker (Service Bus / SQS / RabbitMQ) → Consumer Worker
- **Idempotency**: All message consumers MUST be idempotent — duplicate delivery must be safe
- **Dead Letter Queue**: Monitor DLQ — alert when DLQ depth > 0
- **Poison message handling**: Messages that fail processing after max retries MUST be moved to DLQ with failure metadata

### Async Job Pattern (Long-Running Operations)
- **Use for**: Operations expected to exceed the synchronous response SLA — the NFR-defined p95/p99 response time target, defaulting to 5 seconds where no NFR target exists *(see PERF-17 for the authoritative definition)*
- **Pattern**: Client sends request → API returns `202 Accepted` with job status URL → Client polls status endpoint or receives webhook callback
- **Response**: `{ "jobId": "abc-123", "status": "processing", "statusUrl": "/api/v1/jobs/abc-123" }`

**Anti-patterns (REJECT)**:
- Polling for status updates when webhooks or push (SignalR/WebSocket) is feasible
- Tight coupling via direct database access between services — use API or messaging
- Synchronous calls inside message consumers — blocks throughput, causes timeouts
- Long-running operations blocking HTTP response thread — use async job pattern
- Unbounded retries without backoff — causes retry storms

**Verification**:
- All external HTTP calls have explicit timeout configuration
- Retry policies use exponential backoff with jitter (not fixed intervals)
- Circuit breaker is configured for each external dependency
- Message consumers are idempotent (re-processing the same message produces the same result)
- Long-running operations exceeding the synchronous response SLA use the async job pattern with 202 Accepted
- No synchronous blocking calls exist inside message consumer handlers
- Dead letter queue monitoring and alerting is configured

---

## Rule APIDESIGN-09: API Security Standards

> **Cross-reference**: Security headers in this rule align with SECURITY-04 (HTTP Security Headers) in `06-security-architecture/baseline/security-baseline.md` (canonical owner for header requirements). Input validation requirements align with SECURITY-05 (Input Validation) and API-10 (Request Payload Validation) in their respective files. All rules are independently enforced to ensure coverage regardless of extension opt-in combination.

**Rule**: All API endpoints MUST implement security controls appropriate to their sensitivity:

**Authentication**:
- All endpoints require authentication by default unless explicitly designated as public
- Use `[Authorize]` or equivalent decorator on controllers — use explicit `[AllowAnonymous]` only where justified and documented
- Public endpoints MUST be documented with rationale for why authentication is not required

**Anti-Enumeration**:
- NEVER return different HTTP status codes based on whether a resource exists vs. access is denied
- Use `404 Not Found` for both "resource doesn't exist" AND "you don't have access" — prevents resource enumeration attacks
- Exception: Admin/internal APIs with explicit audit logging may use 403

**Input Validation**:
- Validate `Content-Type` header on POST/PUT/PATCH — reject unexpected MIME types with 415 Unsupported Media Type
- Sanitise all path parameters — prevent path traversal attacks in file-serving endpoints
- Enforce maximum request body size — reject oversized payloads before processing
- Validate and whitelist query parameter names — ignore or reject unexpected parameters

**Response Security**:
- Never expose internal implementation details (stack traces, server versions, internal paths) in responses
- Set appropriate security headers: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Strict-Transport-Security`
- Do not include sensitive data in URL query parameters (tokens, passwords, PII) — use headers or request body
- Ensure CORS is configured with explicit allowed origins — never use wildcard `*` in production

**Verification**:
- All endpoints have explicit authentication requirement (authorize or allow-anonymous)
- No endpoint reveals resource existence through different status codes for "not found" vs "forbidden"
- Content-Type validation is enforced on all mutation endpoints
- Path parameters are sanitised against traversal patterns (`../`, encoded variants)
- Security headers are set on all responses
- CORS configuration uses explicit origin lists, not wildcards
- No sensitive data appears in URL query strings or server error responses

---

## Rule APIDESIGN-10: API Design Review Checklist

**Rule**: Before any API endpoint is approved for implementation or merged, it MUST pass this design review checklist:

| # | Check | Pass Criteria |
|---|-------|---------------|
| 1 | Resource naming | URLs are noun-based, plural, kebab-case, max 2 levels deep |
| 2 | HTTP methods | Correct method per operation semantics (GET=read, POST=create, etc.) |
| 3 | Status codes | All responses use standard codes per APIDESIGN-03 |
| 4 | Error format | All errors follow ProblemDetails with traceId per APIDESIGN-04 |
| 5 | Versioning | Strategy is consistent; breaking changes are in a new version |
| 6 | DTOs | Separate request/response DTOs — no entity/model exposure |
| 7 | Pagination | All collection endpoints paginated with standard envelope |
| 8 | OpenAPI spec | Spec updated with summaries, examples, and error responses |
| 9 | Resilience | Explicit timeouts and retry policies configured for external calls |
| 10 | Authentication | Every endpoint explicitly secured or explicitly marked anonymous |
| 11 | Input validation | Request body, path params, and query params validated and sanitised |
| 12 | Response security | No internal details exposed; security headers configured |
| 13 | Batch endpoints | Per-item status, max size enforced, atomicity documented (if applicable) |

**Verification**:
- All 13 checklist items are evaluated before endpoint approval
- Any failing item is a blocking finding that must be resolved before merge
- Checklist results are documented in the code review or design review output

---

## Rule APIDESIGN-11: Versioning — Breaking vs Non-Breaking Changes

> **Cross-reference**: This requirement aligns with API-03 (versioning strategy) and API-07 (deprecation policy) in `api-contracts.md` (canonical owner for contract governance). Both rules are independently enforced to ensure coverage regardless of extension opt-in combination.

**Rule**: API changes MUST be classified correctly to determine whether a new version is required:

### Breaking Changes (REQUIRE new major version)
- Removing a field from response
- Renaming a field (request or response)
- Changing a field's data type
- Removing an endpoint
- Changing required/optional status of a request field (optional → required)
- Changing the HTTP method for an endpoint
- Changing the URL path of an existing endpoint
- Changing the authentication requirement (authenticated → different scope)
- Changing pagination format or default behavior
- Removing or renaming an enum value

### Non-Breaking Changes (NO new version needed)
- Adding a new optional field to response
- Adding a new endpoint
- Adding a new optional request parameter
- Bug fixes that don't change the contract
- Adding a new enum value (if clients handle unknown values gracefully)
- Performance improvements with same contract
- Adding new optional headers

### Deprecation Policy
- Old version MUST be supported for minimum 6 months after new version release
- Deprecated endpoints MUST include response headers: `Deprecation: true` + `Sunset: [ISO-8601-date]`
- Consumers MUST be notified via changelog, API documentation update, and (where possible) direct communication
- Deprecated version documentation MUST clearly indicate the replacement endpoint/version

**Verification**:
- All API changes are classified as breaking or non-breaking before merge
- Breaking changes result in a new major version (v1 → v2)
- Non-breaking additions do not trigger a new major version
- Deprecated endpoints include `Deprecation` and `Sunset` headers
- Deprecation timeline (minimum 6 months) is documented and tracked
- Consumer notification is sent for all deprecations

---

## Rule APIDESIGN-12: Bulk / Batch API Operations

**Rule**: APIs that require operations on multiple resources in a single request MUST follow a consistent batch pattern with per-item status reporting and bounded request sizes:

**Batch Endpoint Convention**:
- Use a dedicated batch endpoint: `POST /api/v1/{resource}/batch` (e.g., `POST /api/v1/orders/batch`)
- The batch endpoint is always a POST regardless of the underlying operation type (create, update, delete)
- Include an `operation` field per item when the batch supports mixed operations

**Request Format**:
```json
{
  "operations": [
    { "method": "create", "body": { "name": "Item A", "quantity": 5 } },
    { "method": "create", "body": { "name": "Item B", "quantity": 3 } },
    { "method": "update", "id": "item-123", "body": { "quantity": 10 } }
  ]
}
```

**Response Format — Per-Item Status (Partial Success)**:
```json
{
  "results": [
    { "index": 0, "status": 201, "id": "item-456", "body": { "name": "Item A", "quantity": 5 } },
    { "index": 1, "status": 400, "error": { "type": "https://tools.ietf.org/html/rfc7231#section-6.5.1", "title": "Validation Failed", "status": 400, "errors": { "name": ["Duplicate name"] } } },
    { "index": 2, "status": 200, "id": "item-123", "body": { "quantity": 10 } }
  ],
  "summary": {
    "total": 3,
    "succeeded": 2,
    "failed": 1
  }
}
```

**Rules**:
- **Maximum batch size**: 100 items per request (hard limit — reject with 400 if exceeded). The limit is configurable per endpoint but MUST always have a server-enforced cap.
- **Per-item status**: Every item in the batch MUST have an individual status in the response — no silent drops
- **Index correlation**: Response items MUST include the `index` field matching the request array position for client correlation
- **Partial success model**: The HTTP response status for the batch request itself is `200 OK` when at least one item succeeds, `207 Multi-Status` when mixed results occur, or `400 Bad Request` when the batch envelope itself is invalid (e.g., exceeds max size, malformed structure)
- **Atomicity documentation**: Each batch endpoint MUST explicitly document whether it is:
  - **Atomic (all-or-nothing)**: All items succeed or all items are rolled back — use database transactions
  - **Non-atomic (partial success)**: Each item is processed independently — some may succeed while others fail
- **Error format consistency**: Per-item errors MUST use the same ProblemDetails format as single-resource error responses (APIDESIGN-04)
- **Idempotency for batch**: Batch endpoints SHOULD support an `Idempotency-Key` header (per APIDESIGN-08 async patterns) to enable safe retries of the entire batch
- **Ordering**: Items MUST be processed in array order unless the endpoint explicitly documents parallel/unordered processing
- **Validation**: Validate the entire batch envelope (size, structure) before processing any items — fail fast on malformed requests

**Anti-patterns (REJECT)**:
- Batch endpoint that returns only a single success/failure for the whole batch without per-item details
- No maximum batch size enforced (allows unbounded payloads causing memory/timeout issues)
- Silently dropping failed items from the response (client cannot detect partial failure)
- Using GET or DELETE with a request body for batch operations — always use POST
- Returning 200 with an empty results array when all items fail — use appropriate status codes

**When to Use Batch Endpoints**:
- Client needs to create/update/delete multiple resources in one network round-trip
- Reducing HTTP overhead for high-frequency, multi-item operations (e.g., bulk imports, multi-select actions)
- Administrative operations affecting multiple records (bulk status changes, batch assignments)

**When NOT to Use** (prefer single-resource endpoints):
- Operations on a single resource — use standard CRUD endpoints
- Operations that are inherently sequential with dependencies between items
- Simple parent-child creation — use nested resource creation instead (`POST /orders` with items in body)

**Verification**:
- Batch endpoints enforce a maximum item count (server-side, not client-trusted)
- Response includes per-item status with index correlation
- Atomicity behavior (all-or-nothing vs partial success) is explicitly documented per batch endpoint
- Per-item errors follow the ProblemDetails format (APIDESIGN-04)
- No batch endpoint silently drops failures or returns ambiguous success status
- Batch size validation occurs before processing any items
- Batch endpoint is documented in the OpenAPI spec with request/response examples

---

## Stage Applicability Matrix

| APIDESIGN Rule | Requirements | App Design | Functional Design | NFR Design | Code Gen | Code Review |
|----------------|:---:|:---:|:---:|:---:|:---:|:---:|
| APIDESIGN-01 (Resource Naming) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| APIDESIGN-02 (HTTP Methods) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| APIDESIGN-03 (Status Codes) | N/A | N/A | ✓ | N/A | ✓ | ✓ |
| APIDESIGN-04 (Error Format) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| APIDESIGN-05 (DTO Standards) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| APIDESIGN-06 (Pagination) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| APIDESIGN-07 (Contract-First) | ✓ | ✓ | N/A | N/A | ✓ | ✓ |
| APIDESIGN-08 (Integration) | N/A | ✓ | N/A | ✓ | ✓ | ✓ |
| APIDESIGN-09 (Security) | N/A | ✓ | ✓ | ✓ | ✓ | ✓ |
| APIDESIGN-10 (Review Checklist) | N/A | N/A | N/A | N/A | N/A | ✓ |
| APIDESIGN-11 (Versioning Detail) | ✓ | ✓ | N/A | N/A | ✓ | ✓ |
| APIDESIGN-12 (Bulk/Batch Ops) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
