---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "memory-management", "opt_in": "tfo-standards/01-application-architecture/memory/memory-management.opt-in.md", "phases": ["inception", "plan"], "triggers": ["agent memory, conversation state, or multi-agent systems"]}}
---
# Memory Management Extension

## Overview

Defines the architecture, governance, and implementation patterns for agent memory in multi-agent conversational systems. Memory is a first-class architectural concern — not an implementation detail.

**Enforcement**: Applied across all agents, workflows, and prompt construction logic. Memory rules are cross-cutting and interact with Security, Observability, Resilience, and Database extensions.

### Language Neutrality

The rules in this document are **language-neutral**. The normative content is the rule statements, tables, and **Verification** criteria. All code blocks are **reference implementations in Python** — they illustrate the required behaviour and are not themselves requirements. A compliant implementation in any approved backend language satisfies these rules by meeting the verification criteria, not by mirroring the Python idioms.

For .NET / C# backends, the equivalent constructs are:

| Reference implementation (Python) | .NET / C# equivalent |
|---|---|
| Pydantic `BaseModel` for the metadata model (MEM-02) | `record` types with `System.Text.Json` serialization |
| Module-level config dicts for token budgets (MEM-03) | `IOptions<T>` with strongly-typed configuration binding |
| `asyncio.sleep(2 ** attempt)` retry/backoff (MEM-10) | `Task`-based async with **Polly** retry and backoff policies |

### Topology Applicability

Canonical topology names are defined in `03-infrastructure-architecture/infrastructure-baseline.md`: **Topology A** (AI/Agentic — `agent` + `mcp` + `ui`), **Topology B** (Standard Web App — `backend` + `ui`), **Topology C** (Backend Service Only — `backend`).

| Rule | Topology A (AI/Agentic) | Topology B (Standard Web App) | Topology C (Backend Only) |
|---|:---:|:---:|:---:|
| MEM-01 (Memory Tier Classification) | ✓ (T1–T5) | ✓ (T1–T3) | ✓ (T1–T3) |
| MEM-02 (Memory Lifecycle Governance) | ✓ | ✓ | ✓ |
| MEM-03 (Token Budget Allocation) | ✓ | N/A | N/A |
| MEM-04 (Conversation Summarization) | ✓ | N/A | N/A |
| MEM-05 (Memory Retrieval Ranking) | ✓ | N/A | N/A |
| MEM-06 (Cross-Agent Memory Isolation) | ✓ | N/A | N/A |
| MEM-07 (Memory PII Governance) | ✓ | ✓ | ✓ |
| MEM-08 (Memory Garbage Collection) | ✓ | ✓ | ✓ |
| MEM-09 (Memory Observability) | ✓ (all metrics) | ✓ (generic metrics only) | ✓ (generic metrics only) |
| MEM-10 (Memory Failure Resilience) | ✓ | ✓ | ✓ |
| MEM-11 (Memory Poisoning Prevention) | ✓ | N/A | N/A |

**Tier scope**: T4 (semantic/embeddings) and T5 (procedural — `SKILL.md`, prompt templates) exist only in Topology A. T1–T3 (working, session, episodic) are ordinary stateful-application concerns and apply in every topology.

**Prompt-construction scope**: MEM-03, MEM-04, and MEM-05 apply **wherever prompt construction exists**, not strictly by topology. Agentic technology (LangGraph, TFO LLM As A Service, TFO KB As A Service) is designated Topology A only, so Topologies B and C normally have no prompt construction — but if an LLM call is introduced anywhere outside Topology A, these three rules apply to it.

**MEM-09 metric scope**: Generic metrics apply in all topologies — `memory.store.size`, `memory.entries.count`, `memory.read.latency_ms`, `memory.write.latency_ms`, `memory.read.hit_rate`, `memory.gc.*`, and `memory.pii.access_count`. Topology-A-only metrics are `memory.token_budget.*`, `memory.summarization.*`, and `memory.isolation.violation_attempts`.

---

## Rule MEM-01: Memory Tier Classification

**Rule**: All agent memory MUST be classified into explicitly defined tiers. Each tier has distinct storage, TTL, access patterns, and governance characteristics. No memory SHALL exist outside a classified tier.

> **Tier subsets**: Not every tier must be present. The required tier set is determined by the active topology (see Topology Applicability) and the selected memory depth; where the two differ, the narrower set applies. This rule constrains *classification*, not *tier count* — every memory that does exist MUST map to a defined tier.

### Memory Tier Taxonomy

| Tier | Name | Scope | Storage | TTL | Access Pattern |
|------|------|-------|---------|-----|----------------|
| T1 | Working Memory | Single turn/step | In-process object (language-native) | Request lifetime | Synchronous, immediate |
| T2 | Session Memory | Single conversation session | Redis / in-memory cache | Session duration (configurable, default 30 min inactivity) | Fast read/write, key-based |
| T3 | Episodic Memory | Conversation history across sessions | PostgreSQL | Retention policy (default 90 days) | Sequential read, paginated |
| T4 | Semantic Memory | Domain knowledge, learned facts | TFO KB As A Service (managed vector store) or pgvector on managed PostgreSQL | Indefinite (governed by relevance decay) | Similarity search, embedding-based |
| T5 | Procedural Memory | Agent skills, SOP execution patterns | File system / DB (SKILL.md, prompts) | Version-controlled, immutable per release | On-demand load, cached |

### Tier Allocation Rules

```python
# Memory tier determination matrix
TIER_ALLOCATION = {
    # Data Type → Assigned Tier
    "current_turn_state": "T1",          # Working: current tool calls, intermediate results
    "gathered_fields": "T2",              # Session: fields collected during multi-turn
    "conversation_messages": "T3",        # Episodic: full message history
    "conversation_summary": "T3",         # Episodic: compressed conversation summaries
    "user_preferences": "T4",             # Semantic: learned user preferences
    "domain_knowledge": "T4",             # Semantic: HR policies, FAQs
    "agent_skills": "T5",                 # Procedural: SKILL.md content
    "prompt_templates": "T5",             # Procedural: resolved prompts
    "pending_approvals": "T2",            # Session: halt/resume state
    "workflow_state": "T2",               # Session: orchestrator checkpoint (e.g. LangGraph)
}
```

### Tier Storage Mapping

```python
# Storage backend per tier
TIER_STORAGE = {
    "T1": {
        "backend": "in_process",
        "implementation": "in-process object (language-native)",
        "persistence": False,
        "encryption": False,  # Never persisted
    },
    "T2": {
        "backend": "redis",
        "implementation": "Redis hash with JSON serialization",
        "persistence": True,  # Redis persistence + flush to T3 on session end
        "encryption": True,   # AES-256 for PII fields
        "ttl_default": 1800,  # 30 minutes inactivity
        "ttl_max": 86400,     # 24 hours absolute
    },
    "T3": {
        "backend": "postgresql",
        "implementation": "Conversation history table with JSONB",
        "persistence": True,
        "encryption": True,   # Column-level encryption for PII
        "retention_default": 90,  # days
    },
    "T4": {
        "backend": "tfo_kb_as_a_service",  # or "pgvector"
        "implementation": "Embeddings via TFO KB As A Service (managed vector store) or pgvector",
        "persistence": True,
        "encryption": True,
        "retention_default": None,  # Governed by relevance decay
    },
    "T5": {
        "backend": "filesystem_and_db",
        "implementation": "Version-controlled files + DB prompt registry",
        "persistence": True,
        "encryption": False,  # No PII in procedural memory
        "retention_default": None,  # Immutable per version
    },
}
```

