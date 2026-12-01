# Observability Baseline — Activation

**Extension**: Observability Baseline

**Classification**: Functional Extension (Mandatory)

## Mandatory Activation

This extension is **MANDATORY** for all production-grade application development. When a new feature is being developed, this extension SHALL be automatically activated without user opt-in.

### Auto-Activation Criteria

The Observability Baseline rules are automatically enforced when ANY of the following conditions are detected:

- The project is building a production-grade application or service
- The project involves agentic AI, multi-agent orchestration, or LLM-driven workflows
- The project involves multi-tenant systems or shared infrastructure
- A new feature is being developed (feature development always requires observability)

When auto-activation criteria are met, the model SHALL:
1. Inform the user that the Observability Baseline rules are being enforced as mandatory constraints
2. Proceed with all OBSERVABILITY rules as blocking constraints
3. Skip the opt-in question — no user confirmation is required for activation

### Opt-Out (Non-Production Projects Only)

For projects that do NOT meet the auto-activation criteria above (e.g., throwaway prototypes, experiments, or single-use scripts), this extension is not loaded and no question is presented.

## Configuration Questions (Still Required)

Even though activation is mandatory, the following configuration question is still presented during Requirements Analysis to determine enforcement scope:

```markdown
## Question: Tenancy Model (Observability Scope)
What is this project's tenancy model? This governs whether multi-tenant observability rules (tenant context propagation, isolation, per-tenant metrics) are active or marked N/A.

A) Multi-tenant — a single deployment serves multiple tenants/customers/organizations
B) Single-tenant — one deployment serves one tenant
X) Other (please describe after [Answer]: tag below)

[Answer]: 
```

## Recording the Decision

After receiving answers, record in `aidlc-docs/aidlc-state.md`:

1. Under `## Extension Configuration`:

```markdown
| Observability Baseline | Mandatory (Auto-Activated) | Requirements Analysis |
```

2. Under a `## Project Profile` section (create if absent):

```markdown
## Project Profile
| Attribute | Value | Decided At |
|---|---|---|
| tenancy-model | [multi-tenant / single-tenant] | Requirements Analysis |
```

**Tenancy detection assist**: The model MAY propose `multi-tenant` when it detects signals such as tenant/organization tables, per-customer routing, tenant-scoped configuration, or `tenant_id` columns. The proposal is advisory — the **recorded declaration** in `aidlc-state.md` governs whether the multi-tenancy rules (OBS-07 through OBS-10) are active or marked N/A.

## Confirmation Prompt (Informational Only)

When auto-activation occurs, the following informational message is presented to the user:

```markdown
## Notice: Observability Baseline — Mandatory Enforcement (Functional Extension)

This project requires observability as a mandatory functional extension. The Observability Baseline rules are **mandatory** and will be enforced as blocking constraints across all stages. This covers:

- Structured logging standards and correlation
- Distributed tracing requirements
- Metrics collection and dashboarding
- Telemetry sampling strategy (head-based, tail-based, or hybrid — with always-retain rules for errors and slow traces)
- Health check and liveness probe requirements
- Alerting and anomaly detection
- Log retention and integrity
- Multi-tenant observability isolation (if multi-tenant)
- Per-tenant metrics and SLA tracking (if multi-tenant)

All applicable OBSERVABILITY rules (OBS-01 through OBS-19) are active as blocking constraints.
```
