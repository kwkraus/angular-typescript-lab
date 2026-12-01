---
{"aidlc_policy": {"activation": "source", "dependencies": ["security-baseline"], "id": "security-auth", "opt_in": "tfo-standards/06-security-architecture/auth/security-auth.opt-in.md", "phases": ["inception", "plan"], "triggers": ["authentication, authorization, or access control"]}}
---
# Authentication & Authorization Security Rules

## Overview

These authentication and authorization rules are MANDATORY cross-cutting constraints that apply across all AI-DLC phases. They codify the enterprise authentication architecture and access control standards derived from the SynOps2.0 security architecture. They are not optional guidance — they are hard constraints that stages MUST enforce when generating questions, producing design artifacts, generating code, and presenting completion messages.

**Enforcement**: At each applicable stage, the model MUST verify compliance with these rules before presenting the stage completion message to the user.

### Blocking Security Finding Behavior

A **blocking security finding** means:
1. The finding MUST be listed in the stage completion message under a "Security Findings" section with the AUTH rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the AUTH rule ID, description, and stage context

If an AUTH rule is not applicable to the current project (e.g., AUTH-03 when no SPA exists), mark it as **N/A** in the compliance summary — this is not a blocking finding.

### Default Enforcement

All rules in this document are **blocking** by default. If any rule's verification criteria are not met, it is a blocking security finding — follow the blocking finding behavior defined above.

### Verification Criteria Format

Verification items in this document are plain bullet points describing compliance checks. They are distinct from the `- [ ]` / `- [x]` progress-tracking checkboxes used in stage plan files. Each item should be evaluated as compliant or non-compliant during review.

---

## Rule AUTH-01: SSO Integration via Standard Protocols

**Rule**: User authentication MUST be implemented via Single Sign-On (SSO) integration using industry-standard protocols. The following requirements apply:

- Authentication MUST use OpenID Connect (OIDC) or SAML 2.0 protocols exclusively — no custom or proprietary authentication schemes
- Internal (enterprise) users MUST authenticate through the organization's corporate Identity Provider (e.g., Entra ID)
- External/client users MUST authenticate through federated identity — either via direct integration with the client's Identity Provider or through an enterprise B2B federation service
- All authentication traffic MUST use HTTPS (port 443) exclusively
- The SSO integration scenario MUST be documented in design artifacts with a clear rationale for the chosen federation approach

**Verification**:
- No custom username/password authentication is implemented where SSO is available
- Authentication flow uses OIDC or SAML 2.0 protocol
- Enterprise users authenticate through the corporate IdP
- Client/external user federation approach is documented with rationale
- All authentication endpoints use HTTPS exclusively
- Design artifacts document the SSO integration scenario

---

## Rule AUTH-02: Authentication Abstraction Layer

**Rule**: The application MUST implement an authentication abstraction layer that decouples business logic from specific Identity Provider SDKs and features. This ensures portability across identity platforms (Microsoft Entra ID, Okta, Ping Identity, etc.).

Requirements:
- **Provider abstraction**: Application code MUST NOT directly reference IdP-specific SDKs (e.g., MSAL, Okta SDK, Ping SDK) outside of a dedicated authentication module
- **Configurable claim extraction**: IDP claim/token extraction logic MUST be configurable and generic to handle different Identity Providers without code changes
- **Pluggable architecture**: The authentication module MUST support swapping Identity Providers via configuration — not code modification
- **Claim mapping**: A centralized claim mapping configuration MUST translate IdP-specific claims to application-standard claims

**Verification**:
- IdP-specific SDK usage is isolated within a dedicated authentication module/package
- No business logic files import or reference IdP-specific libraries directly
- Claim extraction configuration supports multiple IdP formats (Entra ID, Okta, Ping Identity)
- Changing the IdP requires only configuration changes, not code changes to business logic
- A claim mapping layer exists that normalizes IdP-specific claims to application claims

---

## Rule AUTH-03: OAuth 2.0 Authorization Code Flow with PKCE

**Rule**: All browser-based and SPA (Single Page Application) authentication MUST use the OAuth 2.0 Authorization Code Flow with PKCE (Proof Key for Code Exchange). The following constraints apply:

- **Mandatory PKCE**: All OAuth 2.0 authorization code requests MUST include PKCE challenge and verifier parameters
- **Implicit flow prohibited**: The OAuth 2.0 Implicit Grant flow MUST NOT be used — it is insecure for SPAs as tokens are exposed in browser history and URLs
- **Token storage**: Access tokens MUST NOT be stored in localStorage or sessionStorage — use secure, httpOnly cookies or in-memory storage with refresh token rotation
- **Redirect URI validation**: Redirect URIs MUST be strictly validated — no wildcard or open redirects

