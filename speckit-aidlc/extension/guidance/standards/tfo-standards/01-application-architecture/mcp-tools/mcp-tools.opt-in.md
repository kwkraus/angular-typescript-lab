# MCP & Tools — Opt-In

**Extension**: MCP & Tools (Model Context Protocol Gateway & Tool Governance)

**Enforcement**: MANDATORY for agentic systems with external integrations. Can be partial for single-tool or internal-only systems.

---

## What This Extension Covers

MCP & Tools defines the architecture, governance, and implementation patterns for Model Context Protocol (MCP) gateways and tool management in multi-agent enterprise systems. It governs the full lifecycle — from tool discovery and registration through invocation, error handling, and retirement.

**Relationship to Existing Rules**: This extension COMPLEMENTS and DOES NOT replace:
- **AGENTIC-FW-10** (MCP Gateway Isolation) — this extension provides the implementation detail
- **AGENTIC-FW-11** (Tool Statelessness) — this extension adds lifecycle, governance, and operational rules
- **RESILIENCE-02/03** (MCP Error Format / Circuit Breaker) — this extension adds deeper patterns

**Key Concerns**:
- MCP Gateway architecture and routing
- Tool registration, discovery, and catalog management
- Tool invocation lifecycle (pre-call, execution, post-call)
- Tool schema validation and versioning
- Tool authorization and access control
- Tool result handling and response transformation
- Tool health monitoring and circuit breaker governance
- Tool retirement and deprecation
- Multi-server orchestration and routing
- Tool-to-memory integration (how tool results persist)
- Tool-to-context integration (what context tools receive)

---

## Opt-In Questions

### Question MCP-01: MCP Architecture Depth (MANDATORY)

```markdown
## Question: MCP Architecture
What level of MCP and Tool governance does this project require?

A) Full — multi-server MCP gateway, tool catalog with lifecycle, schema validation, authorization matrix, health monitoring, result persistence, tool versioning (production enterprise)
B) Standard — MCP gateway with routing, tool registration, schema validation, basic health checks (standard production)
C) Minimal — direct MCP server invocation with error handling, no gateway abstraction (prototype/single-server)

[Answer]:
```

**Impact**:

| Rule | Full | Standard | Minimal |
|------|:----:|:--------:|:-------:|
| MCP-01 (Gateway Architecture) | ✓ | ✓ | ✗ |
| MCP-02 (Tool Registration & Catalog) | ✓ | ✓ | Partial |
| MCP-03 (Tool Schema Governance) | ✓ | ✓ | ✓ |
| MCP-04 (Tool Authorization Matrix) | ✓ | ✓ | Partial |
| MCP-05 (Tool Invocation Lifecycle) | ✓ | ✓ | Partial |
| MCP-06 (Tool Result Handling) | ✓ | ✓ | ✓ |
| MCP-07 (Tool Health & Circuit Breaker) | ✓ | ✓ | Partial |
| MCP-08 (Multi-Server Routing) | ✓ | Partial | ✗ |
| MCP-09 (Tool Versioning & Deprecation) | ✓ | Partial | ✗ |
| MCP-10 (Tool Observability) | ✓ | ✓ | Partial |
| MCP-11 (Tool-Memory Integration) | ✓ | Partial | ✗ |
| MCP-12 (Tool-Context Integration) | ✓ | ✓ | Partial |

---

### Question MCP-02: MCP Server Topology (MANDATORY unless MCP-01 = C)

```markdown
## Question: MCP Server Topology
How are your MCP servers organized?

A) Multi-server domain-aligned — separate MCP server per external domain (HRMS server, Ticketing server, DMS server, etc.)
B) Multi-server function-aligned — separate MCP server per function type (LLM server, Knowledge server, Transactional server)
C) Single gateway server — one MCP server proxying to all external systems
D) Hybrid — domain-aligned external servers + internal function-aligned servers

[Answer]:
```

**Impact**:
- A → Per-domain routing rules, domain-specific auth, independent health per domain. Aligns with MCP-08 Single Responsibility Principle (one domain per server)
- B → Function-based routing, shared auth patterns within function groups. Acceptable under MCP-08 when function boundaries are clear
- C → Centralized routing, single point of configuration. Note: monolithic multi-domain servers are an anti-pattern per MCP-08; use only when tool count is small and domains are closely related
- D → Mixed routing strategies, internal vs. external server differentiation. Each server still SHOULD follow Single Responsibility per MCP-08

---

### Question MCP-03: Tool Authorization Model (MANDATORY unless MCP-01 = C)

```markdown
## Question: Tool Authorization
How should tool access be controlled?

A) Role-based — tools authorized based on agent role/type (orchestrator gets routing tools, domain agent gets domain tools)
B) Intent-based — tools authorized based on active business intent/workflow step
C) Capability-based — agents declare capabilities, tools matched by capability tokens
D) Open — all registered tools available to all agents (trust boundary at MCP Gateway auth only)

[Answer]:
```

