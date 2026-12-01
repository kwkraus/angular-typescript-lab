---
{"aidlc_policy": {"activation": "mandatory", "dependencies": [], "id": "observability-baseline", "opt_in": "tfo-standards/05-operations-architecture/observability/observability-baseline.opt-in.md", "phases": ["inception", "plan"], "triggers": ["workspace-or-policy-mandatory"]}}
---
# Baseline Observability Rules

## Overview
These observability rules are cross-cutting constraints that apply across all AI-DLC phases. They are not optional guidance — they are hard constraints that stages MUST enforce when gathering requirements, producing design artifacts, generating code, and presenting completion messages.

This extension is the **AI-DLC enforcement layer** for observability. The authoritative source standard is the Accenture `agentic-observability-standard` (`extensions/accenture/standards/domain/observability/`). Where this file and the Accenture standard overlap, the Accenture standard is the content source of truth; this file defines how those expectations are enforced at each AI-DLC stage.

**Enforcement**: At each applicable stage, the model MUST verify compliance with these rules before presenting the stage completion message to the user.

### Blocking Observability Finding Behavior
A **blocking observability finding** means:
1. The finding MUST be listed in the stage completion message under an "Observability Findings" section with the OBS rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the OBS rule ID, description, and stage context

If an OBS rule is not applicable to the current stage or project (e.g., tenancy rules on a single-tenant project), mark it as **N/A** in the compliance summary — this is not a blocking finding.

### Default Enforcement
All rules in this document are **blocking** by default when the extension is enabled. If any applicable rule's verification criteria are not met, it is a blocking observability finding — follow the blocking finding behavior defined above.

### Verification Criteria Format
Verification items in this document are plain bullet points describing compliance checks. They are distinct from the `- [ ]` / `- [x]` progress-tracking checkboxes used in stage plan files. Each item should be evaluated as compliant, non-compliant, or N/A during review.

---

## Telemetry Stack Policy (Capability Mandated, Stack Defaulted)

- **Mandated capability**: OpenTelemetry-based instrumentation for the three signals — logs, traces, and metrics — is **required**. Every deployable component MUST emit all three via an OpenTelemetry-compatible API/SDK.
- **Default stack**: Unless overridden, the project adopts the Accenture observability stack — OpenTelemetry for instrumentation, Grafana for dashboards, Databricks for analytics, and a centralized immutable store with access control for telemetry data.
- **Override allowed with justification**: A project MAY substitute an equivalent backend (collector, dashboarding, storage, analytics) **only if** it documents the substitution in `aidlc-docs/observability/runtime-model.md` and the equivalent still satisfies every OBS rule below. The OpenTelemetry instrumentation capability itself is NOT overridable.

---

## Tenancy Applicability

Rules OBS-07 through OBS-10 are **multi-tenancy rules**. Their applicability is governed by the `tenancy-model` value recorded in `aidlc-docs/aidlc-state.md` under `## Project Profile`:

- `tenancy-model: multi-tenant` → OBS-07 through OBS-10 are **active and blocking**
- `tenancy-model: single-tenant` → OBS-07 through OBS-10 are marked **N/A** (not blocking)
- If no value is recorded → default to `multi-tenant` enforcement and raise a clarifying question to confirm

---

## Group A: Instrumentation & Telemetry

## Rule OBS-01: Three-Signal Instrumentation

**Rule**: Every deployable component MUST emit all three telemetry signals via an OpenTelemetry-compatible API/SDK:
- **Logs**: structured (JSON or equivalent), with severity levels
- **Traces**: spans for inbound requests, outbound calls, and significant internal operations
- **Metrics**: at minimum request rate, error rate, and latency (RED) for services; saturation/resource metrics where applicable

**Verification**:
- Every service/function entry point initializes an OpenTelemetry tracer, meter, and logger (or routes through a shared instrumentation module)
- No component emits only one or two of the three signals where all three are applicable
- Metric instruments cover request rate, error rate, and latency for request-handling components

---

## Rule OBS-02: Correlation and Context Propagation

**Rule**: A correlation/trace context MUST be created at every entry point and propagated across all layers (services, tools, APIs, async boundaries, message queues). Every log line and metric exemplar MUST be associable with its trace.

**Verification**:
- Trace context (e.g., W3C `traceparent`) is propagated on all outbound calls and across async/queue boundaries
- Every structured log line includes a correlation/trace ID
- No "orphan" log or span lacking a correlation ID in request-handling paths