**Verification**:
- OAuth 2.0 configuration includes PKCE parameters (code_challenge, code_challenge_method)
- No implicit flow (`response_type=token`) is used anywhere in the application
- Access tokens are not stored in browser-accessible storage (localStorage/sessionStorage)
- Redirect URIs are explicitly registered and validated — no wildcard patterns
- SPA authentication libraries are configured for Authorization Code Flow with PKCE

---

## Rule AUTH-04: Managed Identity for Cloud Services

**Rule**: Service authentication to managed cloud resources (databases, message brokers, event hubs, storage, pub/sub systems) MUST use managed identity or workload identity — not static credentials.

Requirements:
- **Database connections**: MUST authenticate via managed identity — no connection strings with embedded username/password
- **Message services**: Event Hubs, Pub/Sub, and message queues MUST use managed identity for service authentication
- **Storage services**: Blob/object storage access MUST use managed identity, not shared access keys
- **No static secrets**: Connection strings with embedded credentials MUST NOT be committed to source code or stored in plaintext configuration files
- **Fallback for local development**: Local development environments MAY use alternative authentication (e.g., developer identity or emulators), but this MUST be clearly separated from production configuration

**Verification**:
- No connection strings contain embedded usernames and passwords in production configuration
- Database, event hub, and storage configurations use managed identity authentication
- No shared access keys or static secrets are stored in application configuration
- Infrastructure-as-code templates configure managed identity assignments for all service-to-service connections
- Local development authentication is separated from production authentication configuration

---

## Rule AUTH-05: Service-to-Service Authentication

**Rule**: Internal service-to-service communication MUST use a defined machine identity model. Human user credentials MUST NOT be used for inter-service calls.

Acceptable authentication mechanisms:
- **Client credentials flow**: OAuth 2.0 client credentials grant for service-to-service API calls
- **Mutual TLS (mTLS)**: Certificate-based mutual authentication for high-security internal channels
- **Workload identity**: Cloud-native workload identity federation for containerized services

Requirements:
- Each service MUST have its own identity — no shared service accounts across multiple services
- Service credentials MUST be rotated automatically — no manual key rotation
- Service-to-service tokens MUST have limited scope and short expiration (≤1 hour for access tokens)
- mTLS certificates MUST be issued by a trusted internal CA with automated renewal

**Verification**:
- Each internal service has a dedicated identity (not shared across services)
- Service-to-service calls use client credentials, mTLS, or workload identity — not user tokens or static API keys
- Service token expiration is ≤1 hour
- Certificate or credential rotation is automated
- No human user credentials are passed between services for machine-to-machine communication

---

## Rule AUTH-06: Authentication Event Logging

**Rule**: All authentication events MUST be logged with structured data for security monitoring and audit purposes. Privacy controls MUST be applied to prevent exposure of sensitive data.

Required log events:
- Login success (with IdP used, tenant context)
- Login failure (with failure reason, IdP used)
- Token issuance and refresh
- Logout (explicit and session timeout)
- SSO session establishment and termination
- Multi-factor authentication challenge and result

Required log fields:
- Timestamp (ISO 8601)
- Correlation/Request ID
- User identifier (pseudonymized where required by data privacy regulations)
- IdP identifier
- Tenant context
- Event type and result
- Client IP (hashed or masked for privacy where required)

Privacy controls:
- Passwords, tokens, and secrets MUST NOT appear in log output
- PII MUST be handled according to applicable data privacy regulations
- Log access MUST be restricted to authorized security personnel

**Verification**:
- All authentication events (success, failure, logout, token refresh) are logged
- Log entries include required fields (timestamp, correlation ID, user ID, IdP, tenant, event type)
- No passwords, access tokens, or refresh tokens appear in log output
- PII handling complies with documented privacy requirements
- Authentication logs are directed to a centralized security log store

---

## Rule AUTH-07: API Gateway Enforcement

**Rule**: All REST API endpoints exposed to the internet MUST be onboarded to an API gateway. The API gateway MUST serve as the single entry point for external traffic.

Requirements:
- **Mandatory gateway routing**: No API endpoint MUST be directly accessible from the internet without passing through the API gateway
- **OAuth 2.0 enforcement**: The API gateway MUST validate OAuth 2.0 tokens (with PKCE) on all protected endpoints before forwarding requests to backend services
- **Gateway-level controls**: The API gateway MUST enforce rate limiting, request size limits, and protocol validation
- **Backend isolation**: Backend services MUST reject requests that do not originate from the API gateway (enforced via network policy or mutual authentication)