> **Vector backend ownership**: The T4 semantic/vector memory backend MUST be either **TFO KB As A Service** (recommended default) or **pgvector** on managed PostgreSQL (accepted alternative). Third-party vector databases — Pinecone, Weaviate, Milvus, ChromaDB, Qdrant — MUST NOT be used. This constraint is platform-wide (see `02-technical-architecture/stack/approved-tech-stack.md`); TECH-PY-06 states the Python-specific form, and PGSQL-04/PGSQL-05 govern the pgvector type and index requirements.

**Verification**:
- Every memory access in code is associated with an explicit tier
- No data is stored in an ad-hoc location outside the tier taxonomy
- Each tier has a defined storage backend, TTL policy, and encryption requirement
- Tier boundaries are enforced — T1 data never persisted, T2 data always has TTL
- Memory allocation aligns with the TIER_ALLOCATION matrix
- T4 semantic memory uses TFO KB As A Service or pgvector — no third-party vector database (see TECH-PY-06)

---

## Rule MEM-02: Memory Lifecycle Governance

**Rule**: All memory entries MUST follow a defined lifecycle. Memory creation, access, mutation, summarization, archival, and deletion MUST be governed by explicit policies. No memory SHALL be created without lifecycle metadata.

### Memory Lifecycle States

```
Created → Active → Accessed → [Summarized] → Archived → Expired → Deleted
                      ↑                                       │
                      └──── Recalled (reactivated) ───────────┘
```

### Lifecycle Metadata (Required per Memory Entry)

```python
from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class MemoryMetadata(BaseModel):
    """Required metadata for all persistent memory entries."""
    memory_id: str                          # Unique identifier
    tier: str                               # T1-T5 classification
    created_at: datetime                    # Creation timestamp
    created_by: str                         # Agent/service that created this memory
    last_accessed_at: Optional[datetime]    # Last read timestamp
    access_count: int = 0                   # Number of times accessed
    ttl_seconds: Optional[int]              # Time-to-live (None = governed by tier policy)
    expires_at: Optional[datetime]          # Computed expiration
    summarized_at: Optional[datetime]       # When summarized (T3 only)
    summary_version: int = 0               # Summarization generation count
    tenant_id: str                          # Multi-tenant isolation key
    session_id: Optional[str]              # Session association (T2, T3)
    user_id: str                           # User association
    contains_pii: bool = False             # PII flag for governance
    pii_categories: list[str] = []         # Specific PII types present
    lifecycle_state: str = "active"        # Current lifecycle state
```

### Lifecycle Transition Rules

| Transition | Trigger | Action |
|------------|---------|--------|
| Created → Active | Memory written to store | Set `created_at`, assign `memory_id` |
| Active → Accessed | Memory read by any agent | Update `last_accessed_at`, increment `access_count` |
| Active → Summarized | Summarization threshold met | Generate summary, update `summarized_at`, preserve original |
| Active → Archived | Retention threshold met (age > TTL, but not deletable) | Move to cold storage, mark `lifecycle_state = "archived"` |
| Archived → Recalled | Agent retrieves archived memory | Move back to active store, update `last_accessed_at` |
| Active/Archived → Expired | TTL exceeded OR retention policy triggered | Mark for deletion, no new reads permitted |
| Expired → Deleted | Garbage collection runs | Permanent removal (hard delete for PII, soft delete for audit trail) |

### Lifecycle Policy Configuration

```python
LIFECYCLE_POLICIES = {
    "T2_session": {
        "inactivity_timeout": 1800,      # 30 min → session expires
        "absolute_timeout": 86400,       # 24 hr → force expire regardless
        "on_expire": "flush_to_T3",      # Persist to episodic before deletion
    },
    "T3_episodic": {
        "retention_days": 90,            # Default retention
        "summarize_after_messages": 20,  # Trigger summarization
        "archive_after_days": 60,        # Move to cold storage
        "delete_after_days": 90,         # Hard delete
        "pii_delete_override": 30,       # PII deleted sooner (GDPR)
    },
    "T4_semantic": {
        "relevance_decay_days": 180,     # Re-evaluate relevance
        "min_access_count": 1,           # Keep if accessed at least once in window
        "orphan_cleanup_days": 365,      # Remove if never accessed
    },
}
```

**Verification**:
- Every persistent memory entry includes MemoryMetadata
- Lifecycle transitions are logged (audit trail)
- TTL is enforced — no memory exists beyond its defined expiration without explicit renewal
- PII-containing memory has stricter TTL than non-PII memory
- Summarization thresholds are configured and triggered automatically
- Session end triggers T2 → T3 flush (no session memory is silently lost)

### Memory Entry Integrity Protection (Cryptographic Signing)

All persistent memory entries (T2, T3, T4 tiers) MUST be protected with cryptographic integrity verification to detect tampering and ensure authenticity.

**Signing Requirements**:
- **Mandatory signing**: All memory entries in T2 (Session), T3 (Episodic), and T4 (Semantic) tiers MUST be cryptographically signed at creation
- **Signature scope**: The signature MUST cover: `memory_id`, content hash (SHA-256 of the memory content), `created_by`, `created_at`, and `tenant_id`
- **Algorithm**: Use HMAC-SHA256 minimum for intra-system signing; support asymmetric signing (RSA-2048 or ECDSA P-256) for cross-system memory transfer
- **Key management**: Signing keys MUST be stored in the platform's managed secrets vault (Azure Key Vault, AWS KMS, GCP Secret Manager per ENCRYPT-02) — never in application code or configuration files
- **Signature storage**: The signature MUST be stored as part of the memory entry metadata (new field: `integrity_signature`)

**Verification Requirements**:
- **Verify before use**: Before any memory entry is used in agent reasoning or injected into prompt context, its signature MUST be verified
- **Verification failure handling**: If signature verification fails:
  1. The memory entry MUST NOT be used in reasoning
  2. The failure MUST be logged as a security incident with full context (memory_id, tier, expected vs. actual signature)
  3. The memory entry MUST be quarantined for investigation
  4. An alert MUST be generated per MEM-09 observability requirements
- **Re-signing on update**: When a memory entry is legitimately updated, it MUST be re-signed with the new content hash

**Extended Metadata for Integrity**:

```python
class MemoryMetadata(BaseModel):
    """Required metadata for all persistent memory entries (extended for integrity)."""
    # ... existing fields ...
    memory_id: str
    tier: str
    created_at: datetime
    created_by: str
    # ... other existing fields ...
    
    # Integrity protection fields (NEW)
    content_hash: str                       # SHA-256 hash of memory content
    integrity_signature: str                # HMAC-SHA256 or asymmetric signature
    signature_algorithm: str = "HMAC-SHA256"  # Algorithm used
    signature_key_id: str                   # Reference to signing key in vault
    last_verified_at: Optional[datetime]    # Last successful verification timestamp
    verification_failures: int = 0          # Count of failed verifications (anomaly indicator)
```

