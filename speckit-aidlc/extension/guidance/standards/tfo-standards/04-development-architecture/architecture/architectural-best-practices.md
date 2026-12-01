---
{"aidlc_policy": {"activation": "mandatory", "dependencies": [], "id": "architectural-best-practices", "opt_in": "tfo-standards/04-development-architecture/architecture/architectural-best-practices.opt-in.md", "phases": ["inception", "plan"], "triggers": ["workspace-or-policy-mandatory"]}}
---
# Architectural Best Practices Rules

## Overview
These architectural rules are cross-cutting constraints that apply across AI-DLC phases (primarily Inception and Construction). They ensure that generated designs and code follow established architectural principles. They are not optional guidance — they are hard constraints that stages MUST enforce when enabled.

**Enforcement**: At each applicable stage, the model MUST verify compliance with these rules before presenting the stage completion message to the user.

### Blocking Architecture Finding Behavior
A **blocking architecture finding** means:
1. The finding MUST be listed in the stage completion message under an "Architecture Findings" section with the ARCH rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the ARCH rule ID, description, and stage context

If an ARCH rule is not applicable to the current project (e.g., ARCH-05 when no APIs exist), mark it as **N/A** in the compliance summary — this is not a blocking finding.

### Default Enforcement
All rules in this document are **blocking** by default. If any rule's verification criteria are not met, it is a blocking architecture finding — follow the blocking finding behavior defined above.

### Verification Criteria Format
Verification items are plain bullet points describing compliance checks. Each item should be evaluated as compliant or non-compliant during review.

---

## Rule ARCH-01: Separation of Concerns

**Rule**: Every application MUST maintain clear separation between distinct responsibilities:
- **Layered structure**: Presentation, business logic, and data access MUST reside in separate modules/layers
- **No cross-layer leakage**: Data access code MUST NOT appear in controllers/handlers; UI rendering MUST NOT appear in business logic
- **Single responsibility**: Each module/class/function should have one well-defined purpose
- **Bounded contexts**: In systems with multiple domains, each domain MUST have its own boundary with explicit interfaces

**Verification**:
- No database queries or ORM calls in controller/handler layers
- No HTTP/request handling logic in service/business layers
- Each module/package has a cohesive set of responsibilities
- Cross-domain communication happens through defined interfaces, not direct internal access

---

## Rule ARCH-02: Dependency Management and Inversion

**Rule**: Dependencies between components MUST flow in one direction and favor abstractions:
- **Dependency direction**: High-level modules MUST NOT depend on low-level modules; both should depend on abstractions
- **No circular dependencies**: Circular dependencies between packages/modules are forbidden
- **Explicit dependency declaration**: All dependencies (internal and external) MUST be explicitly declared, not implicitly resolved
- **Interface segregation**: Clients should not be forced to depend on interfaces they don't use

**Verification**:
- No circular import/reference chains between packages or modules
- Core business logic does not import infrastructure-specific libraries directly (uses abstractions/ports)
- Dependency graphs flow from outer layers (infrastructure, UI) toward inner layers (domain, business logic)
- Interfaces/contracts are defined at the boundary between layers

---

## Rule ARCH-03: API Design Consistency

**Rule**: All APIs (REST, GraphQL, gRPC, event contracts) MUST follow consistent design principles:
- **Naming conventions**: Use consistent naming (e.g., plural nouns for REST resources, consistent casing)
- **Versioning strategy**: APIs MUST have an explicit versioning strategy (URL path, header, or content negotiation)
- **Error response format**: All error responses MUST follow a consistent schema (error code, message, details)
- **Pagination**: Collection endpoints MUST support pagination with consistent parameters
- **Idempotency**: Mutating operations SHOULD be idempotent where possible; non-idempotent operations MUST be documented
- **OpenAPI contract**: APIs SHOULD expose an OpenAPI v3 specification document and be designed RESTfully assuming any service may be reused
- **API Gateway fronting** (optional): Where available, APIs SHOULD be fronted by the organization's API Gateway / API Management layer for centralized rate limiting, threat protection, and token validation

**Verification**:
- All endpoints follow the same naming convention consistently
- A versioning strategy is documented and applied
- Error responses use a uniform schema across all endpoints
- Collection endpoints include pagination support
- Mutating endpoints document idempotency behavior
- An OpenAPI v3 contract exists for the API surface
- If an API Gateway is used, APIs are registered and routed through it