**Verification**:
- All internet-facing API endpoints are registered in the API gateway
- No backend service port is directly exposed to the internet
- API gateway validates OAuth 2.0 tokens on all protected routes
- Gateway configuration includes rate limiting and request size limits
- Backend services verify request origin (gateway IP allowlist, mTLS, or signed headers)

---

## Rule AUTH-08: Role-Based Access Control (RBAC)

**Rule**: The application MUST implement Role-Based Access Control to restrict functional module access based on user roles. Authorization decisions MUST be enforced server-side.

Requirements:
- **Role definition**: A documented role hierarchy MUST define which functional modules and operations each role can access
- **Server-side enforcement**: Authorization checks MUST be performed server-side on every request — client-side role checks are for UX only, never for security
- **Granular permissions**: Roles MUST map to specific permissions (read, write, delete, admin) on specific resource types — not blanket access
- **Separation of duties**: Administrative and operational roles MUST be separated — no single role should combine data access with system administration
- **Role assignment audit**: Role assignments and changes MUST be logged and auditable

**Verification**:
- A documented role hierarchy exists defining roles and their permitted operations
- Every API endpoint has server-side authorization middleware enforcing role requirements
- No endpoint relies solely on client-side role checks for security
- Roles follow least privilege — no role has broader access than its documented function requires
- Role assignment changes are logged with actor, timestamp, and before/after values

---

## Rule AUTH-09: Least Privilege Data Access

**Rule**: The Least Privilege Principle MUST be applied for all data access. No user or application may have more access than is required for their assigned job function(s).

Requirements:
- **User data access**: Users MUST only access data scoped to their role, tenant, and organizational unit
- **Application service accounts**: Service accounts MUST have permissions limited to the specific operations they perform — no broad database admin privileges for application services
- **Object-level authorization**: Every request that references a resource by ID MUST verify the requesting principal owns or has permission to access that resource (prevent IDOR/BOLA vulnerabilities)
- **Data filtering**: Query results MUST be filtered server-side based on the caller's authorization scope — never return all data and filter client-side
- **Privilege escalation prevention**: No API endpoint should allow a user to grant themselves or others higher privileges than they currently possess

**Verification**:
- Data queries are scoped by the caller's tenant, role, and permissions
- No endpoint returns unfiltered datasets relying on client-side filtering
- Object-level authorization checks exist for all resource-by-ID lookups
- Service account permissions are documented and limited to required operations only
- No endpoint allows privilege self-escalation

---

## Rule AUTH-10: Memory and Context Access Control

**Rule**: Where applicable (AI/agent systems, multi-tenant caches, shared session stores), memory and context isolation MUST be enforced through RBAC and tenant boundaries.

Requirements:
- **Tenant isolation**: Data in shared memory/cache systems MUST be isolated by tenant — no cross-tenant data leakage
- **Session isolation**: User session data MUST be isolated — no user can access another user's session context
- **Agent context isolation**: In AI/agent architectures, agent memory and context MUST be scoped to the authorized user/session/tenant
- **RBAC on memory operations**: Read/write access to shared memory stores MUST respect the caller's role and permissions

**Verification**:
- Cache/memory keys include tenant identifier ensuring isolation
- No API or internal operation can access cross-tenant memory without explicit multi-tenant admin privilege
- Session stores enforce per-user isolation
- AI/agent context is scoped to the authenticated user's tenant and session
- Memory access operations validate caller permissions before read/write

---

## Rule AUTH-11: Rate Limiting and Abuse Prevention

**Rule**: All public-facing and authenticated endpoints MUST implement rate limiting and abuse prevention controls.

Requirements:
- **Request throttling**: Enforce per-user and per-IP request rate limits appropriate to the endpoint's expected usage pattern
- **Quotas**: Define and enforce usage quotas for API consumers (per tenant, per application, per user as appropriate)
- **Concurrency limits**: Limit concurrent requests per session/user to prevent resource exhaustion
- **Timeouts**: All API operations MUST have defined timeout limits — no unbounded request processing
- **Graduated response**: Rate limit violations MUST return appropriate HTTP 429 responses with Retry-After headers
- **Authentication-specific limits**: Login endpoints MUST have stricter rate limits and implement progressive delays or account lockout after repeated failures

**Verification**:
- Rate limiting is configured on all public-facing endpoints
- API gateway or middleware enforces per-user/per-IP rate limits
- Login endpoints have brute-force protection (lockout, delay, or CAPTCHA)
- HTTP 429 responses include Retry-After headers
- Timeout limits are defined for all API operations
- Concurrency limits prevent single-user resource exhaustion