### Source Trust Verification

Memory updates MUST be validated against a trusted-source registry to prevent unauthorized or malicious memory injection.

**Trusted Source Registry**:
- **Registry requirement**: A Trusted Source Registry MUST exist defining which agents, services, and systems are authorized to write to each memory tier
- **Registry structure**: Each entry in the registry includes: `source_id`, `source_type` (Agent, Tool, Service, External), `trust_level`, `permitted_tiers`, `permitted_operations` (create, update, delete)
- **Trust levels**: Define trust levels that govern what validation is applied:
  - **System (L4)**: Platform infrastructure — highest trust, full access
  - **Agent (L3)**: Registered AI agents — write to T1/T2/T3, restricted T4 writes
  - **Tool (L2)**: Registered tools — write to T1/T2 only unless explicitly authorized
  - **External (L1)**: External integrations — lowest trust, writes require additional validation

**Source Verification Process**:
- **Identity verification**: Every memory write MUST include the source identity, verified against the trusted-source registry
- **Trust level check**: The source's trust level MUST be sufficient for the requested operation (tier + operation type)
- **Rejection handling**: Writes from untrusted, unknown, or insufficiently-privileged sources MUST be rejected and logged
- **Anomaly detection**: Unusual write patterns from a trusted source (volume spike, off-hours activity, unexpected tiers) MUST trigger alerts

**Trusted Source Registry Example**:

```python
TRUSTED_SOURCE_REGISTRY = {
    "leave-management-agent": {
        "source_type": "Agent",
        "trust_level": "L3",
        "permitted_tiers": ["T1", "T2", "T3"],
        "permitted_operations": ["create", "update"],
        "rate_limit": 100,  # writes per minute
    },
    "hr-policy-tool": {
        "source_type": "Tool",
        "trust_level": "L2",
        "permitted_tiers": ["T1", "T2"],
        "permitted_operations": ["create"],
        "rate_limit": 50,
    },
    "kb-ingestion-service": {
        "source_type": "Service",
        "trust_level": "L4",
        "permitted_tiers": ["T4"],
        "permitted_operations": ["create", "update", "delete"],
        "rate_limit": 1000,
    },
}
```

**Cross-Reference**: Links to AGENTIC-FW-38 (Tool and API Registry Governance) for tool authorization patterns.

**Verification** (Extended):
- Every persistent memory entry includes MemoryMetadata
- Lifecycle transitions are logged (audit trail)
- TTL is enforced — no memory exists beyond its defined expiration without explicit renewal
- PII-containing memory has stricter TTL than non-PII memory
- Summarization thresholds are configured and triggered automatically
- Session end triggers T2 → T3 flush (no session memory is silently lost)
- Memory entries in T2, T3, T4 tiers are cryptographically signed at creation
- Signature verification occurs before any memory entry is used in reasoning
- Invalid signatures trigger security incident logging, quarantine, and alerts
- A Trusted Source Registry exists defining authorized memory writers per tier
- Memory writes are validated against the trusted-source registry
- Writes from untrusted or unknown sources are rejected and logged
- Anomalous write patterns trigger alerts

---

## Rule MEM-03: Token Budget Allocation

**Rule**: Every prompt constructed for LLM invocation MUST allocate token budget explicitly across memory sources. No memory injection SHALL exceed its allocated budget. Token budget overflow MUST be handled by priority-based truncation.

### Token Budget Framework

```python
class TokenBudget(BaseModel):
    """Token budget allocation for a single LLM invocation."""
    total_limit: int                    # Model's context window (e.g., 128K, 32K)
    reserved_output: int                # Tokens reserved for LLM response
    available_input: int                # total_limit - reserved_output
    
    # Budget allocation (percentages of available_input)
    system_prompt: float = 0.15         # 15% — persona, constraints, instructions
    skill_content: float = 0.10         # 10% — SKILL.md body (Level 2)
    conversation_history: float = 0.30  # 30% — recent messages + summaries
    retrieved_context: float = 0.25     # 25% — RAG results, knowledge base
    working_memory: float = 0.10        # 10% — current turn state, gathered fields
    tool_results: float = 0.05          # 5% — results from tool calls
    buffer: float = 0.05               # 5% — safety buffer for encoding overhead

TOKEN_BUDGETS = {
    "super_agent": TokenBudget(
        total_limit=128000,
        reserved_output=4096,
        system_prompt=0.10,
        skill_content=0.05,
        conversation_history=0.35,
        retrieved_context=0.25,
        working_memory=0.15,
        tool_results=0.05,
        buffer=0.05,
    ),
    "domain_agent": TokenBudget(
        total_limit=128000,
        reserved_output=4096,
        system_prompt=0.15,
        skill_content=0.15,
        conversation_history=0.25,
        retrieved_context=0.25,
        working_memory=0.10,
        tool_results=0.05,
        buffer=0.05,
    ),
    "classification_agent": TokenBudget(
        total_limit=32000,
        reserved_output=1024,
        system_prompt=0.20,
        skill_content=0.10,
        conversation_history=0.40,
        retrieved_context=0.15,
        working_memory=0.05,
        tool_results=0.05,
        buffer=0.05,
    ),
}
```

### Budget Overflow Handling

When a memory source exceeds its token budget, apply priority-based truncation:

```python
# Priority order for truncation (lowest priority truncated first)
TRUNCATION_PRIORITY = [
    "tool_results",          # P5 — oldest tool results dropped first
    "retrieved_context",     # P4 — least relevant RAG results dropped
    "conversation_history",  # P3 — oldest messages summarized/dropped
    "working_memory",        # P2 — least critical state pruned
    "skill_content",         # P1 — never truncated (load Level 1 only if needed)
    "system_prompt",         # P0 — NEVER truncated
]
```

### Budget Enforcement Pattern

```python
async def construct_prompt(agent_type: str, memory_sources: dict) -> str:
    budget = TOKEN_BUDGETS[agent_type]
    allocated = {}
    
    for source, max_pct in budget.allocations():
        max_tokens = int(budget.available_input * max_pct)
        content = memory_sources.get(source, "")
        token_count = count_tokens(content)
        
        if token_count > max_tokens:
            content = truncate_by_priority(content, max_tokens, source)
            log_budget_overflow(source, token_count, max_tokens)
        
        allocated[source] = content
    
    return assemble_prompt(allocated)
```

**Verification**:
- Every prompt construction function defines explicit token budgets
- No memory source exceeds its allocated percentage without triggering truncation
- Truncation follows the defined priority order — system prompt is NEVER truncated
- Token budget configuration is externalized (not hardcoded in prompt construction logic)
- Budget overflow events are logged for observability
- Total allocated percentages sum to ≤ 1.0 (100%)

---

## Rule MEM-04: Conversation Summarization

**Rule**: Conversation history MUST be summarized when message count or token usage exceeds configured thresholds. Summaries MUST preserve intent, key decisions, gathered information, and emotional tone. Original messages MUST be retained in archival storage even after summarization.

### Summarization Triggers

