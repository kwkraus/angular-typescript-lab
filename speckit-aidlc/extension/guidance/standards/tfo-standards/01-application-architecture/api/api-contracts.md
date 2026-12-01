---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "api-contracts", "opt_in": "tfo-standards/01-application-architecture/api/api-contracts.opt-in.md", "phases": ["inception", "plan"], "triggers": ["API versioning, public contracts, or compatibility"]}}
---
# API Versioning & Contract Extension

## Overview

Rules for managing API contracts between containers — OpenAPI specs for agent, tool schemas for MCP, and breaking change detection in CI.

**Enforcement**: Applied when containers expose APIs consumed by other containers.

---

## Rule API-01: OpenAPI Spec for Agent

**Rule**: The agent MUST maintain an OpenAPI spec:

```
src/agents/contracts/
└── openapi.yaml    ← Source of truth for agent API
```

```yaml
# src/agents/contracts/openapi.yaml
openapi: "3.0.3"
info:
  title: Agent API
  version: "1.0.0"
paths:
  /api/v1/execute:
    post:
      summary: Execute an agent task
      requestBody:
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/TaskRequest'
      responses:
        '200':
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/TaskResponse'
```

**Verification**:
- `openapi.yaml` exists and is valid
- All exposed endpoints are documented
- Request/response schemas match Pydantic models in code
- CI validates spec matches implementation

---

## Rule API-02: MCP Tool Schema Registry

**Rule**: MCP MUST maintain a tool schema registry:

```
src/mcp/contracts/
└── tools.json    ← All tool schemas (source of truth)
```

```json
{
  "version": "1.0.0",
  "tools": [
    {
      "name": "read_file",
      "description": "Read contents of a file",
      "inputSchema": {
        "type": "object",
        "properties": {
          "path": {"type": "string"}
        },
        "required": ["path"]
      },
      "outputSchema": {
        "type": "object",
        "properties": {
          "content": {"type": "string"},
          "size": {"type": "number"}
        }
      }
    }
  ]
}
```

**Verification**:
- `tools.json` exists with all tool schemas
- Schema matches actual tool implementation
- CI validates schema consistency

---

## Rule API-03: Versioning Strategy

**Rule**: Cross-container APIs MUST be versioned:

- URL path versioning: `/api/v1/...`, `/api/v2/...`
- Major version bump = breaking change
- Minor/patch changes are backward compatible
- Old versions supported for at least 1 release cycle
- **Maximum two active major versions** at any time — when v3 is released, v1 MUST be decommissioned
- Version change is only permitted for breaking changes — non-breaking additions do not warrant a new major version

**Verification**:
- All endpoints have version prefix
- Breaking changes documented in CHANGELOG
- Old version still works until explicitly deprecated
- No more than two major versions are active concurrently in production
- Decommissioning plan documented when a third version is introduced

---

## Rule API-04: Breaking Change Detection

**Rule**: CI MUST detect breaking API changes:

```yaml
# In CI pipeline
- name: Check API contract
  run: |
    # Compare current spec with published spec
    npx @openapitools/openapi-diff previous-openapi.yaml current-openapi.yaml
    # Fail if breaking changes detected
```

Breaking changes include:
- Removing an endpoint
- Removing a required response field
- Adding a required request field
- Changing field types

**Verification**:
- CI step compares API spec against last published version
- Breaking changes fail the build
- Non-breaking additions (new optional fields, new endpoints) pass

---

## Rule API-05: API Contract Testing

**Rule**: All APIs MUST have contract tests that validate behavior against the published specification:

- An API testing tool (Bruno, Postman, or equivalent) MUST be used for manual and automated API contract validation
- Contract test collections MUST be stored in version control alongside the API specification
- CI pipelines MUST execute contract tests on every PR that modifies API-related code
- Tests MUST cover: happy-path scenarios, error responses, authentication enforcement, and input validation boundaries

```
src/{service}/contracts/
├── openapi.yaml          ← Spec (source of truth)
└── tests/
    ├── collection.json   ← Bruno/Postman collection
    └── README.md         ← How to run contract tests locally
```

**Verification**:
- API contract test collection exists in version control
- CI executes contract tests on API code changes
- Tests validate both success and error response contracts
- Authentication and authorization scenarios are tested
- Test results are reported in CI pipeline output

---

## Rule API-06: API Gateway Routing

**Rule**: All externally-exposed REST API endpoints MUST be routed through an API gateway. The solution MUST be onboarded to the **TfO-managed API Gateway** as the primary option. The gateway MUST enforce:

- **Authentication validation**: Verify OAuth 2.0 / JWT tokens before forwarding to backend
- **Rate limiting**: Per-client and per-endpoint rate limits *(implementation: see PERF-12)*
- **Request size limits**: Reject payloads exceeding configured thresholds
- **Logging and monitoring**: Access logs for every request with correlation ID
- **Caching**: GET responses MAY be cached at the gateway layer with appropriate cache-control headers
- **Threat protection**: Block known attack patterns (SQL injection in URLs, oversized headers, malformed requests)

**Gateway priority** (see `tfo-standards/02-technical-architecture/stack/approved-tech-stack.md` for full list):
1. **TfO-managed API Gateway** (recommended — onboard via TfO platform team)
2. If the TfO-managed gateway cannot be used (documented justification required), use an approved alternative per the tech stack file

No backend service port MUST be directly accessible from the internet without passing through the gateway.

**Verification**:
- All internet-facing endpoints are registered in the gateway configuration
- Solution is onboarded to TfO-managed API Gateway, or has documented justification for using an alternative
- Gateway enforces authentication on all protected routes
- Rate limiting configuration exists with defined thresholds
- Access logging is enabled on the gateway
- No backend service is directly exposed to external traffic
- Alternative gateway (if used) is from the approved list in `tfo-standards/02-technical-architecture/stack/approved-tech-stack.md`


---

## Rule API-07: API Deprecation Policy

> **Cross-reference**: APIDESIGN-11 in `api-design-standards.md` independently enforces the same breaking/non-breaking classification and deprecation requirements. Both are maintained for opt-in coverage.

**Rule**: Deprecated API versions and endpoints MUST follow a formal deprecation process with clear timelines and consumer notification:

**Deprecation Requirements**:
- Old version MUST be supported for minimum 6 months after new version release
- Deprecated endpoints MUST include response headers: `Deprecation: true` + `Sunset: [ISO-8601-date]`
- Consumers MUST be notified via changelog, API documentation update, and (where possible) direct communication
- Deprecated version documentation MUST clearly indicate the replacement endpoint/version

**Breaking vs Non-Breaking Classification**:

Breaking Changes (REQUIRE new major version):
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

Non-Breaking Changes (NO new version needed):
- Adding a new optional field to response
- Adding a new endpoint
- Adding a new optional request parameter
- Bug fixes that don't change the contract
- Adding a new enum value (if clients handle unknown values gracefully)
- Performance improvements with same contract
- Adding new optional headers

**Verification**:
- All API changes are classified as breaking or non-breaking before merge
- Breaking changes result in a new major version (v1 → v2)
- Non-breaking additions do not trigger a new major version
- Deprecated endpoints include `Deprecation` and `Sunset` headers
- Deprecation timeline (minimum 6 months) is documented and tracked
- Consumer notification is sent for all deprecations

---

## Rule API-08: RESTful Resource Naming

> **Cross-reference**: This requirement aligns with APIDESIGN-01 in `api-design-standards.md` (canonical owner for naming conventions). Both rules are independently enforced to ensure coverage regardless of extension opt-in combination.

**Rule**: All REST API endpoints MUST use noun-based plural resource URLs. HTTP verbs define the action — no verb-in-URL patterns.

**Naming Convention**:
| Operation | Method | URL Pattern | Example |
|---|---|---|---|
| List/search | GET | `/api/v1/{resources}` | `GET /api/v1/users` |
| Get single | GET | `/api/v1/{resources}/{id}` | `GET /api/v1/users/123` |
| Create | POST | `/api/v1/{resources}` | `POST /api/v1/users` |
| Update (full) | PUT | `/api/v1/{resources}/{id}` | `PUT /api/v1/users/123` |
| Update (partial) | PATCH | `/api/v1/{resources}/{id}` | `PATCH /api/v1/users/123` |
| Delete | DELETE | `/api/v1/{resources}/{id}` | `DELETE /api/v1/users/123` |

**Rules**:
- Resource names MUST be **plural nouns** in lowercase (`/users`, `/orders`, `/notifications`)
- No verbs in URL paths — the HTTP method IS the verb
- Nested resources for parent-child relationships: `/api/v1/users/{userId}/orders`
- Maximum nesting depth: 2 levels (avoid `/a/{id}/b/{id}/c/{id}/d`)
- Query parameters for filtering, sorting, pagination: `?status=active&sort=createdAt&page=1&size=20`
- Action-like operations that don't fit CRUD SHOULD use sub-resources: `POST /api/v1/orders/{id}/cancel` (not `POST /api/v1/cancelOrder`)

