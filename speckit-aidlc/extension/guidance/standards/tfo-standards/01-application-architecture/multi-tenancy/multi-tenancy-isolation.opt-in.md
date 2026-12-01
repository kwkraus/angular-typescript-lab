# Multi-Tenancy Isolation — Activation

**Extension**: Multi-Tenancy Isolation

**Classification**: Functional Extension (Mandatory)

## Mandatory Activation

This extension is **MANDATORY** for all multi-tenant application development. When a new feature is being developed under a multi-tenant domain, this extension SHALL be automatically activated without user opt-in.

### Auto-Activation Criteria

The Multi-Tenancy Isolation rules are automatically enforced when ANY of the following conditions are detected:

- The project serves multiple client organizations or tenants
- The project involves tenant-scoped data isolation, per-client configuration, or organizational boundaries
- The application context references multi-tenant deployment or tenant isolation
- A new feature is being developed in a system that serves multiple tenants

When auto-activation criteria are met, the model SHALL:
1. Inform the user that the Multi-Tenancy Isolation rules are being enforced as mandatory constraints
2. Proceed with all MULTI-TENANCY rules as blocking constraints
3. Skip the activation opt-in question — no user confirmation is required for activation

### Opt-Out (Single-Tenant Projects Only)

For projects that are explicitly single-tenant (e.g., internal-only tools, single-organization deployments), this extension is not loaded and no question is presented.

## Configuration Questions (Still Required)

Even though activation is mandatory, the following configuration questions are still presented during Requirements Analysis to determine the isolation strategy and SSO model:

```markdown
## Question: Multi-Tenancy Isolation Strategy
Which tenant isolation strategy will be used?

A) Physical Database Separation — one dedicated database per client for transactional data, plus a shared common database for client configuration, DB connection strings, and API connection strings (recommended for compliance-sensitive enterprise clients with GDPR/RTBF requirements)
B) Logical Data Separation — single shared database, client identifier column on every table (recommended for rapid iteration, lower operational overhead, and cost-efficient scaling)
X) Other (please describe after [Answer]: tag below)

[Answer]: 
```

```markdown
## Question: SSO Strategy
Which Single Sign-On (SSO) strategy will be used for client authentication?

A) Client SSO — each client uses their own identity provider (Azure AD tenant, Okta, etc.) and OAuth configuration is stored per client in ClientMaster
B) Platform SSO — a single platform-level identity provider (e.g., Accenture SSO) authenticates all users, with client assignment determined post-login
C) Hybrid — platform SSO for internal users, client SSO for external/client users
X) Other (please describe after [Answer]: tag below)

[Answer]: 
```

## Recording the Decision

After receiving answers, record in `aidlc-docs/aidlc-state.md`:

1. Under `## Extension Configuration`:

```markdown
| Multi-Tenancy Isolation | Mandatory (Auto-Activated) | Requirements Analysis |
| Isolation Strategy | [Physical / Logical] | Requirements Analysis |
| SSO Strategy | [Client SSO / Platform SSO / Hybrid] | Requirements Analysis |
```

## Confirmation Prompt (Informational Only)

When auto-activation occurs, the following informational message is presented to the user:

```markdown
## Notice: Multi-Tenancy Isolation — Mandatory Enforcement (Functional Domain Agent)

This project has been identified as a multi-tenant system. The Multi-Tenancy Isolation rules are **mandatory** and will be enforced as blocking constraints across all stages. This covers:

- Tenant data isolation (physical or logical)
- Tenant-scoped access control and query filtering
- Cross-tenant data leakage prevention
- Tenant-aware connection management
- Per-tenant configuration and routing
- Tenant context propagation across services
- SSO and identity federation per tenant
- Tenant lifecycle management (onboarding, offboarding, data purge)

**Conditional (applies only when an AI/agent layer exists):**
- Client-scoped AI execution and credential isolation (MT-09)
- Per-tenant LLM configuration in ClientMaster (MT-07 AI addendum)
- Per-tenant AI observability — token usage, LLM call logs (MT-08 AI addendum)

All applicable MULTI-TENANCY rules are active as blocking constraints.
```
