# Memory Management — Opt-In

**Extension**: Memory Management (Agent Memory Architecture)

**Enforcement**: MANDATORY for multi-agent conversational systems. Can be partial for single-agent or stateless applications.

---

## What This Extension Covers

Memory Management defines how agents store, retrieve, classify, and govern information across interactions. It covers the full memory lifecycle — from ephemeral working memory during a single turn to long-term persistent memory across sessions.

**Key Concerns**:
- Memory tier classification and storage strategy
- Memory lifecycle (creation, access, summarization, eviction, archival)
- Cross-agent memory isolation and sharing boundaries
- Conversation summarization and compaction
- Memory retrieval ranking for prompt injection
- PII handling within memory stores
- Token budget allocation for memory in prompts
- Memory garbage collection and retention policies

---

## Opt-In Questions

### Question MEM-01: Memory Architecture Depth (MANDATORY)

```markdown
## Question: Memory Architecture
What level of memory management does this project require?

A) Full — multi-tier memory (working + episodic + semantic + procedural), cross-agent sharing, summarization, long-term persistence (production multi-agent)
B) Standard — session memory + conversation history with summarization, basic persistence (standard conversational app)
C) Minimal — in-session working memory only, no persistence beyond session (stateless or prototype)

[Answer]:
```

**Impact**:

| Rule | Full | Standard | Minimal |
|------|:----:|:--------:|:-------:|
| MEM-01 (Memory Tier Classification) | ✓ (T1–T5) | ✓ (T1–T3) | ✓ (T1 only) |
| MEM-02 (Memory Lifecycle Governance) | ✓ | ✓ | Partial |
| MEM-03 (Token Budget Allocation) | ✓ | ✓ | ✓ if prompt construction exists |
| MEM-04 (Conversation Summarization) | ✓ | ✓ | ✗ |
| MEM-05 (Memory Retrieval Ranking) | ✓ | ✓ | ✗ |
| MEM-06 (Cross-Agent Memory Isolation) | ✓ | ✗ | ✗ |
| MEM-07 (Memory PII Governance) | ✓ | ✓ | Partial |
| MEM-08 (Memory Garbage Collection) | ✓ | ✓ | ✗ |
| MEM-09 (Memory Observability) | ✓ | Partial | ✗ |
| MEM-10 (Memory Failure Resilience) | ✓ | ✓ | ✗ |

> **Depth vs topology**: These two axes are independent and both constrain the tier set. The **active topology** determines which rules are in scope (see the Topology Applicability table in `memory-management.md` — T4/T5 exist only in Topology A). The **depth answer above** determines how many tiers are required within that scope. Where the two differ, the **narrower** set applies — e.g. Topology B (T1–T3) at Full depth requires T1–T3, not T1–T5.

---

### Question MEM-02: Memory Persistence Backend (MANDATORY unless MEM-01 = C)

```markdown
## Question: Memory Storage Backend
Where will persistent memory be stored?

A) PostgreSQL — relational storage for structured conversation history and session state
B) Redis + PostgreSQL — Redis for hot/working memory, PostgreSQL for cold/persistent memory
C) TFO KB As A Service + PostgreSQL — managed semantic memory (T4) + transactional storage
D) pgvector on PostgreSQL — semantic memory co-located with transactional data (single-tenant or small corpus)
E) Redis + TFO KB As A Service + PostgreSQL — full tier separation (Redis hot, managed KB semantic, PostgreSQL transactional/archival)
F) Custom — project-specific combination (provide details)
X) Other (please describe after [Answer]: tag below)

[Answer]:
```