---

## Rule ARCH-04: Configuration and Environment Management

**Rule**: Application configuration MUST be externalized and environment-aware:
- **No hardcoded config**: Connection strings, feature flags, timeouts, and resource identifiers MUST NOT be hardcoded in source
- **Environment separation**: Configuration MUST support multiple environments (dev, staging, production) without code changes
- **Secrets management**: Secrets MUST be loaded from a secrets manager at runtime — never from config files, environment variables in source control, or code
- **Configuration validation**: Applications MUST validate configuration at startup and fail fast with clear error messages if required config is missing

**Verification**:
- No hardcoded URLs, connection strings, or magic numbers in business logic
- Environment-specific values are loaded from external configuration (env vars, config service, parameter store)
- Secrets are retrieved from a secrets manager, not from config files checked into source control
- Application startup validates required configuration and fails with descriptive errors if missing

---

## Rule ARCH-05: Resilience and Fault Tolerance

**Rule**: Distributed systems and external integrations MUST implement resilience patterns:
- **Circuit breaker**: Calls to external services MUST use circuit breakers to prevent cascade failures
- **Retry with backoff**: Transient failures MUST be retried with exponential backoff and jitter
- **Timeouts**: Every external call MUST have an explicit timeout configured — no unbounded waits
- **Bulkhead isolation**: Independent subsystems SHOULD be isolated so that failure in one does not bring down others
- **Graceful degradation**: When a dependency is unavailable, the system SHOULD degrade gracefully rather than fail entirely

**Verification**:
- External service calls have circuit breakers configured
- Retry policies use exponential backoff with jitter (not fixed intervals)
- All HTTP clients, database connections, and message consumers have explicit timeouts
- Critical paths have fallback behavior defined for dependency failures
- No unbounded blocking calls exist in the codebase

---

## Rule ARCH-06: Observability by Design

**Rule**: Applications MUST be designed for observability from the start:
- **Structured logging**: All log output MUST be structured (JSON or key-value) with consistent fields (timestamp, correlation ID, service name, level)
- **Distributed tracing**: In multi-service systems, requests MUST propagate trace/correlation IDs across service boundaries
- **Health checks**: Every deployable component MUST expose a health check endpoint (liveness and readiness)
- **Metrics**: Key business and operational metrics MUST be emitted (request count, latency, error rate, queue depth)
- **Centralized logging stack**: Logs SHOULD be shipped to a centralized logging platform (e.g., Elastic Stack with Elasticsearch/Kibana/Logstash/Beats, or equivalent). Use structured JSON loggers appropriate to the tech stack (see `tfo-standards/02-technical-architecture/stack/approved-tech-stack.md` for the per-language logger recommendations)
- **Log entry content**: Every log entry MUST carry timestamp (ISO 8601), level, message, searchable properties, and exception details. PII and secrets MUST be filtered before logging
- **Correlation ID propagation**: A correlation/transaction ID MUST flow from the API gateway/entry point through all downstream services into logs for end-to-end tracing
- **Three pillars**: Adopt the three pillars of observability — logs, metrics (RED/USE patterns), and distributed traces (OpenTelemetry or equivalent) — correlated by the same trace/correlation ID

**Verification**:
- Logging uses structured JSON format with consistent fields across all services
- Trace/correlation IDs are propagated in headers across service calls
- Each service exposes `/health` or equivalent health check endpoints
- Application emits key metrics (latency, error rates, throughput)
- Logs ship to a centralized logging platform
- Log entries include timestamp, level, message, searchable properties, and exception detail
- PII/secrets are filtered before logging
- Three pillars (logs, metrics, traces) are implemented and correlated by the same ID

---

## Rule ARCH-07: Data Architecture Principles