---

## Rule OBS-03: Centralized, Immutable, Access-Controlled Telemetry Storage

**Rule**: Telemetry MUST be shipped to a centralized store that is append-only/immutable, access-controlled, and governed by a retention policy.

**Verification**:
- Telemetry is routed to a centralized backend (not local-only files) via a collector or exporter
- Storage is append-only or tamper-evident; application roles cannot delete their own telemetry
- A retention policy is defined (default minimum 90 days unless a documented compliance requirement differs)
- Access to telemetry data enforces authentication and authorization (ties to data-governance and security standards)

---

## Group B: Application & Agentic Observability

## Rule OBS-04: Monitoring, Alerting, and SLOs

**Rule**: Key operational signals MUST be monitored with alerting configured for failures, SLA/SLO breaches, and anomalous patterns. At least one SLO (e.g., availability or latency target) MUST be defined per user-facing service.

**Verification**:
- A dashboard or alarm configuration exists for the component's key metrics
- Alerts are configured for error-rate spikes, latency breaches, and availability drops
- At least one SLO with a target and measurement window is documented

---

## Rule OBS-05: Agent Lifecycle Traceability (Agentic Systems)

**Rule**: For agentic components, the full decision lifecycle MUST be traceable: reasoning → decision → tool invocation → outcome. Tool calls and memory operations MUST be individually traced and logged.

**Applicability**: Active when the system includes agents, multi-agent workflows, MCP, or tool-using LLM components. Otherwise N/A.

**Verification**:
- Each agent action carries a trace ID linking reasoning, tool calls, and outputs
- Tool executions emit spans/logs with inputs, outputs, and status
- Decision points and their outcomes are recorded for audit/replay

**Performance Compliance Note** (cross-reference: PERF-09, AGENTIC-FW-13):

