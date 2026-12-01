---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "dotnet-backend-stack", "opt_in": "tfo-standards/02-technical-architecture/dotnet-backend/dotnet-backend-stack.opt-in.md", "phases": ["inception", "plan"], "triggers": [".NET or C# confirmed as the backend stack"]}}
---
# .NET Backend Tech Stack Rules

## Overview

These rules define the **mandatory technology choices** for .NET / C# backend applications. When .NET is selected as the backend language, these technology constraints are enforced as blocking rules across all applicable AI-DLC stages.

.NET (latest LTS) Web API is the **Recommended** TfO backend for CRUD/enterprise applications (see `02-technical-architecture/stack/approved-tech-stack.md`). Python/FastAPI remains the preferred stack for AI/agentic workloads — where a project needs agentic orchestration, see `02-technical-architecture/python-backend/python-backend-stack.md` instead.

**Enforcement**: These rules apply from the Design stage onward. The model MUST verify compliance with these technology choices before presenting the stage completion message to the user.

### Topology Applicability

| Rule Group | Topology A (AI/Agentic) | Topology B (Standard Web App) | Topology C (Backend Only) |
|---|:---:|:---:|:---:|
| Core Rules (TECH-NET-01 to TECH-NET-05) | Backend-API container only | ✓ | ✓ |
| Coding & Quality Rules (TECH-NET-06 to TECH-NET-12) | Backend-API container only | ✓ | ✓ |

- .NET is the **Recommended** backend for Topology B (Standard Web App) and Topology C (Backend Only).
- In Topology A (AI/Agentic), the Agent and MCP containers use Python (see `python-backend-stack.md`); .NET rules apply only if the Backend-API container is implemented in .NET.

> **Clarification — "Web App" vs "Web API"**: In both Topology B and Topology C the .NET backend is an **ASP.NET Core Web API** — the API rules are identical. The topologies differ only in packaging, not in backend style:
> - **Topology B (Standard Web App)** = Web API **+ a bundled SPA** (`backend` + `ui` containers). "Web App" refers to the whole deployable unit (API + UI together), not a server-rendered MVC app.
> - **Topology C (Backend Service Only)** = **standalone Web API** (`backend` container only) — headless, consumed by other services or a separately-deployed frontend.
>
> Choose B when your .NET Web API ships with its own SPA; choose C when it is deployed on its own. (Canonical topology names are defined in `03-infrastructure-architecture/infrastructure-baseline.md`.)

### Blocking Tech Stack Finding Behavior

A **blocking tech stack finding** means:
1. The finding MUST be listed in the stage completion message under a "Tech Stack Findings" section with the TECH-NET rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the TECH-NET rule ID, description, and stage context

### Cross-Referenced Standards

These .NET rules build on, and MUST be read together with, the following always-relevant standards. Where both apply, satisfy the **stricter** requirement and do not double-count one control as two findings:

| Concern | Authoritative Rules | Referenced By |
|---|---|---|
| **Approved Tech Stack** | `02-technical-architecture/stack/approved-tech-stack.md` (Backend, Database, Observability, Testing sections) | TECH-NET-01, -02, -05, -10, -11 |
| **API Security** | `06-security-architecture/auth/security-auth.md` (AUTH-01 to AUTH-17); `01-application-architecture/api/api-contracts.md` (API-14); `01-application-architecture/api/api-design-standards.md` (APIDESIGN-09); `06-security-architecture/baseline/security-baseline.md` (SECURITY-05, SECURITY-08) | TECH-NET-04, -12 |
| **Error Management** | `04-development-architecture/resilience/error-handling.md` (RESILIENCE-01 to RESILIENCE-06); `01-application-architecture/api/api-contracts.md` (API-09); `01-application-architecture/api/api-design-standards.md` (APIDESIGN-04, RFC 7807) | TECH-NET-06 |
| **Testing** | `05-operations-architecture/quality/quality-assurance.md` (QA-01 to QA-10); `05-operations-architecture/test-harness/steering/master-test-harness.md` (TH-001 to TH-020) | TECH-NET-11 |
| **API Design & Contracts** | `01-application-architecture/api/api-contracts.md` (API-01 to API-15); `01-application-architecture/api/api-design-standards.md` (APIDESIGN-01 to APIDESIGN-12) | TECH-NET-01, -12 |
| **API Performance** | `04-development-architecture/performance/api-performance-common.md` (PERF-01 to PERF-18) | TECH-NET-02, -03, -09, -13 |
| **Configuration & Secrets** | `03-infrastructure-architecture/config/config-secrets.md` (CONFIG-01 to CONFIG-04); `06-security-architecture/encryption/security-encryption.md` (ENCRYPT-02) | TECH-NET-03, -14 |
| **Serialization / Deserialization Security** | `06-security-architecture/baseline/security-code-scanning.md` (SECSCAN-18) | TECH-NET-15 |
| **Globalization** | `04-development-architecture/globalization/globalization-standards.md` (G11N-01 to G11N-15) | TECH-NET-19 |
| **Health & Lifecycle** | `01-application-architecture/api/api-contracts.md` (API-12); `03-infrastructure-architecture/platform/cluster-architecture.md` (PLATFORM-04) | TECH-NET-20, -21 |
| **Security Headers** | `06-security-architecture/baseline/security-baseline.md` (SECURITY-04); `06-security-architecture/baseline/security-code-scanning.md` (SECSCAN-13) | TECH-NET-22 |
| **Observability** | `05-operations-architecture/observability/observability-baseline.md` (OBS-01 to OBS-19) | TECH-NET-10 |

> **Note on language-specific performance rules**: `04-development-architecture/performance/api-performance-python.md` (PERF-PY-01 to PERF-PY-15) is Python/FastAPI-specific and is **N/A** for .NET services. The common performance rules (PERF-01 to PERF-18) apply to all backends including .NET; TECH-NET-13 realizes them for the .NET stack.

---

## Core Rules (Backend Technology)

---

## Rule TECH-NET-01: REST API Framework — ASP.NET Core Web API

**Rule**: All REST API endpoints SHALL be implemented using **ASP.NET Core Web API** on the latest .NET LTS. No alternative .NET web framework (classic ASP.NET MVC on .NET Framework, Nancy, ServiceStack, etc.) SHALL be used for new API development.

Mandatory conventions:
- Controllers MUST be decorated with `[ApiController]` and use **attribute routing** with conventional HTTP verb attributes (`[HttpGet]`, `[HttpPost]`, `[HttpPut]`, `[HttpDelete]`) and `[FromBody]` / `[FromRoute]` / `[FromQuery]` binding
- Action methods MUST return `IActionResult` (or `ActionResult<T>`) with appropriate status codes
- Use dependency injection (registered in `Program.cs`) for all services, repositories, and cross-cutting concerns
- Follow RESTful noun-based resource URLs (`/accounts/456`, not `/deleteAccount`) — aligns with API-01 / APIDESIGN-01
- Enable HTTPS redirection and authorization middleware in the request pipeline
- Expose Swagger/OpenAPI in the **Development** environment only