**Rule**: Data storage and access patterns MUST follow sound architectural principles:
- **Schema management**: Database schema changes MUST use versioned migrations — never manual DDL in production
- **Data ownership**: Each service/module MUST own its data store — no shared databases between services
- **Caching strategy**: If caching is used, cache invalidation strategy MUST be explicitly designed and documented
- **Data consistency**: The consistency model (strong, eventual) MUST be chosen deliberately and documented for each data flow
- **Standard RDBMS**: PostgreSQL is the standard RDBMS for new projects (managed DBaaS); target the latest supported (in-life) major version. Legacy MS SQL Server SHOULD plan migration at the next major re-architecture
- **Three modeling perspectives**: Model data in three perspectives: Conceptual (what entities and relationships exist) → Logical (how they relate, DBMS-agnostic) → Physical (how on a specific DBMS with types, indexes, constraints)

**Verification**:
- Database schema changes are managed through versioned migration files
- No two services directly access the same database/table
- Cache invalidation strategy is documented (TTL, event-driven, write-through, etc.)
- Data consistency requirements are documented for cross-service data flows
- New projects use managed PostgreSQL on the latest in-life major version, or have documented justification for an alternative
- Data models exist at conceptual, logical, and physical levels with clear traceability between them

---

## Rule ARCH-08: Modularity and Extensibility

**Rule**: Systems MUST be designed for change and extension:
- **Open/Closed principle**: Modules should be open for extension, closed for modification — use abstractions, domain agents, or event-driven patterns
- **Feature isolation**: New features SHOULD be addable without modifying existing stable code
- **Contract stability**: Published interfaces/APIs MUST maintain backward compatibility within a major version
- **Plugin architecture**: For extensible systems, use well-defined extension points rather than modifying core code
- **Justified microservices**: Use microservices only where warranted; design explicitly for service discovery, load balancing, fault tolerance, and monitoring. Break monoliths apart in a controlled, incremental manner — not as a default architecture choice
- **Configuration-driven, MVP-first**: Build expandable, configuration-driven solutions with self-service configuration; start with an MVP covering current functionality plus minimum future needs. Avoid over-engineering for speculative future requirements

**Verification**:
- Adding a new feature does not require modifying unrelated existing modules
- Public interfaces have backward compatibility considerations documented
- Extension points (hooks, domain agents, event handlers) are used for customization rather than direct code modification
- Core modules have stable, well-defined interfaces
- Microservice adoption is justified (not default); service discovery, load balancing, fault tolerance, and monitoring are designed in
- The solution is configuration-driven and scoped as an MVP with planned extensibility

---

## Rule ARCH-09: Testing Architecture

**Rule**: The system architecture MUST support testability:
- **Dependency injection**: Components MUST accept their dependencies via injection (constructor, parameter, or framework DI) — not create them internally
- **Test boundaries**: Each architectural layer MUST be testable in isolation (unit tests without requiring upper or lower layers)
- **Contract testing**: Service boundaries MUST have contract tests verifying that providers meet consumer expectations. Contract-test APIs by validating implementations against the OpenAPI v3 spec (and consumer-driven contracts for cross-service calls) in CI so breaking changes are caught before release
- **Test data management**: Tests MUST NOT depend on shared mutable state or external service availability for unit/integration tests. Use synthetic/masked data for all test tiers — never use production/restricted data without data-owner approval
- **Standard test frameworks**: Use standard frameworks appropriate to the tech stack (see `tfo-standards/02-technical-architecture/stack/approved-tech-stack.md` for per-language framework recommendations); Selenium (required) and Tosca (strategic) for functional/UI automation
- **Test pyramid**: Follow a test pyramid: many fast isolated unit tests (mock external deps), fewer service/integration tests (real DB via ephemeral/containerized instance), few end-to-end UI tests
- **Coverage gate**: Enforce a coverage threshold as a pipeline gate; fail the build on new uncovered critical paths; quarantine flaky tests rather than disabling silently
- **Shift-left testing**: Write unit tests with the code and run them in the pipeline; performance/SQE testing is required for most applications and runs throughout the lifecycle

**Verification**:
- Dependencies are injected, not instantiated internally (enables mocking/stubbing)
- Each layer has tests that run without requiring other layers (using mocks/stubs at boundaries)
- Service contracts are verified through automated contract tests against OpenAPI specs
- Tests use synthetic/local test doubles, not shared external services or production data
- The test suite follows the pyramid shape (unit > integration > e2e)
- A coverage threshold gates the pipeline; flaky tests are quarantined transparently
- Unit tests are written with the code and execute in the CI pipeline

---

## Rule ARCH-10: Documentation as Architecture

