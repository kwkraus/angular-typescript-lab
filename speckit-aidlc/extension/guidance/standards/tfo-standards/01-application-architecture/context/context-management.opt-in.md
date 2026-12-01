# Context Management — Opt-In

**Extension**: Context Management (Agent Execution Context Architecture)

**Enforcement**: MANDATORY for multi-agent, multi-channel conversational systems. Can be partial for single-agent or single-channel applications.

---

## What This Extension Covers

Context Management defines how runtime execution context is assembled, propagated, transformed, and governed across agents, channels, and workflow transitions. Context is distinct from Memory — it is the **assembled, ready-to-use information package** provided to an agent at invocation time.

**Key Concerns**:
- Context assembly pipeline (what context an agent receives)
- Context propagation across agent boundaries (Super Agent → Agent → Tool)
- Cross-channel context continuity (same user, different channel)
- Context transformation between workflow steps
- Context immutability and versioning during execution
- Context security and data minimization (least-privilege context)
- Context schema validation
- Intent transition context preservation

---

## Distinction: Memory vs. Context

| Aspect | Memory | Context |
|--------|--------|---------|
| **What** | Stored information across time | Assembled information for a specific invocation |
| **When** | Persisted across sessions | Constructed per agent call |
| **Scope** | Broad — entire conversation history | Narrow — only what this agent needs now |
| **Lifecycle** | Long-lived (minutes to months) | Short-lived (single invocation) |
| **Source** | Memory stores (Redis, PostgreSQL, Vector) | Assembled FROM memory + request + state |
| **Governance** | Retention, GC, TTL | Schema validation, least-privilege, propagation |
| **Extension** | `memory/memory-management.md` | `context/context-management.md` (THIS) |

---

## Opt-In Questions

### Question CTX-01: Context Architecture Depth (MANDATORY)

```markdown
## Question: Context Architecture
What level of context management does this project require?

A) Full — multi-layer context assembly, cross-agent propagation, cross-channel continuity, intent transitions, schema validation (production multi-agent, multi-channel)
B) Standard — context assembly pipeline with schema validation, single-channel propagation (standard conversational app)
C) Minimal — basic request context passed to agents, no formal propagation rules (single-agent or prototype)

[Answer]:
```

**Impact**:

| Rule | Full | Standard | Minimal |
|------|:----:|:--------:|:-------:|
| CTX-01 (Context Assembly Pipeline) | ✓ | ✓ | ✓ |
| CTX-02 (Context Schema Validation) | ✓ | ✓ | Partial |
| CTX-03 (Context Propagation Rules) | ✓ | ✓ | ✗ |
| CTX-04 (Cross-Channel Context Continuity) | ✓ | ✗ | ✗ |
| CTX-05 (Context Data Minimization) | ✓ | ✓ | Partial |
| CTX-06 (Intent Transition Context) | ✓ | ✗ | ✗ |
| CTX-07 (Context Immutability) | ✓ | ✓ | ✗ |
| CTX-08 (Context Enrichment Pipeline) | ✓ | Partial | ✗ |
| CTX-09 (Context Observability) | ✓ | Partial | ✗ |
| CTX-10 (Context Failure Handling) | ✓ | ✓ | ✗ |
| CTX-11 (Context-to-Prompt Serialization) | ✓ | ✓ | ✗ |
| CTX-12 (Prompt-Level Context Caching) | Recommended | Optional | ✗ |
| CTX-13 (Multi-Modal Context Support) | If CTX-04 = Yes | If CTX-04 = Yes | ✗ |

---

### Question CTX-02: Channel Context Strategy (MANDATORY if multi-channel)

```markdown
## Question: Cross-Channel Context
How should context be handled when users switch between channels mid-conversation?

A) Full continuity — seamless context transfer, user resumes exactly where they left off on any channel
B) Partial continuity — core context (identity, case state) transfers, but conversation history restarts per channel
C) Channel-isolated — each channel maintains independent context, no cross-channel transfer
D) Not applicable — single-channel application

[Answer]:
```