---

## Rule AUTH-12: Token Validation

**Rule**: All token-based authentication and authorization MUST implement comprehensive server-side token validation on every request.

Required validation checks:
- **Signature verification**: Token signature MUST be verified against the IdP's published signing keys (JWKS)
- **Issuer validation**: Token `iss` claim MUST match the expected Identity Provider
- **Audience validation**: Token `aud` claim MUST match the target resource/API — accept only tokens explicitly intended for the target resource
- **Expiration check**: Token `exp` claim MUST be checked — reject expired tokens
- **Scope/permission validation**: Token scopes MUST be verified against the required permissions for the requested operation
- **Not-before check**: Token `nbf` claim MUST be checked where present
- **Token type**: Verify the token type (access token vs ID token) is appropriate for the context

**Verification**:
- Token validation middleware is applied to all protected endpoints
- Signature verification uses the IdP's JWKS endpoint (not hardcoded keys)
- Issuer, audience, and expiration claims are all validated
- Tokens intended for other resources/APIs are rejected (audience mismatch)
- Scope validation ensures the token grants permission for the requested operation
- No endpoint accepts tokens without full validation (no "skip validation" flags in production)

---

## Rule AUTH-13: Session Management for Sensitive Data Access

**Rule**: Applications handling sensitive data (HR records, employee PII, financial data) MUST implement robust session management controls beyond basic token expiration.

Requirements:
- **Idle timeout**: Sessions accessing sensitive employee data MUST have an idle timeout of ≤15 minutes — configurable per data sensitivity level
- **Absolute session lifetime**: Regardless of activity, sessions MUST have a maximum absolute lifetime (≤8 hours for standard access, ≤4 hours for administrative/HR-sensitive access)
- **Concurrent session control**: Users MUST NOT have unlimited concurrent sessions — define a maximum concurrent session count per user (recommend ≤3) with policy for handling excess (terminate oldest or reject new)
- **Session fixation prevention**: Session identifiers MUST be regenerated after successful authentication — never reuse pre-authentication session IDs
- **Step-up authentication**: Access to highly sensitive operations (salary changes, disciplinary records, bulk employee data export) MUST require step-up/re-authentication even within an active session
- **Session revocation**: Administrators MUST be able to revoke all active sessions for a specific user immediately (e.g., on termination or security incident)
- **Secure session storage**: Session state MUST be stored server-side — no sensitive session data in client-side cookies or browser storage

**Verification**:
- Idle timeout is configured and enforced (≤15 minutes for sensitive data access)
- Absolute session lifetime is enforced regardless of user activity
- Concurrent session limits are defined and enforced
- Session IDs are regenerated post-authentication
- Step-up authentication is required for high-sensitivity operations
- Administrative session revocation capability exists and is tested
- No sensitive session data is stored client-side

---

## Rule AUTH-14: Delegation and Impersonation Controls

**Rule**: In enterprise HR applications, delegation patterns (manager approving on behalf of, HR acting on behalf of employee, agent acting on behalf of user) MUST have explicit security controls.

Requirements:
- **Explicit delegation grants**: Delegation MUST be explicitly granted via a documented authorization model — no implicit "manager can do anything their reports can do"
- **Delegation scope**: Delegated access MUST be scoped to specific operations and time-bound — no permanent open-ended delegation
- **Audit trail**: All actions performed under delegation MUST log both the acting principal AND the delegated principal — the audit trail must clearly show "User A acted on behalf of User B"
- **Impersonation restrictions**: Administrative impersonation (viewing the system as another user) MUST be restricted to specific roles, time-limited, and fully logged
- **No privilege escalation via delegation**: A delegate MUST NOT gain permissions exceeding what the delegating user possesses
- **Revocation**: Delegation grants MUST be revocable immediately by the delegating user, their manager, or an administrator

**Verification**:
- Delegation model is documented with explicit scope and time boundaries
- All delegated actions are logged with both acting and delegated principal identities
- Delegation cannot grant permissions beyond the delegating user's own permissions
- Impersonation requires explicit role authorization and is time-limited
- Delegation grants are revocable and have defined expiration
- No implicit delegation exists based solely on organizational hierarchy

---

## Rule AUTH-15: Agent Identity and Trust Propagation

**Rule**: In agentic AI architectures, AI agents that act on behalf of users MUST have a defined identity, trust boundary, and delegation chain model.