Anti-patterns prohibited:
- Building APIs on .NET Framework (classic ASP.NET) or unsupported/EOL .NET versions
- Verb-in-URL action endpoints (`/getUser`, `/deleteAccount`)
- Business logic or data access inside controllers
- Returning raw domain entities instead of dedicated DTOs
- Exposing Swagger UI in Production

**Verification**:
- All endpoints are ASP.NET Core Web API controllers decorated with `[ApiController]` using attribute routing
- Actions return `IActionResult` / `ActionResult<T>` with correct status codes
- HTTPS redirection and authorization middleware are enabled; Swagger is Development-only
- No business logic or SQL appears in controllers

---

## Rule TECH-NET-02: Database & Data Access — PostgreSQL with Dapper

**Rule**: The primary relational database SHALL be **PostgreSQL** (managed DBaaS). Data access SHALL use **Dapper** with parameterized queries as the standard micro-ORM. **SQLKata** MAY be used as a query builder for complex/portable queries; **Entity Framework** is **Accepted** for bulk operations or when Dapper is insufficient.

Mandatory conventions:
- Use Dapper with `@`-named parameter binding — never string-concatenated or interpolated SQL
- Use PostgreSQL (managed — Azure Database for PostgreSQL, Amazon RDS, or Cloud SQL); no self-managed instances
- Keep business logic **out of stored procedures**; CRUD lives in the API/Dapper layer. Stored procedures are reserved for very high complexity (4+ joins, temp tables, loops) or top-performance/migration cases, with documented justification
- Use connection pooling (Npgsql pooling) — configuration per PERF-06
- Use parameterized queries for query-plan reuse (performance angle per PERF-11), not only for injection safety
- Define explicit schemas, keys, and constraints at the database level
- See TECH-NET-13 for query performance (pagination, N+1 prevention, batch operations)

Anti-patterns prohibited:
- MySQL/SQLite/MongoDB as the primary relational store (without documented justification / ARB exception)
- String-concatenated or interpolated SQL (SQL injection vector)
- Free/community SSPL MongoDB (Banned per approved-tech-stack); if NoSQL is required, use an approved DBaaS (Azure Cosmos DB or MongoDB Atlas on Azure)
- CRUD logic buried in stored procedures
- `DapperPlus` without a documented EA exception

**Verification**:
- Connection targets managed PostgreSQL; data access uses Dapper with parameterized queries
- No string-concatenated SQL exists in the codebase
- Stored-procedure usage (if any) is justified by complexity or performance/migration need
- Any NoSQL store is an approved DBaaS, not community SSPL MongoDB

---

## Rule TECH-NET-03: Data Layer — Layering, Repository Pattern & DI

**Rule**: Code MUST follow **Controller → Service → Repository** layering with no SQL/DB access in controllers or services. Data access SHALL be implemented through a generic repository interface reused by entity-specific repositories, with all dependencies registered in `Program.cs` and injected via interfaces.

Mandatory conventions:
- Implement a generic repository interface (e.g., `IGenericRepository<T>` with async `GetByIdAsync` / `GetAllAsync` / `AddAsync` / `UpdateAsync` / `DeleteAsync`) reused by entity-specific repositories
- Register services and repositories with `AddScoped`; register the DB connection/context factory appropriately (scoped connection per request); inject via interfaces
- Connection strings and configuration MUST be externalized into `appsettings.json` / `appsettings.{Environment}.json`, read via `IConfiguration`
- Committed configuration MUST contain **placeholders only** — real connection strings and secrets are supplied via environment configuration or a secrets store (Azure Key Vault / AWS Secrets Manager / GCP Secret Manager), authenticated via Managed Identity
- Data methods across all layers SHOULD be async (`Task` / `Task<IEnumerable<T>>`); bulk writes SHOULD be wrapped in an explicit transaction

Anti-patterns prohibited:
- SQL or `IDbConnection` usage inside controllers or services
- Concrete repository/service instantiation with `new` instead of DI
- Real connection strings or secrets committed to source control
- Synchronous data methods for I/O-bound operations
- Bulk writes without an explicit transaction boundary

**Verification**:
- Controllers depend on services; services depend on repository interfaces; only repositories touch the database
- A generic repository interface exists and is reused; DI registrations exist in `Program.cs`
- Connection strings/config are read via `IConfiguration`; no real secrets are committed
- Data methods are async; bulk writes use explicit transactions

---

## Rule TECH-NET-04: Authentication — OAuth2/OIDC with MSAL & IdP Abstraction

**Rule**: All authentication and authorization SHALL use **OAuth2/OIDC**. The API SHALL validate JWT bearer tokens issued by the configured Identity Provider (Accenture ESO / Azure AD via **MSAL**) and MUST support multiple IdPs via an abstraction layer. This rule realizes the API-security standards (AUTH-01 to AUTH-17, API-14, APIDESIGN-09) for the .NET stack.