**Rule**: Architectural decisions MUST be documented and maintained:
- **ADRs (Architecture Decision Records)**: Significant architectural decisions MUST be recorded with context, decision, and consequences
- **Component diagrams**: System architecture MUST be documented with component/service diagrams showing boundaries and communication
- **Dependency documentation**: External dependencies and their purpose MUST be documented
- **Runbook references**: Operational procedures (deployment, rollback, incident response) SHOULD be referenced from architecture documentation

**Verification**:
- Significant design decisions have ADR entries (or equivalent documentation)
- A system architecture diagram exists showing components and their interactions
- External dependencies are listed with purpose and version
- Deployment and operational procedures are documented or referenced

---

## Rule ARCH-11: Identity and Authentication Architecture

**Rule**: Applications with authentication MUST implement an identity-provider-agnostic architecture that supports multiple IdPs without code changes:

- **Authentication abstraction layer**: The application MUST NOT be tightly coupled to any specific Identity Provider SDK (Entra ID, Okta, Ping Identity, etc.). Introduce an authentication abstraction layer (port/adapter pattern) that isolates IdP-specific logic behind a generic interface
- **Configurable claim/token extraction**: IDP claim mapping and token extraction logic MUST be configurable and generic — capable of handling different identity providers (Microsoft Entra ID, Ping Identity, Okta, etc.) through configuration, not code changes
- **Authorization Code Flow with PKCE**: Angular SPA and web UI applications MUST use Authorization Code Flow with PKCE. The implicit flow is forbidden
- **Refresh token handling**: Refresh tokens MUST be handled carefully — prefer backend-mediated token refresh where possible. When client-side handling is unavoidable, enforce secure storage (no localStorage for tokens) and implement token rotation
- **Service-to-service authentication**: Define a separate machine identity model for inter-service communication (.NET ↔ FastAPI ↔ other internal services). Use client credentials flow, mTLS, or workload identity federation — never shared secrets or user tokens for service-to-service calls
- **Authentication event logging**: Log all authentication events (login success/failure, token issuance, token refresh, logout, IdP used, tenant context) with appropriate privacy controls — mask PII, do not log raw tokens or credentials

**Verification**:
- No direct imports of IdP-specific SDKs (MSAL, Okta SDK, Ping SDK) in business logic or controllers — only in the authentication adapter layer
- Claim mapping is configuration-driven (e.g., config file, environment variable, or admin setting) not hardcoded
- SPA/web UI authentication uses Authorization Code Flow with PKCE (verify PKCE challenge parameters are present)
- No implicit flow (`response_type=token`) is used anywhere
- Refresh tokens are not stored in localStorage or sessionStorage on the client; backend-mediated refresh is preferred
- Token rotation is configured for refresh tokens
- Service-to-service calls use dedicated machine credentials (client credentials, mTLS, or workload identity) — not user access tokens
- Authentication events are logged with: event type, timestamp, IdP identifier, tenant context, success/failure status
- Logs do not contain raw tokens, passwords, or unmasked PII

---

## Rule ARCH-12: Loose Coupling

**Rule**: Components and services MUST minimize dependencies on each other's internal implementations:

- **Abstraction-based interaction**: Components MUST interact through abstractions (interfaces, contracts, events) — never through direct implementation references
- **Change isolation**: A change to one component MUST NOT cascade modifications to unrelated components
- **Event-driven preference**: For cross-domain interactions, prefer event-driven (publish/subscribe) communication over direct synchronous calls
- **Contract-only knowledge**: A consumer MUST know only the contract (interface, API spec, event schema) of its dependency — not the internal structure
- **Dependency count limit**: If a single component depends on more than 5 other components directly, flag it for decomposition review
- **Justified microservice decomposition**: When decomposing a monolith into services, do so in a controlled, incremental manner. Each split MUST be justified by independent scaling needs, independent deployment cadence, or team ownership boundaries — not decomposed speculatively

**Anti-patterns (REJECT)**:
- Direct class instantiation instead of dependency injection
- Importing internal modules from another domain/bounded context
- Shared mutable state between components without an explicit state management layer
- Synchronous request chains spanning 3+ services (indicates tight coupling)
- Speculative microservice splits that add network complexity without clear justification