**Impact**:
- A → Full context serialization/deserialization across channels, channel-agnostic context store
- B → Core context schema defined, channel-specific history remains local
- C → No cross-channel context infrastructure needed
- D → CTX-04 (Cross-Channel Context) marked N/A

---

### Question CTX-04: Multi-Modal Context (MANDATORY if agents process non-text input)

```markdown
## Question: Multi-Modal Context Support
Will your agents process non-text input (images, audio, documents, or structured data files)?

A) Yes — agents receive and process images, documents, or audio as part of their context (enable CTX-13)
B) No — all agent input is text-only; no multi-modal content enters the context pipeline
X) Other (please describe after [Answer]: tag below)

[Answer]:
```

**Impact**:
- A → CTX-13 (Multi-Modal Context Support) is MANDATORY; schemas must include content_type discriminator, budget accounting for non-text payloads, PII redaction per ENCRYPT-01
- B → CTX-13 marked N/A; no multi-modal schema fields required

---

### Question CTX-03: Context Propagation Depth (MANDATORY unless CTX-01 = C)

```markdown
## Question: Context Propagation
How deep should context propagate in the agent execution chain?

A) Full chain — Context flows: Request → Super Agent → Agent → Tool → Response (with transformation at each boundary)
B) Agent-level — Context assembled for each agent independently (no propagation from Super Agent state)
C) Request-level — Flat context provided at request entry, no intermediate propagation

[Answer]:
```

**Impact**:
- A → Context transformation rules at each boundary, propagation contracts defined
- B → Each agent assembles its own context from stores (independent assembly)
- C → Single context object passed through, no transformation logic

---

## Rules Enforced Summary

| Rule ID | Rule Name | Scope |
|---------|-----------|-------|
| CTX-01 | Context Assembly Pipeline | All agent invocations |
| CTX-02 | Context Schema Validation | All context objects |
| CTX-03 | Context Propagation Rules | Multi-agent workflows |
| CTX-04 | Cross-Channel Context Continuity | Multi-channel systems |
| CTX-05 | Context Data Minimization | All agent invocations |
| CTX-06 | Intent Transition Context | Workflow routing changes |
| CTX-07 | Context Immutability | During agent execution |
| CTX-08 | Context Enrichment Pipeline | Pre-invocation enrichment |
| CTX-09 | Context Observability | Runtime monitoring |
| CTX-10 | Context Failure Handling | Assembly and propagation failures |
| CTX-11 | Context-to-Prompt Serialization | LLM prompt construction |
| CTX-12 | Prompt-Level Context Caching | Multi-turn optimization (recommended) |
| CTX-13 | Multi-Modal Context Support | Non-text input processing (if enabled) |

---

## How This Connects to Other Extensions

```
core-workflow.md (entry point)
    │
    └── 01-application-architecture/
        ├── memory/ (provides the stored data that context assembles FROM)
        ├── context/ ← THIS EXTENSION
        │   ├── Depends on: Memory Management (memory is the source, context is the assembly)
        │   ├── Interacts with: Enterprise Agentic Framework (AGENTIC-FW-03 Super Agent boundaries)
        │   ├── Interacts with: Security/Auth (identity context, token propagation)
        │   ├── Interacts with: Multi-Tenancy (tenant context isolation)
        │   ├── Interacts with: Observability (context trace correlation)
        │   └── Interacts with: Application Context (channel NFRs inform context strategy)
        └── resilience/ (context assembly failures use resilience patterns)
```

---

## Validation at Design & Code Generation Stages

When the AI generates context-related code, validate against answers:

- If CTX-01 = A (Full) → all context pipeline stages MUST be implemented (blocking if missing)
- If CTX-02 = A (Full continuity) → cross-channel context serialization MUST exist (blocking if missing)
- If CTX-03 = A (Full chain) → context transformation at every boundary MUST be defined (blocking if missing)
- Context schema validation (CTX-02) → ALWAYS enforced regardless of depth selection (blocking)
- Context data minimization (CTX-05) → ALWAYS enforced (blocking) — agents MUST NOT receive more context than needed
