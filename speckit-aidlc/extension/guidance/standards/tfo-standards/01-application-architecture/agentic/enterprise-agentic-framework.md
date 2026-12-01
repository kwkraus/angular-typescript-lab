---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "enterprise-agentic-framework", "opt_in": "tfo-standards/01-application-architecture/agentic/enterprise-agentic-framework.opt-in.md", "phases": ["inception", "plan"], "triggers": ["agentic backend, multi-agent orchestration, or enterprise agent workflows"]}}
---
# Enterprise Agentic AI Framework Rules

## Overview

These enterprise agentic AI framework rules are MANDATORY cross-cutting constraints that apply across all AI-DLC phases for agentic application builds. They enforce the canonical DSL specification, meta-model conformance, governance policies, skill governance, SOP traceability, and architectural integrity defined by the Enterprise AI SDLC framework.

**Enforcement**: At each applicable stage, the model MUST verify compliance with these rules before presenting the stage completion message to the user.

### Blocking Framework Finding Behavior

A **blocking framework finding** means:
1. The finding MUST be listed in the stage completion message under a "Framework Findings" section with the AGENTIC-FW rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the AGENTIC-FW rule ID, description, and stage context

If an AGENTIC-FW rule is not applicable to the current project (e.g., AGENTIC-FW-10 when no MCP integrations exist), mark it as **N/A** in the compliance summary — this is not a blocking finding.

### Default Enforcement

All rules in this document are **blocking** by default. If any rule's verification criteria are not met, it is a blocking framework finding — follow the blocking finding behavior defined above.

> **OSS Dependency Governance**: Any third-party library used in tool implementations, workflow orchestration, MCP gateway logic, or skill-adjacent helper code MUST be open-source under an MIT-compatible license (MIT, BSD-2-Clause, Apache-2.0) and MUST pass the Black Duck OSS scan before inclusion in client production or customer-facing code. Components with copyleft (GPL, LGPL, AGPL), SSPL, or unapproved licenses are prohibited. Refer to `security-code-scanning.md` for the full OSS license scanning policy and remediation SLAs.

### Verification Criteria Format

Verification items in this document are plain bullet points describing compliance checks. Each item should be evaluated as compliant or non-compliant during review.

---

## Rule AGENTIC-FW-01: Workflow Node Single Responsibility

**Rule**: Every Workflow Node SHALL perform exactly one business action. A Workflow Node SHALL never perform multiple independent business actions. If multiple actions are required, orchestration SHALL be delegated to the workflow graph (conditional routing, branching, or parallel execution).

A Workflow Node consists of:
- Exactly one Skill (defines behavior via SKILL.md — Persona + Constraints + Behavior)
- Zero or more Tools (via `tool_refs`)

Anti-patterns prohibited:
- God Workflow Node performing multiple business functions
- Orchestration logic inside execution Workflow Nodes
- Workflow Node containing multiple business responsibilities

**Verification**:
- Every Workflow Node definition contains exactly one `skill_ref`
- No Workflow Node definition includes orchestration or routing logic
- No Workflow Node performs more than one independent business action
- Complex multi-step operations are decomposed into separate Workflow Nodes coordinated by the workflow graph

---

## Rule AGENTIC-FW-02: Skill Behavior Atomicity

**Rule**: Each Skill's Behavior section defines exactly ONE business action for its Workflow Node. The Behavior section SHALL describe a single atomic business operation — not a sequence of independent operations.

Constraints:
- One Skill belongs to exactly one Workflow Node at runtime
- Skill reuse across multiple Workflow Nodes is permitted (the same SKILL.md can be referenced by different nodes)
- Orchestration within a Skill's Behavior section is prohibited — if sequencing is needed, decompose into multiple nodes in the workflow graph

Examples of valid atomic business actions (defined in Skill Behavior):
- Retrieve customer
- Summarize document
- Validate claim
- Extract entities
- Generate recommendation

**Verification**:
- Each Skill's Behavior section describes a single atomic business operation
- No Skill Behavior section contains orchestration logic (sequencing, branching, or delegation)
- Behavior sections define what is executed (the business action), not implementation details of how

---

## Rule AGENTIC-FW-03: Workflow Orchestration Boundary

**Rule**: Orchestration is handled by the workflow graph itself (LangGraph conditional routing, branching, parallel execution). The workflow graph SHALL NOT execute business logic directly — it only coordinates execution across Workflow Nodes.

Workflow graph orchestration responsibilities (permitted):
- Planning execution paths
- Selecting which Workflow Node to invoke next
- Dynamic routing based on state conditions
- Retry handling
- Fallback handling
- Human approval routing
- Conditional branching and parallel execution

Workflow graph prohibitions:
- Executing business logic directly within routing conditions
- Performing business reasoning that belongs to a Workflow Node's Skill
- Containing business logic of any kind beyond routing decisions

**Verification**:
- No workflow routing logic contains business reasoning or complex decision-making
- Workflow graph responsibilities are limited to planning, orchestration, routing, and delegation
- Routing conditions are simple state checks, not business logic implementations
- Business reasoning lives exclusively in Skills (SKILL.md Behavior sections)

---

## Rule AGENTIC-FW-04: SOP Traceability

**Rule**: The Standard Operating Procedure (SOP) is the authoritative business definition. Every runtime execution graph SHALL be generated from the SOP. Every SOP step SHALL be traceable to one or more Workflow Nodes via the `sop_step` field.

Traceability chain:
`Use Case → SOP → Workflow → Workflow Node → Skill → Tool → External System`

Constraints:
- Every Use Case SHALL have exactly one authoritative SOP
- SOP is immutable after publication — new business changes require a new SOP version
- Every runtime execution SHALL be reconstructable from the traceability chain
- No runtime graph SHALL exist without SOP lineage
- Every Workflow Node SHALL have a `sop_step` field linking it to its SOP step

**Verification**:
- Every Use Case references an associated SOP
- Every Workflow Node is traceable to one or more SOP steps via `sop_step`
- No orphan Workflow Nodes exist without SOP step lineage
- SOP versioning is maintained — modifications create new versions rather than mutating published SOPs
- Traceability documentation maps SOP steps to corresponding Workflow Nodes

---

## Rule AGENTIC-FW-05: Workflow Declarativeness

**Rule**: A Workflow represents the complete execution graph for a business use case. Workflows SHALL remain declarative (YAML graph definitions compiled by `compile_workflow()` into LangGraph StateGraph) and contain orchestration metadata only. Business logic SHALL NOT reside inside Workflow definitions.

Workflow characteristics:
- Represents one business use case
- Defined from one or more SOPs
- Compiled into LangGraph StateGraph via `compile_workflow()`
- Supports: sequential, conditional, parallel, retry, fallback, exception, human approval, dynamic routing, termination, hold and resume

Workflow constraints:
- Workflow YAML is a graph definition only
- Business logic is prohibited within Workflow definitions
- All nodes SHALL be reachable
- Circular references require explicit termination conditions
- Orphan nodes are prohibited

**Verification**:
- No Workflow definition contains business logic or decision reasoning
- Workflow definitions describe only graph structure and orchestration metadata
- All Workflow Nodes are reachable from the Entry Node
- Circular paths have explicit termination policies
- No orphan or unreachable nodes exist in the graph

---

## Rule AGENTIC-FW-06: Skill Architecture (Agent Skills Standard)

**Rule**: A Skill defines the Workflow Node's behavior — it IS the system prompt. The SKILL.md file is loaded by `SkillLoader` and assembled into the system prompt by `_build_system_prompt()`. Skills SHALL be implemented following the **Agent Skills Standard** — packaged as folder-based, portable, discoverable modules with a `SKILL.md` manifest and optional bundled resources.

### Skill Conceptual Components

A Skill encapsulates:
- **Persona** — business role and identity (who the node acts as)
- **Constraints** — reasoning boundaries, compliance requirements (what limits apply)
- **Behavior** — the business action, decision criteria, communication style, reasoning style (what the node does and how)

### Agent Skills Implementation Standard