**Anti-patterns (REJECT)**:
```
❌ GET /api/v1/getUsers
❌ POST /api/v1/createUser
❌ POST /api/v1/deleteUser/123
❌ GET /api/v1/fetchOrderById?id=456
❌ POST /api/v1/user (singular)
```

**Verification**:
- All endpoints use plural noun resource paths (not verbs)
- HTTP methods map correctly to CRUD operations
- No verb-named endpoints exist in the API surface
- Nested resources do not exceed 2 levels of depth
- Action endpoints use sub-resource pattern (not verb-in-URL)

---

## Rule API-09: Consistent Error Response Schema

**Rule**: All API error responses MUST follow a standardized schema with appropriate HTTP status codes. Inconsistent error formats across endpoints are prohibited.

**Error Schema Ownership**: The error response body structure is defined once by **APIDESIGN-04 (RFC 7807 Problem Details)** — a flat `ProblemDetails` object with a mandatory `traceId` extension member. This rule does NOT define a competing schema; it defines the HTTP status-code usage and the machine-readable error codes that populate that schema. Custom/nested error envelopes are prohibited.

**HTTP Status Code Mapping**:
| Status | When to use | Error code example |
|---|---|---|
| 400 Bad Request | Malformed request syntax, invalid JSON | `INVALID_REQUEST` |
| 401 Unauthorized | Missing or invalid authentication | `AUTHENTICATION_REQUIRED` |
| 403 Forbidden | Authenticated but lacks permission | `INSUFFICIENT_PERMISSIONS` |
| 404 Not Found | Resource does not exist | `RESOURCE_NOT_FOUND` |
| 409 Conflict | Request conflicts with current state (duplicate, version conflict) | `CONFLICT` |
| 422 Unprocessable Entity | Valid syntax but failed business validation | `VALIDATION_ERROR` |
| 429 Too Many Requests | Rate limit exceeded | `RATE_LIMIT_EXCEEDED` |
| 500 Internal Server Error | Unexpected server failure | `INTERNAL_ERROR` |
| 502 Bad Gateway | Downstream service unavailable | `UPSTREAM_ERROR` |
| 503 Service Unavailable | Service temporarily unavailable | `SERVICE_UNAVAILABLE` |

> **Anti-enumeration note**: For public-facing endpoints where revealing resource existence is a security risk, return `404 Not Found` instead of `403` to prevent enumeration attacks (see APIDESIGN-09). Use `403` only when the client's identity is known AND resource existence is not sensitive (e.g., internal/admin APIs with audit logging).

**Rules**:
- The error response body MUST conform to the RFC 7807 ProblemDetails schema defined in APIDESIGN-04 (including the mandatory `traceId`)
- A machine-readable error code MUST be carried consistently (via the ProblemDetails `type` URI or a documented error-code extension member) so clients can handle errors programmatically
- Validation errors (422) MUST include field-level details per APIDESIGN-04 (the `errors` map)
- 500 errors MUST NOT include stack traces, internal class names, or database error details — only a generic message plus `traceId` for server-side lookup
- Error codes MUST be consistent across all endpoints (same error = same code regardless of endpoint)
- Success responses (2xx) MUST NOT use the error schema

**Verification**:
- All error responses conform to the APIDESIGN-04 ProblemDetails schema (including `traceId`)
- HTTP status codes are used correctly per the mapping table
- Validation errors include field-level details
- 500 responses do not expose internal implementation details
- Error codes are consistent and documented in the API spec

---

## Rule API-10: Request Payload Validation & Size Limits

> **Cross-reference**: Input validation requirements in this rule align with SECURITY-05 (Input Validation on All API Parameters) in `06-security-architecture/baseline/security-baseline.md` (canonical owner for security-framed validation). Both rules are independently enforced to ensure coverage regardless of extension opt-in combination.

**Rule**: All API endpoints MUST validate inbound request payloads against their schema before processing, and MUST enforce maximum request body size limits.

**Rules**:
- **Schema validation**: Every request body MUST be validated against the endpoint's defined schema (OpenAPI/Pydantic/DTO) before any business logic executes. Invalid payloads are rejected with 400/422 immediately.
- **Size limits**: Maximum request body size MUST be enforced:
  - Default: 1 MB for standard API endpoints
  - File upload endpoints: configurable (e.g., 10 MB) with explicit limit
  - Reject oversized payloads with HTTP 413 (Payload Too Large) BEFORE parsing