Requirements:
- **Agent identity**: Each AI agent MUST have a distinct machine identity separate from the user it serves — agents MUST NOT impersonate users by using user tokens directly for downstream calls
- **Delegation chain**: The full delegation chain (user → agent → tool/service) MUST be propagated and auditable — downstream services MUST be able to verify both the originating user and the acting agent
- **Scoped agent permissions**: Agent permissions MUST be a strict subset of the delegating user's permissions — an agent MUST NOT be able to access data or perform operations that the user cannot
- **Agent action boundaries**: Define explicit boundaries for what actions an agent can take autonomously vs. what requires human confirmation (especially for write operations on HR data)
- **Agent session binding**: Agent context and actions MUST be bound to a specific authenticated user session — if the user session expires or is revoked, agent actions MUST cease immediately
- **Trust decay**: Long-running agent operations MUST periodically re-verify user authorization — not rely on a single initial authorization check for extended autonomous workflows
- **Agent audit**: All agent-initiated actions MUST be distinguishable in audit logs from direct user actions

**Verification**:
- AI agents have dedicated machine identities (not reusing user tokens for downstream calls)
- Delegation chain (user → agent → service) is propagated in request headers/context
- Agent permissions are verified as a subset of the user's permissions before each action
- Human confirmation gates exist for sensitive HR operations (salary changes, terminations, data exports)
- Agent sessions are bound to user sessions and terminate when user sessions expire
- Periodic re-authorization occurs for long-running agent workflows
- Audit logs clearly distinguish agent-initiated vs. direct user actions

---

## Rule AUTH-16: Consent-Based Access Control for Employee Data

**Rule**: For applications processing employee/HR data, access control MUST incorporate consent and lawful basis tracking in compliance with data protection regulations (GDPR, CCPA, and jurisdiction-specific requirements).

Requirements:
- **Lawful basis documentation**: Every category of employee data processing MUST have a documented lawful basis (consent, legitimate interest, legal obligation, contractual necessity)
- **Consent tracking**: Where consent is the lawful basis, the system MUST track and enforce: when consent was given, what was consented to, and consent withdrawal
- **Purpose limitation enforcement**: Data access MUST be restricted to the documented purpose — access granted for payroll processing MUST NOT enable access for performance analytics without separate authorization
- **Automated decision-making controls**: Where AI/agents make or inform decisions about employees (performance scoring, promotion recommendations, workforce planning), the system MUST: inform the affected employee, provide explanation of the decision logic, and enable human review (GDPR Article 22)
- **Data subject access**: Employees MUST be able to request what data is held about them and how it's processed — the system MUST support data subject access requests (DSARs) programmatically
- **Consent withdrawal**: When consent is withdrawn, access to data processed under that consent MUST be revoked immediately — including from agent memory and context stores

**Verification**:
- Lawful basis is documented for each employee data processing category
- Consent records are stored with timestamp, scope, and mechanism
- Purpose limitation is enforced at the data access layer (not just documented)
- Automated decision-making about employees triggers explanation and human review workflows
- DSAR support is implemented with appropriate access controls
- Consent withdrawal triggers immediate access revocation including from AI/agent context

---

## Rule AUTH-17: SQL Ingestion Pattern Governance

**Rule**: All SQL-based data ingestion — whether via application code, ETL/ELT pipelines, migration scripts, or AI/agent-generated queries — MUST follow strict governance controls to prevent injection, data corruption, unauthorized access, and performance degradation.

This rule applies across all backend services (FastAPI, .NET, Node.js) and data platforms (PostgreSQL, SQL Server, etc.).

### 17.1 Parameterized Queries Only — No Dynamic SQL Construction