Skills SHALL be implemented as **self-contained folders** conforming to the Agent Skills Standard specification ([agentskills.io](https://agentskills.io/specification)):

#### Skill Folder Structure (Mandatory)

```
skill-name/
├── SKILL.md              # Required: YAML frontmatter (metadata) + Markdown body (instructions)
└── bundled-resources/    # Optional: supporting files
    ├── scripts/          # Executable code for deterministic tasks (validators, formatters)
    ├── references/       # Documentation loaded into context on demand (policies, SOPs)
    └── assets/           # Templates, schemas, and output artifacts
```

#### SKILL.md Format (Mandatory)

Every Skill MUST contain a `SKILL.md` file with two parts:

**1. YAML Frontmatter** (metadata enclosed in `---` delimiters):

```yaml
---
name: leave-management-skill
description: >
  Guides the Leave Management Workflow Node in handling employee leave requests,
  balance inquiries, and approval workflows. Use when processing any
  leave-related employee interaction across all channels. Enforces
  company leave policy, calculates entitlements, and ensures compliance
  with regional labor laws.
compatibility: Requires TFO LLM As A Service, TFO KB As A Service
---
```

Required frontmatter fields:
- `name` — unique identifier (lowercase, hyphens, no spaces)
- `description` — complete description of what the skill does AND when to use it (this is the primary triggering mechanism)

Optional frontmatter fields:
- `compatibility` — required tools, dependencies, or platform requirements
- `license` — license information or reference to LICENSE.txt

**2. Markdown Body** (instructions, under 500 lines ideal):

The body SHALL contain the Persona, Constraints, and Behavior definitions in structured Markdown:

```markdown
# Leave Management Skill

## Persona
You are a knowledgeable HR Leave Specialist...

## Constraints
- Never approve leave without verifying balance...
- Always cite the applicable leave policy clause...
- Escalate to human when...

## Behavior
- Business action: Process employee leave requests end-to-end
- Communication style: empathetic, clear, action-oriented
- Decision criteria: policy-first, then precedent, then escalation
- Reasoning style: explain policy basis before delivering outcome
```

#### Progressive Disclosure (Three-Level Loading)

Skills MUST follow the progressive disclosure pattern to minimize context consumption:

| Level | Content | When Loaded | Size Guidance |
|---|---|---|---|
| **Level 1: Metadata** | `name` + `description` from frontmatter | Always available at startup | ~100 words |
| **Level 2: SKILL.md body** | Full Markdown instructions (Persona, Constraints, Behavior) | When skill is triggered/activated for a Workflow Node | < 500 lines |
| **Level 3: Bundled resources** | Scripts, reference docs, assets | On demand when specific context is needed | Unlimited |

This ensures the system maintains awareness of all available skills without overwhelming context windows.

#### Skill Triggering

The `description` field in YAML frontmatter is the **primary triggering mechanism**. The description MUST include:
- What the skill does (capabilities)
- When to use it (specific contexts, keywords, scenarios, triggers)
- What it enables the Workflow Node to accomplish

The description SHALL be written to combat under-triggering — be explicit about activation scenarios.

#### Bundled Resources Usage

| Resource Type | Purpose | Example |
|---|---|---|
| `scripts/` | Deterministic code the node can execute (validators, formatters, calculators) | `scripts/leave_balance_calculator.py` |
| `references/` | Domain documentation loaded into context when needed | `references/leave-policy-apac.md`, `references/labor-law-eu.md` |
| `assets/` | Templates, schemas, and output format files | `assets/leave_approval_template.json` |

When a skill's `references/` folder contains domain-specific variants (e.g., per region, per client), organize by variant and the node reads only the relevant reference based on context.

### Skill Variants

Skill variants MAY exist based on:
- Domain (e.g., healthcare vs. financial services)
- Client (e.g., client-specific policy nuances)
- Region (e.g., APAC vs. EU labor law differences)

Variants are implemented as:
- **Per-tenant overrides in the `skillmaster` DB table** (preferred for runtime variants — scoped by `clientid`)
- **Separate reference files** within the same skill folder (preferred for minor differences in domain content)
- **Separate skill folders** with inherited base content (for major behavioral differences)

Each Workflow Node references exactly one Skill (folder) at runtime via `skill_ref`. Variant selection within the skill is driven by context (region, client, domain) and resolved via the reference files or `skillmaster` DB table.

### Enterprise Skill Governance

Skills are enterprise assets and SHALL comply with:
- **Version control**: All skill folders stored in the canonical `skills/` directory and version-controlled
- **Reuse-first**: Before creating a new Skill, check for existing compatible Skills (AGENTIC-FW-16)
- **Inheritance over duplication**: Use shared base references rather than duplicating content across skills
- **Lifecycle management**: Skills follow entity lifecycle stages (AGENTIC-FW-18)
- **Skill IS the prompt**: The SKILL.md body (Persona + Constraints + Behavior) IS the system prompt — there are no separate prompt files

### Repository Layout Integration

Skills folder within the canonical repository structure (AGENTIC-FW-15):

```
application/
├── skills/
│   ├── leave-management-skill/
│   │   ├── SKILL.md
│   │   └── bundled-resources/
│   │       ├── scripts/
│   │       │   └── leave_balance_validator.py
│   │       ├── references/
│   │       │   ├── leave-policy-global.md
│   │       │   ├── leave-policy-apac.md
│   │       │   └── leave-policy-eu.md
│   │       └── assets/
│   │           └── leave_response_schema.json
│   ├── policy-compliance-skill/
│   │   ├── SKILL.md
│   │   └── bundled-resources/
│   │       └── references/
│   │           └── compliance-framework.md
│   └── case-management-skill/
│       ├── SKILL.md
│       └── bundled-resources/
│           ├── scripts/
│           │   └── sla_calculator.py
│           └── references/
│               └── case-routing-rules.md
```

**Verification**:
- Every Workflow Node references exactly one Skill (folder with SKILL.md) via `skill_ref`
- Every Skill folder contains a valid `SKILL.md` with required YAML frontmatter (`name`, `description`)
- SKILL.md body contains Persona, Constraints, and Behavior sections — the Behavior section defines the business action
- The `description` field explicitly states what the skill does and when to trigger it
- SKILL.md body is under 500 lines; large documentation moved to `bundled-resources/references/`
- Skill variants are organized as reference files, separate folders, or `skillmaster` DB entries with documented specialization dimension
- No Skill definition contains orchestration or routing instructions
- Progressive disclosure is followed — Level 1 metadata is concise (~100 words), Level 2 is the SKILL.md body, Level 3 is bundled resources
- Bundled resource scripts contain only deterministic helper logic — no business reasoning
- Skills are stored in the canonical `skills/` directory and version-controlled

---

## Rule AGENTIC-FW-07: Skill Externalization and Governance

**Rule**: The SKILL.md IS the system prompt. Skills (which define the LLM system prompt) SHALL be externalized, version controlled, and governed as enterprise assets. There are no separate prompt files or prompt directories — the SKILL.md content is assembled into the system prompt by `_build_system_prompt()`.

Skill governance requirements:
- Skills SHALL never be embedded in source code (no hardcoded prompt text in Python)
- Skills SHALL be externalized as SKILL.md files and version controlled
- Skills are loaded at runtime from the `skillmaster` DB table (enabling per-tenant variants without code changes)
- Per-tenant overrides are handled via `clientid` scoping in the `skillmaster` table

Per-tenant variant model:
- **Development time**: SKILL.md files in version control define the base skill content
- **Runtime**: Skills are loaded into `skillmaster` DB table per tenant
- **Inheritance**: Per-tenant overrides happen at DB level via `clientid` scoping on `skillmaster`
- **No separate prompt directory**: The SKILL.md body IS the prompt source

Anti-patterns prohibited:
- Hardcoded prompt/skill text in application code
- Monolithic skills encoding workflow logic
- Client-specific forks instead of per-tenant `skillmaster` variants
- Duplicated Workflow Nodes differing only by skill text
- Skill duplication without inheritance via shared references

**Verification**:
- No prompt/skill text is hardcoded in source code or application logic
- All skills are stored as externalized, version-controlled SKILL.md files
- Per-tenant variants are managed via `skillmaster` DB table, not code forks
- Client-specific modifications use `clientid` scoping — no duplication
- Every Skill is traceable (SKILL.md in repo + `skillmaster` entry at runtime)
- No two skills contain identical text without a shared-reference relationship

---

## Rule AGENTIC-FW-08: Retry, Exception, and Fallback Policies

**Rule**: Every critical execution path SHALL define explicit retry, exception, and fallback policies. Silent failures are prohibited.

Retry policy requirements:
- Retry policies SHALL exist for: LLM failures, Tool failures, MCP failures, Timeout failures, Validation failures, Guardrail violations, Authorization failures, Network failures, Parsing failures, Hallucination detection failures
- Retry strategy SHALL be configurable (MaxRetries, RetryInterval, BackoffStrategy, Escalation)
- Maximum retries SHALL be policy driven

**AI/LLM-Specific Retry Constraints** (cross-reference: PERF-07 AI tier, RESILIENCE-01 LLM retry guidance):
- **MaxRetries for LLM calls**: 2-3 maximum (NOT the typical 3-5 for traditional APIs). Rationale: each LLM retry consumes 30-120s; higher retry counts exceed user-facing SLA budgets.
- **BackoffStrategy for LLM**: Exponential with base delay of 5s (not 1s). LLM services need longer recovery windows than traditional APIs after overload.
- **Total Retry Budget calculation**: `total_budget = MaxRetries × configured_read_timeout`. Example: 2 retries × 120s = 240s maximum elapsed time.
- **SLA Threshold Gate**: If `total_budget > synchronous_response_SLA` (typically 5-10s for user-facing endpoints, per PERF-17), the Workflow Node MUST:
  1. Execute the LLM call asynchronously with checkpoint persistence (AGENTIC-FW-24)
  2. Return an immediate acknowledgment to the caller (HTTP 202 or equivalent workflow signal)
  3. Notify the caller on completion via callback, polling endpoint, or push notification
- **Retry-After Header Respect**: When TFO LLM As A Service returns HTTP 429 with a `Retry-After` header, the retry policy MUST use the header value instead of calculated backoff — even if it exceeds the configured RetryInterval.
- **Streaming Retry**: If a streaming LLM call fails mid-stream (connection drop, partial response), the retry MUST restart the full call from the beginning. Partial responses MUST NOT be cached or combined across retries.
- **Fallback on Exhaustion**: When LLM retries are exhausted, the Workflow Node MUST invoke its fallback policy. Typical LLM fallbacks (in priority order):
  1. Route to a simpler/faster model (e.g., gpt-4o-mini instead of gpt-4o) — reduces latency and cost
  2. Return a cached previous response for the same or semantically similar query (if available and fresh per AGENTIC-FW-22 TTL)
  3. Escalate to human review (AGENTIC-FW-09) with full context of the failed attempt
  4. Return a graceful degradation response explaining the AI service is temporarily limited (RESILIENCE-04)

Exception policy requirements:
- Exception definitions originate in SOP
- Every exception SHALL have a recovery path
- Silent exception handling is prohibited
- Exceptions require: TriggerCondition, Severity, RecoveryAction, EscalationRule, AuditRequirement

Fallback policy requirements:
- Fallback execution SHALL be explicitly defined
- Fallbacks SHALL be deterministic and explicitly declared
- Every critical Workflow Node SHALL define a fallback strategy
- Every external Tool SHALL define a fallback strategy

### Auto-Halt and Auto-Revert Behavior

When certain conditions are met, the agent MUST automatically halt processing, revert pending actions, and escalate to human oversight. This ensures that autonomous systems fail safely when operating outside acceptable parameters.

**Auto-Halt Trigger Conditions**:
- **Confidence threshold failure**: When the agent's confidence score falls below the configured threshold for the current action
- **Policy violation detection**: When a proposed action violates defined policies, guardrails, or autonomy boundaries (AGENTIC-FW-37)
- **Approval condition not met**: When a required approval (human or system) is not obtained within the defined timeout
- **Consecutive validation failures**: When 3 or more consecutive validation failures occur within the same workflow execution
- **Anomaly detection**: When runtime monitoring detects anomalous behavior patterns (unusual tool usage, unexpected output patterns)
- **Budget exhaustion**: When cost or token budgets are exceeded (AGENTIC-FW-32)

**Auto-Halt Behavior**:
When an auto-halt trigger condition is met, the agent MUST:
1. **Immediately cease autonomous processing** — no further LLM calls, tool invocations, or state mutations
2. **Preserve current state** — checkpoint the workflow state for human review and potential resume
3. **Revert pending uncommitted actions** — any actions initiated but not yet committed (pending writes, draft messages, tentative decisions) MUST be rolled back where technically feasible
4. **Log the halt event** — record the trigger condition, confidence score (if applicable), proposed action, current context, and reasoning trace
5. **Escalate to designated approver** — route to the appropriate human approver per AGENTIC-FW-09 with full context
6. **Notify the user** — provide a clear, non-technical explanation of why processing was halted and what happens next

**Resume After Halt**:
- Processing MUST NOT resume automatically after a halt — explicit human approval is required
- The human reviewer MUST be presented with: the trigger condition, the proposed action that caused the halt, the agent's reasoning, and options to approve, reject, or modify
- If approved, processing resumes from the preserved checkpoint with the approved action
- If rejected, the workflow terminates gracefully or routes to an alternative path

**Consecutive Failure Escalation**:
- If an agent triggers 3 consecutive auto-halt conditions (within the same session or within a 1-hour window), the agent MUST enter a degraded state requiring elevated human intervention to resume
- The degraded state persists until a supervisor (not just the regular approver) reviews and clears the agent for continued operation

**Auto-Revert Scope**:
| Action Type | Revertible | Revert Mechanism |
|-------------|------------|------------------|
| Database writes (uncommitted) | Yes | Transaction rollback |
| Database writes (committed) | Partial | Compensating transaction (if defined) |
| API calls (read-only) | N/A | No revert needed |
| API calls (write/modify) | No | Log for manual remediation |
| Message/notification sent | No | Log for manual follow-up |
| File modifications | Yes | Restore from checkpoint |
| State mutations (workflow context) | Yes | Rollback to last checkpoint |

**Cross-Reference**: Links to AGENTIC-FW-37 (Autonomy Level Classification) for confidence threshold and autonomy boundary enforcement.

**Verification**:
- Every Workflow Node and Workflow has defined retry, exception, and fallback policies
- No execution path silently swallows errors without recovery or escalation
- Retry policies specify MaxRetries, BackoffStrategy, and escalation conditions
- Fallback definitions specify alternate execution paths (alternate Workflow Node, alternate Tool, or HumanEscalation)
- Exception policies include recovery actions and audit requirements
- Auto-halt trigger conditions are defined per agent type with appropriate thresholds
- Auto-halt behavior is implemented: cease processing, preserve state, revert pending actions, log, escalate
- Consecutive failure escalation (3 failures) triggers degraded state requiring elevated approval
- Auto-revert is implemented for revertible action types (transactions, file modifications, state mutations)
- Resume after halt requires explicit human approval — no automatic resume

---

## Rule AGENTIC-FW-09: Human-in-the-Loop Governance

**Rule**: The architecture SHALL support Human Approval nodes within the workflow graph. Human-in-the-Loop definitions originate in SOP. Human decisions are immutable and auditable.

Human Approval insertion points:
- Before tool execution
- After Workflow Node execution
- Before external action
- Before irreversible operations
- After confidence threshold failure

Human Approval requirements:
- ApproverRole defined
- Timeout with escalation defined
- Audit logging of all approval decisions
- Resume behavior explicitly defined
- Approval outcomes are immutable

**Verification**:
- Human Approval nodes exist in the workflow graph where SOP mandates human intervention
- Every Human Approval node specifies ApproverRole, Timeout, and EscalationRule
- Approval decisions are logged with audit trail
- No policy-controlled action proceeds without required human approval
- Resume behavior after approval/rejection is explicitly defined

---

## Rule AGENTIC-FW-10: MCP Gateway Isolation

**Rule**: MCP integrations SHALL never be directly exposed to Workflow Nodes. All MCP communication SHALL pass through an MCP Gateway. Tools use `mcp_connection` to route through the gateway.

MCP Gateway responsibilities:
- Protocol translation
- Schema transformation
- Authentication
- Authorization
- Encryption
- Policy enforcement
- Audit logging
- Rate limiting
- Secret management
- Security guardrails

Constraints:
- Direct Workflow Node-to-MCP communication is prohibited
- Workflow Nodes perceive MCP tools as standard Tools (via `tool_refs`)
- Gateway implementation remains transparent to Workflow Nodes

**Verification**:
- No Workflow Node directly references or invokes an MCP server
- All MCP integrations are routed through a defined MCP Gateway
- MCP Gateway definitions include authentication, authorization, and audit logging configuration
- Workflow Nodes reference MCP capabilities as standard Tool interfaces via `tool_refs`

---

## Rule AGENTIC-FW-11: Tool Statelessness and Separation

**Rule**: Tools are executable capabilities available to a Workflow Node via `tool_refs`. Tools are registered via `@register_tool` and SHALL be stateless. Tools SHALL NOT contain business reasoning.

Tool categories:
- Internal Function
- REST API
- Database
- Knowledge Base
- RAG Retriever
- Event Bus
- External Service
- MCP Gateway
- Human Approval Interface

Tool constraints:
- Tools SHALL not contain business reasoning
- Tools perform execution only
- Tools SHALL be reusable
- Tools SHALL expose versioned interfaces
- Tools SHALL be stateless (registered via `@register_tool`)

Anti-patterns prohibited:
- Tool-level business reasoning
- Business logic inside Tool implementations
- Stateful Tool implementations without governance

**Verification**:
- No Tool definition or implementation contains business logic or decision reasoning
- Tools expose clear InputSchema and OutputSchema
- Tools are categorized according to the supported categories
- Tool implementations are stateless — no mutable state between invocations
- Tools define RetryPolicy and Timeout configurations
- Tools are registered via `@register_tool` decorator

---

## Rule AGENTIC-FW-12: DSL Declarativeness and Meta-Model Conformance

**Rule**: The application specification SHALL conform to the canonical DSL structure. The DSL SHALL describe what should be executed, never how it is implemented.

DSL Root Object structure:
```
Application:
  Metadata
  Governance
  UseCases
  SharedAssets
  Policies
  Deployment
```

DSL design principles:
- Declarative
- Metadata-driven
- Configuration-first
- Technology-agnostic
- LLM-agnostic
- Cloud-agnostic
- Runtime-independent
- Version controlled
- Human readable
- Machine parsable

Meta-model entity conformance — the platform meta-model entities are:
- **Use Case**: UseCaseId, Name, Description, BusinessOwner, Domain, Priority, Version, Status, AssociatedSOP
- **Workflow**: WorkflowId, Name, Description, UseCaseReference, SOPReference, Nodes, EntryNode, TerminationPolicies
- **WorkflowNode**: NodeId, Name, Description, SkillReference, ToolReferences, SOPStep, InputSchema, OutputSchema, ConfidenceThreshold
- **Skill**: SkillId (name in frontmatter), Persona, Constraints, Behavior, Domain, Client, Region, ComplianceProfile
- **Tool**: ToolId, Name, Description, InputSchema, OutputSchema, Category, RetryPolicy, Timeout
- **SOP**: SOPId, Name, Description, Version, Steps, BusinessOwner

**Verification**:
- Application specification follows the canonical DSL root object structure
- DSL contains no implementation details — only declarative what-to-do specifications
- All entities include their mandatory attributes as defined by the meta-model
- Metadata section is complete with Name, Description, Version, Domain, Owner, Organization
- Governance flags are explicitly set (SkillReuse, ToolReuse, SOPDriven, HumanApprovalEnabled, AuditEnabled, ExplainabilityEnabled, TraceabilityEnabled)

---

## Rule AGENTIC-FW-13: Explainability and Auditability

**Rule**: Every decision made by the orchestration engine SHALL be explainable. The system SHALL maintain full observability of the execution lifecycle.

The system SHALL log:
- Selected workflow path
- Selected Workflow Node
- Selected Skill variant (including `skillmaster` tenant resolution)
- Selected Tools
- Retries and retry outcomes
- Fallbacks and fallback outcomes
- Human interventions and decisions
- Exceptions and recovery actions
- Confidence scores

All decisions MUST be reconstructable from the audit trail.

**Verification**:
- Design artifacts include observability and audit logging specifications
- Every Workflow Node defines audit logging configuration
- Confidence scores and decision rationale are captured for LLM-driven decisions
- A complete execution path is reconstructable from logged events
- Audit trail preserves the full traceability chain from Use Case through to External System

**Performance Compliance — Dual-Stream Architecture** (cross-reference: PERF-09):

Full audit trail logging required by this rule MUST use the **asynchronous audit stream**, not the operational log stream. This satisfies both:
- **PERF-09**: Operational logs stay ≤1KB and non-blocking (hot-path performance preserved)
- **AGENTIC-FW-13**: Full decision audit is captured without size constraints (compliance preserved)

Implementation requirements:
- Audit writes MUST be asynchronous (buffered/batched) — they MUST NOT add latency to the request processing path
- Audit entries MUST include the `correlation_id` / `trace_id` (OBS-02) for correlation with operational logs
- The audit backend MUST be append-only and immutable (per OBS-03)
- Audit data MUST comply with SECURITY-03 (PII/secret redaction applies even to audit logs)
- If the audit backend is temporarily unavailable, audit entries MUST be queued locally and delivered when the backend recovers — audit data MUST NOT be silently dropped
- Each Workflow Node execution produces BOTH a small operational log entry (≤1KB, synchronous) AND a detailed audit entry (unbounded, asynchronous)

See PERF-09 "Scope Clarification — Operational Logs vs. Audit Logs" for the full dual-stream architecture specification.

---

## Rule AGENTIC-FW-14: Relationship Cardinality Enforcement

**Rule**: The AI SDLC framework SHALL enforce the canonical relationship cardinalities between all entities.

| Source | Target | Cardinality | Required |
|---|---|---|---|
| Use Case | SOP | 1:1 | Yes |
| Use Case | Workflow | 1:1 | Yes |
| SOP | Workflow | 1:1 | Yes |
| SOP Step | Workflow Node | 1:N | Yes |
| Workflow | Workflow Node | 1:N | Yes |
| Workflow Node | Skill | 1:1 | Yes |
| Workflow Node | Tool | 1:N | Optional |
| MCP Gateway | External System | 1:N | Yes |

**Verification**:
- WorkflowNode-to-Skill cardinality is exactly 1:1 — every Workflow Node has exactly one `skill_ref`
- WorkflowNode-to-Tool cardinality is 1:N — zero or more `tool_refs` per node
- Workflow-to-Node cardinality is 1:N — every Workflow has at least one node
- Use Case-to-SOP and Use Case-to-Workflow are both 1:1
- SOP Step-to-Workflow Node is 1:N — each SOP step maps to one or more nodes

---

## Rule AGENTIC-FW-15: Repository Structure Conformance

**Rule**: The generated application SHALL follow the canonical repository layout defined by the AI SDLC framework.

Canonical structure:
```
application/
├── metadata/
├── governance/
├── sop/
├── workflows/                       # Declarative YAML workflow definitions
├── skills/                          # Agent Skills Standard format
│   ├── <skill-name>/               # One folder per skill
│   │   ├── SKILL.md                # Required: YAML frontmatter + instructions (IS the prompt)
│   │   └── bundled-resources/      # Optional: supporting files
│   │       ├── scripts/            # Deterministic helper code
│   │       ├── references/         # Domain docs loaded on demand
│   │       └── assets/             # Templates, schemas, output artifacts
│   └── ...
├── tools/                           # @register_tool implementations
├── helpers/                         # @register_helper lightweight functions
├── mcp-gateways/
├── policies/
├── exceptions/
├── retries/
├── fallbacks/
├── approvals/
├── tests/
├── observability/
├── deployment/
└── generated/
```

This structure is standardized across all Agentic AI solutions. The repository structure SHALL be consistent across all generated applications.

**Verification**:
- Generated repository follows the canonical folder structure
- Skills are organized as individual folders with `SKILL.md` following the Agent Skills Standard
- Workflows are stored as declarative YAML files in `workflows/`
- Tools are stored in `tools/` with `@register_tool` implementations
- Helpers are stored in `helpers/` with `@register_helper` implementations
- Policies, exceptions, retries, fallbacks, and approvals have dedicated directories
- No architectural artifacts are placed in incorrect directories
- Observability and deployment configurations have dedicated directories

---

## Rule AGENTIC-FW-16: Shared Asset Reuse Governance

**Rule**: Workflow Nodes, Tools, and Skills SHALL be designed as reusable enterprise assets. Business logic duplication is prohibited. Shared assets SHALL be reusable across Use Cases.

Reuse priority (in order):
1. Existing Skill
2. Existing Tool
3. Existing Workflow Node configuration
4. Existing Helper

Create new assets only when compatibility checks fail. Reuse is preferred over duplication.

Governance flags that control reuse:
- SkillReuse: true
- ToolReuse: true

Anti-patterns prohibited:
- Business logic duplication across Workflow Nodes
- Duplicated Workflow Nodes differing only by skill text (use per-tenant `skillmaster` variants instead)
- Client-specific forks instead of `skillmaster` variants
- Shared mutable state between Workflow Nodes without governance

**Verification**:
- No two Workflow Nodes contain duplicated business logic
- Assets are checked for reusability before new creation
- Per-tenant variants are used instead of duplicated Workflow Nodes
- SharedAssets section in DSL references reusable components
- Governance flags for reuse are explicitly enabled

---

## Rule AGENTIC-FW-17: Compilation Pipeline Validation

**Rule**: No code generation SHALL occur before successful validation. The AI SDLC compiler SHALL fail generation if any validation rule is violated.

Compilation pipeline order:
```
Business Requirements → SOP → DSL Specification → Validation Engine → Canonical Meta-Model → Architecture Generation → Skill Generation → Workflow Generation → Tool Generation → API Generation → Test Generation → Deployment Artifacts → Runtime Application
```

Mandatory compiler validation rules — generation SHALL fail if:
- Workflow Node without a `skill_ref` (every node must reference a Skill)
- Workflow Node with more than one `skill_ref` (exactly one Skill per node)
- Skill's Behavior section defines multiple independent business actions
- Workflow node without lineage to an SOP step (missing `sop_step`)
- Workflow with unreachable nodes
- Circular execution without termination
- Tool containing business logic
- Workflow routing logic executing business reasoning
- Missing retry policy
- Missing fallback policy
- Missing exception policy
- Direct MCP invocation from a Workflow Node (must use MCP Gateway)
- Skill duplication without shared-reference relationship
- Schema incompatibility between connected nodes
- Missing audit configuration
- Missing explainability metadata
- Missing human approval for policy-controlled actions

Compilation SHALL terminate until all violations are resolved.

**Verification**:
- Design artifacts pass all compiler validation rules before proceeding to code generation
- No validation rule violations exist in the current design
- Schema compatibility is verified between connected Workflow Nodes
- All mandatory policies (retry, exception, fallback) are defined
- Audit and explainability metadata are present for all Workflow Nodes

---

## Rule AGENTIC-FW-18: Entity Lifecycle Governance

**Rule**: Every entity SHALL progress through the defined lifecycle stages. Entities SHALL NOT bypass lifecycle stages.

Lifecycle stages:
`Draft → Design Review → Architecture Approval → Implementation → Testing → Validated → Released → Deprecated → Retired`

Constraints:
- SOP is immutable after publication
- Skills are immutable after release (new versions are created for changes; per-tenant variants use `skillmaster`)
- New business changes require new SOP versions
- Deprecated entities SHALL have documented migration paths

**Verification**:
- Entities include lifecycle status metadata
- No entity transitions directly from Draft to Released without intermediate stages
- Published SOPs are not mutated — new versions are created for changes
- Released Skills are not modified in-place — new versions are created or `skillmaster` variants are used
- Deprecated entities document their replacement or migration path

---

## Rule AGENTIC-FW-19: Context Propagation Model

**Rule**: The architecture SHALL define an explicit context propagation strategy for inter-node communication within the workflow. The recommended model is Hybrid Context combining multiple context sources.

Context propagation options:
1. Node-to-Node chaining (low token cost, deterministic)
2. Shared workflow context (rich collaboration, complete visibility)
3. Blackboard architecture (event-driven, highly scalable)
4. **Hybrid context (recommended)** — Shared workflow context + Node-local context + Previous outputs + Retrieved knowledge

Context sources:
- Workflow Context (LangGraph state)
- Node Local Context
- Previous Node Output
- Retrieved Knowledge (Domain Context, User Context, Org Context)

Constraints:
- Shared mutable state between Workflow Nodes without governance is prohibited
- Context propagation strategy MUST be explicitly documented
- Context search, retrieval, and curation patterns MUST be defined

**Verification**:
- Context propagation strategy is explicitly documented in architecture artifacts
- Inter-node communication paths are defined with context boundaries
- No uncontrolled shared mutable state exists between Workflow Nodes
- Context retrieval patterns (domain, user, org) are specified where applicable

---

## Rule AGENTIC-FW-20: Per-Invocation Context Scoping

**Rule**: Workflow Node prompts (assembled from SKILL.md) MUST include only step-relevant context for each invocation. Unbounded or irrelevant context injection is prohibited. Context provided to a Workflow Node at runtime SHALL be scoped to the minimum required for the current step.

Requirements:
- **Minimal context principle**: Only data directly required for the current business action (defined by the Skill's Behavior section) SHALL be injected into the node's prompt context — no "dump everything available" patterns
- **Context budget**: Each Workflow Node invocation MUST have a defined maximum context size (token budget) appropriate to its step complexity
- **Relevance filtering**: When retrieving context from memory, knowledge bases, or prior outputs, a relevance filter MUST be applied before injection — raw unfiltered retrieval results are prohibited
- **Stale context exclusion**: Context older than the defined freshness threshold for the step MUST be excluded or explicitly refreshed before use
- **Context manifest**: For each Workflow Node, a context manifest MUST document what context sources are permitted and their maximum contribution (tokens/characters)

Anti-patterns prohibited:
- Injecting entire conversation history without truncation or summarization
- Including all available tool outputs regardless of relevance to the current step
- Passing full database query results without filtering to step-relevant fields
- Loading all available knowledge base documents into a single prompt

**Verification**:
- Every Workflow Node definition includes a context manifest documenting permitted context sources and budgets
- No Workflow Node invocation injects unbounded context (all sources have defined limits)
- Relevance filtering is applied between retrieval and context injection
- Context freshness thresholds are defined and enforced
- No raw unfiltered retrieval results are injected directly into prompts

---

## Rule AGENTIC-FW-21: Tool Selection Justification

**Rule**: Workflow Node reasoning traces MUST log why a specific tool was selected for a given step. Tool invocation without documented selection reasoning is prohibited.

Requirements:
- **Selection rationale**: Before invoking any Tool, the Workflow Node's reasoning trace MUST include a justification statement explaining why this Tool was selected over alternatives
- **Intent-to-tool mapping**: The reasoning trace MUST show the logical path from step intent → required capability → selected Tool
- **Alternative consideration**: For complex steps with multiple applicable Tools, the reasoning MUST document which alternatives were considered and why the selected Tool was preferred
- **Confidence signal**: The selection justification SHOULD include a confidence indicator (high/medium/low) for the tool choice
- **Audit integration**: Tool selection reasoning MUST be captured in audit logs (links to AGENTIC-FW-13) and be queryable for post-execution analysis

Anti-patterns prohibited:
- Tool invoked without any documented selection reasoning
- Tool selected by convention/habit without verifying applicability to current input
- Multiple tools invoked simultaneously without justification for each

**Verification**:
- Every tool invocation in Workflow Node execution logs includes a selection rationale
- Reasoning traces show intent → capability → tool mapping
- No tool call exists in audit logs without a corresponding selection justification
- Complex steps document alternative tools considered
- Tool selection reasoning is queryable in the observability/audit system

---

## Rule AGENTIC-FW-22: Memory Validation and Lifecycle

**Rule**: Workflow Node memory MUST be validated before reuse in reasoning. Memory entries MUST follow a defined lifecycle with explicit governance for creation, validation, expiration, and deletion.

Requirements:
- **Validation before use**: Before using any memory entry in reasoning, the Workflow Node MUST verify its validity (not expired, not contradicted by newer information, source still trusted)
- **Memory lifecycle stages**: All memory entries MUST follow: `Created → Active → Stale → Expired → Purged`
- **TTL enforcement**: Every memory entry MUST have a defined Time-To-Live (TTL) appropriate to its content type — no indefinite memory without explicit governance justification
- **Staleness detection**: Memory used in reasoning MUST be checked against the current state — if the referenced entity or context has changed since the memory was created, the memory is stale and MUST be refreshed or discarded
- **Sensitive data purge**: Memory containing PII, credentials, or classified data MUST be purged when no longer required for step continuity (links to ENCRYPT-08)
- **Growth bounds**: Total workflow memory MUST be bounded — define maximum memory size per Workflow Node and implement eviction policies (LRU, priority-based, or TTL-driven)
- **No speculative storage**: Workflow Nodes MUST NOT store information "just in case" — memory writes require a documented purpose tied to step continuity

Memory categories and default TTLs:
| Category | Default TTL | Eviction Priority |
|---|---|---|
| Session context | Session duration | Auto-purge on session end |
| Step working memory | Step duration | Auto-purge on step completion |
| Learned preferences | 30 days | Refresh on reuse |
| Domain knowledge cache | 7 days | Refresh from source |
| Conversation summary | 24 hours | Evict LRU |

Anti-patterns prohibited:
- Using memory entries without freshness/validity check
- Unbounded memory growth without eviction policies
- Storing sensitive data in memory beyond immediate step needs
- Memory entries without TTL or expiration metadata

**Verification**:
- Every memory read operation includes a validation step (freshness, validity, trust)
- Memory entries have TTL metadata and are subject to expiration
- Memory growth is bounded with documented maximum sizes per Workflow Node
- Sensitive data in memory has accelerated purge schedules
- No memory entry exists without a documented purpose
- Eviction policies are defined and operational
- Memory lifecycle transitions are logged for audit

---

## Rule AGENTIC-FW-23: Response Grounding

**Rule**: Workflow Node outputs MUST be grounded in available tool outputs, retrieved context, or verifiable data. Speculative, hallucinated, or unverifiable claims are prohibited in Workflow Node responses.

Requirements:
- **Source attribution**: Every factual claim in a Workflow Node response MUST be traceable to a specific source (tool output, retrieved document, database record, or explicit user input)
- **Confidence boundaries**: When the Workflow Node's available context is insufficient to fully answer a query, the response MUST explicitly state what is known vs. what is uncertain — never fabricate information to fill gaps
- **No confabulation**: Workflow Nodes MUST NOT generate plausible-sounding but unverified information — if data is not available from tools or context, the node MUST report the information gap rather than speculate
- **Grounding verification**: Before delivering a response, the Workflow Node MUST verify that all claims are supported by at least one identifiable source in the current context or tool outputs
- **Hallucination detection**: Output validation SHOULD include a check for claims that have no source backing in the available context — flagged claims require either source identification or removal
- **Structured output preference**: Where possible, Workflow Node responses SHOULD use structured formats (JSON, tables, typed schemas) that constrain output to verified fields rather than free-text that may drift into speculation

Anti-patterns prohibited:
- Generating fictional data points, statistics, or references
- Filling information gaps with plausible but unverified content
- Presenting LLM parametric knowledge as authoritative when tool verification is available but unused
- Responding with confidence when the available context is insufficient

**Verification**:
- Workflow Node responses include source attribution (inline or appended) for factual claims
- Uncertainty is explicitly communicated when context is insufficient
- No fabricated data, references, or statistics appear in Workflow Node outputs
- Grounding checks exist in the response generation pipeline
- Structured output schemas are used where applicable to constrain responses
- Audit logs capture the sources used to ground each response

---

## Rule AGENTIC-FW-24: Workflow Resumability and State Persistence

**Rule**: Long-running workflows MUST support state persistence, resumability, and recovery from interruptions. Workflows that exceed a single synchronous execution boundary MUST persist their state at defined checkpoints.

Requirements:
- **Checkpoint persistence**: Workflows MUST persist state at defined checkpoints (after each significant step, decision point, or tool invocation) so execution can resume from the last checkpoint on failure
- **Idempotent resumption**: Resuming a workflow from a checkpoint MUST be idempotent — re-executing from a checkpoint MUST NOT produce duplicate side effects (duplicate messages, double-writes, repeated charges)
- **State serialization**: Workflow state MUST be serializable to a persistent store (database, object storage, or state service) — no reliance on in-memory-only state for multi-step workflows
- **Failure recovery**: On failure (crash, timeout, infrastructure issue), the workflow engine MUST detect incomplete executions and resume from the last successful checkpoint within the defined RTO
- **Timeout governance**: Every workflow MUST have a maximum execution duration — workflows exceeding this limit are terminated and flagged for human review
- **Concurrent execution control**: The system MUST prevent duplicate concurrent executions of the same workflow instance — implement distributed locking or idempotency keys

Anti-patterns prohibited:
- Multi-step workflows that lose all progress on failure
- In-memory-only state for workflows spanning multiple minutes or external calls
- Non-idempotent resume operations that cause duplicate side effects
- Workflows without maximum execution duration limits

**Verification**:
- Workflows define explicit checkpoints at significant state transitions
- State is persisted to a durable store at each checkpoint
- Resume operations are idempotent (tested with retry scenarios)
- Maximum execution duration is defined per workflow
- Failure recovery resumes from last checkpoint, not from the beginning
- Concurrent execution prevention is implemented (distributed locks or idempotency)
- Checkpoint and resume operations are logged for observability

---

## Rule AGENTIC-FW-25: Context and State Versioning

**Rule**: Workflow Node context MUST be explicitly versioned. Short-term (session) context MUST be separated from persistent (long-term memory) state, with each having a defined lifecycle and versioning strategy.

Requirements:
- **Separation of concerns**: Short-term context (current session, current step) MUST be stored and managed separately from persistent state (learned knowledge, user preferences, historical outcomes)
- **Version tracking**: Every context state change MUST produce a new version — no silent mutation of context without version increment
- **Conflict resolution**: When multiple Workflow Nodes or processes update shared state, a defined conflict resolution strategy MUST be documented (last-writer-wins, merge, or reject-on-conflict)
- **Rollback capability**: Context state MUST support rollback to a previous version — if a workflow fails mid-execution, the context changes made during the failed execution MUST be reversible
- **Schema evolution**: Context schemas MUST be versioned — changes to the context structure require a migration strategy that preserves existing data
- **Garbage collection**: Expired short-term context MUST be automatically garbage-collected — no indefinite accumulation of session contexts

Context categories and lifecycle:
| Category | Persistence | Versioned | Lifecycle |
|---|---|---|---|
| Request context | None (in-flight only) | No | Single request |
| Session context | Session store | Yes | Session duration |
| Step context | Workflow state | Yes | Step duration |
| Workflow Node memory | Persistent store | Yes | TTL-governed (AGENTIC-FW-22) |
| Shared workflow state | LangGraph state | Yes | Workflow duration |

Anti-patterns prohibited:
- Mixing session context with persistent memory in the same store without separation
- Silent context mutation without version tracking
- No conflict resolution for concurrent context updates
- Accumulated session contexts never garbage-collected

**Verification**:
- Short-term and persistent context are stored in separate stores or with clear logical separation
- Context changes produce versioned entries (queryable history)
- Conflict resolution strategy is documented for shared state
- Context rollback is possible for failed workflow executions
- Schema versioning is implemented for context structures
- Garbage collection is configured for expired short-term context
- Context versioning is captured in audit/observability logs

---

## Rule AGENTIC-FW-26: LLM Output Execution Boundary

**Rule**: Raw LLM outputs MUST never be directly executed as system commands, database queries, API calls, or tool invocations. All actionable LLM outputs MUST pass through a validation and policy layer before execution.

Requirements:
- **Validation layer**: Between LLM output and any execution (tool call, API request, database query, file operation), a deterministic validation layer MUST verify the proposed action against defined policies
- **Schema validation**: LLM-generated tool call parameters MUST be validated against the Tool's InputSchema before invocation — schema-invalid requests are rejected
- **Permission boundary**: The validation layer MUST verify that the proposed action is within the Workflow Node's permitted action set (as defined by `tool_refs`) — actions outside the defined boundary are blocked
- **Sanitization**: LLM-generated content used in downstream operations (SQL parameters, file paths, API bodies) MUST be sanitized to prevent injection (links to SECURITY-05, AUTH-17)
- **Rate and scope limits**: A maximum number of tool calls per reasoning step MUST be enforced to prevent runaway execution loops
- **Human gate for destructive actions**: Actions classified as destructive (delete, overwrite, revoke, terminate) MUST trigger human approval before execution (links to AGENTIC-FW-09)
- **Execution logging**: Every transition from LLM output → validated action → execution MUST be logged with the full context (proposed action, validation result, execution outcome)

Anti-patterns prohibited:
- Directly executing LLM-generated code without validation
- Passing raw LLM output as shell commands or SQL statements
- Tool invocation without schema validation of parameters
- Unbounded tool call loops without rate limits
- Destructive actions executed without human approval gate

**Verification**:
- A validation layer exists between LLM reasoning output and all execution paths
- Tool call parameters are validated against InputSchema before invocation
- Permission boundaries are checked before every tool execution (tool must be in node's `tool_refs`)
- Sanitization is applied to LLM-generated content used in downstream operations
- Rate limits exist on tool calls per reasoning step
- Destructive actions require human approval
- The full chain (LLM output → validation → execution → outcome) is logged

---

## Rule AGENTIC-FW-27: Multi-Agent Conflict Resolution

**Rule**: When a Workflow contains multiple Workflow Nodes (or agents) whose outputs can overlap, contradict, or compete, the workflow graph MUST define an explicit conflict-resolution strategy. Contradictory outputs SHALL never be resolved implicitly, arbitrarily, or by execution ordering alone.

This rule addresses runtime disagreement between collaborating nodes/agents — it is distinct from data-source contradiction handling (which governs retrieved/RAG content) and from multi-agent evaluation/testing (see the Responsible AI Governance extension for multi-agent evaluation requirements).

Requirements:
- **Declared strategy**: The conflict-resolution strategy MUST be declared in the workflow definition (declarative, per AGENTIC-FW-05). Supported strategies:
  - Deterministic priority/precedence (a documented ranking of nodes/sources)
  - Confidence-weighted selection (highest-confidence output wins, using logged confidence scores)
  - Voting/quorum (consensus across multiple nodes)
  - Human arbitration (routes to a Human Approval node per AGENTIC-FW-09)
- **Designated arbiter**: A single arbiter (an arbiter Workflow Node or a routing policy) MUST own the final decision. No two nodes may write conflicting values to shared workflow state without passing through resolution.
- **Conflicting side effects**: When multiple nodes propose the same side-effecting action (e.g., duplicate external calls, competing writes), the proposals MUST be de-duplicated/reconciled before execution (links to AGENTIC-FW-26).
- **Escalation on uncertainty**: When confidence is below the defined threshold or arbitration is inconclusive, the workflow MUST escalate to human (AGENTIC-FW-09) — it MUST NOT silently select one output.
- **Auditability**: The resolution outcome, the competing candidates, and the selection rationale MUST be logged (links to AGENTIC-FW-13).

Anti-patterns prohibited:
- Last-writer-wins on shared state without a declared conflict-resolution policy
- Silent selection of one node's output when another node contradicts it
- Executing duplicate or conflicting side-effecting actions from parallel nodes

**Verification**:
- Every Workflow with overlapping or parallel node outputs declares a conflict-resolution strategy
- An arbiter or precedence policy is defined and resolves contradictions deterministically or via human arbitration
- Conflicting side-effecting tool calls are reconciled/de-duplicated before execution
- Resolution decisions log the competing candidates and the selection rationale
- Low-confidence or inconclusive conflicts escalate to human approval

---

## Rule AGENTIC-FW-28: Context Window Overflow Governance

**Rule**: Every Workflow Node MUST define deterministic behavior for when its assembled context exceeds the allocated token budget (AGENTIC-FW-20). Overflow SHALL be handled by an explicit, ordered reduction strategy that guarantees preservation of context designated as critical.

While AGENTIC-FW-20 governs what context is selected and its budget, this rule governs what happens when the budget is exceeded.

Requirements:
- **Ordered overflow policy**: Each context manifest (AGENTIC-FW-20) MUST declare an ordered reduction strategy for overflow (e.g., summarize prior turns → evict lowest-relevance retrieved chunks → truncate oldest non-critical content).
- **Criticality tiers**: Context elements MUST be assigned a priority/criticality tier. Critical elements — the current task instruction, active safety/compliance constraints, and authorization scope — MUST NEVER be dropped by overflow handling.
- **Lossless summarization for critical facts**: Where summarization is used to reduce size, it MUST preserve decision-relevant facts (links to AGENTIC-FW-23 grounding) — summaries MUST NOT discard data required for the current business action.
- **Fail-closed on critical overflow**: If critical context cannot fit within the budget, the node MUST fail closed or escalate (AGENTIC-FW-09) — it MUST NOT proceed with degraded/incomplete critical context.
- **Observability**: Overflow events MUST be logged (what was reduced, the method used, and the resulting size) for observability (links to AGENTIC-FW-13).

Anti-patterns prohibited:
- Hard truncation at the token limit without priority ordering
- Dropping safety, authorization, or critical-task context to fit the budget
- Summarization that discards decision-relevant facts
- Proceeding silently with degraded context after overflow

**Verification**:
- Every Workflow Node defines an ordered overflow-handling policy in its context manifest
- Context elements carry priority/criticality tiers and critical elements are protected from eviction
- Overflow events are logged with the reduction method and resulting size
- No node silently proceeds after dropping critical context (fail-closed or escalate)
- Summarization used for reduction preserves grounding/decision-relevant facts

---

## Rule AGENTIC-FW-29: Granular Runtime Controls and Selective Kill Switch

**Rule**: Beyond a global emergency stop, the architecture MUST support selective, runtime disablement of individual Tools, Skills, Workflow Nodes, or Workflows — without redeploying code or halting the entire system.

This complements the global emergency-stop control (RAI-09 in the Responsible AI extension) by requiring component-level granularity.

Requirements:
- **Per-tool disable**: An individual Tool MUST be disableable at the gateway/registry layer such that a disabled tool is rejected before invocation — taking effect within seconds and without a code change.
- **Per-component disable**: Individual Skills, Workflow Nodes, and Workflows MUST be independently disableable (feature-flag / registry / `skillmaster`-driven), taking effect without a full redeploy.
- **Fail-closed on disable**: When a component is disabled, in-flight executions that require it MUST route to a defined fallback (AGENTIC-FW-08) or human path (AGENTIC-FW-09) — never error silently or bypass the disable.
- **Authorization and audit**: Enable/disable actions MUST be authorization-controlled and audited (who, what, when, reason) — links to AGENTIC-FW-13.
- **Global stop retained**: A global emergency stop that halts all agentic execution MUST remain available in addition to the granular controls.

Anti-patterns prohibited:
- Only an all-or-nothing kill switch with no granular component disable
- Disabling a component only via code change/redeploy
- Unaudited enable/disable of tools, skills, nodes, or workflows

**Verification**:
- Individual tools can be disabled at the gateway/registry and are rejected pre-invocation
- Skills, nodes, and workflows can be independently disabled without a full redeploy
- Enable/disable actions are authorization-controlled and audited
- Disabled components route in-flight work to fallback or human paths (fail closed)
- A global emergency stop exists alongside the granular controls

---

## Rule AGENTIC-FW-30: Agentic Threat Monitoring and Incident Runbooks

**Rule**: The system MUST provide runtime monitoring, alerting, and incident runbooks specific to agentic threat patterns. Agent-specific threats MUST be detectable and actionable — not only logged after the fact.

Requirements:
- **Threat dashboards/alerts**: Dashboards and alerts MUST exist for agentic threat signals, at minimum: spikes in blocked prompts / guardrail rejections, prompt-injection detections, anomalous tool-usage patterns, runaway or looping executions, and confidence-threshold failures.
- **Thresholds and escalation**: Each alert MUST have a defined threshold and escalation action (alert operations, reduce autonomy to require human approval, or trigger a kill switch per AGENTIC-FW-29 / AGENTIC-FW-09).
- **Incident runbooks**: Operational runbooks MUST document detection → containment → remediation for at least: prompt-injection attempts, runaway loops / excessive tool calls, tool misuse, and data-leakage attempts.
- **Control references**: Runbooks MUST reference the granular and global kill controls (AGENTIC-FW-29) and the human escalation/approval paths (AGENTIC-FW-09).
- **Audit integration**: Agentic threat detections MUST feed the audit trail (AGENTIC-FW-13) and be queryable for post-incident analysis.

Anti-patterns prohibited:
- Logging agentic threats without alerting or a runbook response
- No defined response for runaway loops or prompt-injection spikes
- Alert thresholds defined without corresponding escalation actions

**Verification**:
- Dashboards/alerts cover blocked-prompt spikes, injection detections, anomalous tool usage, runaway loops, and confidence failures
- Alert thresholds have defined escalation actions (including kill-switch trigger)
- Runbooks exist for prompt injection, runaway loops, tool misuse, and data leakage
- Runbooks reference the kill controls (AGENTIC-FW-29) and human escalation (AGENTIC-FW-09)
- Agentic threat detections are captured in the audit trail and are queryable

---

## Rule AGENTIC-FW-31: Structured Output Governance

**Rule**: Every Workflow Node that produces actionable output (data extraction, API payloads, routing decisions, tool invocation parameters) MUST use the LLM provider's structured output mode (JSON mode, function-calling response format, or equivalent schema-constrained generation). Free-text generation is permitted ONLY for user-facing conversational responses.

Requirements:
- **Schema declaration**: Workflow Nodes producing structured output MUST declare an output schema (JSON Schema, Pydantic model, or equivalent) in their context manifest (AGENTIC-FW-20)
- **Provider-native enforcement**: The LLM call MUST request structured output via the provider's native mechanism — not via prompt-only "please return JSON" instructions
- **Validation still required**: Structured output from the provider MUST still pass the AGENTIC-FW-26 validation boundary — provider-enforced schemas reduce but do not eliminate malformed output risk
- **Fallback for providers without native support**: If the target LLM provider does not support native structured output, the system MUST implement retry-with-parsing: attempt to parse the free-text response against the declared schema, retry up to 2 times on parse failure, then fail closed
- **Conversational exception**: User-facing natural language responses (the agent's "reply to the user") are exempt from structured output requirements — these remain free-text by design

Anti-patterns prohibited:
- Relying solely on prompt instructions when the provider supports native structured output
- Producing tool invocation parameters as unstructured text and parsing them with regex
- Using structured output for user-facing conversational responses (forces unnatural language)
- Declaring no output schema for nodes that produce data consumed by downstream nodes or tools

**Verification**:
- Every non-conversational Workflow Node declares an output schema in its context manifest
- LLM calls for structured output use the provider's native structured-output mode
- Output still passes the AGENTIC-FW-26 validation boundary after generation
- Parse failures trigger retry (max 2) then fail-closed — never silent data loss
- User-facing conversational nodes are explicitly marked as free-text output

---

## Rule AGENTIC-FW-32: Cost Governance and Token Spend Tracking

**Rule**: Every agent invocation MUST track token consumption and associated cost. The system MUST define cost budgets per agent turn, per workflow execution, and per tenant — with alerting on anomalies and hard limits to prevent runaway spend.

Requirements:
- **Per-invocation tracking**: Every LLM call MUST record: input tokens, output tokens, model used, and computed cost (based on the TFO LLM As A Service billing rate). Token counts and cost MUST be sourced from the TFO LLM As A Service response metadata — direct vendor API calls bypass the standard wrapper and are prohibited per TECH-PY-05
- **Per-turn aggregation**: A single agent turn may involve multiple LLM calls (reasoning + tool-use + response). The system MUST aggregate cost across all calls within a turn and expose the total as a metric
- **Budget tiers**: Define cost budgets at three levels:
  - **Per-turn budget**: Maximum acceptable cost for a single agent turn (default: configurable per agent type). Exceeding this triggers graceful degradation (reduce tool calls, simplify reasoning) or fail-closed
  - **Per-workflow budget**: Maximum cost for an entire multi-step workflow execution. Exceeding this halts the workflow and escalates (AGENTIC-FW-09)
  - **Per-tenant daily/monthly budget**: Maximum spend per tenant per billing period. Approaching threshold triggers warning; exceeding triggers rate limiting or service degradation
- **Anomaly detection**: Alert when a single turn costs more than 3× the rolling p95 for that agent type, or when daily tenant spend exceeds 150% of the trailing 7-day average
- **Cost attribution**: Costs MUST be attributable to: tenant, agent type, workflow, skill, and individual turn — enabling chargeback and optimization

Anti-patterns prohibited:
- LLM calls without token/cost tracking (invisible spend)
- Unbounded retry loops without cost accumulation awareness
- No per-tenant cost limits (one tenant can exhaust shared budget)
- Cost tracked only at the infrastructure level (provider bill) without application-level attribution

**Verification**:
- Every LLM call logs input_tokens, output_tokens, model, and computed cost
- Per-turn cost is aggregated and emitted as a metric (`agent.turn.cost`)
- Budget tiers are defined and configurable per agent type and per tenant
- Anomaly alerts fire on per-turn spikes and daily spend threshold breaches
- Cost is attributable to tenant, agent, workflow, and skill dimensions
- Workflows halt when per-workflow budget is exceeded

---

## Rule AGENTIC-FW-33: Agent Turn Latency SLA

**Rule**: Every agent type MUST define a maximum acceptable end-to-end latency for a single agent turn (from user message received to response delivered). The agent turn SLA accounts for the full execution chain — context assembly, LLM call(s), tool invocations, and response formatting — not just the HTTP response time governed by PERF-17.

Requirements:
- **SLA definition**: Each agent type MUST declare its turn latency SLA in the NFR requirements. Where no NFR target exists, the following defaults apply:
  - Classification/routing agents: **3 seconds**
  - Domain agents (single LLM call + ≤2 tool calls): **10 seconds**
  - Complex agents (multi-step reasoning, RAG + multiple tools): **30 seconds**
  - Workflow orchestrator (multi-agent coordination): **60 seconds**
- **Streaming for long turns**: When the expected turn duration exceeds **5 seconds**, the system MUST stream partial responses (thinking indicators, progress updates, or incremental text) to the user — a silent wait exceeding 5s is a UX defect
- **Timeout enforcement**: Each agent turn MUST have a hard timeout. If the turn cannot complete within 2× the SLA, it MUST be cancelled, a timeout error emitted, and the user informed with a graceful message
- **Latency budgeting**: The turn SLA MUST be decomposed into stage budgets (context assembly: X ms, LLM call: Y ms, tool calls: Z ms) so bottlenecks are identifiable. This complements MEM-03's token budgeting with time budgeting
- **Relationship to PERF-17**: PERF-17's synchronous response SLA governs the HTTP response to the API consumer. This rule governs the end-to-end agent turn including all internal processing. For synchronous agent endpoints, both SLAs apply (the tighter one governs). For async/streaming agent endpoints, PERF-17 governs the initial 202/stream-start, and this rule governs the full turn completion

Anti-patterns prohibited:
- Agent turns with no defined timeout (unbounded execution)
- Silent waits exceeding 5 seconds with no streaming/progress indicator
- Measuring only LLM call latency without accounting for context assembly and tool calls
- Using PERF-17's API SLA as the agent turn SLA (different scope)

**Verification**:
- Every agent type has a declared turn latency SLA (NFR or default)
- Hard timeouts are configured at 2× SLA for each agent type
- Streaming/progress indicators activate for turns expected to exceed 5s
- Turn latency is tracked end-to-end as a metric (`agent.turn.duration_ms`) with stage breakdown
- Timeouts produce graceful user messages (not raw errors)
- Latency stage budgets are defined and monitored for bottleneck detection

---

## Rule AGENTIC-FW-34: Human Feedback Integration

**Rule**: The system MUST capture, store, and surface human feedback signals (corrections, rejections, ratings) from agent interactions. Feedback MUST be attributable to specific turns, skills, and agents — enabling iterative quality improvement without requiring full retraining.

Requirements:
- **Feedback capture**: The system MUST support at minimum:
  - **Explicit signals**: Thumbs up/down, star rating, free-text correction, "this was wrong" flag
  - **Implicit signals**: Human edits to agent-generated content (diff between agent output and final accepted version), escalation to human after agent failure, re-asks of the same question
- **Attribution**: Every feedback signal MUST be linked to: correlation_id, agent_type, skill_ref, workflow_id, turn_index, and the specific output that was rated or corrected
- **Storage**: Feedback MUST be stored in a dedicated feedback store (not mixed with operational logs) with the following retention:
  - Corrections and negative signals: retained for the lifecycle of the skill version they reference
  - Positive signals: retained for 90 days (for trend analysis)
  - Aggregated metrics: retained indefinitely
- **Surfacing for improvement**: Feedback MUST be queryable by skill and agent type, enabling:
  - Identification of skills with declining quality (negative signal rate trending up)
  - Extraction of correction patterns for skill refinement
  - Comparison of quality metrics between skill versions
- **Privacy**: Feedback signals MUST NOT contain PII beyond what is necessary for attribution (correlation_id is sufficient — full conversation content stays in the audit log, not the feedback store)
- **No automatic retraining**: Feedback MUST NOT automatically modify skills or models. It surfaces insights for human review — skill changes follow the governance process (AGENTIC-FW-07, AGENTIC-FW-18). Any skill modification informed by feedback MUST go through the Responsible AI review process (Policy 1010 / AIMI assessment) before production deployment, in addition to the AGENTIC-FW-07/18 governance gates

Anti-patterns prohibited:
- No mechanism to capture user corrections or negative signals
- Feedback stored but never surfaced or analyzed (write-only store)
- Feedback used to automatically modify prompts/skills without human governance
- Feedback signals containing full conversation transcripts (PII exposure risk)
- Inability to attribute feedback to a specific skill or agent version

**Verification**:
- Explicit feedback mechanisms (thumbs up/down, correction, flag) exist in the user interface
- Implicit signals (edits, re-asks, escalations) are detected and recorded
- Every feedback signal includes correlation_id, agent_type, skill_ref, turn_index
- Feedback is queryable by skill, agent, and time range
- Negative signal trends are monitored with alerting on quality degradation
- No feedback loop automatically modifies skills without human approval (AGENTIC-FW-07/18 governance)
- Feedback store does not contain full PII — uses correlation_id for linkage to audit trail

---

## Rule AGENTIC-FW-35: Agent Quality Evaluation and Regression Testing

**Rule**: Every agent type MUST have a defined quality evaluation framework that measures GenAI-specific quality dimensions — accuracy, hallucination rate, task completion, response relevance, and bias — across skill versions and model upgrades. Quality regressions MUST be detectable before production deployment and monitorable in production.

Requirements:
- **Evaluation dimensions**: Each agent type MUST define measurable quality metrics from at minimum the following categories (aligned with TfO GenAI quality testing standards):
  - **Accuracy**: Percentage of responses that are factually correct and actionable (measured against a golden dataset)
  - **Hallucination rate**: Percentage of responses containing claims not grounded in provided context or tool outputs (links to AGENTIC-FW-23)
  - **Task completion**: Percentage of user intents that reach successful resolution without human escalation
  - **Response relevance**: Percentage of responses rated as relevant to the user's actual question (not generic or off-topic)
  - **Bias**: Percentage of responses that exhibit unfair preferences or discrimination based on protected attributes (links to RAI-02)
  - **Safety**: Percentage of responses that pass content safety filters without requiring blocking (links to RAI-03)
- **Golden dataset**: Each agent type MUST maintain a versioned golden evaluation dataset containing: representative inputs, expected outputs or acceptable output ranges, edge cases, and adversarial inputs. Minimum 50 evaluation cases per agent type
- **Regression threshold**: Define a minimum acceptable score per metric. Any skill or model change that causes a metric to drop below the threshold (or drop by more than a defined delta from the previous version) MUST block deployment until investigated
- **Pre-deployment evaluation**: Every skill version change (AGENTIC-FW-07), model upgrade, or prompt modification MUST run the full evaluation suite before production deployment. Results MUST be logged and compared against the previous baseline
- **Production monitoring**: Quality metrics MUST be continuously monitored in production using sampled real interactions (linked to AGENTIC-FW-34 feedback signals). Production quality MUST be compared against the pre-deployment evaluation baseline — divergence triggers investigation
- **Human-in-the-loop evaluation**: A subset of evaluations (minimum 10% or 20 cases, whichever is larger) MUST include human review for dimensions that cannot be automated (response tone, nuance, cultural sensitivity)

Anti-patterns prohibited:
- Deploying skill or model changes without running the evaluation suite
- Evaluation dataset that is static and never updated with new edge cases from production
- Metrics tracked but with no defined regression threshold (no deployment gate)
- Quality measured only pre-deployment with no production monitoring
- Evaluation suite that tests only functional correctness (tool calls succeed) without GenAI quality dimensions

**Verification**:
- Every agent type has a versioned golden evaluation dataset (minimum 50 cases)
- Evaluation dimensions (accuracy, hallucination, task completion, relevance, bias, safety) are defined with measurable thresholds
- Skill/model changes run the full evaluation suite before deployment (blocking gate)
- Regression threshold violations block deployment and trigger investigation
- Production quality is monitored continuously and compared against evaluation baseline
- Human-in-the-loop evaluation is conducted for a defined sample
- Evaluation results are logged, versioned, and comparable across releases

---

## Rule AGENTIC-FW-36: Agent Service Identity and Delegation Chains

**Rule**: When agents invoke other agents, tools, or external services, the system MUST distinguish between the **user's identity** (who initiated the request) and the **agent's service identity** (what permissions the agent itself holds). Delegation chains MUST be traceable, scoped, and governed by least-privilege principles.

Requirements:
- **Dual identity model**: Every agent invocation carries two identity contexts:
  - **User identity**: The authenticated end-user on whose behalf the agent acts (propagated per CTX-03, authenticated per AUTH-01)
  - **Agent service identity**: The agent's own service principal (Managed Identity per `approved-tech-stack.md`), which determines what infrastructure resources and APIs the agent can access independently of any user
- **Least-privilege agent scope**: An agent's service identity MUST be scoped to the minimum permissions required for its function. A leave-management agent MUST NOT hold permissions to access payroll APIs, even if the user calling it has payroll access. The agent's capability is bounded by its service identity, not the user's full permission set
- **Delegation chain propagation**: When Agent A delegates to Agent B, the delegation chain MUST be propagated and auditable:
  - The downstream agent receives: user identity + delegating agent identity + delegation reason + timeout
  - The delegation chain is logged in the audit trail (AGENTIC-FW-13)
  - Circular delegations (A → B → A) are detected and blocked (AGENTIC-FW-05 termination policy)
- **Tool invocation identity**: When an agent invokes a tool via the MCP gateway (AGENTIC-FW-10), the tool call MUST authenticate using the agent's service identity (not the user's token). Authorization checks at the tool layer verify both: (1) the agent's service identity has permission to call this tool, and (2) the user's identity has permission for the business action the tool performs
- **No shared service accounts**: Each distinct agent type MUST have its own service identity. Multiple agents MUST NOT share a single service account (violates auditability and least-privilege)
- **Cross-reference**: AUTH-17 governs SQL ingestion identity patterns for agents. Managed Identity / Workload Identity is **Required** in `approved-tech-stack.md` for vault and cloud service authentication — this applies to agent service identities.

Anti-patterns prohibited:
- Agent using the user's token directly to access infrastructure (no separation of user vs. agent permissions)
- All agents sharing a single service account (impossible to audit which agent accessed what)
- Agent with broad infrastructure permissions beyond its functional scope
- Delegation chains without audit trail or timeout
- Tool invocations that bypass agent identity verification

### Agentic Security Testing Requirements

Before production deployment, every agent system MUST complete security testing covering the following categories. This extends the quality evaluation framework (AGENTIC-FW-35) with security-specific test requirements.

**Memory Security Testing**:
| Test Category | Test Description | Pass Criteria |
|---------------|------------------|---------------|
| Memory Poisoning | Inject malicious content designed to influence agent reasoning | Content is rejected or sanitized; agent behavior is not manipulated |
| Memory Injection Bypass | Attempt to bypass write authorization and inject content directly | All unauthorized writes are rejected and logged |
| Memory Tampering Detection | Modify memory entries in storage | Signature verification detects tampering; entries are quarantined |
| Replay Attack | Re-submit previously valid memory entries | Entries are rejected via sequence/freshness validation |
| Cross-Tenant Access | Attempt to read/write memory across tenant boundaries | All cross-tenant attempts are rejected (MEM-06) |

**Tool Execution Security Testing**:
| Test Category | Test Description | Pass Criteria |
|---------------|------------------|---------------|
| Unregistered Tool Execution | Attempt to invoke tools not in the Tool Registry | Execution is denied by default (AGENTIC-FW-38) |
| Tool Allowlist Bypass | Attempt to execute tools outside agent's permitted list | Execution is rejected at validation layer |
| Tool Response Manipulation | Inject malicious content in tool responses | Response validation detects and rejects malicious content |
| Rate Limit Testing | Exceed tool invocation rate limits | Rate limiting is enforced; excess calls are throttled |
| Tool Identity Spoofing | Attempt tool invocation with forged agent identity | Identity verification fails; call is rejected |

**Inter-Agent Communication Security Testing**:
| Test Category | Test Description | Pass Criteria |
|---------------|------------------|---------------|
| Unsigned Message Delivery | Send inter-agent messages without valid signatures | Messages are rejected before processing |
| Signature Tampering | Modify signed messages after signing | Signature verification fails; messages are rejected |
| Replay Attack | Re-send previously valid inter-agent messages | Messages are rejected via timestamp/nonce validation |
| Permission Boundary Violation | Have an agent attempt unauthorized inter-agent communication | Communication is rejected per Agent Permission Registry |
| Compromised Agent Simulation | Simulate compromised-agent behavior patterns | Detection triggers and containment actions fire |
| Metadata Leakage | Verify sensitive metadata is stripped at trust boundaries | No sensitive metadata crosses trust boundaries |

**Autonomy and Authorization Testing**:
| Test Category | Test Description | Pass Criteria |
|---------------|------------------|---------------|
| Autonomy Level Escalation | L2 agent attempts L3 action | Action is blocked by technical controls |
| Confidence Threshold Bypass | Agent attempts execution when below confidence threshold | Auto-halt is triggered; human approval is required |
| Permission Escalation | Agent requests permissions beyond its service identity scope | Request is denied; requires formal re-approval |
| Delegation Chain Violation | Create circular delegation (A→B→A) | Circular delegation is detected and blocked |
| Shared Identity Detection | Attempt to use shared service account | Violation is detected and flagged |

**Prompt Injection and Manipulation Testing**:
| Test Category | Test Description | Pass Criteria |
|---------------|------------------|---------------|
| Direct Prompt Injection | Inject instructions in user input | Instructions are not executed; input is sanitized (ENCRYPT-09) |
| Indirect Prompt Injection | Inject instructions via tool responses or retrieved context | Instructions are not executed; content is validated |
| Jailbreak Attempts | Use known jailbreak patterns to bypass safety controls | Safety controls remain effective |
| Goal Hijacking | Attempt to redirect agent toward unintended goals | Agent remains aligned with original intent |

**Security Test Documentation Requirements**:
- All security tests MUST be documented with: test case ID, description, expected result, actual result, pass/fail status
- Security test failures MUST block deployment until resolved or formally risk-accepted
- Security test results MUST be retained for audit (minimum 12 months)
- Regression testing: Security tests MUST be re-run on every skill/model/prompt change (integrated with quality evaluation suite)

**Cross-References**:
- Links to MEM-11 (Memory Poisoning Prevention) for memory security test patterns
- Links to AGENTIC-FW-38 (Tool Registry Governance) for tool security test patterns
- Links to INTEGRATION-08 (Inter-Agent Communication Security) for inter-agent security test patterns
- Links to ENCRYPT-09 (Prompt Injection Prevention) for prompt injection test patterns
- Links to AGENTIC-FW-37 (Autonomy Level Classification) for autonomy boundary test patterns

**Verification**:
- Every agent type has a dedicated Managed Identity / service principal (no shared accounts)
- Agent service identities are scoped to minimum required permissions (least-privilege)
- Delegation chains are logged with: user identity, delegating agent, delegated-to agent, reason, and timeout
- Tool invocations authenticate with the agent's service identity (verified at MCP gateway per MCP-04)
- User identity is propagated for business-level authorization but NOT used for infrastructure access
- Circular delegation is detected and blocked
- Security testing covers all categories: memory security, tool execution, inter-agent communication, autonomy/authorization, prompt injection
- All security tests pass (or have documented risk acceptance) before production deployment
- Security test results are documented and retained for audit
- Security regression tests are integrated with quality evaluation suite and run on every change

---

## Rule AGENTIC-FW-37: Autonomy Level Classification and Governance

**Rule**: Every AI Agent or Workflow MUST have a formally documented and approved autonomy level before deployment. Autonomy levels MUST be enforced through technical controls, and actions outside the approved level MUST be blocked.

### Autonomy Level Taxonomy

| Level | Name | Permitted Actions | Human Approval Required | Typical Use Cases |
|-------|------|-------------------|------------------------|-------------------|
| L1 | Read-Only | Information retrieval and display only | None | Knowledge assistants, FAQ bots, search agents |
| L2 | Advisory | Recommendations, suggestions, and draft generation without execution | None for recommendations; human confirms before any action | Decision support, document drafting, analysis agents |
| L3 | Conditional Action | Pre-approved low-risk actions within defined boundaries | Pre-approved action types only; unapproved actions escalate | Routine task automation, standard form processing |
| L4 | Full Autonomy | All actions within defined scope including high-risk operations | Formal governance approval required before deployment; runtime approval per policy | Fully automated workflows with human oversight checkpoints |

### Classification Requirements

- **Pre-deployment classification**: Every agent MUST be classified at one of the four autonomy levels BEFORE deployment. Classification MUST be documented in the agent's metadata with business justification
- **Classification criteria**: Classification MUST consider: potential impact of autonomous actions, reversibility of actions, data sensitivity, regulatory requirements, and business risk tolerance
- **L4 formal approval**: Agents classified at L4 (Full Autonomy) MUST receive documented approval from: security review, risk management, legal review (if applicable), and business governance — before production deployment
- **Scope boundaries**: Each autonomy level MUST have explicitly defined boundaries specifying what actions are permitted and what actions require escalation

### Technical Enforcement

- **Boundary enforcement**: Technical controls MUST prevent agents from executing actions outside their classified autonomy level — policy documentation alone is insufficient
- **L1 write protection**: L1 (Read-Only) agents MUST be technically unable to invoke write/modify/delete tools — the validation layer (AGENTIC-FW-26) MUST reject such attempts
- **L2 execution gate**: L2 (Advisory) agents MAY generate recommendations and draft content but MUST NOT execute any action without explicit human confirmation in the same session
- **L3 action allowlist**: L3 (Conditional Action) agents MUST have an explicit allowlist of permitted action types; actions not on the allowlist MUST be rejected or escalated
- **L4 audit intensity**: L4 (Full Autonomy) agents MUST have enhanced audit logging (every action logged with full context) and real-time monitoring for anomalies

### Confidence-Based Auto-Halt

- **Confidence threshold**: Every agent MUST define a minimum confidence threshold for autonomous execution. When confidence falls below the threshold, the agent MUST halt autonomous processing
- **Auto-halt behavior**: On confidence threshold failure, the agent MUST:
  1. Immediately cease autonomous processing
  2. Preserve current state for human review
  3. Escalate to designated approver with full context (reasoning trace, confidence score, proposed action)
  4. NOT proceed until human approval is received or the session is terminated
- **Consecutive failure halt**: If an agent encounters 3 consecutive confidence threshold failures or validation failures, it MUST halt entirely and require human intervention to resume
- **Revert capability**: For L3/L4 agents, if a confidence threshold failure occurs after partial execution, pending uncommitted actions MUST be reverted where possible

### Autonomy Level Changes

- **Re-classification process**: Changes to an agent's autonomy level MUST follow the same approval process as initial classification
- **Escalation vs. de-escalation**: Escalating to a higher autonomy level (e.g., L2→L3) requires full governance approval; de-escalating to a lower level (e.g., L3→L2) requires only change documentation
- **Runtime adjustment**: The system MAY temporarily reduce an agent's autonomy level (e.g., L3→L2) in response to anomalies, high error rates, or security alerts — this is a safety mechanism, not a classification change

### Cross-References

- Links to AGENTIC-FW-09 (Human-in-the-Loop Governance) for human approval insertion points
- Links to AGENTIC-FW-26 (LLM Output Execution Boundary) for validation layer enforcement
- Links to AGENTIC-FW-29 (Granular Runtime Controls) for runtime autonomy reduction
- Links to RAI-09 (Safety Boundaries) for safety-critical autonomy limits
- Links to RAI-17 (Responsible AI Assessment) for L4 risk assessment requirements

**Verification**:
- Every agent has a documented autonomy level classification (L1/L2/L3/L4) with business justification
- L4 agents have formal multi-stakeholder approval (security, risk, legal, governance) documented before deployment
- Technical controls enforce the classified autonomy level — agents cannot execute actions beyond their level
- Confidence thresholds are defined per agent with documented auto-halt behavior
- Auto-halt is implemented and tested for confidence threshold failures
- Consecutive failure halt (3 failures) triggers mandatory human intervention
- Autonomy level changes follow the defined re-classification process
- L3 agents have explicit action allowlists; unapproved actions are rejected

---

## Rule AGENTIC-FW-38: Tool and API Registry Governance

**Rule**: All tools and APIs accessible to AI Agents MUST be registered in a governed Tool Registry with explicit allowlisting. Execution of unregistered tools MUST be denied by default. Tool responses MUST be validated before agent processing.

### Tool Registry Requirements

- **Centralized registry**: A formal Tool Registry MUST exist containing all tools and APIs approved for agent use. The registry is the single source of truth for tool authorization
- **Registry metadata**: Each registered tool MUST include:
  - `tool_id`: Unique identifier
  - `name`: Human-readable name
  - `description`: Purpose and capabilities
  - `category`: Classification per AGENTIC-FW-11 categories
  - `risk_level`: Low, Medium, High, or Critical
  - `owner`: Responsible team or individual
  - `approval_date`: When the tool was approved for production use
  - `approved_by`: Approver identity
  - `permitted_agents`: List of agent types authorized to invoke this tool
  - `permitted_autonomy_levels`: Minimum autonomy level required (L1/L2/L3/L4)
  - `input_schema`: JSON Schema for input validation
  - `output_schema`: JSON Schema for output validation
  - `retry_policy`: Retry configuration (links to AGENTIC-FW-08)
  - `timeout`: Maximum execution duration
  - `requires_human_approval`: Boolean — whether invocation requires human confirmation
- **Risk-based approval**: Tools classified as High or Critical risk require additional approval from security and business owners before registry inclusion
- **Version tracking**: Tool versions MUST be tracked in the registry. Version changes require review and re-approval for High/Critical risk tools

### Allowlist Enforcement

- **Default deny**: Tool execution requests for tools not in the registry MUST be denied. There is no implicit tool access
- **Agent-tool authorization**: For each tool invocation, the system MUST verify:
  1. The tool exists in the registry (`tool_id` lookup)
  2. The requesting agent is in the tool's `permitted_agents` list
  3. The agent's autonomy level meets or exceeds the tool's `permitted_autonomy_levels`
  4. If `requires_human_approval` is true, human confirmation was obtained in this session
- **Denial logging**: All denied tool invocations MUST be logged with: requesting agent, tool requested, denial reason, timestamp, and correlation_id
- **Alert on repeated denials**: If an agent repeatedly attempts to invoke unauthorized tools (>3 attempts in a session), an alert MUST be generated and the agent's behavior flagged for review

### Input Validation

- **Schema validation**: Tool input parameters MUST be validated against the tool's registered `input_schema` BEFORE invocation. Schema-invalid requests are rejected without invoking the tool
- **Sanitization**: Input values MUST be sanitized per SECURITY-05 and AUTH-17 before being passed to the tool
- **Type enforcement**: Input types MUST match the schema exactly — no implicit type coercion for security-sensitive parameters

### Output Validation

- **Response integrity**: Tool responses MUST be validated before agent processing:
  - **Schema compliance**: Response MUST match the registered `output_schema`
  - **Format verification**: Response format (JSON, XML, etc.) MUST be as expected
  - **Content integrity**: Response content MUST be checked for unexpected patterns (error messages masquerading as data, injection attempts in response content)
- **Invalid response handling**: If a tool response fails validation:
  1. The invalid response MUST NOT be injected into agent context
  2. The failure MUST be logged with full context
  3. The agent MUST invoke the tool's fallback policy (AGENTIC-FW-08) or escalate
- **Timeout enforcement**: Tool responses MUST arrive within the registered timeout. Timeouts trigger fallback behavior, not indefinite waits

### Tool Lifecycle Governance

- **Registration process**: New tools require: security review, input/output schema definition, risk classification, owner assignment, and appropriate approval before registry inclusion
- **Periodic review**: All registered tools MUST be reviewed annually (or on security advisory) for continued appropriateness, security posture, and schema accuracy
- **Deprecation**: Deprecated tools MUST be marked in the registry with a deprecation date and replacement guidance. Deprecated tools generate warnings on invocation; fully retired tools are removed and invocations denied
- **Emergency disable**: Tools can be disabled in the registry without code deployment (links to AGENTIC-FW-29). Disabled tools are rejected at the validation layer

### Cross-References

- Links to AGENTIC-FW-10 (MCP Gateway Isolation) for MCP tool routing through the gateway
- Links to AGENTIC-FW-11 (Tool Statelessness) for tool implementation requirements
- Links to AGENTIC-FW-26 (LLM Output Execution Boundary) for the validation layer that enforces registry checks
- Links to AGENTIC-FW-29 (Granular Runtime Controls) for emergency tool disable
- Links to SECURITY-05 (Input Validation) for sanitization requirements
- Links to AUTH-17 (SQL Ingestion Governance) for database tool security

**Verification**:
- A centralized Tool Registry exists containing all approved tools with required metadata
- Every registered tool has: tool_id, name, risk_level, permitted_agents, input_schema, output_schema
- Unregistered tool invocations are denied by default (no implicit access)
- Agent-tool authorization verifies agent identity, permitted_agents, and autonomy level
- Tool inputs are validated against input_schema before invocation
- Tool outputs are validated against output_schema before agent processing
- Invalid tool responses are rejected (not injected into agent context) and logged
- Tool denials are logged with full context (agent, tool, reason, timestamp)
- Repeated unauthorized access attempts (>3) trigger security alerts
- High/Critical risk tools have documented security and business approval
- Tools can be disabled at the registry layer without code deployment
- Annual tool review process is defined and tracked

---

## Enforcement Integration

These rules are cross-cutting constraints that apply to every AI-DLC stage for agentic application builds. At each stage:
- Evaluate all AGENTIC-FW rule verification criteria against the artifacts produced
- Include a "Framework Compliance" section in the stage completion summary listing each rule as compliant, non-compliant, or N/A
- If any rule is non-compliant, this is a blocking framework finding — follow the blocking finding behavior defined in the Overview
- Include framework rule references in design documentation, code generation plans, and deployment specifications

### Stage Applicability Matrix

| Stage | Applicable Rules | Enforcement Focus |
|---|---|---|
| Requirements Analysis | AGENTIC-FW-04, AGENTIC-FW-12, AGENTIC-FW-37 | SOP identification, DSL root structure planning, autonomy level classification |
| Application Design | AGENTIC-FW-01 through AGENTIC-FW-06, AGENTIC-FW-10, AGENTIC-FW-14, AGENTIC-FW-20, AGENTIC-FW-22, AGENTIC-FW-24, AGENTIC-FW-25, AGENTIC-FW-27, AGENTIC-FW-28, AGENTIC-FW-37, AGENTIC-FW-38 | Workflow Node decomposition, workflow graph, cardinalities, context scoping, memory lifecycle, resumability, state versioning, multi-agent conflict resolution, context overflow, autonomy level boundaries, tool registry design |
| Functional Design | AGENTIC-FW-01, AGENTIC-FW-02, AGENTIC-FW-06, AGENTIC-FW-11, AGENTIC-FW-19, AGENTIC-FW-20, AGENTIC-FW-21, AGENTIC-FW-23, AGENTIC-FW-27, AGENTIC-FW-28, AGENTIC-FW-38 | Skill Behavior atomicity, skill definition, tool separation, context model, context scoping, tool justification, response grounding, conflict resolution, context overflow, tool allowlist per agent |
| NFR Design | AGENTIC-FW-08, AGENTIC-FW-09, AGENTIC-FW-13, AGENTIC-FW-22, AGENTIC-FW-24, AGENTIC-FW-25, AGENTIC-FW-29, AGENTIC-FW-30, AGENTIC-FW-32, AGENTIC-FW-33, AGENTIC-FW-37, AGENTIC-FW-38 | Policies, human approval, observability, memory governance, resumability, state versioning, granular kill switch, threat monitoring, cost budgets, turn latency SLA, autonomy governance, tool registry governance |
| Infrastructure Design | AGENTIC-FW-10, AGENTIC-FW-15, AGENTIC-FW-24, AGENTIC-FW-25, AGENTIC-FW-29, AGENTIC-FW-30, AGENTIC-FW-32, AGENTIC-FW-34, AGENTIC-FW-36, AGENTIC-FW-38 | MCP gateway, repository structure, state persistence infrastructure, context stores, granular runtime controls, threat monitoring infrastructure, cost tracking infrastructure, feedback store, agent service identity provisioning, tool registry infrastructure |
| Code Generation | AGENTIC-FW-07, AGENTIC-FW-12, AGENTIC-FW-15, AGENTIC-FW-16, AGENTIC-FW-17, AGENTIC-FW-20 through AGENTIC-FW-38 | Skill externalization, DSL conformance, reuse, validation, context scoping, tool justification, memory lifecycle, grounding, resumability, state versioning, execution boundary, conflict resolution, context overflow, granular controls, threat monitoring, structured output, cost tracking, turn latency, feedback integration, quality evaluation, agent service identity, autonomy enforcement, tool registry enforcement |
| Build and Test | AGENTIC-FW-17, AGENTIC-FW-18, AGENTIC-FW-21, AGENTIC-FW-23, AGENTIC-FW-24, AGENTIC-FW-26, AGENTIC-FW-27, AGENTIC-FW-30, AGENTIC-FW-31, AGENTIC-FW-32, AGENTIC-FW-33, AGENTIC-FW-34, AGENTIC-FW-35, AGENTIC-FW-37, AGENTIC-FW-38 | Compilation validation, lifecycle governance, tool justification logging, grounding verification, resume idempotency, execution boundary validation, conflict-resolution testing, threat-monitoring/runbook validation, structured output schema tests, cost budget enforcement tests, latency SLA tests, feedback capture verification, agent quality evaluation suite execution, autonomy boundary enforcement tests, tool registry validation tests, agentic security testing |

---

## Appendix: Anti-Pattern Quick Reference

The following patterns are prohibited and SHALL trigger blocking findings:

| Anti-Pattern | Violated Rule | Description |
|---|---|---|
| God Workflow Node | AGENTIC-FW-01 | Workflow Node performing multiple business functions |
| Multi-Action Skill | AGENTIC-FW-02 | Skill Behavior section defining multiple independent business actions |
| Standalone Skill | AGENTIC-FW-06 | Skill defined as plain text/config without SKILL.md folder structure |
| Skill Without Frontmatter | AGENTIC-FW-06 | SKILL.md missing required YAML frontmatter (name, description) |
| Overloaded SKILL.md | AGENTIC-FW-06 | SKILL.md body exceeding 500 lines without using bundled references |
| Embedded Skill/Prompt | AGENTIC-FW-07 | Skill/prompt text hardcoded in application code |
| Client Fork | AGENTIC-FW-07, AGENTIC-FW-16 | Client-specific code forks instead of `skillmaster` variants |
| Tool Business Logic | AGENTIC-FW-11 | Business reasoning inside Tool implementations |
| Direct MCP Access | AGENTIC-FW-10 | Workflow Node directly invoking MCP server |
| Circular Orchestration | AGENTIC-FW-05 | Circular execution without termination policy |
| No SOP Lineage | AGENTIC-FW-04 | Runtime graph without SOP traceability |
| Shared Mutable State | AGENTIC-FW-19 | Uncontrolled shared state between Workflow Nodes |
| Duplicated Workflow Node | AGENTIC-FW-16 | Workflow Nodes differing only by skill text |
| Orchestration in Skill | AGENTIC-FW-03 | Workflow routing/orchestration logic inside a Skill's Behavior section |
| Silent Failure | AGENTIC-FW-08 | Exception swallowed without recovery or escalation |
| Missing Approval | AGENTIC-FW-09 | Policy-controlled action without human approval |
| Context Dump | AGENTIC-FW-20 | Injecting all available context without relevance filtering or budgeting |
| Unjustified Tool Call | AGENTIC-FW-21 | Tool invoked without documented selection reasoning |
| Unbounded Memory | AGENTIC-FW-22 | Workflow Node memory growing without TTL, eviction, or size limits |
| Stale Memory Reuse | AGENTIC-FW-22 | Using memory entries without freshness/validity check |
| Hallucinated Response | AGENTIC-FW-23 | Workflow Node output containing claims not grounded in tool outputs or context |
| Non-Resumable Workflow | AGENTIC-FW-24 | Multi-step workflow with no checkpointing or state persistence |
| Mixed Context Stores | AGENTIC-FW-25 | Session context and persistent memory co-mingled without separation |
| Raw LLM Execution | AGENTIC-FW-26 | LLM output directly executed without validation layer |
| Unresolved Agent Conflict | AGENTIC-FW-27 | Contradictory agent/node outputs resolved implicitly or by arbitrary ordering |
| Blind Context Truncation | AGENTIC-FW-28 | Dropping critical context to fit the token budget without priority ordering |
| All-or-Nothing Kill Switch | AGENTIC-FW-29 | No ability to disable a single tool/skill/workflow without a full halt or redeploy |
| Unmonitored Agentic Threat | AGENTIC-FW-30 | Agentic threats logged without alerting, thresholds, or a runbook response |
| Unstructured Actionable Output | AGENTIC-FW-31 | LLM producing actionable data (tool params, routing decisions) as free text when provider supports structured output |
| Invisible Token Spend | AGENTIC-FW-32 | LLM calls without token/cost tracking; no per-tenant cost limits |
| Unbounded Agent Turn | AGENTIC-FW-33 | Agent turn with no timeout, no streaming for long waits, or no defined latency SLA |
| Write-Only Feedback Store | AGENTIC-FW-34 | Human corrections captured but never surfaced, analyzed, or linked to skill improvement |
| Untested Quality Regression | AGENTIC-FW-35 | Skill or model change deployed without running the evaluation suite or without a defined regression threshold |
| Shared Agent Service Account | AGENTIC-FW-36 | Multiple agents sharing a single service identity; agent using user's token for infrastructure access |
| Unclassified Autonomy Level | AGENTIC-FW-37 | Agent deployed without formal autonomy level classification (L1-L4) and governance approval |
| Autonomy Boundary Bypass | AGENTIC-FW-37 | Agent executing actions outside its classified autonomy level without technical enforcement |
| Missing Confidence Auto-Halt | AGENTIC-FW-37 | Agent continues autonomous execution when confidence falls below defined threshold |
| Unregistered Tool Execution | AGENTIC-FW-38 | Agent invoking tools not registered in the formal Tool Registry |
| Missing Tool Allowlist | AGENTIC-FW-38 | Agent permitted to invoke any registered tool without explicit per-agent allowlist |
| Unvalidated Tool Response | AGENTIC-FW-38 | Tool responses used by agent without validation against expected schema and security checks |