```python
SUMMARIZATION_CONFIG = {
    "message_count_trigger": 20,         # Summarize after 20 messages
    "token_count_trigger": 8000,         # Summarize when history exceeds 8K tokens
    "time_trigger_minutes": 60,          # Summarize conversations idle > 60 min then resumed
    "incremental": True,                 # Summarize in chunks, not full re-summarize
    "preserve_last_n": 5,                # Always keep last 5 messages verbatim
    "summary_max_tokens": 1500,          # Maximum tokens per summary block
}
```

### Summarization Requirements

A valid summary MUST contain:

| Element | Description | Example |
|---------|-------------|---------|
| Intent | What the user is trying to accomplish | "User wants to update marital status" |
| Key Decisions | Decisions made during conversation | "Confirmed effective date: 2026-07-01" |
| Gathered Information | Fields/data collected | "New status: Married, Spouse name: Jane" |
| Pending Items | Unresolved questions or actions | "Awaiting document upload" |
| Emotional Tone | User sentiment for empathetic continuity | "Frustrated after failed first attempt" |
| Agent Actions | What the agent did or promised | "Created case #12345, promised 2-day SLA" |

### Summarization Strategy

```python
class ConversationSummarizer:
    """Summarizes conversation history preserving critical context."""
    
    async def summarize(
        self,
        messages: list[Message],
        existing_summary: Optional[str] = None,
    ) -> ConversationSummary:
        """
        Incremental summarization:
        1. Take existing summary (if any)
        2. Add new messages since last summary
        3. Generate updated summary preserving all required elements
        4. Store original messages in T3 archival
        5. Replace in-context history with: summary + last N messages
        """
        ...

    def build_summary_prompt(self, messages, existing_summary) -> str:
        return f"""
        Summarize the following conversation continuation.
        
        Previous summary: {existing_summary or "None - first summarization"}
        
        New messages to incorporate:
        {format_messages(messages)}
        
        Required output structure:
        - Intent: [user's goal]
        - Key Decisions: [decisions made]
        - Gathered Information: [fields collected with values]
        - Pending Items: [unresolved questions]
        - Emotional Tone: [user sentiment]
        - Agent Actions: [actions taken or promised]
        """
```

### Post-Summarization Memory Layout

```
┌─────────────────────────────────────────────────┐
│ Prompt Context (conversation_history allocation)  │
├─────────────────────────────────────────────────┤
│ [Summary Block] — compressed prior history       │
│ "User is updating marital status. Status:        │
│  Married. Spouse: Jane. Effective: 2026-07-01.   │
│  Document upload pending. Case #12345 created."  │
├─────────────────────────────────────────────────┤
│ [Recent Messages] — last 5 verbatim             │
│ User: "I've uploaded the marriage certificate"   │
│ Agent: "Thank you! Let me verify the document."  │
│ ...                                              │
└─────────────────────────────────────────────────┘
```

**Verification**:
- Summarization triggers are configured and enforced (message count OR token count)
- Summaries contain all required elements (intent, decisions, gathered info, pending, tone, actions)
- Original messages are preserved in T3 archival storage (never permanently lost)
- Last N messages are always kept verbatim (configurable, default 5)
- Incremental summarization is used (not full re-summarization on every trigger)
- Summary token count does not exceed configured maximum
- Summarization events are logged with before/after token counts

---

## Rule MEM-05: Memory Retrieval Ranking

**Rule**: When constructing prompts, memory retrieval from persistent stores MUST follow a defined ranking algorithm. The ranking MUST consider recency, relevance, frequency, and source tier. No memory retrieval SHALL use unranked or random selection.

### Retrieval Ranking Algorithm

```python
class MemoryRetriever:
    """Ranks and retrieves memory entries for prompt injection."""
    
    def rank_memories(
        self,
        candidates: list[MemoryEntry],
        query_context: QueryContext,
    ) -> list[RankedMemory]:
        """
        Multi-factor ranking for memory retrieval.
        
        Score = (w1 * recency) + (w2 * relevance) + (w3 * frequency) + (w4 * source_priority)
        """
        scored = []
        for entry in candidates:
            score = (
                self.weights["recency"] * self.recency_score(entry) +
                self.weights["relevance"] * self.relevance_score(entry, query_context) +
                self.weights["frequency"] * self.frequency_score(entry) +
                self.weights["source_priority"] * self.source_score(entry)
            )
            scored.append(RankedMemory(entry=entry, score=score))
        
        return sorted(scored, key=lambda x: x.score, reverse=True)

# Default ranking weights
RANKING_WEIGHTS = {
    "recency": 0.30,          # Recent memories rank higher
    "relevance": 0.40,        # Semantic similarity to current query
    "frequency": 0.15,        # Frequently accessed = probably important
    "source_priority": 0.15,  # Tier priority (T2 > T3 > T4 for immediacy)
}
```

### Source Priority by Tier

| Tier | Priority Score | Rationale |
|------|:-------------:|-----------|
| T2 (Session) | 1.0 | Current session state is always most relevant |
| T3 (Episodic, recent) | 0.8 | Recent conversation history |
| T3 (Episodic, summarized) | 0.6 | Compressed older context |
| T4 (Semantic) | 0.5 | Domain knowledge — relevant but not immediate |
| T5 (Procedural) | 0.3 | Already loaded via skill/prompt — low injection priority |

### Retrieval Pipeline

```
Query → Candidate Generation → Ranking → Budget Filtering → Injection
         (from all tiers)    (multi-factor)  (token limits)  (into prompt)
```

1. **Candidate Generation**: Retrieve potential memories from each relevant tier
2. **Ranking**: Score all candidates using multi-factor algorithm
3. **Budget Filtering**: Take top-N candidates that fit within token budget (MEM-03)
4. **Injection**: Insert ranked memories into prompt at appropriate positions

**Verification**:
- Memory retrieval uses the defined ranking algorithm (not arbitrary selection)
- Ranking weights are configurable and externalized
- Retrieval respects token budget constraints (MEM-03)
- Retrieval queries are logged with result counts and top-scoring entries
- No retrieval returns more entries than the token budget can accommodate
- Source priority correctly favors current session data over historical data

### Memory Contradiction Detection and Resolution

When retrieving memories for prompt injection, the system MUST detect and resolve contradictions between memory entries to prevent inconsistent agent reasoning.

**Why Contradiction Detection is Critical**:
Contradictory memory entries (e.g., "User's leave balance is 10 days" vs. "User's leave balance is 5 days") can cause:
- Inconsistent agent behavior across turns
- Incorrect decisions based on stale or conflicting data
- User confusion when the agent provides contradictory information
- Potential security risk if attackers inject conflicting entries to manipulate behavior (memory poisoning)

**Contradiction Detection Process**:

```python
class ContradictionDetector:
    """Detects and resolves contradictions in retrieved memory entries."""
    
    def detect_contradictions(
        self,
        ranked_memories: list[RankedMemory],
        detection_strategy: str = "semantic",
    ) -> list[ContradictionGroup]:
        """
        Identify groups of memory entries that contradict each other.
        
        Strategies:
        - "semantic": Use embedding similarity to detect conflicting meaning
        - "key_based": Detect entries with same key but different values
        - "entity_based": Detect conflicting claims about the same entity
        """
        contradictions = []
        
        # Group memories by entity/key for comparison
        grouped = self.group_by_subject(ranked_memories)
        
        for subject, entries in grouped.items():
            if len(entries) > 1:
                # Compare entries for contradictions
                conflicts = self.find_conflicts(entries, detection_strategy)
                if conflicts:
                    contradictions.append(ContradictionGroup(
                        subject=subject,
                        conflicting_entries=conflicts,
                        severity=self.assess_severity(conflicts),
                    ))
        
        return contradictions
    
    def assess_severity(self, conflicts: list[RankedMemory]) -> str:
        """
        Assess contradiction severity based on:
        - Recency gap between entries
        - Trust level of sources
        - Impact on decision-making
        """
        if any(e.entry.source_trust_level == "L1" for e in conflicts):
            return "high"  # External source involved — potential poisoning
        
        recency_gap = max(e.entry.created_at for e in conflicts) - \
                      min(e.entry.created_at for e in conflicts)
        if recency_gap > timedelta(hours=24):
            return "medium"  # Old entry vs. new — likely stale data
        
        return "low"  # Recent entries from trusted sources — likely legitimate update
```

**Contradiction Resolution Strategies**:

| Strategy | When to Apply | Resolution Action |
|----------|---------------|-------------------|
| Recency Wins | Conflicting entries from same trusted source | Use the most recent entry; log the superseded entry |
| Trust Level Wins | Conflicting entries from different trust levels | Use entry from higher trust level (L4 > L3 > L2 > L1) |
| Human Escalation | High-severity contradictions or critical data | Halt reasoning; escalate to human for resolution |
| Exclusion | Suspected poisoning (low-trust source conflicts with high-trust) | Exclude the low-trust entry; flag for security review |
| Confidence Scoring | Multiple valid sources with different values | Present both with confidence indicators; let agent reason with uncertainty |

**Resolution Implementation**:

```python
class ContradictionResolver:
    """Resolves detected contradictions before prompt injection."""
    
    RESOLUTION_STRATEGIES = {
        "low": "recency_wins",      # Minor conflict — use newest
        "medium": "trust_level_wins",  # Moderate conflict — use most trusted
        "high": "human_escalation",    # Serious conflict — escalate
    }
    
    async def resolve(
        self,
        contradiction: ContradictionGroup,
        context: ResolutionContext,
    ) -> ResolutionResult:
        strategy = self.RESOLUTION_STRATEGIES[contradiction.severity]
        
        if strategy == "recency_wins":
            winner = max(
                contradiction.conflicting_entries,
                key=lambda e: e.entry.created_at
            )
            return ResolutionResult(
                resolved_entry=winner,
                excluded_entries=self.get_losers(contradiction, winner),
                resolution_reason="recency",
                action_taken="auto_resolved",
            )
        
        elif strategy == "trust_level_wins":
            winner = max(
                contradiction.conflicting_entries,
                key=lambda e: self.trust_level_score(e.entry.source_trust_level)
            )
            return ResolutionResult(
                resolved_entry=winner,
                excluded_entries=self.get_losers(contradiction, winner),
                resolution_reason="trust_level",
                action_taken="auto_resolved",
            )
        
        elif strategy == "human_escalation":
            await self.escalate_to_human(contradiction, context)
            return ResolutionResult(
                resolved_entry=None,
                excluded_entries=contradiction.conflicting_entries,
                resolution_reason="human_escalation",
                action_taken="halted_pending_human",
            )
    
    def trust_level_score(self, level: str) -> int:
        return {"L4": 4, "L3": 3, "L2": 2, "L1": 1}.get(level, 0)
```

**Contradiction Detection in Retrieval Pipeline**:

The retrieval pipeline is extended to include contradiction detection:

```
Query → Candidate Generation → Ranking → **Contradiction Detection** → Resolution → Budget Filtering → Injection
         (from all tiers)    (multi-factor)  (identify conflicts)    (resolve/escalate) (token limits)  (into prompt)
```

**Contradiction Logging and Alerting**:
- All detected contradictions MUST be logged with: subject, conflicting entries (IDs, sources, timestamps), severity, resolution strategy, and outcome
- High-severity contradictions MUST trigger security alerts (potential memory poisoning per MEM-11)
- Contradiction patterns MUST be monitored for anomalies (sudden increase in contradictions may indicate attack)

**Cross-References**:
- Links to MEM-02 (Source Trust Verification) for trust level assessment
- Links to MEM-11 (Memory Poisoning Prevention) for security escalation
- Links to AGENTIC-FW-09 (Human-in-the-Loop) for escalation workflow

**Verification (Extended)**:
- Memory retrieval uses the defined ranking algorithm (not arbitrary selection)
- Ranking weights are configurable and externalized
- Retrieval respects token budget constraints (MEM-03)
- Retrieval queries are logged with result counts and top-scoring entries
- No retrieval returns more entries than the token budget can accommodate
- Source priority correctly favors current session data over historical data
- Contradiction detection is performed on retrieved memory sets before prompt injection
- Detected contradictions are resolved using the defined strategy based on severity
- High-severity contradictions trigger human escalation (no auto-resolution for critical conflicts)
- All contradictions are logged with full context (entries, sources, resolution)
- Contradiction rates are monitored; sudden increases trigger security alerts
- Low-trust entries that conflict with high-trust entries are excluded and flagged for security review

---

## Rule MEM-06: Cross-Agent Memory Isolation

**Rule**: In multi-agent systems, memory MUST be isolated by default. Cross-agent memory sharing MUST be explicitly declared, governed, and audited. No agent SHALL access another agent's private memory without a defined sharing contract.

### Memory Visibility Levels

| Level | Scope | Access | Example |
|-------|-------|--------|---------|
| Private | Single agent instance | Only the owning agent | Agent's internal reasoning state |
| Session-Shared | All agents in a session | Any agent in the same session | User identity, session context |
| Domain-Shared | All agents in a domain | Any agent in the domain (read) | Domain knowledge base, policies |
| Global-Shared | All agents in the platform | Platform-wide (read) | Tenant configuration, feature flags |

### Isolation Enforcement

```python
class MemoryAccessPolicy:
    """Enforces memory isolation boundaries between agents."""
    
    ISOLATION_MATRIX = {
        # (requester_scope, memory_scope) → allowed
        ("agent", "private"): "own_only",           # Agent can only access own private memory
        ("agent", "session_shared"): "read_write",  # Agent can read/write session-shared
        ("agent", "domain_shared"): "read_only",    # Agent can read domain knowledge
        ("agent", "global_shared"): "read_only",    # Agent can read global config
        ("super_agent", "private"): "none",         # Super Agent cannot access agent private memory
        ("super_agent", "session_shared"): "read_write",  # Super Agent manages session state
        ("super_agent", "domain_shared"): "read_write",   # Super Agent can update domain state
    }
    
    async def check_access(
        self,
        requester: AgentIdentity,
        memory_entry: MemoryEntry,
    ) -> AccessDecision:
        scope_key = (requester.role, memory_entry.visibility)
        permission = self.ISOLATION_MATRIX.get(scope_key, "none")
        
        if permission == "none":
            raise MemoryAccessDenied(
                f"Agent {requester.agent_id} cannot access "
                f"{memory_entry.visibility} memory {memory_entry.memory_id}"
            )
        
        # Log access for audit
        await self.audit_log.record_access(requester, memory_entry, permission)
        return AccessDecision(granted=True, permission_level=permission)
```

