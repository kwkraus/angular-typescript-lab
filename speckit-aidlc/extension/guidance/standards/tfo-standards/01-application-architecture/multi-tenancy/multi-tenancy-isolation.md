---
{"aidlc_policy": {"activation": "mandatory", "dependencies": [], "id": "multi-tenancy-isolation", "opt_in": "tfo-standards/01-application-architecture/multi-tenancy/multi-tenancy-isolation.opt-in.md", "phases": ["inception", "plan"], "triggers": ["workspace-or-policy-mandatory"]}}
---
# Multi-Tenancy Isolation Rules

## Overview
These multi-tenancy rules are MANDATORY cross-cutting constraints that apply across all AI-DLC phases when enabled. They are not optional guidance — they are hard constraints that stages MUST enforce when generating questions, producing design artifacts, generating code, and presenting completion messages.

**Enforcement**: At each applicable stage, the model MUST verify compliance with these rules before presenting the stage completion message to the user.

### Blocking Multi-Tenancy Finding Behavior
A **blocking multi-tenancy finding** means:
1. The finding MUST be listed in the stage completion message under a "Multi-Tenancy Findings" section with the MT rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the MT rule ID, description, and stage context

If a MT rule is not applicable to the current stage or project context (e.g., MT-09 when no AI/agent layer exists), mark it as **N/A** in the compliance summary — this is not a blocking finding.

### Default Enforcement
All rules in this document are **blocking** by default. If any rule's verification criteria are not met, it is a blocking multi-tenancy finding — follow the blocking finding behavior defined above.

### Verification Criteria Format
Verification items in this document are plain bullet points describing compliance checks. Each item should be evaluated as compliant or non-compliant during review.

### Isolation Strategy Selection
The user selects the isolation strategy during Requirements Analysis opt-in:
- **Option A (Physical Separation)**: Separate physical database per client for transactional data, PLUS a shared common database holding ClientMaster, ClientConfigMaster, DB connection strings, and API connection strings for external integrations. Enforce Variant A rules.
- **Option B (Logical Separation)**: Single shared database for all tables, with a tenant discriminator column on every transactional table as the isolation boundary. Enforce Variant B rules.

The selected strategy MUST be recorded in `aidlc-docs/aidlc-state.md` under `## Extension Configuration` as:
`Multi-Tenancy Isolation: Enabled (Physical)` or `Multi-Tenancy Isolation: Enabled (Logical)`

All subsequent stages enforce ONLY the variant matching the selected strategy.

---

## Rule MT-01: Data Isolation

**Rule**: Client data MUST be isolated according to the selected strategy. No client's transactional or PII data may be accessible to another client through any code path, query, or misconfiguration.

### Variant A — Physical Separation

Every client MUST have a dedicated physical database for transactional/domain data. A shared common database MUST exist for cross-client configuration: ClientMaster, ClientConfigMaster, DB connection strings, and API connection strings for external integrations. No client PII or transactional data may reside in the shared common database. Database connection strings for each client's physical DB are stored in the shared common database and resolved at runtime per client session.

**Verification (Variant A)**:
- Each client has a dedicated physical database — no transactional data in the shared common DB
- The shared common database contains only configuration/lookup tables (ClientMaster, ClientConfigMaster, connection strings, API endpoints)
- DB connection strings are stored in the common database and resolved at runtime per client
- Per-client backup/restore is independently achievable without affecting other clients
- No client PII exists in the shared common database

### Variant B — Logical Separation

All clients share a single database instance. Every transactional/domain table MUST include a tenant discriminator column (NOT NULL, indexed). The application's data access layer (ORM, repository, or query builder) MUST automatically apply tenant discriminator filtering on all queries by default. No query may return or mutate rows belonging to a different client. Row-level security (RLS) policies or equivalent framework-level guards MUST be implemented as a defence-in-depth measure. A shared configuration schema is permitted for ClientMaster and ClientConfigMaster.

**Naming convention**: This extension does not define physical names. All physical object and column names follow the **active engine's standard**, per the Database Engine selection recorded in `aidlc-docs/aidlc-state.md`:

| Database Engine | Physical convention | Tenant discriminator column |
|---|---|---|
| PostgreSQL | PGSQL-01 / PGSQL-02 — lowercase, no separators; PK named `<tablename>id`, FK matching | `clientid` |
| Other database | DB-01 / DB-02 — PascalCase in double quotes, type-based suffixes | `"ClientUId"` |

Audit columns follow the active engine's standard (PGSQL-03 for PostgreSQL, DB-03 otherwise). Rule text below uses the neutral terms **tenant discriminator column** and **client configuration table**; their physical names resolve at design time from the table above. Application-layer variables (e.g., `clientId` in code) follow their language's own style and are out of scope here.

**Verification (Variant B)**:
- Every transactional/domain table includes a tenant discriminator column (NOT NULL, indexed), named per the active engine's standard
- The data access layer automatically applies tenant discriminator filtering on all queries by default
- No raw query or ad-hoc SQL can bypass tenant discriminator filtering without explicit, auditable override
- Row-level security (RLS) or equivalent is implemented as defence-in-depth
- Integration tests verify that a query scoped to ClientA never returns ClientB data

---

## Rule MT-02: Tenant Identification

**Rule**: Tenant identity MUST be derived from a URL slug extracted from the request path (e.g., `platform.example.com/clienta` → slug = "clienta"). The client slug column MUST be UNIQUE, and its slug values MUST be URL-safe (lowercase, no spaces). It is the sole tenant discriminator. The common UI reads it from `window.location.pathname` at boot. No login picker, no ESO config, and no secondary tenant resolution mechanisms are permitted as the primary identification method.

**Verification**:
- Tenant resolution uses URL path slug as the sole primary discriminator
- The client slug column is defined as UNIQUE in the database schema
- Slug values are validated as URL-safe (lowercase alphanumeric, no spaces)
- No alternative tenant resolution mechanisms (login picker, config files, headers) serve as the primary method
- An invalid or missing slug results in a clear rejection (404 or equivalent) — never a fallback to another client

---

## Rule MT-03: Secret Isolation

**Rule**: Each client MUST have a dedicated secrets vault instance for storing client-specific secrets. The application MUST authenticate to the vault using Managed Identity or Workload Identity only — no static credentials, no hardcoded secrets in code, environment variables, or configuration files. Each vault MUST be accessed with least-privilege permissions scoped to that specific vault. Environment variables reference only the vault URL/identifier (e.g., `CLIENTA_KEY_VAULT_URL`), never the secrets themselves.

### Approved Vault Services for Per-Client Secret Isolation

| Cloud/Platform | Vault Service | Authentication Method | Least-Privilege Role |
|---|---|---|---|
| Azure | Azure Key Vault (e.g., kv-clienta-prod) | Managed Identity | Key Vault Secrets User |
| AWS | AWS Secrets Manager (per-client path prefix or resource tags) | IAM Roles for Service Accounts (IRSA) / Workload Identity | secretsmanager:GetSecretValue scoped to client prefix |
| GCP | GCP Secret Manager (per-client secret labels or project) | Workload Identity Federation | Secret Manager Secret Accessor |
| Kubernetes | K8s Secrets (per-client namespace or name prefix) | Service Account RBAC | get/list on specific Secret resources per client |

### Runtime Injection via External Secrets Operator

When using Kubernetes, client secrets stored in AWS Secrets Manager, GCP Secret Manager, or Azure Key Vault MAY be injected at runtime via the External Secrets Operator (ESO). ESO syncs external vault secrets into per-client K8s Secrets, which are then mounted into pods. The ESO SecretStore/ClusterSecretStore MUST authenticate to the external vault using Workload Identity or Managed Identity — never static credentials.

**Verification**:
- Each client has a dedicated vault instance or logically isolated secret scope (per-client prefix, namespace, or project) — no shared vault for multiple clients' secrets
- Application authenticates to the vault via Managed Identity / Workload Identity / IRSA — no client_id/client_secret or static keys for vault access itself
- No secrets (API keys, client secrets, passwords) appear in source code, .env files, or IaC templates as plaintext values
- Vault access is scoped with least-privilege roles (see table above) — not broader roles like Contributor, Owner, or admin
- Environment variables store only vault URLs/identifiers, not secret values
- Secret naming follows a consistent convention (e.g., PascalCase: ClientAClientId, ClientAClientSecret)
- If K8s Secrets are used, they MUST be combined with etcd encryption at rest and namespace-level RBAC isolation
- If External Secrets Operator is used, SecretStore authentication MUST use Workload Identity or Managed Identity — no static credentials in ESO config