- All SQL statements MUST use parameterized queries (prepared statements) with bind parameters — **never** string concatenation, interpolation, or template literals to build SQL
- ORMs and query builders MUST be configured to use parameterized execution — raw query escape hatches MUST be reviewed and approved
- **Prohibited patterns**:
  - `f"SELECT * FROM users WHERE id = {user_id}"` (Python)
  - `$"SELECT * FROM users WHERE id = {userId}"` (C#)
  - `` `SELECT * FROM users WHERE id = ${userId}` `` (Node.js)
  - Any `string.Format`, `StringBuilder`, or equivalent used to compose SQL with user-controlled values
- **Allowed patterns**:
  - `cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))` (Python/psycopg)
  - `command.Parameters.AddWithValue("@id", userId)` (.NET)
  - `pool.query("SELECT * FROM users WHERE id = $1", [userId])` (Node.js/pg)
  - ORM query methods with typed parameters

**Verification**:
- Static analysis or linting rules detect and block dynamic SQL construction with user input
- No string concatenation/interpolation is used to build SQL anywhere in the codebase
- ORM raw query usage is documented and approved via code review
- CI/CD pipeline includes SQL injection detection scanning (e.g., semgrep, CodeQL rules)

### 17.2 Schema-Restricted Ingestion — No Unrestricted DDL or DML

- Application service accounts MUST NOT have DDL permissions (CREATE, ALTER, DROP, TRUNCATE) on production databases — schema changes MUST go through version-controlled migration pipelines
- Bulk ingestion operations (INSERT, COPY, LOAD) MUST be restricted to designated ingestion service accounts with write access only to specific target tables
- `DELETE` and `UPDATE` statements MUST include a `WHERE` clause — unbounded DELETE/UPDATE is prohibited at the application layer
- `DROP`, `TRUNCATE`, and `ALTER` statements MUST NEVER be generated or executed by application code or AI agents — these are infrastructure operations only

**Verification**:
- Application database roles have only SELECT, INSERT, UPDATE, DELETE on designated tables — no DDL grants
- A separate migration role/pipeline handles schema changes via version-controlled scripts
- Static analysis flags unbounded DELETE/UPDATE (without WHERE clause)
- No application code or agent-generated SQL contains DDL statements
- Bulk ingestion uses dedicated service accounts with scoped permissions

### 17.3 Input Validation and Sanitization Before SQL Execution

- All values destined for SQL parameters MUST be validated against expected types, formats, and ranges **before** query execution — parameterization prevents injection but does not prevent logical errors
- **Type enforcement**: Numeric fields reject non-numeric input; date fields validate format; string fields enforce maximum length
- **Allowlist filtering for identifiers**: Where table names, column names, or sort fields must be dynamic (e.g., user-selected sort column), MUST use an explicit allowlist of permitted identifiers — never pass user input directly as a SQL identifier
- **Payload size limits**: Bulk ingestion payloads MUST have configurable maximum record counts and payload sizes — reject batches exceeding limits before database interaction
- **Encoding normalization**: Input MUST be normalized to UTF-8 before SQL execution — reject or sanitize invalid byte sequences, null bytes, and control characters

**Verification**:
- Input validation layer exists between API/ingestion boundary and SQL execution
- Dynamic identifiers (table/column names) use allowlist validation — never raw user input
- Bulk ingestion has documented maximum batch size and payload size limits
- Invalid encoding or control characters are rejected before reaching the database
- Type validation matches database column types (no implicit type coercion on untrusted input)

### 17.4 Query Execution Controls — Timeouts, Limits, and Circuit Breakers

- All SQL queries MUST have a statement-level timeout configured — no unbounded query execution
- **Read queries**: Maximum execution timeout appropriate to the operation (recommend ≤30 seconds for user-facing, ≤5 minutes for background jobs)
- **Write queries**: Transaction timeout MUST be configured — long-running transactions MUST be decomposed into smaller batches
- **Connection pooling**: All database connections MUST use connection pooling with configured maximum pool size, connection timeout, and idle timeout
- **Circuit breaker**: Database access layers MUST implement circuit breaker patterns — after repeated failures, stop sending queries and fail fast rather than overwhelming the database
- **Query complexity limits**: WHERE IN clauses MUST have a maximum parameter count (recommend ≤1000); queries with excessive JOINs (>5 tables) MUST be reviewed for optimization
- **Row limit enforcement**: SELECT queries without explicit LIMIT/OFFSET or pagination MUST be flagged — unbounded result sets are prohibited for user-facing operations

**Verification**:
- Statement-level timeouts are configured for all database operations
- Connection pool settings are documented (max connections, timeout, idle timeout)
- Circuit breaker pattern is implemented in the database access layer
- No unbounded SELECT queries exist in user-facing code paths
- WHERE IN clause parameter counts are limited
- Long-running write operations are batched with progress tracking

### 17.5 SQL Ingestion Audit and Observability

- All data ingestion operations MUST be logged with: timestamp, service identity, target table, operation type (INSERT/UPDATE/DELETE/COPY), row count affected, and execution duration
- **Sensitive data redaction**: SQL parameter values containing PII MUST be redacted in logs — log the query template and metadata, never the full parameterized values for sensitive tables
- **Anomaly detection**: Monitor and alert on: unusual ingestion volumes (>2x normal), ingestion from unexpected service identities, operations on tables outside the service's designated scope, and query execution times exceeding SLA thresholds
- **Change data capture**: For critical HR/employee tables, enable database-level audit logging (e.g., PostgreSQL pgaudit, SQL Server audit) capturing WHO changed WHAT and WHEN
- **Query tagging**: All application-generated SQL SHOULD include a query comment tag identifying the originating service, module, and operation (e.g., `/* service:payroll module:salary_update */`) for observability and troubleshooting

**Verification**:
- Ingestion operations are logged with required metadata (timestamp, identity, table, operation, row count, duration)
- PII is redacted from SQL logs — no sensitive parameter values in log output
- Alerting is configured for anomalous ingestion patterns
- Critical tables have database-level audit logging enabled
- Application queries include identifying comment tags for traceability

### 17.6 AI/Agent SQL Generation Restrictions

- AI agents and LLM-generated code MUST NOT execute SQL directly against production databases without validation
- **Agent SQL workflow**: Agent-generated SQL MUST follow: generate → validate → approve → execute (never generate → execute)
- **Validation gate**: All agent-generated SQL MUST pass through:
  - Syntax validation (parse without execution)
  - Schema validation (referenced tables and columns exist and are within the agent's authorized scope)
  - Operation validation (only permitted DML operations — no DDL, no system commands)
  - Scope validation (query only touches tables the requesting user is authorized to access per AUTH-09)
- **Read-only by default**: AI agents MUST have read-only database access unless explicitly granted write permissions for specific, documented use cases
- **Query plan review**: For complex agent-generated queries, the execution plan SHOULD be evaluated before execution to prevent full table scans or cartesian products on large tables
- **Human approval for writes**: Agent-generated INSERT, UPDATE, or DELETE operations on production data MUST require human approval before execution — no autonomous writes to sensitive tables
- **No schema inference via SQL**: Agents MUST NOT execute `information_schema` queries, `SHOW TABLES`, `pg_catalog` queries, or equivalent schema discovery commands unless explicitly authorized — prevent schema reconnaissance

**Verification**:
- Agent-generated SQL passes through a validation gate before execution
- Agents have read-only database access by default
- Write operations generated by agents require human approval
- Schema discovery queries are blocked unless explicitly authorized
- Validated SQL is logged with the generating agent's identity and the approving user
- No agent can execute DDL statements under any circumstance

### 17.7 Migration and Schema Change Governance

- All database schema changes MUST be version-controlled and executed through a managed migration pipeline — never via ad-hoc SQL execution
- **Migration tooling**: Use established migration frameworks (Flyway, Liquibase, Alembic, Entity Framework Migrations, Prisma Migrate) — no manual SQL scripts executed directly
- **Rollback capability**: Every migration MUST have a corresponding rollback/down migration — forward-only migrations are prohibited unless documented and approved
- **Review and approval**: Migration scripts MUST undergo code review with attention to: data loss risk, locking behavior, backward compatibility, and performance impact on large tables
- **Staging validation**: Migrations MUST be tested in a staging environment with production-representative data volumes before production execution
- **No application-triggered DDL**: Application code MUST NEVER execute DDL (CREATE/ALTER/DROP) at runtime — schema changes happen exclusively through the migration pipeline

**Verification**:
- All schema changes are version-controlled in migration scripts
- Migration framework is configured and documented in the project
- Every migration has a corresponding rollback script (or documented exception)
- Migrations pass staging environment validation before production deployment
- No DDL is executed by application code at runtime
- Migration execution is logged and auditable (who ran what, when, against which environment)

---

## Enforcement Integration

These rules are cross-cutting constraints that apply to every AI-DLC stage. At each stage:
- Evaluate all AUTH rule verification criteria against the artifacts produced
- Include a "Security Compliance — Authentication & Authorization" section in the stage completion summary listing each rule as compliant, non-compliant, or N/A
- If any rule is non-compliant, this is a blocking security finding — follow the blocking finding behavior defined in the Overview
- Include security rule references in design documentation and test instructions

### Stage Applicability

| Stage | Applicable Rules | Enforcement Focus |
|---|---|---|
| Requirements Analysis | AUTH-01, AUTH-08, AUTH-16 | SSO scenario selection, role hierarchy definition, consent/lawful basis identification |
| Application Design | AUTH-01 through AUTH-17 | Architecture must address all authentication, authorization, delegation, consent, and data access patterns |
| Functional Design | AUTH-02, AUTH-03, AUTH-05, AUTH-07, AUTH-08, AUTH-09, AUTH-10, AUTH-13, AUTH-14, AUTH-15, AUTH-17 | Module-level auth design including session, delegation, agent identity, and SQL ingestion patterns |
| Infrastructure Design | AUTH-01, AUTH-04, AUTH-05, AUTH-07, AUTH-11, AUTH-13, AUTH-17 | Identity provider config, managed identity, gateway, rate limiting, session infrastructure, database role separation |
| Code Generation | AUTH-02 through AUTH-17 | Implementation must comply with all applicable rules |
| Build and Test | AUTH-03, AUTH-05, AUTH-07, AUTH-08, AUTH-09, AUTH-11, AUTH-12, AUTH-13, AUTH-14, AUTH-15, AUTH-17 | Test coverage for auth, session, delegation, agent scenarios, and SQL injection prevention |

---

## Appendix: Agent Trust Model

| Component | Identity Type | Trust Boundary | Constraint |
|---|---|---|---|
| End User | Human identity (IdP token) | Outer boundary — all access originates here | Full RBAC + consent enforcement |
| AI Agent | Machine identity (dedicated) | Inner boundary — acts within user's permission scope | Permissions ≤ user's permissions; action boundaries enforced |
| Agent Tool Call | Agent's identity + user context | Service boundary — downstream service validates both | Delegation chain must be verifiable |
| Background Agent Job | System identity (service account) | Scheduled boundary — no active user session | Scoped to specific pre-authorized operations only |

## Appendix: Authentication Scenario Reference

| Scenario | User Type | Identity Provider | Protocol | Integration Method |
|---|---|---|---|---|
| 1 | Enterprise/Internal Users | Corporate IdP (e.g., Entra ID) | OIDC | Direct SSO |
| 2 | External/Client Users | Client IdP (Okta, Ping, Entra ID, etc.) | OIDC/SAML | Federated B2B Integration |

## Appendix: Service Authentication Model

| Communication Path | Authentication Method | Token/Credential Lifetime |
|---|---|---|
| SPA → Backend API | Authorization Code + PKCE | Access token ≤1 hour, refresh token rotation |
| Backend → Database | Managed Identity | Automatic rotation |
| Backend → Event Hub / Pub/Sub | Managed Identity | Automatic rotation |
| Service → Service (internal) | Client Credentials / mTLS / Workload Identity | Access token ≤1 hour |
| API Gateway → Backend | Mutual authentication or signed headers | Per-request validation |

## Appendix: SQL Ingestion Governance Quick Reference

### Prohibited Patterns (AUTH-17)

| Pattern | Risk | Mitigation |
|---|---|---|
| String concatenation/interpolation in SQL | SQL Injection | Use parameterized queries exclusively |
| Application accounts with DDL permissions | Unauthorized schema modification | Separate application and migration roles |
| Unbounded SELECT (no LIMIT/pagination) | Resource exhaustion, DoS | Enforce row limits on all user-facing queries |
| Unbounded DELETE/UPDATE (no WHERE) | Accidental data destruction | Static analysis + linting to block |
| Agent-generated SQL executed directly | Injection, data exfiltration | Validate → Approve → Execute workflow |
| Ad-hoc schema changes outside migration pipeline | Drift, audit failure, data loss | Version-controlled migrations only |
| Schema discovery queries by agents | Reconnaissance, privilege escalation | Block unless explicitly authorized |
| Long-running transactions without timeout | Connection starvation, deadlocks | Statement-level + transaction timeouts |

### Database Role Separation Model

| Role | Permissions | Used By |
|---|---|---|
| `app_readonly` | SELECT on designated tables | Application services (default), AI agents |
| `app_readwrite` | SELECT, INSERT, UPDATE, DELETE on designated tables | Application services with write requirements |
| `ingestion_service` | INSERT, COPY on ingestion target tables only | ETL/ELT pipelines, bulk loaders |
| `migration_admin` | DDL (CREATE, ALTER, DROP) + DML | CI/CD migration pipeline only — never application code |
| `audit_reader` | SELECT on audit/log tables | Observability and compliance services |

### Framework-Specific Parameterized Query Examples

| Framework | Parameterized Pattern |
|---|---|
| Python (psycopg2/3) | `cursor.execute("SELECT * FROM emp WHERE id = %s", (emp_id,))` |
| Python (SQLAlchemy) | `session.execute(text("SELECT * FROM emp WHERE id = :id"), {"id": emp_id})` |
| FastAPI (async) | `await db.fetch_one(query=employees.select().where(employees.c.id == emp_id))` |
| .NET (EF Core) | `context.Employees.Where(e => e.Id == empId)` |
| .NET (Dapper) | `connection.QueryAsync<Employee>("SELECT * FROM emp WHERE id = @Id", new { Id = empId })` |
| .NET (ADO.NET) | `cmd.Parameters.AddWithValue("@id", empId)` |
| Node.js (pg) | `pool.query("SELECT * FROM emp WHERE id = $1", [empId])` |
| Node.js (Prisma) | `prisma.employee.findUnique({ where: { id: empId } })` |
| Node.js (Knex) | `knex("employees").where("id", empId)` |