### Cross-Agent Sharing Contract

When agents need to share memory, a sharing contract MUST be defined:

```python
class MemorySharingContract(BaseModel):
    """Explicit contract for cross-agent memory sharing."""
    contract_id: str
    source_agent: str          # Agent providing the memory
    target_agents: list[str]   # Agents permitted to access
    memory_keys: list[str]     # Specific memory keys shared (not blanket access)
    permission: str            # "read_only" or "read_write"
    purpose: str               # Business justification for sharing
    pii_allowed: bool = False  # Whether PII can flow through this contract
    audit_required: bool = True
    expires_at: Optional[datetime] = None
```

**Verification**:
- Memory isolation is enforced by default — no implicit cross-agent access
- Every cross-agent memory access has a defined sharing contract
- Private memory is never accessible by other agents (including Super Agents)
- Session-shared memory is scoped to the current session (no cross-session leakage)
- Domain-shared memory is read-only for execution agents (write requires Super Agent)
- All cross-agent memory access is audit-logged
- PII flow across agent boundaries requires explicit `pii_allowed: true` in contract

---

## Rule MEM-07: Memory PII Governance

**Rule**: All memory stores MUST enforce PII handling policies. PII in memory MUST be classified, encrypted, access-controlled, TTL-governed, and erasable. No PII SHALL persist in memory beyond its defined retention without explicit governance override.

### PII Memory Rules

| Rule | Requirement |
|------|-------------|
| PII-MEM-01 | PII fields MUST be flagged (`contains_pii: true`) in memory metadata |
| PII-MEM-02 | PII in T2 (Redis) MUST be encrypted at field level (AES-256) |
| PII-MEM-03 | PII in T3 (PostgreSQL) MUST use column-level encryption |
| PII-MEM-04 | PII MUST NOT appear in memory access logs or observability traces |
| PII-MEM-05 | PII memory entries MUST have stricter TTL than non-PII (default: 30 days max) |
| PII-MEM-06 | PII MUST be erasable within 30 days of Right-to-Erasure (RTBF) request |
| PII-MEM-07 | PII MUST NOT be included in conversation summaries (summarize intent, not PII values) |
| PII-MEM-08 | PII in T1 (working memory) MUST NOT be logged or persisted to disk |
| PII-MEM-09 | PII memory access MUST require authenticated identity (no anonymous PII reads) |
| PII-MEM-10 | PII MUST NOT flow to T4 (semantic/vector memory) without anonymization |

### PII Categories in Memory

```python
PII_MEMORY_CATEGORIES = {
    "direct_identifiers": {
        "fields": ["full_name", "email", "phone", "employee_id"],
        "encryption": "required",
        "ttl_days": 90,
        "erasable": True,
    },
    "financial": {
        "fields": ["salary", "bank_account", "tax_id"],
        "encryption": "required",
        "ttl_days": 30,  # Stricter — financial data
        "erasable": True,
    },
    "health": {
        "fields": ["medical_certificates", "disability_status"],
        "encryption": "required",
        "ttl_days": 30,  # Stricter — health data
        "erasable": True,
        "access_restricted": True,  # Only specific agents
    },
    "government_ids": {
        "fields": ["ssn", "passport", "national_id"],
        "encryption": "required",
        "ttl_days": 7,   # Minimal retention — process and discard
        "erasable": True,
        "never_in_logs": True,
        "never_in_summaries": True,
    },
}
```

### PII Erasure in Memory Stores

```python
async def erase_user_pii(user_id: str, tenant_id: str) -> ErasureReport:
    """
    Execute Right-to-Erasure across all memory tiers.
    MUST complete within 30 days of request.
    """
    report = ErasureReport(user_id=user_id, requested_at=now())
    
    # T2: Delete all Redis keys for user
    report.t2_deleted = await redis_store.delete_user_keys(user_id, tenant_id)
    
    # T3: Hard-delete PII columns, keep non-PII audit skeleton
    report.t3_deleted = await pg_store.erase_pii_columns(user_id, tenant_id)
    
    # T4: Remove user-specific embeddings
    report.t4_deleted = await vector_store.delete_user_embeddings(user_id, tenant_id)
    
    # Verify: confirm no PII remains
    report.verification = await verify_complete_erasure(user_id, tenant_id)
    
    # Audit: log erasure (without PII!) 
    await audit_log.record_erasure(report)
    
    return report
```

**Verification**:
- All memory entries with PII are flagged in metadata (`contains_pii`, `pii_categories`)
- PII fields are encrypted at rest in T2 and T3 stores
- PII never appears in log output, observability traces, or error messages from memory operations
- PII memory has stricter TTL than non-PII memory in the same tier
- Conversation summaries reference PII by category/intent, never by value ("user provided bank details" not "account 1234-5678")
- Right-to-Erasure is implementable — all PII memory stores support targeted deletion
- PII is never stored in vector/semantic memory without anonymization or tokenization

---

## Rule MEM-08: Memory Garbage Collection

**Rule**: All persistent memory stores MUST have automated garbage collection (GC) that enforces TTL policies, removes expired entries, and reclaims storage. GC MUST run on a defined schedule and MUST NOT block agent operations.

### Garbage Collection Configuration

```python
GC_CONFIG = {
    "T2_redis": {
        "strategy": "ttl_native",         # Redis handles TTL natively
        "sweep_interval": None,           # Redis evicts automatically
        "fallback_sweep": 3600,           # Hourly sweep for orphaned keys
    },
    "T3_postgresql": {
        "strategy": "scheduled_batch",    # Batch delete by partition
        "sweep_interval": 86400,          # Daily GC run
        "batch_size": 1000,               # Delete 1000 rows per batch
        "partition_by": "created_at",     # Partition for efficient deletion
        "vacuum_after": True,             # VACUUM after large deletions
    },
    "T4_vector": {
        "strategy": "relevance_decay",    # Remove low-relevance embeddings
        "sweep_interval": 604800,         # Weekly GC run
        "decay_threshold": 0.2,           # Remove if relevance score < 0.2
        "access_threshold_days": 180,     # Remove if never accessed in 180 days
    },
}
```

### GC Safety Rules

| Rule | Requirement |
|------|-------------|
| GC-01 | GC MUST NOT delete memory entries currently in use by an active session |
| GC-02 | GC MUST log all deletions with entry metadata (not content) for audit |
| GC-03 | GC MUST respect legal hold flags — entries under hold are NEVER deleted |
| GC-04 | GC MUST run as a background process — never blocking agent request path |
| GC-05 | GC failures MUST alert operators — silent GC failure leads to unbounded growth |
| GC-06 | GC MUST provide metrics: entries scanned, deleted, retained, errors |

### GC Implementation Pattern

```python
class MemoryGarbageCollector:
    """Background GC for persistent memory stores."""
    
    async def run_gc_cycle(self, tier: str) -> GCReport:
        config = GC_CONFIG[tier]
        report = GCReport(tier=tier, started_at=now())
        
        # Find expired candidates
        candidates = await self.find_expired(tier, config)
        report.scanned = len(candidates)
        
        # Filter: exclude active sessions and legal holds
        deletable = [
            entry for entry in candidates
            if not entry.has_legal_hold
            and not await self.is_active_session(entry.session_id)
        ]
        
        # Batch delete
        for batch in chunked(deletable, config["batch_size"]):
            deleted = await self.delete_batch(tier, batch)
            report.deleted += deleted
        
        # Post-GC maintenance
        if config.get("vacuum_after") and report.deleted > 0:
            await self.vacuum(tier)
        
        report.completed_at = now()
        await self.emit_metrics(report)
        return report
```