- **Type validation**: All fields MUST be validated for correct type (string, number, boolean, array, object) — reject unexpected types
- **Required field validation**: Missing required fields MUST return a clear error identifying which fields are missing
- **String length bounds**: String fields SHOULD define maximum length — reject strings exceeding the bound
- **Array size limits**: Array fields SHOULD define maximum element count — reject oversized arrays
- **No additional properties**: Request schemas SHOULD reject unknown/unexpected fields (strict mode) — or explicitly document if extra fields are silently ignored

**Verification**:
- All endpoints validate request bodies against their defined schema
- Invalid payloads are rejected with 400/422 before business logic executes
- Maximum request body size is configured and enforced (413 on oversize)
- String length, array size, and type validation are defined in schemas
- No endpoint processes unvalidated input

---

## Rule API-11: Pagination Response Standard

**Rule**: All collection/list endpoints MUST return paginated results using the pagination envelope defined in **APIDESIGN-06 (Pagination Standard)**. This rule does NOT define a competing schema — it defines additional enforcement requirements on top of the canonical envelope.

**Pagination Schema Ownership**: The pagination response envelope (field names, structure, offset-based vs cursor-based guidance) is defined once by APIDESIGN-06. Custom/alternative pagination formats are prohibited.

**Rules**:
- All collection endpoints MUST return the `pagination` object defined in APIDESIGN-06 alongside the `data` array
- `page` and `pageSize` MUST be accepted as query parameters with server-enforced defaults and limits (per APIDESIGN-06: default 20, max 100)
- `totalItems` and `totalPages` SHOULD be included when feasible — MAY be omitted for expensive COUNT queries on very large tables (document the omission)
- `hasNextPage` and `hasPreviousPage` MUST always be included (enables clients to navigate without calculating)
- Empty results MUST return `{ "data": [], "pagination": { page: 1, pageSize: 20, totalItems: 0, totalPages: 0, hasNextPage: false, hasPreviousPage: false } }` — not a 404
- High-volume or append-only endpoints SHOULD use cursor-based pagination per APIDESIGN-06

**Verification**:
- All collection endpoints return the APIDESIGN-06 pagination envelope
- Pagination metadata fields are consistent across all endpoints (no team-specific variants)
- Empty result sets return 200 with empty data array (not 404)
- Page size limits are enforced server-side

---

## Rule API-12: Health Check Contract

**Rule**: Every API service MUST expose standardized health check endpoints with a defined response schema for liveness and readiness.

**Endpoints**:
- `GET /health` — Liveness: Is the process alive and accepting requests?
- `GET /health/ready` — Readiness: Is the service ready to handle traffic? (checks dependencies)

**Standard Health Response**:
```json
{
  "status": "healthy",
  "version": "1.2.3",
  "uptime": 3600,
  "checks": [
    { "name": "database", "status": "healthy", "responseTime": 12 },
    { "name": "cache", "status": "healthy", "responseTime": 3 },
    { "name": "downstream-api", "status": "degraded", "responseTime": 2500 }
  ]
}
```

**Status values**: `healthy` | `degraded` | `unhealthy`

**Rules**:
- Liveness (`/health`) MUST return 200 if the process is running — no dependency checks (prevents cascading restarts)
- Readiness (`/health/ready`) MUST check all critical dependencies (database, cache, required downstream services)
- If any critical dependency is unhealthy, readiness MUST return HTTP 503 with the failing check(s) identified
- Health endpoints MUST NOT require authentication (they are called by infrastructure probes)
- Health responses MUST include service version and uptime for operational visibility
- Response time of each dependency check SHOULD be included for diagnosing slowness

**Verification**:
- `/health` endpoint exists and returns 200 when the process is alive
- `/health/ready` checks database and critical downstream dependencies
- Readiness returns 503 when a critical dependency is unreachable
- Health endpoints do not require authentication
- Response includes version, status, and dependency check details

---

## Rule API-13: CORS Policy Standard

**Rule**: APIs consumed by browser-based SPAs MUST configure Cross-Origin Resource Sharing (CORS) correctly. Misconfigured CORS is a security vulnerability.

**Rules**:
- `Access-Control-Allow-Origin` MUST be set to the explicit origin(s) of the frontend application — NEVER use wildcard `*` when credentials (cookies/tokens) are involved
- `Access-Control-Allow-Methods` MUST list only the HTTP methods the API supports (not blanket `*`)
- `Access-Control-Allow-Headers` MUST list only the headers the API accepts (include `Authorization`, `Content-Type`, `X-Correlation-ID` as needed)
- `Access-Control-Allow-Credentials: true` MUST be set if the API accepts cookies or authorization headers from the browser
- `Access-Control-Max-Age` SHOULD be set (recommend 3600 seconds) to reduce preflight request frequency
- Preflight (`OPTIONS`) responses MUST return 204 with correct headers — not 200 with a body