**Impact**:
- A → Single-store patterns, simpler queries, session table design enforced
- B → Two-tier with TTL-based eviction in Redis, persistence flush to PostgreSQL
- C → Embedding-based retrieval via the managed KB service; platform-managed chunking, indexing, and tenant isolation
- D → Embedding-based retrieval in PostgreSQL; project owns chunking, HNSW/IVFFlat index tuning, tenant discriminator filtering, and RLS (see TECH-PY-06, PGSQL-04, PGSQL-05, MT-01). **Note**: raise this choice with the Agentic AI ARB for review — no exception is required, but the platform team should have visibility.
- E → Full tier separation with routing logic, each store purpose-bound
- F → Custom validation — user must provide store mapping

> **Vector backend constraint**: Only TFO KB As A Service (recommended) and pgvector (accepted) are permitted for T4 semantic memory. Third-party vector databases — Pinecone, Weaviate, Milvus, ChromaDB, Qdrant — are Banned (see `02-technical-architecture/stack/approved-tech-stack.md` and TECH-PY-06).

---

### Question MEM-03: Conversation History Strategy (MANDATORY unless MEM-01 = C)

```markdown
## Question: Conversation History Handling
How should long conversations be managed when they exceed token limits?

A) Sliding window — keep last N messages, drop oldest (simple, may lose early context)
B) Summarization — periodically summarize older messages into compressed form (balanced)
C) Hybrid — sliding window for recent + summarized archive for older + full retrieval on demand (comprehensive)
D) Infinite context — store all messages, truncate only at prompt injection time with smart selection (resource-intensive)

[Answer]:
```

**Impact**:
- A → Simple FIFO buffer implementation, configurable window size
- B → Summarization service required, trigger thresholds defined
- C → Multi-layer retrieval, summary generation + window + on-demand expansion
- D → Full message store, intelligent selection algorithm at prompt construction time

---

## Rules Enforced Summary

| Rule ID | Rule Name | Scope |
|---------|-----------|-------|
| MEM-01 | Memory Tier Classification | All memory stores |
| MEM-02 | Memory Lifecycle Governance | All tiers |
| MEM-03 | Token Budget Allocation | Prompt construction |
| MEM-04 | Conversation Summarization | Conversation history |
| MEM-05 | Memory Retrieval Ranking | Prompt injection |
| MEM-06 | Cross-Agent Memory Isolation | Multi-agent systems |
| MEM-07 | Memory PII Governance | All memory stores |
| MEM-08 | Memory Garbage Collection | Persistent stores |
| MEM-09 | Memory Observability | Runtime monitoring |
| MEM-10 | Memory Failure Resilience | All tiers |

---

## How This Connects to Other Extensions

```
core-workflow.md (entry point)
    │
    └── 01-application-architecture/
        ├── infrastructure-baseline.md (container architecture)
        ├── resilience/ (circuit breaker, retry — memory failures use these)
        ├── config/ (memory store credentials — CONFIG rules apply)
        └── memory/ ← THIS EXTENSION
            ├── Interacts with: Enterprise Agentic Framework (AGENTIC-FW-08 retry on memory failures)
            ├── Interacts with: Security/Encryption (ENCRYPT rules apply to memory stores)
            ├── Interacts with: Observability (OBS rules cover memory metrics)
            └── Interacts with: PostgreSQL Standards (DB rules for memory tables)
```

---

## Validation at Design & Code Generation Stages

When the AI generates memory-related code, validate against answers:

- If MEM-01 = A (Full) → all five memory tiers (T1–T5) MUST be implemented (blocking if missing)
- If MEM-02 = B or E (includes Redis) → Redis TTL configuration MUST be defined (blocking if missing)
- If MEM-02 = D (pgvector) → the `vector` extension, explicit embedding dimensions, and an HNSW/IVFFlat index MUST be defined; under multi-tenancy Variant B a tenant discriminator column plus RLS MUST also be defined (blocking if missing)
- If MEM-03 = B or C → summarization service MUST be implemented (blocking if missing)
- Memory PII rules (MEM-07) → ALWAYS validated regardless of depth selection (blocking)
- Token budget allocation (MEM-03) → ALWAYS validated for any prompt construction code (blocking)