**Verification**:
- Components interact through defined interfaces or contracts, not concrete implementations
- Changing the internals of one component does not require changes in unrelated components
- Cross-domain communication uses events/messages where real-time response is not required
- No component has more than 5 direct dependencies without documented justification
- No shared mutable state exists between independently deployable components
- Microservice decompositions are justified with documented reasoning (scaling, deployment cadence, or team ownership)

---

## Rule ARCH-13: High Cohesion

**Rule**: Each component, module, or service MUST contain only strongly related functionality:

- **Single domain focus**: A module MUST serve one domain or subdomain — not multiple unrelated concerns
- **God class/service prohibition**: No class or service should handle more than one business capability. If a class exceeds 500 lines or a service has methods spanning multiple domains, it MUST be decomposed
- **Related data and behavior together**: Data structures and the operations that manipulate them SHOULD reside in the same module
- **Cohesion measurement**: Every public method in a service MUST relate to the service's declared purpose. Methods unrelated to the service's core responsibility MUST be extracted to a separate service

**Anti-patterns (REJECT)**:
- "Utility" or "Helper" classes with unrelated static methods (decompose by domain)
- Services named `CommonService`, `MiscService`, or `GeneralService` — these indicate low cohesion
- A single service handling user management, email sending, and report generation
- Classes with groups of methods that never use the same internal state (indicates multiple responsibilities)

**Verification**:
- No class exceeds 500 lines without documented justification
- No service handles more than one business capability
- All public methods in a service relate to its declared domain responsibility
- No "god class" or "catch-all" service exists in the codebase
- Utility/helper classes are organized by domain, not dumped into a single shared module

---

## Rule ARCH-14: SOLID Principles Compliance

**Rule**: All object-oriented code MUST comply with the full set of SOLID principles:

### Single Responsibility (S)
- Each class/module has exactly one reason to change
- A class that handles both data persistence and business validation violates this principle

### Open/Closed (O)
- Modules are open for extension (via inheritance, composition, plugins, or events) but closed for modification
- Adding a new feature SHOULD NOT require editing existing stable code

### Liskov Substitution (L)
- Subtypes MUST be fully substitutable for their base types without altering program correctness
- A derived class MUST NOT: throw unexpected exceptions, weaken postconditions, strengthen preconditions, or violate invariants established by the base class
- If a subclass overrides a method and changes its behavior in a way that breaks callers expecting the base type's contract, it violates LSP

### Interface Segregation (I)
- Clients MUST NOT be forced to depend on interfaces they do not use
- Prefer multiple small, focused interfaces over one large general-purpose interface
- A class implementing an interface MUST use all methods of that interface — if it leaves methods empty or throws `NotImplemented`, the interface is too broad

### Dependency Inversion (D)
- High-level modules MUST NOT depend on low-level modules — both depend on abstractions
- Abstractions MUST NOT depend on details — details depend on abstractions
- Business logic imports interfaces/ports; infrastructure implements them

**Verification**:
- No class has more than one reason to change (SRP)
- New features are added through extension, not modification of existing code (OCP)
- All subclasses pass the "is substitutable" test for their base types (LSP)
- No class implements an interface with unused/empty methods (ISP)
- Core business logic has no direct imports of infrastructure libraries (DIP)
- SOLID violations found during code review are blocking findings

---

## Rule ARCH-15: Defense in Depth (Architecture Principle)

**Rule**: Security MUST be implemented at every architectural layer — no single layer is trusted to be the sole security boundary:

**Layer-by-layer security**:
- **Network layer**: Firewall rules, network segmentation, private endpoints, no public exposure of backend services
- **API Gateway layer**: Authentication validation, rate limiting, request size limits, threat protection (before traffic reaches application)
- **Application layer**: Input validation, output encoding, authorization checks on every operation, CSRF protection
- **Data layer**: Encryption at rest (AES-256), row-level security, parameterized queries, no raw SQL concatenation
- **Transport layer**: TLS 1.2+ for all communications, certificate validation, no mixed HTTP/HTTPS

**Principles**:
- NEVER rely on a single security control — if one layer is bypassed, others MUST still protect the system
- Apply least privilege at every layer (network ACLs, application roles, database permissions)
- Validate at boundaries — every trust boundary (external → internal, service → service, user → system) MUST validate input
- Assume breach — design internal layers to limit blast radius if an outer layer is compromised