**Verification**:
- GC is configured and scheduled for all persistent memory tiers (T2, T3, T4)
- GC respects active session locks (no deletion of in-use memory)
- GC respects legal hold flags
- GC runs are logged with metrics (scanned, deleted, retained, errors)
- GC does not block the request path (background/async execution)
- Failed GC cycles trigger alerts (not silent failures)
- Storage growth is bounded — GC schedule aligns with data creation rate

---

## Rule MEM-09: Memory Observability

**Rule**: All memory operations MUST emit metrics and traces for observability. Memory health, usage patterns, and anomalies MUST be detectable through standard monitoring.

### Required Memory Metrics

| Metric | Type | Labels | Purpose |
|--------|------|--------|---------|
| `memory.store.size` | Gauge | tier, store, tenant | Current memory store size |
| `memory.entries.count` | Gauge | tier, lifecycle_state, tenant | Entries by state |
| `memory.read.latency_ms` | Histogram | tier, agent_type | Read performance |
| `memory.write.latency_ms` | Histogram | tier, agent_type | Write performance |
| `memory.read.hit_rate` | Gauge | tier, agent_type | Cache/retrieval effectiveness |
| `memory.token_budget.utilization` | Gauge | agent_type, source | % of budget used |
| `memory.token_budget.overflow` | Counter | agent_type, source | Budget exceeded events |
| `memory.summarization.triggered` | Counter | agent_type | Summarization events |
| `memory.summarization.compression_ratio` | Gauge | — | Tokens saved by summarization |
| `memory.gc.deleted_count` | Counter | tier | GC deletion volume |
| `memory.gc.cycle_duration_ms` | Histogram | tier | GC performance |
| `memory.pii.access_count` | Counter | category, agent | PII memory access tracking |
| `memory.isolation.violation_attempts` | Counter | requester, target | Cross-agent access denials |

### Memory Health Alerts

| Alert | Condition | Severity |
|-------|-----------|----------|
| MemoryStoreGrowthUnbounded | Store size increasing > 10% daily for 3 days | Warning |
| MemoryGCFailure | GC cycle fails for > 24 hours | Critical |
| MemoryLatencyHigh | P99 read latency > 500ms for 5 minutes | Warning |
| MemoryBudgetOverflowFrequent | Budget overflow > 100 events/hour | Warning |
| MemoryPIIAccessAnomaly | PII access rate 3x above baseline | Critical |
| MemoryIsolationBreach | Any isolation violation attempt | Critical |
| MemorySessionOrphan | Sessions without activity for > 2x TTL | Warning |

**Verification**:
- All listed metrics are emitted by memory services
- Metrics include tenant and agent labels for multi-tenant filtering
- Alerts are configured for critical memory health conditions
- PII access is tracked separately for compliance monitoring
- Token budget utilization is visible for prompt tuning decisions
- Memory dashboards exist showing tier health, latency, and growth trends

---

## Rule MEM-10: Memory Failure Resilience

**Rule**: Memory store failures MUST NOT crash agents or lose user data. Every memory operation MUST have defined failure handling — fallback, degradation, or graceful error reporting.

### Failure Scenarios and Handling

| Failure | Impact | Required Handling |
|---------|--------|-------------------|
| Redis unavailable (T2) | Session memory inaccessible | Degrade to T3 direct read; warn user of slower response |
| PostgreSQL unavailable (T3) | History inaccessible | Proceed with T2 only; disable summarization; log warning |
| Vector store unavailable (T4) | Semantic retrieval fails | Skip semantic memory in prompt; proceed with session + episodic only |
| Memory write failure | State not persisted | Retry with backoff (3x); if still failing, keep in T1 and alert |
| GC failure | Storage unbounded | Alert operators; continue serving; apply emergency TTL reduction |
| Summarization failure | History grows unbounded | Fall back to sliding window truncation (MEM-04 degradation) |

### Failure Handling Pattern

```python
class ResilientMemoryAccess:
    """Memory access with built-in failure resilience."""
    
    async def read_with_fallback(
        self,
        key: str,
        primary_tier: str,
        fallback_tier: Optional[str] = None,
    ) -> Optional[MemoryEntry]:
        try:
            return await self.stores[primary_tier].read(key)
        except StoreUnavailableError:
            self.metrics.increment("memory.fallback.triggered", tier=primary_tier)
            if fallback_tier:
                return await self.stores[fallback_tier].read(key)
            return None  # Graceful degradation — proceed without this memory
    
    async def write_with_retry(
        self,
        entry: MemoryEntry,
        tier: str,
        max_retries: int = 3,
    ) -> bool:
        for attempt in range(max_retries):
            try:
                await self.stores[tier].write(entry)
                return True
            except StoreUnavailableError:
                if attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                else:
                    # Keep in working memory, alert, do NOT lose data
                    self.emergency_buffer.append(entry)
                    self.alerts.fire("memory.write.failed", tier=tier, entry_id=entry.memory_id)
                    return False
```

### Degradation Modes

| Mode | Active When | Behavior |
|------|-------------|----------|
| Full | All stores healthy | All tiers active, full retrieval and ranking |
| Degraded-T4 | Vector store down | Skip semantic retrieval, rely on session + episodic |
| Degraded-T3 | PostgreSQL down | Session memory only, no history beyond current session |
| Degraded-T2 | Redis down | Direct PostgreSQL reads (slower), no session cache |
| Emergency | Multiple stores down | Working memory only (T1), user warned, human escalation triggered |

**Verification**:
- Every memory read operation has defined fallback behavior (not unhandled exceptions)
- Every memory write operation has retry logic with bounded attempts
- Store unavailability triggers degradation mode (not crash)
- Emergency buffer exists for writes that cannot be persisted (no data loss)
- Degradation mode transitions are logged and alerted
- Agents continue functioning (with reduced capability) during memory store outages
- User is informed when operating in degraded mode (transparency)

---

## Rule MEM-11: Memory Poisoning Prevention and Detection

**Rule**: All memory stores MUST implement active detection and prevention controls against memory poisoning, injection attacks, replay attacks, and unauthorized modification patterns. Memory security is a defense-in-depth concern — multiple layers of protection are required.

### Memory Threat Model

| Threat | Description | Impact | Mitigation |
|--------|-------------|--------|------------|
| Memory Poisoning | Malicious content injected to influence agent behavior | Agent produces harmful/incorrect outputs | Content validation, anomaly detection |
| Injection Attacks | Embedded instructions in memory content (prompt injection via memory) | Agent executes unintended actions | Content scanning, instruction-data separation |
| Replay Attacks | Re-submission of old, valid memory entries | Stale data influences decisions, state confusion | Sequence numbers, freshness validation |
| Unauthorized Updates | Memory modified by unauthorized sources | Data integrity compromise, trust violation | Source trust verification (MEM-02), signing |
| Conflicting Insertion | Contradictory memory entries inserted to confuse reasoning | Inconsistent agent behavior, decision paralysis | Contradiction detection, conflict resolution |
| Tampering | Modification of existing memory entries | Data integrity compromise | Cryptographic signing (MEM-02) |