---

## Rule MT-04: Cross-Tenant Leakage Prevention

**Rule**: Secrets, data, and execution context MUST never be shared or leaked across client boundaries. Every request, agent execution, and database query MUST be scoped to exactly one client. The client context (clientId) MUST be carried through all layers — from the UI through the API layer, into agent orchestration, and down to database queries. No code path may access another client's vault or configuration without explicit, auditable administrative action.

### Variant A — Physical Separation

Database queries are executed against the client-specific physical database — the connection string is resolved from the shared common database at request time. The shared common database is read-only from the application's perspective for config lookups — no transactional writes to it from client-scoped operations.

**Verification (Variant A)**:
- All API calls carry clientId and the backend resolves the correct physical DB connection before processing
- Database queries execute against the client's dedicated database — no cross-DB queries possible
- The shared common database is accessed only for configuration reads — never for client transactional data
- No code path allows one client's request to read from another client's secrets vault
- Unit and integration tests include negative test cases verifying cross-tenant access is denied

**Additional verifications when the application includes an AI/agent layer:**
- Agent/LLM orchestration state includes client context and cannot cross-reference another client's data
- Token generation and LLM calls use only the credentials associated with the requesting client

### Variant B — Logical Separation

Every database query MUST include `WHERE <tenant discriminator> = ?` filtering, using the physical column name resolved from the active engine's standard (see MT-01 Variant B naming convention). A missing tenant discriminator filter on any query is a blocking finding. The ORM/repository layer or row-level security policies MUST enforce tenant scoping by default — isolation does not depend on individual developers remembering to add the filter per query.

**Verification (Variant B)**:
- All API calls carry clientId and the backend validates it before processing
- Every database query includes tenant discriminator filtering — enforced at the framework/ORM level, not per-query developer discipline
- Row-level security (RLS) or equivalent mechanism acts as defence-in-depth against missed filters
- A missing tenant discriminator filter on any query is a blocking finding
- Agent/LLM orchestration state includes client context and cannot cross-reference another client's data
- Token generation and LLM calls use only the credentials associated with the requesting client

---

## Rule MT-05: Single-Instance Dynamic Branding

**Rule**: The Presentation Layer MUST be a single common deployment serving all clients. One compiled application is deployed once. The URL slug drives client context — the application reads `window.location.pathname` on load, extracts the first path segment as the tenant key, and fetches branding configuration (CSS path, logo path) from ClientMaster. Branding is injected at application boot before the UI renders. No per-client rebuild, no per-client deployment, no client-specific code branches. All routes are nested under the client slug (e.g., `/clienta/dashboard`, `/clientb/requests`). Adding a new client's branding requires only a data change (ClientMaster row + CSS/logo assets), not a code change.

### Framework-Specific Implementation Patterns

**React (Recommended)**:
- Define routes with a base `:tenantSlug` parameter (e.g., `/:tenantSlug/dashboard`) so all navigation is scoped under the tenant path
- In the root layout or route loader, extract the tenant slug from the route param (`useParams().tenantSlug`) and fetch branding config (CSS URL, logo URL, theme tokens) from the API
- Apply tenant CSS via dynamically injected `<link>` element or CSS custom properties set on `:root`
- Wrap child routes in a `<BrandingProvider>` context that exposes the resolved branding config to the component tree
- Show a loading state until branding is resolved — never render unstyled/default-branded content