Mandatory conventions:
- Use `Microsoft.Identity.Web` / MSAL for token acquisition and validation; register JWT bearer authentication in `Program.cs`
- Server-side token validation MUST verify: **signature** (via the IdP's JWKS/metadata endpoint), **issuer**, **audience**, **expiration**, and **scopes/roles**
- For SPA/web clients: validate tokens issued via **Authorization Code Flow with PKCE** — implicit flow is prohibited
- For service-to-service calls: use the **client credentials flow** (not user tokens)
- Enforce fine-grained, **per-resource authorization** server-side (policy-based / `[Authorize(Policy = ...)]`) after authentication — never rely on client-side hiding
- Isolate IdP-specific logic behind a generic authentication abstraction (consistent with ARCH-11); claim mapping MUST be configuration-driven, not hardcoded to one IdP's claim names

Anti-patterns prohibited:
- Custom session-based auth without OAuth2, or API-key-only auth for user-facing endpoints
- Accepting tokens without validating signature, issuer, audience, and expiry
- Implicit flow (`response_type=token`) for SPA clients
- Hardcoded credentials/tokens or IdP-specific SDK calls scattered through business logic
- Authorization enforced only in the UI

**Verification**:
- JWT bearer authentication is configured and validates signature (JWKS), issuer, audience, expiry, and scopes/roles
- SPA tokens use Authorization Code Flow + PKCE; service-to-service uses client credentials
- Per-resource authorization is enforced server-side via policies
- IdP-specific code exists only in the auth adapter; claim mapping is configuration-driven

---

## Rule TECH-NET-05: .NET Runtime & Version Pinning

**Rule**: .NET services MUST target the **latest .NET LTS** version and MUST NOT target an EOL/unsupported runtime. The runtime version MUST be pinned consistently across development, CI, and production.

Mandatory conventions:
- Target the **user-selected active .NET LTS** in the project's `<TargetFramework>` (e.g., `net{X}.0`) — when multiple active LTS versions exist, the selection is made via the opt-in question; when only one exists, it is used automatically. Reconcile against the Microsoft .NET support/EOL calendar at design time
- Pin the SDK version via `global.json` so all developers and CI use the same SDK band
- Dockerfiles MUST pin an exact runtime image tag (e.g., `mcr.microsoft.com/dotnet/aspnet:{X}.0-<distro>`) — never `:latest`
- The pinned version MUST NOT be EOL or approaching EOL within 6 months
- Rebuild base images at least every 30 days (per approved-tech-stack version policy)

Anti-patterns prohibited:
- Targeting .NET Framework or an out-of-support .NET version
- Using `:latest` or floating runtime image tags in Dockerfiles
- No `global.json` (allows inconsistent SDK usage across environments)
- Different runtime versions across dev / CI / production

**Verification**:
- `<TargetFramework>` targets the user-selected active .NET LTS; not EOL within 6 months
- `global.json` pins the SDK; Dockerfile pins an exact runtime tag
- Dev, CI, and production use the same .NET version

---

## Coding & Quality Rules

---

## Rule TECH-NET-06: Exception Handling & Error Management

**Rule**: Applications MUST define a structured exception hierarchy and return consistent, machine-readable error responses. This rule realizes the error-management standards (RESILIENCE-01 to RESILIENCE-06, API-09, APIDESIGN-04) for the .NET stack. No bare `catch` blocks or unstructured error responses.

Mandatory conventions:
- Define a base application exception with domain-specific subclasses (e.g., `NotFoundException`, `ValidationException`, `AuthorizationException`, `ExternalServiceException`)
- Register a **global exception-handling middleware** (or `IExceptionHandler`) that maps exceptions to the correct HTTP status codes and a consistent body
- Error responses MUST follow the **RFC 7807 Problem Details** format (`ProblemDetails` / `ValidationProblemDetails`) with a stable error code, human-readable message, and a correlation/trace ID — aligns with APIDESIGN-04 and API-09
- Distinguish error classes with appropriate status: invalid input → 4xx (validation problem), backend failure → 5xx, downstream/connectivity failure → 502/503/504 (aligns with TfO invalid-parameter / technical / connection-exception contract)
- Never expose stack traces or raw exception messages to clients in Production; log full details server-side with the correlation ID
- Apply resilience patterns (retry with backoff, circuit breaker, timeouts) for external calls per RESILIENCE-01/-03; idempotency for retried mutations per RESILIENCE-06

Anti-patterns prohibited:
- Empty or swallowing `catch { }` blocks without logging
- Returning stack traces or raw exception text to API consumers
- Inconsistent error shapes across endpoints
- Throwing generic exceptions without a domain-specific error code
- External calls without timeouts or resilience handling

**Verification**:
- A custom exception hierarchy and global exception-handling middleware exist
- Error responses use RFC 7807 Problem Details with error code, message, and correlation ID
- No stack traces are exposed in Production; all unhandled errors are logged server-side with correlation IDs
- External calls apply timeouts and resilience patterns

---

## Rule TECH-NET-07: Dependency Management & NuGet Version Pinning

**Rule**: All NuGet dependencies MUST be pinned to exact versions with a reproducible lock mechanism. No floating version ranges in production builds.

Mandatory conventions:
- Use **Central Package Management** via `Directory.Packages.props` (`ManagePackageVersionsCentrally=true`) to define exact versions in one place
- Enable NuGet lock files (`RestorePackagesWithLockFile=true` → `packages.lock.json`) committed to the repository; CI restores with `--locked-mode`
- Package versions MUST be exact (`1.2.3`) — no floating (`1.2.*`, `[1.0,)`) versions in production
- Dependency updates MUST be explicit (reviewed PR) — never auto-floated at restore time

Anti-patterns prohibited:
- Floating/wildcard version ranges in `.csproj` or `Directory.Packages.props`
- Missing `packages.lock.json` in the repository
- Per-project version drift instead of central management
- Restoring without locked mode in CI

**Verification**:
- `Directory.Packages.props` centralizes exact package versions; `packages.lock.json` is committed
- CI restore uses locked mode; no floating versions exist in production build files
- Builds are reproducible from a given commit

> **OSS Compliance Note**: All third-party NuGet packages used in production MUST be scanned via **Black Duck** to confirm license compliance before deployment. Copyleft licenses (GPL, LGPL, AGPL, SSPL) are prohibited unless an explicit EA/ARB exception is granted. Prefer MIT, BSD, or Apache 2.0 licensed packages.

---

## Rule TECH-NET-08: Code Formatting, Analyzers & Nullable Reference Types

**Rule**: All C# code MUST pass automated formatting and static analysis with zero violations in CI. Configuration MUST be centralized and enforced at build time.

Mandatory conventions:
- Enforce a repository-root `.editorconfig` as the single source of style/analyzer configuration
- Run `dotnet format --verify-no-changes` in CI — the build fails on any formatting violation
- Enable Roslyn analyzers (`EnableNETAnalyzers=true`, `AnalysisLevel=latest`) and/or StyleCop analyzers; treat analyzer violations as build errors where practical
- Enable **nullable reference types** (`<Nullable>enable</Nullable>`) and `TreatWarningsAsErrors=true` for the solution
- Any analyzer suppression (`#pragma warning disable` / `[SuppressMessage]`) MUST carry a justification comment

Anti-patterns prohibited:
- Committing code that fails `dotnet format` or analyzer checks
- Disabling nullable reference types on new projects
- Suppressing warnings without a documented justification
- Relying on per-developer IDE settings instead of `.editorconfig`

**Verification**:
- `.editorconfig` exists at the repository root; CI runs `dotnet format --verify-no-changes`
- Roslyn/StyleCop analyzers are enabled; nullable reference types and `TreatWarningsAsErrors` are on
- Any suppression has an accompanying justification

---

## Rule TECH-NET-09: Async Discipline

**Rule**: Async and sync code MUST NOT be mixed inappropriately. Blocking on asynchronous operations exhausts thread-pool threads and degrades throughput under load.

Mandatory conventions:
- All I/O-bound operations (database, HTTP, file, messaging) MUST be `async` and return `Task` / `Task<T>` (or `ValueTask<T>`)
- Never block on async code with `.Result`, `.Wait()`, or `GetAwaiter().GetResult()` in request paths
- Propagate `CancellationToken` from the controller action through service and repository layers
- Use `IHttpClientFactory` with typed/named clients for outbound HTTP — do not instantiate `HttpClient` per request (also satisfies connection reuse per PERF-06)
- Every outbound call (HTTP, DB, messaging) MUST set an explicit timeout per PERF-07
- Bulk writes SHOULD use async transactions

For broader async and I/O performance patterns, see TECH-NET-13 and PERF-01 / PERF-04 / PERF-07.

Anti-patterns prohibited:
- `.Result` / `.Wait()` / `.GetAwaiter().GetResult()` on tasks in request-handling code
- `async void` methods (except event handlers)
- Synchronous I/O APIs inside async paths
- New `HttpClient()` per call (socket exhaustion)
- Ignoring/dropping `CancellationToken`

**Verification**:
- I/O operations are async and return `Task`/`Task<T>`; no blocking `.Result`/`.Wait()` in request paths
- `CancellationToken` is propagated through the layers
- Outbound HTTP uses `IHttpClientFactory`
- No `async void` outside event handlers

---

## Rule TECH-NET-10: Structured Logging with Serilog

**Rule**: All services MUST emit **structured JSON logs** using **Serilog** (the Recommended .NET logging library), integrated with the observability standards (OBS-01 to OBS-19).

Mandatory conventions:
- Configure Serilog as the logging provider with a JSON formatter; ship logs to the centralized platform (Elastic Stack)
- Log the **start and end of each transaction** with an ISO 8601 timestamp, log level, message, HTTP method/verb, URL, and a **transaction/correlation ID** enabling end-to-end tracing (aligns with OBS-02, TfO transaction-logging expectations)
- Use structured properties (message templates with named placeholders) — never string-concatenated log messages
- Emit the three telemetry signals (logs, metrics, traces) via an OpenTelemetry-compatible pipeline per OBS-01
- Apply PII filtering/masking before logging; never log secrets, tokens, or sensitive payloads

Anti-patterns prohibited:
- `Console.WriteLine` / unstructured text logging
- String-concatenated or interpolated log messages (loses structure)
- Logging PII, secrets, tokens, or full request/response bodies
- Missing correlation ID / no end-to-end traceability

**Verification**:
- Serilog is configured with JSON output and centralized shipping
- Each transaction logs start/end with timestamp, level, verb, URL, and correlation ID
- Structured message templates are used; PII/secrets are filtered
- Telemetry integrates with the OpenTelemetry pipeline per OBS-01/-02

---

## Rule TECH-NET-11: Testing

**Rule**: Every use case MUST have automated tests. Unit tests SHALL use **xUnit** (Recommended; NUnit or MSTest Accepted), and the project MUST satisfy the quality-assurance standards (QA-01 to QA-10) and test-harness expectations (TH-001 to TH-020).

Mandatory conventions:
- Unit tests use xUnit/NUnit/MSTest with a mocking library (e.g., Moq / NSubstitute) for dependencies
- Meet the minimum unit-test coverage target defined by QA-05 / TH-001 (≥80% across modules unless a documented exception applies)
- Provide integration tests for external connections (database, APIs, messaging) per QA-10, using `WebApplicationFactory<T>` for in-process API integration testing
- Provide contract tests for published API specs per API-05 / TH-002
- Tests MUST be deterministic and reproducible (no time/random-dependent flakiness) per TH-007
- E2E/UI automation (where a SPA exists) uses Selenium or Playwright per approved-tech-stack

Anti-patterns prohibited:
- Shipping use cases without automated tests
- Coverage below the QA-05/TH-001 target without a documented exception
- Non-deterministic tests (dependent on wall-clock time, ordering, or shared mutable state)
- Integration tests that hit real production dependencies

**Verification**:
- Unit tests exist (xUnit/NUnit/MSTest) and meet the coverage target (QA-05 / TH-001)
- Integration tests cover external connections (QA-10) via `WebApplicationFactory<T>`
- Contract tests validate published API specs (API-05 / TH-002)
- Tests are deterministic and reproducible (TH-007)

---

## Rule TECH-NET-12: API Contract, Versioning & Documentation

**Rule**: Every API MUST publish an **OpenAPI v3 (Swagger)** contract and follow the platform API-design standards (API-01 to API-15, APIDESIGN-01 to APIDESIGN-12).

Mandatory conventions:
- Generate and maintain an OpenAPI v3 spec (Swashbuckle / built-in OpenAPI); one spec per API
- Version APIs in the **URI path** using whole-number majors (`/api/v1`); create a new major only for breaking changes; at most two versions co-exist (aligns with API-03 / APIDESIGN-11 and the TfO versioning policy)
- Use dedicated request/response DTOs (not domain entities) with server-side validation (`DataAnnotations` / FluentValidation) per APIDESIGN-05 and SECURITY-05
- Classify every endpoint as `public` or `protected` in the spec per API-14; configure CORS correctly for browser SPAs per API-13
- Expose Swagger UI in the Development environment only

Anti-patterns prohibited:
- Missing or stale OpenAPI spec
- Query-string or header versioning instead of URI-path versioning; more than two live versions
- Binding directly to domain entities / mass-assignment without an explicit DTO allowlist
- Unvalidated request payloads; misconfigured or wildcard CORS on credentialed endpoints
- Swagger UI exposed in Production

**Verification**:
- An OpenAPI v3 spec exists and is maintained per API; versioning is in the URI path with ≤2 live majors
- Endpoints use DTOs with server-side validation; each endpoint is classified public/protected
- CORS is correctly configured; Swagger is Development-only

---

## Rule TECH-NET-13: API Performance

**Rule**: .NET APIs MUST apply the common API performance standards (PERF-01 to PERF-18). This rule realizes those language-agnostic rules for the .NET / ASP.NET Core stack. (The Python-specific PERF-PY rules do not apply to .NET.)

Mandatory conventions:
- **Async end-to-end** (PERF-01, PERF-04): all I/O-bound work is `async`; no blocking (`.Result`/`.Wait()`) and no artificial delays — see TECH-NET-09
- **Connection pooling** (PERF-06): use Npgsql connection pooling for the database and `IHttpClientFactory` for outbound HTTP
- **Explicit timeouts** (PERF-07): every DB, HTTP, and messaging call sets a timeout; combine with resilience (Polly) per TECH-NET-06
- **Distributed caching** (PERF-02, PERF-10): cache stable/reference data and resolved configuration/secrets in Redis (`IDistributedCache`) or `IMemoryCache` with explicit TTLs — never fetch per request
- **HTTP response caching** (PERF-13): set `Cache-Control` / `ETag` on cacheable GET endpoints
- **Response compression** (PERF-03): enable Gzip/Brotli response compression middleware for text payloads
- **Pagination** (PERF-05): all collection endpoints enforce server-side pagination with a maximum page size — never return unbounded lists (aligns with APIDESIGN-06)
- **Lean payloads** (PERF-08): return only required fields via DTOs/projections; avoid over-fetching
- **N+1 prevention & loading strategy** (PERF-14, PERF-16): when using Entity Framework, declare an explicit loading strategy (`Include` / split queries / projections) — no lazy loading that triggers per-row queries during serialization
- **Batch/bulk operations** (PERF-15): process multi-item operations in batches with minimal round-trips, not one-at-a-time loops
- **Application-level rate limiting** (PERF-12): apply the ASP.NET Core rate-limiting middleware as defense-in-depth (in addition to gateway throttling)
- **Background offloading** (PERF-17): offload work expected to exceed the synchronous response SLA (the NFR-defined p95/p99 response target; 5s where none is defined) to a background worker (`IHostedService` / `BackgroundService` / queue), returning a task ID and status endpoint
- **Streaming** (PERF-18): stream large payloads (`IAsyncEnumerable<T>`, file streaming) rather than buffering entire responses in memory

Anti-patterns prohibited:
- Synchronous/blocking I/O in request paths (see TECH-NET-09)
- Missing timeouts on external calls
- Per-request fetching of reference data, config, or secrets (no caching)
- Unbounded list endpoints without pagination
- EF lazy loading causing N+1 queries; returning full entities instead of projections
- Long-running work executed inline in the request instead of a background worker
- Buffering large payloads fully in memory instead of streaming

**Verification**:
- I/O is async with explicit timeouts; DB uses Npgsql pooling and outbound HTTP uses `IHttpClientFactory`
- Stable data, config, and secrets are cached with TTLs; cacheable GETs set caching headers; response compression is enabled
- Collection endpoints are paginated with a max page size; responses use lean DTOs/projections
- EF queries declare a loading strategy (no N+1); multi-item operations are batched
- Rate limiting is configured; long-running work is offloaded to background workers; large payloads are streamed

---

## Rule TECH-NET-14: Strongly-Typed Configuration with Startup Validation

**Rule**: Application configuration MUST be bound to strongly-typed option classes via the Options pattern and validated at startup — the application MUST fail fast on missing or invalid configuration rather than failing lazily at first use. This realizes CONFIG-03 for the .NET stack.

Mandatory conventions:
- Bind configuration sections to typed classes using `services.Configure<T>()` / `AddOptions<T>().Bind(...)`; inject `IOptions<T>` / `IOptionsSnapshot<T>` — never read raw `IConfiguration["key"]` scattered through business code
- Add `DataAnnotations` validation on option classes and call `.ValidateDataAnnotations().ValidateOnStart()` so invalid config aborts startup
- Validate presence AND correctness (type, format, allowed values) of required settings at startup
- Group related settings into cohesive option classes with meaningful names

Anti-patterns prohibited:
- Reading `IConfiguration["..."]` directly in controllers/services instead of typed options
- No startup validation (config errors surface at first request instead of boot)
- Stringly-typed config access with manual parsing scattered across the codebase
- Silent fallback to defaults for required configuration

**Verification**:
- Configuration is bound to typed option classes and injected via `IOptions<T>`
- `ValidateOnStart()` (with DataAnnotations or a custom validator) is configured for required options
- Startup fails fast on missing/invalid configuration
- No ad-hoc `IConfiguration` string indexing exists in business logic

---

## Rule TECH-NET-15: Safe Serialization & No Insecure Deserialization

**Rule**: Serialization MUST use `System.Text.Json` with safe defaults. Deserialization of untrusted input using unsafe mechanisms is PROHIBITED. This realizes SECSCAN-18 for the .NET stack.

Mandatory conventions:
- Use `System.Text.Json` as the default serializer; prefer source-generated `JsonSerializerContext` for performance and trimming safety
- Deserialize only into known DTO types with explicit properties — never into polymorphic types with type-name resolution from untrusted input
- Validate deserialized DTOs before use (see TECH-NET-12 validation)

Anti-patterns prohibited:
- `BinaryFormatter`, `SoapFormatter`, `NetDataContractSerializer`, or `LosFormatter` (obsolete and unsafe — remote code execution risk)
- `Newtonsoft.Json` with `TypeNameHandling.All`/`Auto`/`Objects` on untrusted input
- `System.Text.Json` with a custom resolver that enables arbitrary polymorphic type binding from client input
- Deserializing directly into domain entities (mass-assignment risk — see TECH-NET-12)

**Verification**:
- `System.Text.Json` is the configured serializer; no `BinaryFormatter`/`SoapFormatter`/`NetDataContractSerializer` usage exists
- No `TypeNameHandling` other than `None` is used on untrusted input
- Deserialization targets explicit DTOs and validates before use

---

## Rule TECH-NET-16: Dependency Injection Lifetime Correctness

**Rule**: Service lifetimes MUST be correct and consistent. A longer-lived service MUST NOT capture a shorter-lived dependency (the captive dependency problem), which causes stale state, leaks, and concurrency bugs.

Mandatory conventions:
- Register data access (`DbConnection`, `DbContext`, repositories, unit-of-work) as **Scoped** (per request)
- Register stateless helpers as **Transient** or **Singleton**; register shared caches/clients as **Singleton**
- A **Singleton** MUST NOT inject a **Scoped** or **Transient** service directly — resolve scoped dependencies via `IServiceScopeFactory` when needed inside a singleton
- Enable DI scope validation in all environments (`ValidateScopes = true`, on by default in Development — enable everywhere)

Anti-patterns prohibited:
- Injecting a scoped service (e.g., `DbContext`/repository) into a singleton
- Registering `DbContext`/`DbConnection` as singleton
- Capturing `HttpContext`/request-scoped state in a singleton
- Disabling scope validation to silence lifetime errors

**Verification**:
- Data access and request-scoped services are registered as Scoped
- No singleton captures a scoped/transient dependency; singletons use `IServiceScopeFactory` for scoped work
- DI scope validation is enabled in all environments
- The app starts without lifetime/captive-dependency warnings

---

## Rule TECH-NET-17: Resource Management & Disposal

**Rule**: All disposable resources MUST be deterministically released. Leaked database connections, streams, HTTP responses, and timers are a critical stability defect under load.

Mandatory conventions:
- Use `using` declarations / `await using` for any `IDisposable` / `IAsyncDisposable` (connections, streams, `HttpResponseMessage`, `CancellationTokenSource`)
- Types that own disposable fields MUST implement `IDisposable`/`IAsyncDisposable` and dispose them
- Do NOT dispose dependency-injected services whose lifetime the container owns (let the container dispose scoped/singleton services)
- Prefer `IHttpClientFactory`-managed clients over manually created/disposed `HttpClient` (see TECH-NET-09)
- Enable the analyzer rules for disposable misuse (CA2000, CA2213) as build warnings/errors

Anti-patterns prohibited:
- Opening connections/streams without disposing them
- Not disposing `HttpResponseMessage` when reading raw responses
- Manually disposing container-managed services
- Finalizers used as a substitute for deterministic disposal

**Verification**:
- Disposable resources are wrapped in `using`/`await using` or disposed in an owning type's `Dispose`
- Analyzer rules CA2000/CA2213 are enabled and clean
- Container-managed services are not manually disposed
- No connection/stream leaks are observed under load tests

---

## Rule TECH-NET-18: UTC Time Handling

**Rule**: All server-side timestamps MUST be timezone-aware and stored/computed in UTC. Local-time APIs that depend on the server's timezone are PROHIBITED.

Mandatory conventions:
- Use `DateTimeOffset` (preferred) or `DateTime.UtcNow` for "now"; store timestamps in UTC
- Inject `TimeProvider` (`TimeProvider.System`) instead of calling `DateTime.UtcNow` directly, so time is mockable in tests
- Convert to the user's local time only at the presentation boundary, using an explicit timezone
- Persist timestamps in UTC columns (`timestamptz` in PostgreSQL)

Anti-patterns prohibited:
- `DateTime.Now` / `DateTime.Today` for server logic (depends on server timezone)
- Storing local-time values without an offset
- Direct `DateTime.UtcNow` calls in business logic that needs to be unit-tested (use `TimeProvider`)
- Ambiguous `DateTime` with `Kind = Unspecified` crossing layers

**Verification**:
- Server logic uses `DateTimeOffset`/`DateTime.UtcNow` (or injected `TimeProvider`) — no `DateTime.Now`/`Today`
- Timestamps are persisted in UTC (`timestamptz`)
- Time-dependent logic is unit-testable via `TimeProvider`

---

## Rule TECH-NET-19: Culture-Invariant Parsing & Formatting

**Rule**: All machine-to-machine parsing and formatting (persistence, serialization, IDs, file names, API values) MUST use `CultureInfo.InvariantCulture`. Culture-sensitive formatting is reserved for user-facing display only. This realizes G11N-02 for the .NET stack.

Mandatory conventions:
- Pass `CultureInfo.InvariantCulture` explicitly to `ToString`, `Parse`, `TryParse`, and string interpolation for numbers, dates, and currency used in machine contexts
- Use `StringComparison.Ordinal` / `OrdinalIgnoreCase` for non-linguistic string comparisons (keys, tokens, identifiers, paths)
- Use culture-aware comparison/formatting only for user-facing text, with the culture chosen explicitly (per G11N-02)

Anti-patterns prohibited:
- Culture-dependent `ToString()`/`Parse()` on numbers or dates in persistence, serialization, or API payloads
- `StringComparison.CurrentCulture` (implicit) for identifiers/keys/tokens
- Relying on the ambient thread culture for machine-readable output

**Verification**:
- Machine I/O uses `CultureInfo.InvariantCulture`; identifier/key comparisons use ordinal comparison
- User-facing formatting uses an explicitly chosen culture (per G11N-02)
- No implicit current-culture formatting exists in persistence/serialization/API code

---

## Rule TECH-NET-20: Health Check Endpoints

**Rule**: Every service MUST expose standardized **liveness** and **readiness** health check endpoints. This realizes API-12 and PLATFORM-04 for the .NET stack.

Mandatory conventions:
- Register ASP.NET Core health checks (`AddHealthChecks()`) and map a liveness endpoint (`/health`) and a readiness endpoint (`/ready`)
- Liveness reflects process health only; readiness verifies critical dependencies (database, downstream services, cache) with bounded timeouts
- Health endpoints MUST be lightweight, unauthenticated (or use platform probe auth), and return a defined response schema per API-12
- Readiness failures MUST remove the pod from rotation without crashing the process

Anti-patterns prohibited:
- No health endpoints (K8s cannot manage the pod lifecycle)
- Liveness probes that check external dependencies (causes restart storms when a dependency is down)
- Readiness checks without timeouts (can hang the probe)
- Heavy/expensive work inside health checks

**Verification**:
- Liveness (`/health`) and readiness (`/ready`) endpoints are registered and mapped
- Readiness verifies critical dependencies with bounded timeouts; liveness checks process only
- Health responses follow the API-12 schema and are probe-accessible

---

## Rule TECH-NET-21: Graceful Shutdown

**Rule**: Services MUST shut down gracefully on SIGTERM — draining in-flight requests and releasing resources within the platform's termination grace period — to enable zero-downtime deployments.

Mandatory conventions:
- Rely on the .NET Generic Host graceful shutdown; hook `IHostApplicationLifetime` (`ApplicationStopping`/`ApplicationStopped`) to stop accepting new work and flush state
- Propagate the shutdown `CancellationToken` into long-running/background operations so they observe cancellation (see TECH-NET-09)
- Configure `HostOptions.ShutdownTimeout` to fit within the container/K8s termination grace period
- Background workers (`BackgroundService`) MUST implement cooperative cancellation in `ExecuteAsync`
- Flush logs/telemetry buffers on shutdown

Anti-patterns prohibited:
- Ignoring the shutdown `CancellationToken` in background/long-running work
- Shutdown timeout longer than the platform termination grace period (forced kill mid-request)
- Blocking or non-cooperative background loops that cannot be cancelled
- Dropping in-flight requests on shutdown

**Verification**:
- `IHostApplicationLifetime` / host graceful shutdown is used; background services honor the shutdown token
- `ShutdownTimeout` fits within the platform termination grace period
- In-flight requests drain and telemetry flushes on SIGTERM

---

## Rule TECH-NET-22: Security Headers & HTTPS/HSTS

**Rule**: Services MUST enforce HTTPS and set the required HTTP security headers on responses. This is the .NET realization of SECURITY-04 and SECSCAN-13 — those files remain the authoritative source for the required header set.

Mandatory conventions:
- Enable `UseHttpsRedirection()` and `UseHsts()` (HSTS in non-Development environments)
- Set `X-Content-Type-Options: nosniff` and, where the service returns HTML or is browser-facing, `X-Frame-Options`/`Content-Security-Policy` per SECURITY-04
- Configure CORS explicitly for browser SPAs (allowlist origins; no wildcard on credentialed endpoints) — aligns with API-13
- Apply headers centrally via middleware, not per-controller

Anti-patterns prohibited:
- Serving over HTTP without redirection/HSTS
- Missing `X-Content-Type-Options: nosniff`
- Wildcard CORS (`AllowAnyOrigin`) combined with credentials
- Setting security headers ad-hoc in individual controllers

**Verification**:
- HTTPS redirection and HSTS (non-Development) are enabled
- Required security headers per SECURITY-04/SECSCAN-13 are set via middleware
- CORS is explicitly configured with an origin allowlist (no wildcard + credentials)

---

## Rule TECH-NET-23: Thread Safety & No Shared Mutable State

**Rule**: Shared state accessed concurrently MUST be thread-safe. Mutable static/shared state without synchronization is PROHIBITED — ASP.NET Core handles requests concurrently across threads.

Mandatory conventions:
- Avoid mutable `static` fields; prefer immutable data, per-request scoped state, or DI singletons designed to be thread-safe
- Use concurrent collections (`ConcurrentDictionary`, `Channel<T>`) or explicit synchronization (`lock`, `SemaphoreSlim`) for shared mutable state
- Singleton services MUST be stateless or internally thread-safe (they are shared across all requests)
- Do not store request-specific data in singleton fields

Anti-patterns prohibited:
- Mutable `static` fields updated at runtime without synchronization
- Non-thread-safe collections (`Dictionary`, `List`) shared across requests without locking
- Stateful singletons holding per-request data
- `lock` on `this` or on a publicly reachable object

**Verification**:
- No unsynchronized mutable static/shared state exists
- Shared mutable state uses concurrent collections or explicit synchronization
- Singleton services are stateless or provably thread-safe
- Locks are taken on private, dedicated lock objects

---

## Rule TECH-NET-24: C# Naming Conventions

**Rule**: All C# identifiers MUST follow the standard .NET naming conventions. These conventions MUST be encoded in `.editorconfig` and enforced by analyzers (see TECH-NET-08, which owns the enforcement mechanism).

Mandatory conventions:
- **Types** (class, struct, record, enum, delegate): `PascalCase`
- **Interfaces**: `I` prefix + `PascalCase` (e.g., `IOrderRepository`)
- **Methods, properties, events, public/protected fields**: `PascalCase`
- **Local variables and parameters**: `camelCase`
- **Private/internal instance fields**: `_camelCase` (leading underscore); `static` private fields: `_camelCase`
- **Constants and `static readonly`**: `PascalCase`
- **Generic type parameters**: `T` prefix with a descriptive name (`TKey`, `TValue`) or a bare `T`
- **Async methods**: `Async` suffix (e.g., `GetOrderAsync`); non-async methods MUST NOT carry the suffix
- **Boolean members**: affirmative predicate prefix (`Is`, `Has`, `Can`, `Should`)
- **Enums**: singular name for non-flags (`OrderStatus`); plural for `[Flags]` enums
- Use meaningful, pronounceable names; expand abbreviations except well-known ones (`Id`, `Url`, `Db`, `Api`)

Anti-patterns prohibited:
- Hungarian notation (`strName`, `iCount`) or type-encoding prefixes
- `PascalCase` locals/parameters or `camelCase` public members
- Private fields without the `_` prefix (when the team convention is underscore) — MUST be consistent repo-wide
- `Async` suffix on synchronous methods, or missing on async methods
- Single-letter names (except loop counters and simple lambda parameters) and cryptic abbreviations

**Verification**:
- Identifiers follow the casing rules above; interfaces use the `I` prefix; async methods use the `Async` suffix
- `.editorconfig` encodes the naming rules and analyzers flag violations (per TECH-NET-08)
- No Hungarian notation or type-prefixing exists
- Boolean members use `Is/Has/Can/Should`; enums use correct singular/plural form

---

## Rule TECH-NET-25: Modern C# Idioms

**Rule**: Code MUST use idiomatic, modern C# constructs for clarity and safety. Verbose or legacy patterns where a clearer language feature exists are prohibited.

Mandatory conventions:
- Use `var` when the type is apparent from the right-hand side; use explicit types when it aids readability
- Use **pattern matching** (`is`, switch expressions, property/relational patterns) instead of type-check-then-cast chains
- Use `is null` / `is not null` for null checks (not `== null` / `!= null`, which can be overloaded)
- Use `nameof(...)` instead of hardcoded member-name string literals (arguments, logging, `INotifyPropertyChanged`)
- Use string interpolation (`$"..."`) over concatenation; use `StringBuilder` for loops/large concatenations (string comparison semantics: see TECH-NET-19)
- Use expression-bodied members where they improve readability for trivial members
- Use collection initializers / collection expressions and target-typed `new()` where they reduce noise
- Use `??`, `?.`, and `??=` for null-coalescing/propagation instead of verbose null branches

Anti-patterns prohibited:
- `== null` / `!= null` where the type may overload equality (use `is null`/`is not null`)
- Type-check followed by explicit cast (`if (x is Foo) { var f = (Foo)x; }`) instead of `if (x is Foo f)`
- Hardcoded member-name strings instead of `nameof`
- String concatenation with `+` in loops (use `StringBuilder`)
- Reintroducing verbose boilerplate where a modern, equally-clear feature exists

**Verification**:
- Null checks use `is null`/`is not null`; type tests use pattern matching
- `nameof` is used for member-name references; string interpolation/`StringBuilder` are used appropriately
- Modern constructs (pattern matching, null-coalescing, target-typed new) are used where they improve clarity
- Analyzer style rules for these idioms are enabled (per TECH-NET-08)

---

## Rule TECH-NET-26: Immutability & Type Design

**Rule**: Types MUST prefer immutability and be designed intentionally for their role. This also prevents over-posting/mass-assignment (the .NET realization of SECSCAN-21, complementing TECH-NET-12).

Mandatory conventions:
- Request/response DTOs MUST be `record` types with `init`-only members (immutable after construction) — bind requests to DTOs, never to domain entities
- Fields that are not reassigned after construction MUST be `readonly`
- Classes not explicitly designed for inheritance MUST be `sealed` by default
- Prefer **composition over inheritance**; use interfaces for polymorphism rather than deep base-class hierarchies
- Expose immutable/read-only types (`IReadOnlyList<T>`, `IReadOnlyDictionary<T>`) on public APIs rather than mutable collections
- Value-like concepts SHOULD be modeled as `record` / `readonly struct` where appropriate

Anti-patterns prohibited:
- Binding request bodies directly to EF/domain entities (mass-assignment/over-posting — see SECSCAN-21, TECH-NET-12)
- Mutable public fields; settable properties on DTOs that should be `init`-only
- Deep inheritance hierarchies where composition would be clearer
- Non-`sealed` classes exposed for extension without an explicit design reason
- Returning mutable internal collections from public members (breaks encapsulation)

**Verification**:
- Request/response DTOs are immutable `record`s with `init`-only members; requests bind to DTOs, not entities
- Non-reassigned fields are `readonly`; classes are `sealed` unless designed for inheritance
- Public APIs expose read-only collection types
- Composition is favored over inheritance; no over-posting path exists

---

## Rule TECH-NET-27: Method & Class Design

**Rule**: Methods and classes MUST be small, focused, and readable. This is the code-level realization of the cohesion/SOLID principles owned by ARCH-13 and ARCH-14.

Mandatory conventions:
- Each method does one thing (Single Responsibility); extract helpers rather than growing long methods
- Use **guard clauses / early returns** to validate inputs and reduce nesting (input validation itself: see TECH-NET-12); use `ArgumentNullException.ThrowIfNull(...)` and `ArgumentException.ThrowIf*` guards
- Method parameter count SHOULD be ≤ 4 — beyond that, introduce a parameter object / options record
- Prefer return values (including tuples/records) over `out`/`ref` parameters where it reads more clearly
- No magic numbers or magic strings — use named constants, `enum`s, or configuration (config: see TECH-NET-14)
- Keep nesting shallow; avoid deeply nested conditionals and arrow-code

Anti-patterns prohibited:
- Long "god" methods doing multiple unrelated things
- Deeply nested `if`/`for` blocks instead of guard clauses / extraction
- Long parameter lists (> ~4) instead of a parameter object
- Magic numbers/strings embedded in logic
- `out`/`ref` parameters where a return type or record is clearer

**Verification**:
- Methods are focused and reasonably short; guard clauses reduce nesting
- Parameter counts are bounded (parameter objects used where needed)
- No magic numbers/strings — named constants/enums/config are used
- Design aligns with ARCH-13 (cohesion) and ARCH-14 (SOLID)

---

## Stage Applicability

| Stage | Core Rules | Coding & Quality Rules |
|---|---|---|
| Application Design | TECH-NET-01, -02, -03, -04, -05 | TECH-NET-12, -14, -16, -26 |
| Functional Design | TECH-NET-01, -03, -04 | TECH-NET-06, -12, -26, -27 |
| NFR Design | TECH-NET-02, -04, -05 | TECH-NET-09, -10, -13, -20, -22 |
| Infrastructure Design | TECH-NET-02, -05 | TECH-NET-07, -10, -13, -20, -21 |
| Code Generation | TECH-NET-01, -02, -03, -04 | TECH-NET-06 through TECH-NET-27 |
| Build and Test | TECH-NET-01, -02, -05 | TECH-NET-07, -08, -11, -13, -15, -17, -24, -25 |

## Dependency Summary

| Component | Technology | Status | Applies to |
|---|---|---|---|
| REST API | ASP.NET Core Web API (latest .NET LTS) | Recommended | B, C (A backend-API only) |
| Data Access | Dapper + parameterized SQL (SQLKata for complex queries) | Recommended | B, C |
| ORM (bulk) | Entity Framework | Accepted | B, C |
| Database | PostgreSQL (managed DBaaS) | Recommended | B, C |
| Authentication | OAuth2/OIDC (JWT validation + MSAL + IdP abstraction) | Required | B, C |
| Logging | Serilog (structured JSON) | Recommended | B, C |
| Unit Testing | xUnit (NUnit / MSTest accepted) | Recommended | B, C |
| API Contract | OpenAPI v3 / Swagger (Swashbuckle) | Required | B, C |

## .NET Library / Package Reference

All packages listed below MUST undergo a **Black Duck OSS scan** to verify license compliance before use. Prefer MIT / BSD / Apache 2.0. Copyleft licenses (GPL/LGPL/AGPL/SSPL) are prohibited without an EA/ARB exception.

| Purpose | Package | Notes |
|---|---|---|
| Data access | `Dapper` | Micro-ORM, parameterized queries |
| Query builder | `SqlKata` | Portable/complex query construction on Dapper |
| ORM (bulk) | `Microsoft.EntityFrameworkCore` + `Npgsql.EntityFrameworkCore.PostgreSQL` | Bulk ops / when Dapper insufficient |
| PostgreSQL driver | `Npgsql` | ADO.NET provider with connection pooling |
| Auth | `Microsoft.Identity.Web` / `Microsoft.AspNetCore.Authentication.JwtBearer` | MSAL-based OAuth2/OIDC + JWT bearer validation |
| Logging | `Serilog.AspNetCore` + `Serilog.Formatting.Compact` | Structured JSON logging |
| OpenAPI | `Swashbuckle.AspNetCore` | OpenAPI v3 / Swagger generation |
| Validation | `FluentValidation.AspNetCore` | Request DTO validation |
| Resilience | `Microsoft.Extensions.Http.Resilience` (Polly) | Retry, circuit breaker, timeout for HTTP |
| Caching | `Microsoft.Extensions.Caching.StackExchangeRedis` / `IMemoryCache` | Distributed + in-memory caching (PERF-02, PERF-10) |
| Testing | `xunit` + `Moq`/`NSubstitute` + `Microsoft.AspNetCore.Mvc.Testing` | Unit + in-process integration testing |

---

## Appendix: Anti-Pattern Quick Reference

| Anti-Pattern | Violated Rule |
|---|---|
| API built on .NET Framework / EOL .NET | TECH-NET-01, TECH-NET-05 |
| String-concatenated SQL | TECH-NET-02 |
| SQL/DB access in controllers or services | TECH-NET-03 |
| Real connection strings/secrets committed | TECH-NET-03 |
| Tokens accepted without signature/issuer/audience validation | TECH-NET-04 |
| Implicit flow for SPA clients | TECH-NET-04 |
| `:latest` runtime image tag | TECH-NET-05 |
| Stack traces exposed to clients | TECH-NET-06 |
| Floating NuGet versions / no lock file | TECH-NET-07 |
| Nullable reference types disabled on new project | TECH-NET-08 |
| `.Result` / `.Wait()` blocking on async | TECH-NET-09 |
| `new HttpClient()` per request | TECH-NET-09 |
| `Console.WriteLine` / unstructured logging | TECH-NET-10 |
| PII/secrets in logs | TECH-NET-10 |
| Use case shipped without tests | TECH-NET-11 |
| Missing/stale OpenAPI spec; >2 live API versions | TECH-NET-12 |
| Unbounded list endpoint (no pagination) | TECH-NET-13 |
| Per-request fetch of reference data/config/secrets (no caching) | TECH-NET-13 |
| EF lazy loading causing N+1 queries | TECH-NET-13 |
| Long-running work inline instead of background worker | TECH-NET-13 |
| Direct `IConfiguration` indexing in business logic; no startup validation | TECH-NET-14 |
| `BinaryFormatter` / `TypeNameHandling` on untrusted input | TECH-NET-15 |
| Singleton capturing a scoped service (captive dependency) | TECH-NET-16 |
| Undisposed connections / streams / `HttpResponseMessage` | TECH-NET-17 |
| `DateTime.Now` / `DateTime.Today` in server logic | TECH-NET-18 |
| Culture-dependent parsing/formatting for machine I/O | TECH-NET-19 |
| Missing liveness/readiness health endpoints | TECH-NET-20 |
| Background work that ignores the shutdown token | TECH-NET-21 |
| Serving without HTTPS/HSTS; missing `nosniff` header | TECH-NET-22 |
| Unsynchronized mutable static/shared state | TECH-NET-23 |
| Hungarian notation; wrong casing; missing `Async` suffix | TECH-NET-24 |
| `== null` / type-check-then-cast; hardcoded member-name strings | TECH-NET-25 |
| Mutable DTOs; binding requests to entities; non-`sealed` by default | TECH-NET-26 |
| God methods; deep nesting; magic numbers/strings; >4 parameters | TECH-NET-27 |