**Impact**:
- A → Agent-role-to-tool-set mapping enforced at gateway
- B → Workflow-aware authorization, tools scoped to current SOP step
- C → Capability token exchange, fine-grained per-tool access control
- D → No tool-level access control within the agent layer (simpler, less secure)

---

### Question MCP-04: Tool Result Persistence Strategy (MANDATORY for Full depth)

```markdown
## Question: Tool Result Persistence
How should tool execution results be handled for memory and audit?

A) Full persistence — all tool results stored in memory tier T3 with TTL, queryable for replay and audit
B) Selective persistence — only tool results flagged as "stateful" are persisted (e.g., ticket creation returns case_id)
C) Ephemeral only — tool results live in working memory (T1) for current turn, not persisted beyond session
D) Audit-only — tool results not in agent memory but logged to audit trail for compliance

[Answer]:
```

**Impact**:
- A → All tool results stored in T3 with memory lifecycle governance (MEM-02 applies)
- B → Tool catalog marks tools as stateful/stateless, only stateful results persist
- C → Minimal memory footprint, tool results discarded after turn
- D → Compliance-focused, results in audit log but not available for agent recall

---

### Question MCP-05: MCP Protocol Mode (MANDATORY)

```markdown
## Question: MCP Communication Protocol
How do agents communicate with MCP servers?

A) HTTP/REST + SSE — Standard HTTP calls with Server-Sent Events for streaming responses
B) HTTP/REST only — Simple request/response, no streaming
C) stdio — Local process communication (MCP servers as child processes)
D) Mixed — stdio for local development, HTTP/REST + SSE for production

[Answer]:
```

**Impact**:
- A → SSE connection management, streaming response handling, keep-alive configuration
- B → Simple HTTP client, timeout handling, retry on failure
- C → Process lifecycle management, stdin/stdout protocol, local-only deployment
- D → Environment-aware transport layer, abstraction over protocol differences

---

## Rules Enforced Summary

| Rule ID | Rule Name | Scope |
|---------|-----------|-------|
| MCP-01 | Gateway Architecture | MCP routing layer |
| MCP-02 | Tool Registration & Catalog | Tool lifecycle management |
| MCP-03 | Tool Schema Governance | Input/output validation |
| MCP-04 | Tool Authorization Matrix | Access control |
| MCP-05 | Tool Invocation Lifecycle | Pre/execute/post hooks |
| MCP-06 | Tool Result Handling | Response transformation |
| MCP-07 | Tool Health & Circuit Breaker | Availability management |
| MCP-08 | Multi-Server Routing & Single Responsibility | Request routing logic, one domain per server |
| MCP-09 | Tool Versioning & Deprecation | Lifecycle governance |
| MCP-10 | Tool Observability (supplements OBS-15) | Gateway-level monitoring and tracing |
| MCP-11 | Tool-Memory Integration | Result persistence |
| MCP-12 | Tool-Context Integration | Context propagation to tools |

---

## How This Connects to Other Extensions

```
core-workflow.md (entry point)
    │
    └── 04-development-architecture/
        ├── memory/ (MCP-11 links: tool results → memory tiers)
        ├── context/ (MCP-12 links: context propagation to tools via CTX-03)
        ├── resilience/ (MCP-07 extends: RESILIENCE-02/03 circuit breaker patterns)
        ├── config/ (CONFIG rules apply: MCP server credentials, connection strings)
        └── mcp-tools/ ← THIS EXTENSION
            ├── Complements: AGENTIC-FW-10 (Gateway Isolation — this adds implementation)
            ├── Complements: AGENTIC-FW-11 (Tool Statelessness — this adds lifecycle)
            ├── Interacts with: Security/Auth (AUTH-11 delegation chain through tools)
            ├── Interacts with: Observability (OBS-05 tool tracing, OBS-15 Tier 2 baseline metrics)
            └── Interacts with: Integration Patterns (external system connections)
```

---

## Validation at Design & Code Generation Stages

When the AI generates MCP/Tool-related code, validate against answers:

- If MCP-01 = A (Full) → all 12 rules MUST be fully implemented (blocking if missing)
- If MCP-02 = D (Hybrid) → both internal and external routing strategies MUST be defined (blocking)
- If MCP-03 = A (Role-based) → agent-role-to-tool mapping MUST exist (blocking)
- If MCP-04 = A (Full persistence) → tool results MUST integrate with Memory MEM-02 lifecycle (blocking)
- Tool schema validation (MCP-03) → ALWAYS enforced regardless of depth (blocking)
- Tool result error format (MCP-06) → ALWAYS enforced, extends RESILIENCE-02 (blocking)
- Gateway isolation (MCP-01) → ALWAYS enforced for Standard/Full, enforces AGENTIC-FW-10 (blocking)