**Anti-patterns (REJECT)**:
```
❌ Access-Control-Allow-Origin: *              (with credentials = security vulnerability)
❌ Access-Control-Allow-Origin: ${req.origin}   (reflecting any origin = same as wildcard)
❌ No CORS headers at all (browser blocks cross-origin requests from SPA)
```

**Correct Configuration**:
```
✅ Access-Control-Allow-Origin: https://app.example.com
✅ Access-Control-Allow-Methods: GET, POST, PUT, DELETE, PATCH
✅ Access-Control-Allow-Headers: Authorization, Content-Type, X-Correlation-ID
✅ Access-Control-Allow-Credentials: true
✅ Access-Control-Max-Age: 3600
```

**Verification**:
- CORS middleware is configured on all API endpoints consumed by browser SPAs
- `Access-Control-Allow-Origin` lists explicit permitted origins (no wildcard with credentials)
- Origin is not blindly reflected from the request
- Preflight cache is configured (Max-Age > 0)
- CORS configuration is tested in integration/E2E tests

---

## Rule API-14: Authentication Enforcement Contract

**Rule**: Every API endpoint MUST be explicitly classified as `public` or `protected` in the OpenAPI spec. The security contract MUST be declared per endpoint — not assumed.

**Rules**:
- Every endpoint in the OpenAPI spec MUST declare its `security` requirement:
  - Protected endpoints: `security: [{ bearerAuth: [] }]` (or with specific scopes)
  - Public endpoints: `security: []` (empty array = explicitly public)
- No endpoint may exist without an explicit security declaration — ambiguous endpoints are a security gap
- Protected endpoints MUST return:
  - HTTP 401 when no token is provided or token is invalid/expired
  - HTTP 403 when token is valid but lacks required scope/permission
- Public endpoints MUST be documented with justification for why they don't require authentication
- The OpenAPI security scheme MUST be defined at the document level:

```yaml
components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT

# Per-endpoint declaration:
paths:
  /api/v1/users:
    get:
      security:
        - bearerAuth: ["users:read"]  # Protected — requires scope
  /api/v1/health:
    get:
      security: []  # Explicitly public
```

**Verification**:
- Every endpoint in the OpenAPI spec has an explicit `security` declaration
- No endpoint is left without security classification (no implicit defaults)
- Protected endpoints return 401 for missing/invalid tokens and 403 for insufficient scope
- Public endpoints have documented justification
- Security scheme is defined in the OpenAPI components section

---

## Rule API-15: Bulk/Batch Endpoint Design

**Rule**: Endpoints that accept or process multiple items MUST follow a consistent bulk API pattern with per-item result reporting.

**Standard Bulk Request**:
```
POST /api/v1/users/bulk
Content-Type: application/json

{
  "items": [
    { "name": "Alice", "email": "alice@example.com" },
    { "name": "Bob", "email": "invalid-email" },
    { "name": "Charlie", "email": "charlie@example.com" }
  ]
}
```

**Standard Bulk Response** (HTTP 207 Multi-Status for partial success):
```json
{
  "results": [
    { "index": 0, "status": "created", "id": "user-123" },
    { "index": 1, "status": 400, "error": { "type": "https://tools.ietf.org/html/rfc7231#section-6.5.1", "title": "Validation Failed", "status": 400, "traceId": "00-abc123def456-789012-00", "errors": { "email": ["Invalid email format"] } } },
    { "index": 2, "status": "created", "id": "user-456" }
  ],
  "summary": {
    "total": 3,
    "succeeded": 2,
    "failed": 1
  }
}
```

**Rules**:
- Bulk endpoints MUST use path suffix `/bulk` or `/batch` to distinguish from single-item endpoints
- Response MUST report status per item (not just overall success/failure)
- Use HTTP 207 (Multi-Status) when some items succeed and others fail
- Use HTTP 200 when all items succeed
- Use HTTP 422 when ALL items fail validation (fail-fast before processing any)
- Maximum batch size MUST be enforced (recommend 100 items per request — configurable)
- Item ordering in response MUST match request ordering (or include `index` for correlation)
- Bulk operations SHOULD be atomic per item (one item's failure does not roll back others) unless explicitly documented as transactional

**Verification**:
- Bulk endpoints follow the `/bulk` or `/batch` path convention
- Response includes per-item status with success/failure detail
- HTTP 207 is used for partial success scenarios
- Maximum batch size is enforced and documented
- Response order correlates to request order