**Anti-patterns (REJECT)**:
- Relying solely on API gateway authentication without application-level authorization checks
- Database accessible from the internet without network segmentation
- Internal service-to-service communication without any authentication (assuming "internal = trusted")
- Single point of failure for security (e.g., one firewall rule as the only protection)

**Verification**:
- Security controls exist at network, gateway, application, and data layers
- No single layer is the sole security boundary
- Least privilege is applied at network, application, and data levels
- Internal service communication has authentication/authorization (not trust-by-network)
- Input validation occurs at every trust boundary crossing
- Encryption is applied at rest and in transit across all layers

---

## Rule ARCH-16: Architecture Assessment Scoring Model

**Rule**: When evaluating existing or proposed architecture against ARCH rules, a graduated scoring model MUST be applied:

| Score | Definition | Action Required |
|-------|-----------|-----------------|
| **Compliant** | Architecture fully satisfies the principle — all verification criteria pass | None — proceed |
| **Partial** | Some areas comply, others need improvement — specific gaps identified | Document gaps as technical debt; plan remediation within 2 sprints |
| **Non-Compliant** | Principle is violated — blocking architectural debt | Blocking finding — must be resolved before proceeding to next stage |
| **N/A** | Principle is not applicable to this architecture scope | Document rationale for N/A determination |

**Rules**:
- Every ARCH rule MUST be scored during Application Design and Code Generation stages
- Scores are recorded in the stage completion summary under "Architecture Compliance"
- **Non-Compliant** scores are blocking findings — the stage cannot proceed until resolved
- **Partial** scores are non-blocking but MUST be tracked as architectural debt with a remediation timeline
- **N/A** determinations MUST include a brief rationale (1 sentence)
- Architecture debt items from Partial scores MUST be logged in `aidlc-docs/audit.md`

**Verification**:
- All ARCH rules are scored at applicable stages
- Non-Compliant findings block stage progression
- Partial findings are documented as architectural debt with remediation plan
- N/A determinations include documented rationale
- Architecture compliance summary is present in stage completion messages

---

## Enforcement Integration

These rules are cross-cutting constraints that apply to every applicable AI-DLC stage. At each stage:
- Evaluate all ARCH rule verification criteria against the artifacts produced
- Include an "Architecture Compliance" section in the stage completion summary listing each rule as compliant, non-compliant, or N/A
- If any rule is non-compliant, this is a blocking architecture finding — follow the blocking finding behavior defined in the Overview
- Include architecture rule references in design documentation

---

## Stage Applicability Matrix

| ARCH Rule | Requirements | App Design | Functional Design | NFR Design | Infra Design | Code Gen |
|-----------|:---:|:---:|:---:|:---:|:---:|:---:|
| ARCH-01 | N/A | ✓ | ✓ | ✓ | N/A | ✓ |
| ARCH-02 | N/A | ✓ | ✓ | N/A | N/A | ✓ |
| ARCH-03 | ✓ | ✓ | ✓ | N/A | N/A | ✓ |
| ARCH-04 | N/A | N/A | N/A | ✓ | ✓ | ✓ |
| ARCH-05 | N/A | ✓ | N/A | ✓ | ✓ | ✓ |
| ARCH-06 | N/A | N/A | N/A | ✓ | ✓ | ✓ |
| ARCH-07 | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| ARCH-08 | N/A | ✓ | ✓ | N/A | N/A | ✓ |
| ARCH-09 | N/A | ✓ | ✓ | N/A | N/A | ✓ |
| ARCH-10 | ✓ | ✓ | N/A | N/A | N/A | ✓ |
| ARCH-11 | ✓ | ✓ | ✓ | ✓ | N/A | ✓ |
| ARCH-12 | N/A | ✓ | ✓ | N/A | N/A | ✓ |
| ARCH-13 | N/A | ✓ | ✓ | N/A | N/A | ✓ |
| ARCH-14 | N/A | ✓ | ✓ | N/A | N/A | ✓ |
| ARCH-15 | N/A | ✓ | N/A | ✓ | ✓ | ✓ |
| ARCH-16 | N/A | ✓ | N/A | N/A | N/A | ✓ |