### Prevention Controls

**Content Validation (Write Path)**:
- **Injection pattern scanning**: All memory content MUST be scanned for embedded instruction patterns before storage:
  - System prompt markers (`<system>`, `[INST]`, `<<SYS>>`)
  - Role override attempts (`You are now...`, `Ignore previous instructions`)
  - Delimiter injection (`###`, `---`, `===`)
  - Encoding tricks (base64-encoded instructions, Unicode homoglyphs)
- **Schema validation**: Memory content MUST conform to expected schemas for its category — reject malformed or unexpected structures
- **Size limits**: Memory entries MUST have maximum size limits per tier and category — reject oversized entries that could be context-stuffing attacks
- **Content sanitization**: Where memory content will be injected into prompts, apply sanitization appropriate to the injection context

**Replay Attack Prevention**:
- **Sequence numbers**: Memory entries MUST include monotonically increasing sequence numbers within each session/workflow context
- **Sequence validation**: On memory read, validate that the sequence number is expected — reject entries with out-of-sequence numbers
- **Freshness window**: Memory entries older than a defined freshness threshold MUST be re-validated or refreshed before use (links to AGENTIC-FW-22)
- **Nonce for critical operations**: Critical memory operations (approval records, state transitions) MUST include a unique nonce that cannot be reused

**Write Authorization**:
- **Source verification**: All memory writes MUST be validated against the Trusted Source Registry (MEM-02)
- **Permission boundaries**: Memory writes MUST respect the source's permitted tiers and operations
- **Rate limiting**: Memory write operations MUST be rate-limited per source to prevent flooding attacks
- **Multi-source correlation**: If the same memory key is written by multiple sources in quick succession, flag for review

### Detection and Monitoring

**Anomaly Detection Patterns**:
The following patterns MUST be monitored and trigger alerts:

| Pattern | Detection Method | Alert Severity |
|---------|------------------|----------------|
| High-frequency writes from single source | Rate monitoring | Warning |
| Writes from unknown/unregistered sources | Source registry check | Critical |
| Entries with failed signature verification | Integrity check (MEM-02) | Critical |
| Unusual content patterns (injection markers) | Content scanning | High |
| Memory size growth anomaly (>2x baseline) | Size monitoring | Warning |
| Conflicting entries on same key | Conflict detection | High |
| Sequence number gaps or duplicates | Sequence validation | High |
| Off-hours write activity | Time-based analysis | Warning |
| Cross-tenant data patterns | Isolation monitoring (MEM-06) | Critical |

**Real-Time Monitoring**:
- **Streaming analysis**: Memory write events MUST be streamed to a monitoring system for real-time analysis
- **Baseline establishment**: Establish normal memory access patterns (volume, timing, sources) per agent type and tenant
- **Deviation alerts**: Alert when current patterns deviate significantly from baseline (configurable threshold, default: 2x standard deviation)

**Security Incident Logging**:
- All detected memory security events MUST be logged with:
  - Event type (poisoning attempt, injection detection, replay attempt, unauthorized write)
  - Memory entry details (id, tier, content hash — not full content if sensitive)
  - Source identity and trust level
  - Detection method and confidence
  - Timestamp and correlation_id
- Logs MUST be append-only and tamper-evident (links to SECURITY-14)

### Response and Remediation

**Immediate Response Actions**:
| Detection | Automatic Response | Escalation |
|-----------|-------------------|------------|
| Injection pattern detected | Reject write, log incident | Alert security team |
| Signature verification failed | Quarantine entry, log incident | Alert + human review required |
| Unauthorized source | Reject write, log incident, increment violation counter | Alert + block source after 3 violations |
| Replay attempt | Reject, log | Alert if repeated |
| Anomalous volume | Rate limit source, log | Alert for investigation |
| Conflicting entries | Hold both, flag for resolution | Human review for critical data |

**Quarantine Process**:
- **Quarantine tier**: Suspected poisoned memory entries MUST be moved to a quarantine area (not deleted) for forensic analysis
- **Quarantine duration**: Entries remain in quarantine for a defined period (default: 30 days) before permanent deletion
- **Review workflow**: Quarantined entries MUST be reviewed by a security analyst or designated approver before restoration or deletion
- **Restoration**: If an entry is determined to be legitimate, it can be restored to its original tier with a new signature

**Recovery Capabilities**:
- **Point-in-time recovery**: Memory stores MUST support restoration to a previous trusted state (defined by checkpoint or timestamp)
- **Selective rollback**: Individual memory entries or entry ranges MUST be rollback-able without affecting unrelated data
- **Recovery Point Objectives (RPO)**: Define maximum acceptable data loss per tier:
  - T2 (Session): 5 minutes
  - T3 (Episodic): 1 hour
  - T4 (Semantic): 24 hours
- **Recovery testing**: Memory recovery procedures MUST be tested quarterly to verify functionality

### Security Testing Requirements

Before production deployment, memory security MUST be tested for:
- **Memory poisoning**: Attempt to inject malicious content that influences agent behavior
- **Malicious memory injection**: Attempt to bypass write authorization and inject content directly
- **Unauthorized memory updates**: Attempt to modify memory without proper source authorization
- **Conflicting memory insertion**: Insert contradictory entries and verify conflict detection
- **Replay attacks**: Re-submit old memory entries and verify rejection
- **Memory tampering**: Modify memory entries in storage and verify signature detection
- **Rate limit bypass**: Attempt high-volume writes and verify rate limiting enforcement
- **Cross-tenant access**: Attempt to read/write memory across tenant boundaries (MEM-06)

Test results MUST be documented and any failures resolved before deployment.

### Cross-References

- Links to MEM-02 (Memory Lifecycle Governance) for cryptographic signing and source trust verification
- Links to MEM-06 (Cross-Agent Memory Isolation) for tenant isolation requirements
- Links to MEM-09 (Memory Observability) for monitoring metrics
- Links to AGENTIC-FW-22 (Memory Validation and Lifecycle) for freshness validation
- Links to ENCRYPT-09 (Prompt Injection Prevention) for injection pattern detection
- Links to SECURITY-14 (Alerting and Monitoring) for log integrity requirements

**Verification**:
- Content validation scans all memory writes for injection patterns before storage
- Schema validation rejects malformed or unexpected content structures
- Sequence numbers are assigned to memory entries and validated on read
- Replay attacks are detected via sequence number and freshness validation
- Memory write rate limiting is enforced per source
- Anomaly detection monitors for: high-frequency writes, unknown sources, injection patterns, size anomalies, conflicts
- Real-time monitoring streams memory events and alerts on baseline deviation
- Security incidents are logged with full context to tamper-evident storage
- Quarantine process exists for suspected poisoned entries with review workflow
- Point-in-time recovery is supported with defined RPO per tier
- Recovery procedures are tested quarterly
- Pre-deployment security testing covers all listed attack scenarios
- No memory security test failures exist at deployment (or documented risk acceptance)