**Angular (Accepted)**:
- Define routes with a base `:tenantSlug` parameter (e.g., `/:tenantSlug/dashboard`) so all navigation is scoped under the tenant path
- Use `APP_INITIALIZER` to extract the tenant slug from the activated route (or `window.location.pathname` since the router isn't ready at initializer time) and fetch branding config from the API before bootstrap completes
- Apply tenant CSS via dynamically injected `<link>` element or CSS custom properties set on `:root`
- Provide a `BrandingService` (root-scoped singleton) that exposes the resolved branding config (CSS URL, logo URL, theme tokens) to components via dependency injection
- Show a loading/splash screen until branding is resolved — never render unstyled/default-branded content
- Inside routed components, read the tenant slug from `ActivatedRoute.params` — consistent with the router as single source of truth

**Verification**:
- Only one deployment artifact (build/container) exists for the UI — no per-client builds
- Branding (CSS, logo) is loaded dynamically at runtime based on URL slug, not baked into the build
- No hardcoded client names, logos, or styles exist in the UI source code
- All routes are nested under the client slug path segment
- Adding a new client's visual identity requires only a ClientMaster database entry and static assets (CSS file, logo image) — zero code changes, zero rebuilds
- OAuth redirect/logout URLs are loaded from the client configuration table's API configuration column — not hardcoded per client
- Feature flags (RoleFeatureMapping in client data) drive visible modules per client without code changes

---

## Rule MT-06: Repeatable Onboarding

**Rule**: Onboarding a new client MUST be achievable in less than 1 day using a repeatable, auditable process. The onboarding playbook MUST cover: (1) Secrets vault provisioning with Workload Identity / Managed Identity access (see MT-03 approved vault services table), (2) secrets population with consistent naming, (3) environment variable configuration for the new vault URL/identifier, (4) credential helper function creation following existing patterns, (5) application wiring (token generator dispatch + ClientMaster row insertion), (6) unit test coverage for the new client helper, and (7) client data store setup. Each step MUST have a defined owner (Platform Ops, DevOps, or Developer) and estimated effort.

### Variant A — Physical Separation (Step 7)
Create the client's physical database, run schema migrations, and register the DB connection string in the shared common database.

### Variant B — Logical Separation (Step 7)
Seed client-specific reference data with the new tenant discriminator value in shared tables — no new database provisioning required.

**Verification**:
- A documented onboarding playbook exists with clearly defined steps
- Each step has an assigned team/role and time estimate
- The playbook follows the established pattern (no ad-hoc or one-off procedures)
- Adding a new client does not require architectural changes — only configuration, data, and small repeatable code additions
- The onboarding process is auditable (tracked in version control, ticketing system, or equivalent)
- Total estimated effort for onboarding is under 1 day (8 hours)

---

## Rule MT-07: Client Configuration as Single Source of Truth

**Rule**: The client configuration table (ClientMaster) in the shared configuration database MUST be the single source of truth for all **client-specific business configuration**. It MUST store: client identity (tenant discriminator and client slug), API/OAuth configuration (JSONB), branding paths (CSS and logo), and an activation flag. No client-specific business configuration may be scattered across environment variables, code constants, or separate config files. The activation flag MUST allow disabling a client without data deletion. Physical column names follow the active engine's standard (see MT-01 Variant B naming convention).

**Note on boundary with CONFIG-01/CONFIG-04**: Infrastructure-level environment variables (LOG_LEVEL, PORT, service endpoints, feature flags not specific to a single client) remain governed by CONFIG-01 and CONFIG-04. MT-07 applies specifically to per-client business configuration (branding, OAuth details, service integrations that differ per tenant). These two concerns are complementary, not conflicting.

**Additional requirement when the application includes an AI/agent layer:**
- LLM configuration (model_id, base_url, engine_id, auth_config) MUST also be stored as JSONB in ClientMaster — each tenant may use different LLM providers or models.

**Verification**:
- All client-specific business configuration is stored in ClientMaster — no fragmented config across multiple systems
- API configuration (OAuth client, tenant, token URL, redirect/logout URLs) is stored as JSONB in ClientMaster
- Branding paths (CSS, logo) are stored in ClientMaster
- An activation boolean flag exists and can disable a client without deleting their data or configuration
- The mandatory audit columns (per the active engine's standard — PGSQL-03 or DB-03) track all configuration changes
- No client-specific business configuration is hardcoded in application source code

**Additional verification when the application includes an AI/agent layer:**
- LLM configuration (model_id, base_url, engine_id, auth_config) is stored as JSONB in ClientMaster

---

## Rule MT-08: Observability Per Tenant

**Rule**: All system activity MUST be observable on a per-client basis. Observability data (request counts, error rates, latency, cost attribution) MUST be routed to a central observability repository — NOT stored in application transactional tables. The detailed observability architecture is defined in a separate dedicated file (path to be provided). Secrets vault access logging MUST be enabled for all client vaults (see MT-03 approved vault services table for provider-specific audit logging). Configuration changes in ClientMaster MUST be auditable via the mandatory audit columns (per DB-03).

**Additional requirement when the application includes an AI/agent layer:**
- AI-specific observability data (token usage, LLM call logs, interaction tracking, prompt/completion token counts) MUST also be routed to the central observability repository on a per-client basis.

**Verification**:
- Observability data (request metrics, error rates, cost attribution) is sent to the central observability repository — not stored in application transactional tables
- Secrets vault access logging is enabled on all client vaults (CloudTrail for AWS, Diagnostic Logs for Azure Key Vault, Audit Logs for GCP Secret Manager, or K8s audit logs)
- Configuration changes to ClientMaster are tracked with actor and timestamp
- Per-client usage data can be queried from the central repository for billing, debugging, or compliance
- No observability/telemetry data pollutes application transactional tables

**Additional verification when the application includes an AI/agent layer:**
- Token usage and LLM call logs are captured per client in the central observability repository

**Note**: The full observability architecture and central repository design is covered in a separate rule file (path TBD — to be linked when provided).

---

## Rule MT-09: Client-Scoped AI Execution (Conditional — AI/Agent Layer Only)

**Applicability**: This rule applies ONLY when the application includes an AI/agent orchestration layer. If no AI/agent layer exists, mark as N/A in the compliance summary.

**Rule**: The AI orchestration layer MUST inject client context into every execution node's state. A Client Resolver node (or equivalent initialization step) MUST fetch client-specific config and credentials before any downstream processing. No execution node may access data or credentials belonging to a different client.

### Variant A — Physical Separation
All DB queries within the AI execution graph target the client's physical database — connection resolved from the shared common database. Skills/tools are loaded from the client's configuration in their dedicated database.

### Variant B — Logical Separation
All DB queries within the AI execution graph include tenant discriminator filtering — enforced by the data access layer. Skills/tools are loaded from configuration filtered by the tenant discriminator column.

**Verification**:
- Execution graph state includes client context (clientId, config, credentials) injected at entry
- A Client Resolver node (or equivalent) fetches per-client configuration before downstream processing
- Skills/tools are loaded only for the current client (via dedicated DB in Variant A, or tenant discriminator filter in Variant B)
- LLM calls use the client's credentials (fetched from that client's secrets vault) — not shared or default credentials
- No execution node can reference, query, or access another client's data, vault, or configuration

---

## Enforcement Integration

These rules are cross-cutting constraints that apply to every AI-DLC stage when enabled. At each stage:
- Evaluate all MT rule verification criteria against the artifacts produced (using the correct variant based on the selected isolation strategy)
- Include a "Multi-Tenancy Compliance" section in the stage completion summary listing each rule as compliant, non-compliant, or N/A
- If any rule is non-compliant, this is a blocking multi-tenancy finding — follow the blocking finding behavior defined in the Overview
- Include multi-tenancy rule references in design documentation, code generation plans, and test instructions

### Stage Applicability Guide

| Rule | Requirements | Application Design | Functional Design | NFR Design | Infrastructure Design | Code Generation | Build & Test |
|------|---|---|---|---|---|---|---|
| MT-01 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| MT-02 | ✓ | ✓ | ✓ | — | — | ✓ | ✓ |
| MT-03 | ✓ | ✓ | — | ✓ | ✓ | ✓ | ✓ |
| MT-04 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| MT-05 | ✓ | ✓ | ✓ | — | — | ✓ | ✓ |
| MT-06 | ✓ | — | — | — | ✓ | ✓ | ✓ |
| MT-07 | ✓ | ✓ | ✓ | — | — | ✓ | — |
| MT-08 | ✓ | — | — | ✓ | ✓ | ✓ | ✓ |
| MT-09 | ✓ | ✓ | ✓ | — | — | ✓ | ✓ |

Legend: ✓ = Enforce at this stage | — = N/A for this stage