The "full decision lifecycle traceability" required by this rule is achieved via the **audit log stream** — an asynchronous, buffered pipeline separate from the operational log stream. This rule does NOT require logging full reasoning traces in the synchronous operational log (which would violate PERF-09's ≤1KB limit and hot-path restrictions).

The relationship between streams:
- **Operational log** (synchronous, PERF-09 governed): Emits a lightweight span/log per agent action with `trace_id`, `node_id`, `tool_name`, `duration`, `status`. Sufficient for real-time dashboards and alerting.
- **Audit log** (asynchronous, OBS-05/AGENTIC-FW-13 governed): Emits the full reasoning trace, tool selection justification, inputs/outputs, and confidence scores. Used for compliance, forensics, and decision reconstruction.

Both streams are linked by `trace_id` (OBS-02). Together they satisfy OBS-05's requirement that "the full decision lifecycle MUST be traceable" without degrading hot-path performance.

See PERF-09 "Scope Clarification — Operational Logs vs. Audit Logs" for the full dual-stream architecture specification and PERF-PY-11 for the Python implementation pattern.

---

## Rule OBS-06: Human-in-the-Loop Interaction Tracking

**Rule**: Human approvals, overrides, and escalations MUST be captured with full context (who, what, when, decision) in audit-ready telemetry.

**Applicability**: Active when the system has human-approval or escalation flows. Otherwise N/A.

**Verification**:
- Every approval/override/escalation produces an audit event with actor, timestamp, and decision
- Human-intervention events are queryable and retained per policy

---

## Group C: Multi-Tenancy Observability

> Active only when `tenancy-model: multi-tenant`. Marked N/A for single-tenant projects.

## Rule OBS-07: Tenant Context Propagation

**Rule**: A `tenant_id` (and, where relevant, `org_id` / `user_id`) MUST be a first-class dimension on every log line, trace span, and metric, propagated alongside the correlation/trace context across all layers.

**Verification**:
- `tenant_id` is attached as a span attribute, log field, and metric attribute in request-handling paths
- `tenant_id` propagates across service, tool, and async/queue boundaries
- No tenant-scoped operation emits telemetry without a resolvable `tenant_id`

---

## Rule OBS-08: Tenant Isolation of Telemetry Data

**Rule**: Telemetry storage, queries, and dashboards MUST enforce per-tenant access control so that no tenant (or operator scoped to a tenant) can view another tenant's signals.

**Verification**:
- Telemetry queries/dashboards are scoped/filtered by `tenant_id` with enforced authorization
- Cross-tenant access requires an explicitly privileged, audited role
- Exported/shared dashboards cannot leak cross-tenant data (ties to data-governance and security standards)

---

## Rule OBS-09: Per-Tenant Metrics, SLOs, and Cost Attribution

**Rule**: Key business and operational metrics, SLOs, and resource/cost attribution MUST be sliceable per tenant — not only as global aggregates.

**Verification**:
- RED metrics and at least one business metric are available sliced by `tenant_id`
- SLOs can be evaluated per tenant where SLAs are tenant-specific
- Resource consumption / cost can be attributed per tenant

---

## Rule OBS-10: Cardinality Control and Tenant-Aware Alerting

**Rule**: High-cardinality tenant dimensions MUST be bounded to protect the metrics backend, and alerting MUST support per-tenant anomaly and noisy-neighbor detection.

**Verification**:
- A cardinality-control strategy is documented for `tenant_id` as a metric label (e.g., bucketing, top-N, exemplars-only, or aggregation tiers) to prevent metric explosion
- Alerts can fire per tenant (not just global), and noisy-neighbor / per-tenant quota breaches are detectable
- The strategy is recorded in `aidlc-docs/observability/telemetry-contracts.md`

---

## Group D: Govern Through Artifacts (Traceability)

**Principle**: Governance asks *"what artifact produced this code?"* — not *"what prompt produced this code?"* When this extension is enabled, every produced artifact is assigned a stable ID and linked along the chain:

```text
REQ-NNN → US-NNN → DESIGN-NNN → CODE-NNN → TEST-NNN
```

The chain is **always enforced when the extension is enabled**, with rigor adapted to the requirements depth (see `common/depth-levels.md`):

- **Minimal / Standard depth**: a minimal chain `REQ → CODE → TEST` is acceptable (intermediate US/DESIGN links optional where those stages were skipped)
- **Comprehensive depth**: the full five-link chain is required **plus** a maintained traceability matrix artifact

**Self-contained enforcement (no core-stage changes required)**: This extension directs the assistant to assign and maintain artifact IDs as part of its gate evaluation. The core stage rule files are NOT modified. Instead, when the observability extension is enabled and the assistant is producing or reviewing an artifact at any stage, it MUST:
- Assign the next available ID in the correct prefix (`REQ-`, `US-`, `DESIGN-`, `CODE-`, `TEST-`) if the artifact does not already carry one
- Record the ID and its upstream link in the traceability matrix (or inline in the artifact)
- Flag the absence of an ID as a finding at the gate (OBS-11 non-compliant)

This keeps the core workflow files untouched while the extension handles ID lifecycle entirely.

## Rule OBS-11: Artifact-ID Assignment

**Rule**: Each artifact produced by a stage MUST carry a stable, unique ID with a consistent prefix: `REQ-` (requirements), `US-` (user stories), `DESIGN-` (design elements), `CODE-` (code units/modules), `TEST-` (tests). IDs are assigned at the stage that creates the artifact and never reused.

**Verification**:
- Requirements entries are labeled `REQ-NNN`; user stories `US-NNN`; design elements `DESIGN-NNN`
- Generated code units reference a `CODE-NNN` identifier; tests reference `TEST-NNN`
- IDs are unique and stable across regenerations (not renumbered on edit)

---

## Rule OBS-12: Traceability Links Maintained

**Rule**: Every downstream artifact MUST reference the upstream artifact ID(s) it derives from. Each `CODE-NNN` MUST trace to at least one upstream design/story/requirement; each `TEST-NNN` MUST trace to the `CODE-NNN` and/or requirement it validates.

**Verification**:
- No `CODE-NNN` exists without an upstream link (to `DESIGN`/`US`/`REQ`)
- No `TEST-NNN` exists without a link to what it verifies
- No `REQ-NNN` reaches Build & Test without at least one downstream `CODE`/`TEST` link (orphan requirement detection)

---

## Rule OBS-13: Provenance in Generated Code and Tests

**Rule**: Generated code and test files MUST embed their artifact-ID provenance (e.g., a header comment or docstring referencing the `CODE-NNN` and the upstream `DESIGN`/`US`/`REQ` IDs), so lineage is recoverable from the source itself.

**Verification**:
- Generated source/test files include a provenance reference to their artifact IDs and upstream links
- Provenance references match the IDs recorded in the spec/design artifacts

---

## Rule OBS-14: Traceability Matrix Artifact (Comprehensive Depth)

**Rule**: At comprehensive depth, a traceability matrix MUST be created and kept current at every stage that produces or changes artifacts.

**Applicability**: Required at **comprehensive** depth. At minimal/standard depth a lightweight matrix is recommended but not blocking.

**Verification**:
- `aidlc-docs/observability/traceability-matrix.md` exists and maps `REQ → US → DESIGN → CODE → TEST`
- The matrix is updated in the same interaction where new artifacts are produced
- No broken links (every referenced ID resolves to a real artifact)

---

## Group E: Metrics Catalog (Extensible)

This catalog defines the **baseline metrics** that MUST be instrumented when the extension is enabled. Metrics are organized into three tiers. Projects MUST implement all applicable Tier 1 and Tier 2 metrics; Tier 3 (Business) metrics are placeholders that MUST be defined per project in `aidlc-docs/observability/business-metrics.md`.

### Extension Mechanism

The catalog below is the **baseline**. Projects extend it by:
1. Adding project-specific metrics to `aidlc-docs/observability/telemetry-contracts.md` under an `## Extended Metrics` section
2. Each extended metric follows the same format: name, type, dimensions, owner (developer or business)
3. Extended metrics become part of the project's contract and are enforced at Code Generation and Build & Test gates
4. Business stakeholders define Tier 3 metrics during Requirements Analysis; developers define additional Tier 1/2 metrics during Design

### Tier 1 — Platform / Infrastructure (always required)

These are runtime and resource signals. Required for every deployable component.

| Metric | Type | Key Dimensions | OBS Rule |
|---|---|---|---|
| `request.total_received` | Counter | `service`, `endpoint`, `tenant_id` | OBS-01 |
| `request.total_processed` | Counter | `service`, `endpoint`, `status`, `tenant_id` | OBS-01 |
| `request.execution_time` | Histogram | `service`, `endpoint`, `tenant_id` | OBS-01 |
| `api.latency` | Histogram | `service`, `endpoint`, `method`, `tenant_id` | OBS-01 |
| `api.success_rate` | Gauge (derived) | `service`, `endpoint`, `tenant_id` | OBS-04 |
| `error.exception_rate` | Counter | `service`, `exception_type`, `tenant_id` | OBS-04 |
| `error.failed_transactions` | Counter | `service`, `transaction_type`, `tenant_id` | OBS-04 |
| `resource.cpu_utilization` | Gauge | `service`, `instance` | OBS-04 |
| `resource.memory_utilization` | Gauge | `service`, `instance` | OBS-04 |

### Tier 2 — Agent / Application (required when agentic components present)

These are agent-specific signals. Required when the system includes agents, multi-agent workflows, or tool-using LLM components (matches OBS-05 applicability).

| Metric | Type | Key Dimensions | OBS Rule |
|---|---|---|---|
| `agent.request_count` | Counter | `agent_name`, `intent`, `tenant_id` | OBS-05 |
| `agent.execution_time` | Histogram | `agent_name`, `intent`, `tenant_id` | OBS-05 |
| `agent.error_count` | Counter | `agent_name`, `error_type`, `tenant_id` | OBS-05 |
| `tool.execution_time` | Histogram | `tool_name`, `agent_name`, `tenant_id` | OBS-05 |
| `tool.usage_count` | Counter | `tool_name`, `agent_name`, `tenant_id` | OBS-05 |
| `tool.error_count` | Counter | `tool_name`, `error_type`, `tenant_id` | OBS-05 |

### Tier 3 — Business Metrics (placeholder — project-defined)

Business metrics are **domain-specific** and cannot be predefined in a generic extension. Projects MUST define at least one business-outcome metric during Requirements Analysis and record it in `aidlc-docs/observability/business-metrics.md`.

**Placeholder examples** (replace with real metrics during requirements):

| Metric | Type | Key Dimensions | Owner |
|---|---|---|---|
| `business.orders_placed` | Counter | `tenant_id`, `channel` | Business |
| `business.revenue_processed` | Counter | `tenant_id`, `currency` | Business |
| `business.user_satisfaction_score` | Gauge | `tenant_id`, `touchpoint` | Business |
| `business.sla_breach_count` | Counter | `tenant_id`, `sla_type` | Business |

## Rule OBS-15: Baseline Metrics Implementation

**Rule**: Tier 1 and Tier 2 metrics are **mandatory and automatically enforced** — the developer does not choose whether to add them. They are a required part of every implementation, like security controls. The gate blocks without them.

**Tier 1 — Platform/Infra (MANDATORY — always enforced, every component):**
Every deployable component MUST implement ALL of the following. No exceptions, no opt-out.

| Metric | Type | Key Dimensions |
|---|---|---|
| `request.total_received` | Counter | `service`, `endpoint`, `tenant_id` |
| `request.total_processed` | Counter | `service`, `endpoint`, `status`, `tenant_id` |
| `request.execution_time` | Histogram | `service`, `endpoint`, `tenant_id` |
| `api.latency` | Histogram | `service`, `endpoint`, `method`, `tenant_id` |
| `api.success_rate` | Gauge (derived) | `service`, `endpoint`, `tenant_id` |
| `error.exception_rate` | Counter | `service`, `exception_type`, `tenant_id` |
| `error.failed_transactions` | Counter | `service`, `transaction_type`, `tenant_id` |
| `resource.cpu_utilization` | Gauge | `service`, `instance` |
| `resource.memory_utilization` | Gauge | `service`, `instance` |

**Tier 2 — Agent/App (MANDATORY — enforced when agentic components exist):**
Every component containing agent logic, tool usage, or LLM interactions MUST implement ALL of the following.

| Metric | Type | Key Dimensions |
|---|---|---|
| `agent.request_count` | Counter | `agent_name`, `intent`, `tenant_id` |
| `agent.execution_time` | Histogram | `agent_name`, `intent`, `tenant_id` |
| `agent.error_count` | Counter | `agent_name`, `error_type`, `tenant_id` |
| `tool.execution_time` | Histogram | `tool_name`, `agent_name`, `tenant_id` |
| `tool.usage_count` | Counter | `tool_name`, `agent_name`, `tenant_id` |
| `tool.error_count` | Counter | `tool_name`, `error_type`, `tenant_id` |

**Tier 3 — Business (AWARENESS — developer must know, business defines):**
Business metrics are domain-specific. The developer MUST be aware of what business metrics exist for the project. At least one business-outcome metric MUST be defined per project during Requirements Analysis and recorded in `aidlc-docs/observability/business-metrics.md`.

The developer's responsibility for Tier 3:
- **Know** what business metrics exist (read `business-metrics.md`)
- **Implement** the instrumentation when their use case affects a business metric
- **Propose** new business metrics when they identify measurable business outcomes

Placeholder examples (replace with real metrics during requirements):

| Metric | Type | Key Dimensions | Owner |
|---|---|---|---|
| `business.orders_placed` | Counter | `tenant_id`, `channel` | Business |
| `business.revenue_processed` | Counter | `tenant_id`, `currency` | Business |
| `business.user_satisfaction_score` | Gauge | `tenant_id`, `touchpoint` | Business |
| `business.sla_breach_count` | Counter | `tenant_id`, `sla_type` | Business |

**Enforcement behavior:**
- **Tier 1 missing → BLOCKING.** Gate shows `OBS-15: Tier 1 metrics missing` and withholds "Continue."
- **Tier 2 missing (on agentic component) → BLOCKING.** Same behavior.
- **Tier 3 not defined for the project → BLOCKING at Requirements gate only.** At least one must exist. At Code Gen, the developer must instrument any Tier 3 metric their use case touches.
- **Developer unaware of Tier 3 → NON-BLOCKING warning.** The gate reminds the developer to check `business-metrics.md`.

**Verification**:
- All 9 Tier 1 metrics present for every service
- All 6 Tier 2 metrics present for every agentic component
- At least one Tier 3 metric defined in `business-metrics.md`
- All metrics carry `tenant_id` when multi-tenant (links to OBS-07, OBS-09)
- Developer confirms awareness of Tier 3 metrics applicable to their use case
- Extended metrics added by the project are documented in `telemetry-contracts.md`

---

## Rule OBS-16: Metrics Extension Process

**Rule**: When a developer or business stakeholder identifies a new metric need, it MUST be added through the defined extension path — not ad-hoc instrumentation without documentation.

**Extension path**:
1. Developer/stakeholder proposes the metric (name, type, dimensions, owner, tier)
2. The metric is added to `aidlc-docs/observability/telemetry-contracts.md` under `## Extended Metrics`
3. Code Generation and Build & Test gates enforce the new metric's presence
4. The metric appears in the project's dashboards/alerts as part of operations

**Verification**:
- No production metric exists without a corresponding entry in `telemetry-contracts.md`
- Extended metrics follow the naming convention: `{tier}.{domain}.{metric_name}`
- Each extended metric entry includes: name, type, dimensions, owner, and rationale

---

## Rule OBS-18: Use-Case Operational Metrics

**Rule**: Every use case, workflow, or processing function implemented by a developer MUST emit a standard set of operational metrics. This is **mandatory for all use cases** — not optional or only when someone remembers. Whenever a developer implements a new use case, adding these metrics is a required part of the implementation, enforced at the Code Generation gate.

**The three mandatory questions every use case must answer via metrics:**
1. **How many times was it invoked?** (invocation count)
2. **How many items/documents/records did it process?** (throughput count)
3. **What was the outcome?** (success/failure/partial)

**Naming convention**:
```
usecase.{usecase_name}.invocations        — Counter
usecase.{usecase_name}.items_processed    — Counter
usecase.{usecase_name}.outcome            — Counter (with status dimension)
```

**Mandatory dimensions** (in addition to standard `tenant_id` from OBS-07):
| Dimension | Required | Notes |
|---|---|---|
| `usecase` | Always | The function/workflow name (e.g., `marital_status_update`, `claim_submission`) |
| `item_type` | Always | What was processed (e.g., `document`, `record`, `email`, `image`) |
| `status` | Always | Outcome: `success`, `failed`, `partial`, `skipped` |
| `agent.name` | If agentic | Which agent executed the use case |
| `tenant_id` | If multi-tenant | From OBS-07 |

**How it works in practice:**
1. Developer designs a new use case (e.g., "Marital Status Update")
2. During Design, the use case is registered in `telemetry-contracts.md` with its metric names
3. During Code Generation, the developer MUST instrument the three counters — the gate blocks if any are missing
4. During Build & Test, tests verify the metrics emit correctly with proper dimensions

**Generic template** (copy for each use case):
```python
# Replace {usecase_name} with the actual use case identifier
usecase_{usecase_name}_invocations.add(1, {
    "usecase": "{usecase_name}",
    "tenant_id": ctx.tenant_id,
    "agent.name": agent_name,  # if agentic
})

usecase_{usecase_name}_items_processed.add(item_count, {
    "usecase": "{usecase_name}",
    "item_type": "{document|record|...}",
    "tenant_id": ctx.tenant_id,
})

usecase_{usecase_name}_outcome.add(1, {
    "usecase": "{usecase_name}",
    "status": "{success|failed|partial}",
    "tenant_id": ctx.tenant_id,
})
```

**Verification**:
- Every use case identified in requirements or design has a corresponding `usecase.*` metric set in the code
- All three counters (invocations, items_processed, outcome) are present — no partial implementations
- Metrics carry all mandatory dimensions (`usecase`, `item_type`, `status`, plus `tenant_id` if multi-tenant)
- Metrics are documented in `telemetry-contracts.md` under the use case entry
- No use case reaches Build & Test without all three counters instrumented
- The gate treats missing use-case metrics the same as missing telemetry (OBS-01) — a blocking finding

---

## Rule OBS-19: Sampling Strategy

**Rule**: Every deployable component MUST define and document a telemetry sampling strategy that balances observability fidelity, storage cost, and system performance. The strategy MUST ensure that critical signals (errors, high-latency operations, security events) are never lost due to sampling, while routine traffic is sampled at a rate that maintains statistical significance for SLO calculations.

**Requirements**:
- **Always-sample rules**: Traces with error status (`status = ERROR`), latency exceeding a defined threshold (e.g., > p99 target), security-relevant operations, and human-in-the-loop events (OBS-06) MUST be retained at 100% — never dropped by any sampling decision
- **Baseline sample rate**: A probabilistic or rate-limiting sample rate MUST be defined for normal (non-error, non-slow) traffic. The rate MUST be sufficient to maintain statistical significance for SLO measurement (minimum: enough samples to detect a 1% SLO breach within the compliance window)
- **Sampling approach selection**: The project MUST document which sampling approach is used and why:
  - **Head-based sampling**: Decision made at trace creation (low overhead, blind to outcomes) — acceptable for high-throughput services where tail-based is operationally impractical
  - **Tail-based sampling**: Decision made after trace completion (intelligent, captures anomalies) — preferred when an OpenTelemetry Collector with tail-sampling processor is deployed
  - **Hybrid**: Head-based probabilistic + tail-based for errors/slow — recommended for most production systems
- **Propagation consistency**: Once a sampling decision is made at the head, it MUST propagate to all downstream services via trace context — child services MUST NOT independently re-sample an already-sampled trace (no double-sampling)
- **Diagnostic pipeline**: A separate unsampled pipeline SHOULD be maintained for short-term error diagnosis (e.g., last 15 minutes of all error traces at full fidelity, regardless of sampling)
- **Cardinality awareness**: Sampling configuration MUST account for high-cardinality dimensions (e.g., per-tenant in multi-tenant systems) to ensure no single tenant's traffic dominates the sampled dataset

**Configuration documentation**: The sampling strategy MUST be documented in `aidlc-docs/observability/telemetry-contracts.md` under a `## Sampling Strategy` section, including:
- Chosen approach (head, tail, or hybrid)
- Baseline sample rate with justification
- Always-retain rules (error, slow, security, HITL)
- Estimated storage impact at current traffic volume
- Review cadence (sampling rates SHOULD be reviewed quarterly or when traffic patterns change significantly)

**Example configuration** (OpenTelemetry Collector tail-sampling processor):
```yaml
processors:
  tail_sampling:
    decision_wait: 10s
    num_traces: 100000
    policies:
      # Always keep errors
      - name: errors-policy
        type: status_code
        status_code:
          status_codes: [ERROR]
      # Always keep slow traces (> 2s)
      - name: latency-policy
        type: latency
        latency:
          threshold_ms: 2000
      # Sample normal traffic at 10%
      - name: probabilistic-policy
        type: probabilistic
        probabilistic:
          sampling_percentage: 10
```

**Verification**:
- A sampling strategy is documented in `telemetry-contracts.md` under `## Sampling Strategy`
- Error traces and traces exceeding the latency threshold are never dropped (100% retention verified)
- The documented sample rate provides sufficient data points for SLO calculation within the compliance window
- Downstream services do not re-sample already-sampled traces (propagation consistency)
- No security-relevant events or human-in-the-loop events are subject to probabilistic sampling
- Cost impact of the chosen rate is documented and acceptable to the team
- Sampling configuration is reviewable as code (not UI-only configuration)

---

## Group F: Trace Naming and Attributes (Company Standard)

This section encodes the **mandatory company trace naming convention** for all telemetry spans. It applies to every trace emitted by any component when the extension is enabled.

### Trace Name Convention

Every root span (trace entry point) MUST follow this naming pattern:

**Mandatory (minimum):**
```
{ClientName}_{Deal}_{Usecase}_{AgentId|AgentName}
```

**Good to have (recommended when metadata is available):**
```
{ClientName}_{Deal}_{Offering}/{SubOffering}_{Usecase}_{AgentId|AgentName}
```

Examples:
- `Acme_D2024-001_InvoiceRetrieval_billing-agent`
- `Globex_D2024-042_Claims/AutoClaims_ClaimValidation_claims-agent`

### Minimum Required Custom Attributes

Every trace span MUST carry the following custom attributes (in addition to standard OTel attributes and `tenant_id` from OBS-07):

| Attribute | Required | Notes |
|---|---|---|
| `client.name` | **Mandatory** | The client/customer name |
| `deal` | **Mandatory** | The deal identifier |
| `request.id` | **Mandatory** | Unique request ID (correlates with OBS-02) |
| `offering` | Recommended | The offering category |
| `sub_offering` | Recommended | Sub-offering within the offering |
| `usecase` | Mandatory if applicable | The use case or function name |
| `agent.name` | Mandatory for agentic | Agent name or ID (required for agentic use cases) |
| `process` | Mandatory if applicable | Process, Job, or API identifier |

## Rule OBS-17: Trace Naming and Attribute Compliance

**Rule**: Every root span MUST follow the company trace naming convention and carry all mandatory custom attributes. Non-agentic spans may omit `agent.name`; spans where offering/sub-offering is unknown may omit those fields. All other mandatory fields MUST be present on every span.

**Verification**:
- Root span names match the pattern `{ClientName}_{Deal}_{Usecase}_{AgentId|AgentName}`
- Attributes `client.name`, `deal`, and `request.id` are present on every span
- `agent.name` is present on spans within agentic workflows
- `usecase` and `process` are present where applicable (non-trivial business operations)
- Attribute values are not empty strings or placeholder values in production

**Configuration**: The values for `client.name` and `deal` are typically set once per project/deployment and injected via environment configuration. They MUST be documented in `aidlc-docs/observability/telemetry-contracts.md` under `## Trace Configuration`.

---

## Phase Integration

The model intelligently applies only the rules relevant to each stage. Recommended mapping:

| Stage (phase) | Primary OBS rules |
|---|---|
| Requirements Analysis (Inception) | OBS-11 (assign `REQ-`); capture observability + tenancy requirements; draft `business-metrics.md`; define at least one Tier 3 metric (OBS-15); capture `client.name` and `deal` for trace config |
| User Stories (Inception) | OBS-11 (assign `US-`), OBS-12 (link to `REQ-`) |
| Application / Units Design (Inception) | OBS-11 (`DESIGN-`), OBS-12, OBS-07 (tenant dimension in models), telemetry-contract drafting, identify applicable Tier 1/2 metrics, define trace naming pattern (OBS-17), define sampling approach (OBS-19) |
| NFR / Infrastructure Design (Construction) | OBS-01..OBS-04, OBS-07..OBS-10, OBS-15, OBS-16, OBS-17, OBS-19 (finalize sampling config), finalize `telemetry-contracts.md` + `runtime-model.md` |
| Code Generation (Construction) | OBS-01, OBS-02, OBS-05, OBS-06, OBS-07, OBS-11 (`CODE-`), OBS-12, OBS-13, OBS-15 (implement metrics), OBS-17 (trace names + attributes), OBS-19 (implement sampling configuration) |
| Build and Test (Construction) | OBS-11 (`TEST-`), OBS-12, OBS-14; verify telemetry + metrics + trace naming actually emit correctly; verify sampling retains errors/slow traces (OBS-19) |
| Operations | OBS-03, OBS-04, OBS-08, OBS-09, OBS-10, OBS-15 (dashboards per metric), OBS-17 (validate trace names in production), OBS-19 (review sampling rates quarterly) — alerts, retention, per-tenant SLOs |

---

## Project Artifacts

When enabled, this extension produces/maintains the following under `aidlc-docs/observability/`:

```text
aidlc-docs/observability/
├── business-metrics.md        # business/KPI signals, per-tenant where applicable
├── telemetry-contracts.md     # signals each component emits; tenant dimensions; cardinality strategy
├── runtime-model.md           # telemetry stack + any documented stack overrides
└── traceability-matrix.md     # REQ→US→DESIGN→CODE→TEST (required at comprehensive depth)
```

These are **generated artifacts** (project outputs), distinct from this extension's **rules** (which live here under `extensions/`).

---

## Enforcement Integration

These rules are cross-cutting constraints that apply to every applicable AI-DLC stage. At each stage:
- Evaluate all applicable OBS rule verification criteria against the artifacts produced
- Include an "Observability Compliance" section in the stage completion summary listing each rule as compliant, non-compliant, or N/A (with brief rationale for N/A — especially tenancy rules on single-tenant projects)
- If any applicable rule is non-compliant, this is a blocking observability finding — follow the blocking finding behavior defined in the Overview
- Include observability rule references in design documentation and test instructions
- Before enforcing tenancy rules (OBS-07..OBS-10), confirm `tenancy-model` in `aidlc-docs/aidlc-state.md`

---

## Relationship to Other Extensions and Standards

- **Accenture `agentic-observability-standard`** — authoritative content source; this extension enforces it within AI-DLC.
- **Built-in `security-baseline`** — SECURITY-03 (app logging) and SECURITY-14 (alerting/log integrity) overlap with OBS-03/OBS-04. Security rules own the security-event and log-integrity angle; OBS rules own business/developer/agent telemetry and traceability. When both are enabled, satisfy the stricter requirement; do not double-count a single control as two separate findings.
- **`data-governance` / `agentic-ai-security` standards** — tenant isolation (OBS-08) and access-controlled telemetry (OBS-03) must align with their access-control and classification rules.
