---
{"aidlc_policy": {"activation": "source", "dependencies": ["memory-management"], "id": "context-management", "opt_in": "tfo-standards/01-application-architecture/context/context-management.opt-in.md", "phases": ["inception", "plan"], "triggers": ["conversational agents, context assembly, or multiple channels"]}}
---
# Context Management Extension

## Overview

Defines the architecture, governance, and implementation patterns for agent execution context in multi-agent, multi-channel conversational systems. Context is the **assembled, validated, and scoped information package** delivered to an agent at invocation time — distinct from memory (stored data) and prompts (instructions).

**Enforcement**: Applied across all agent invocations, workflow transitions, and channel handoffs. Context rules are cross-cutting and interact with Memory, Security, Multi-Tenancy, and Observability extensions.

### Language Neutrality

The rules in this document are **language-neutral**. The normative content is the rule statements, ASCII diagrams, tables, and **Verification** criteria. All code blocks are **reference implementations in Python** — they illustrate the required behaviour and are not themselves requirements.

A compliant implementation in any approved backend language (see `approved-tech-stack.md`) satisfies these rules by meeting the verification criteria, not by mirroring the Python idioms. When implementing in a non-Python stack:

- Use your language's **typed schema/validation framework** wherever the reference uses Pydantic (e.g., records + FluentValidation in .NET, Zod in TypeScript)
- Use your language's **immutability primitives** wherever the reference uses `__setattr__` override (e.g., `init`-only properties in .NET, `Object.freeze()` in JS/TS)
- Use your language's **async pipeline pattern** wherever the reference uses `async def` pipeline stages (e.g., middleware pipeline in ASP.NET Core, async middleware in Express/Fastify)

For language-specific implementation guidance, refer to the corresponding tech-stack extension (`python-backend-stack.md`, `dotnet-backend-stack.md`). Those documents translate platform-wide patterns into idiomatic constructs for their language.

> **OSS Dependency Governance**: Any third-party library or framework used to implement these rules — whether schema validation, immutability enforcement, hashing, or pipeline orchestration — MUST be open-source under an MIT-compatible license (MIT, BSD-2-Clause, Apache-2.0) and MUST pass the Black Duck OSS scan before inclusion. Components with copyleft (GPL, LGPL, AGPL), SSPL, or unapproved licenses are prohibited. Refer to `security-code-scanning.md` for the full OSS license scanning policy and remediation SLAs.

---

## Rule CTX-01: Context Assembly Pipeline

**Rule**: Every agent invocation MUST receive context assembled through a defined pipeline. Context MUST NOT be ad-hoc or informally constructed. The assembly pipeline MUST be deterministic, auditable, and consistently ordered.

### Context Assembly Stages

```
┌──────────────────────────────────────────────────────────────────────┐
│                    CONTEXT ASSEMBLY PIPELINE                          │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Stage 1: Identity Resolution                                        │
│  ┌─────────────────────────────────────────────────────────┐        │
│  │ Auth token → User identity → Tenant → Roles → Permissions │       │
│  └─────────────────────────────────────────────────────────┘        │
│                           ↓                                          │
│  Stage 2: Session State Retrieval                                    │
│  ┌─────────────────────────────────────────────────────────┐        │
│  │ Session ID → Active state → Gathered fields → Workflow pos │       │
│  └─────────────────────────────────────────────────────────┘        │
│                           ↓                                          │
│  Stage 3: Conversation History Assembly                              │
│  ┌─────────────────────────────────────────────────────────┐        │
│  │ Summary (if exists) + Recent N messages (per MEM-04)      │       │
│  └─────────────────────────────────────────────────────────┘        │
│                           ↓                                          │
│  Stage 4: Domain Knowledge Retrieval                                 │
│  ┌─────────────────────────────────────────────────────────┐        │
│  │ Query → RAG retrieval → Ranked results (per MEM-05)       │       │
│  └─────────────────────────────────────────────────────────┘        │
│                           ↓                                          │
│  Stage 5: Context Enrichment                                         │
│  ┌─────────────────────────────────────────────────────────┐        │
│  │ Tenant config → Feature flags → Agent capabilities → Tools │       │
│  └─────────────────────────────────────────────────────────┘        │
│                           ↓                                          │
│  Stage 6: Context Validation & Minimization                          │
│  ┌─────────────────────────────────────────────────────────┐        │
│  │ Schema check → PII minimization → Budget enforcement       │       │
│  └─────────────────────────────────────────────────────────┘        │
│                           ↓                                          │
│  Stage 7: Context Freeze (Immutable Snapshot)                        │
│  ┌─────────────────────────────────────────────────────────┐        │
│  │ Version stamp → Hash → Correlation ID assignment           │       │
│  └─────────────────────────────────────────────────────────┘        │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

### Pipeline Implementation

```python
class ContextAssemblyPipeline:
    """Assembles execution context through ordered stages."""
    
    def __init__(self, stages: list[ContextStage]):
        self.stages = stages  # Ordered list of assembly stages
    
    async def assemble(
        self,
        request: IncomingRequest,
        agent_type: str,
    ) -> AgentContext:
        """
        Execute all assembly stages in order.
        Each stage enriches the context object.
        Pipeline is deterministic — same inputs produce same context.
        """
        context = AgentContext(
            correlation_id=generate_correlation_id(),
            assembled_at=now(),
            agent_type=agent_type,
        )
        
        for stage in self.stages:
            try:
                context = await stage.execute(context, request)
            except StageFailureError as e:
                context = await self.handle_stage_failure(stage, context, e)
        
        # Freeze: context is now immutable for this invocation
        context.freeze()
        return context

# Standard pipeline for domain agents
DOMAIN_AGENT_PIPELINE = ContextAssemblyPipeline(stages=[
    IdentityResolutionStage(),
    SessionStateRetrievalStage(),
    ConversationHistoryStage(),
    DomainKnowledgeRetrievalStage(),
    ContextEnrichmentStage(),
    ValidationAndMinimizationStage(),
    ContextFreezeStage(),
])
```

### Assembled Context Structure

```python
class AgentContext(BaseModel):
    """The complete context object delivered to an agent at invocation time."""
    
    # --- Metadata ---
    correlation_id: str                    # Unique ID for this invocation
    assembled_at: datetime                 # Assembly timestamp
    agent_type: str                        # Target agent type
    context_version: str                   # Schema version
    context_hash: Optional[str] = None     # Integrity hash (set at freeze)
    
    # --- Stage 1: Identity ---
    identity: IdentityContext              # User, tenant, roles, permissions
    
    # --- Stage 2: Session ---
    session: SessionContext                # Session state, workflow position
    
    # --- Stage 3: Conversation ---
    conversation: ConversationContext      # History, summaries, recent messages
    
    # --- Stage 4: Domain Knowledge ---
    knowledge: KnowledgeContext            # Retrieved domain knowledge
    
    # --- Stage 5: Enrichment ---
    enrichment: EnrichmentContext          # Tenant config, features, capabilities
    
    # --- Stage 6: Validation Result ---
    validation: ValidationResult           # Schema compliance, PII audit
    
    # --- Immutability ---
    _frozen: bool = False
    
    def freeze(self):
        self.context_hash = self._compute_hash()
        self._frozen = True
    
    def __setattr__(self, key, value):
        if getattr(self, '_frozen', False) and key != '_frozen':
            raise ContextMutationError(f"Context is frozen. Cannot modify '{key}'")
        super().__setattr__(key, value)
```

**Verification**:
- Every agent invocation goes through the context assembly pipeline
- Pipeline stages execute in defined order (identity → session → history → knowledge → enrichment → validation → freeze)
- No agent receives informally constructed context (no dict literals passed as context)
- Context assembly is deterministic — same inputs produce same output
- Failed stages have defined fallback behavior (not silent failures)
- Assembled context includes correlation_id for tracing

---

## Rule CTX-02: Context Schema Validation

**Rule**: Every context object MUST be validated against a typed schema before delivery to an agent. Schema violations MUST be blocking — agents SHALL NOT receive malformed context. Schemas MUST be versioned.

### Schema Definition Pattern

```python
from pydantic import BaseModel, validator, Field
from typing import Optional
from datetime import datetime

class IdentityContext(BaseModel):
    """Schema for identity portion of agent context."""
    user_id: str = Field(..., min_length=1)
    tenant_id: str = Field(..., min_length=1)
    employee_id: Optional[str] = None
    roles: list[str] = Field(default_factory=list)
    permissions: list[str] = Field(default_factory=list)
    auth_method: str                       # "oauth2", "sso", "api_key"
    auth_verified_at: datetime
    channel: str                           # "chat", "voice", "email", "web", "mobile", "whatsapp"
    
    @validator("channel")
    def validate_channel(cls, v):
        allowed = {"chat", "voice", "email", "web", "mobile", "whatsapp"}
        if v not in allowed:
            raise ValueError(f"Invalid channel: {v}. Must be one of {allowed}")
        return v

class SessionContext(BaseModel):
    """Schema for session portion of agent context."""
    session_id: str = Field(..., min_length=1)
    session_state: str = Field(default="active")  # active, halted, resuming
    workflow_position: Optional[str] = None        # Current node in workflow graph
    gathered_fields: dict = Field(default_factory=dict)  # Fields collected so far
    pending_fields: list[str] = Field(default_factory=list)  # Fields still needed
    created_at: datetime
    last_activity_at: datetime
    turn_count: int = Field(ge=0)
    
    @validator("session_state")
    def validate_state(cls, v):
        allowed = {"active", "halted", "resuming", "expired"}
        if v not in allowed:
            raise ValueError(f"Invalid session state: {v}")
        return v

class ConversationContext(BaseModel):
    """Schema for conversation history in context."""
    summary: Optional[str] = None               # Compressed history (from MEM-04)
    recent_messages: list[MessageEntry] = Field(default_factory=list)
    message_count_total: int = Field(ge=0)      # Total messages in session
    last_user_message: str                      # Current user input
    last_agent_response: Optional[str] = None   # Previous agent response
    
class MessageEntry(BaseModel):
    """Single message in conversation context."""
    role: str                     # "user", "agent", "system"
    content: str
    timestamp: datetime
    agent_id: Optional[str] = None  # Which agent generated this (if agent role)

class KnowledgeContext(BaseModel):
    """Schema for retrieved domain knowledge in context."""
    retrieved_documents: list[RetrievedDocument] = Field(default_factory=list)
    retrieval_query: Optional[str] = None
    retrieval_score_threshold: float = 0.7
    total_candidates: int = 0
    
class RetrievedDocument(BaseModel):
    """Single retrieved knowledge document."""
    document_id: str
    title: str
    content: str
    relevance_score: float = Field(ge=0.0, le=1.0)
    source: str                     # "knowledge_base", "policy", "faq"
    metadata: dict = Field(default_factory=dict)

class EnrichmentContext(BaseModel):
    """Schema for context enrichment data."""
    tenant_config: dict = Field(default_factory=dict)     # Tenant-specific settings
    feature_flags: dict = Field(default_factory=dict)     # Active feature flags
    available_tools: list[str] = Field(default_factory=list)  # Tools agent can invoke
    agent_capabilities: list[str] = Field(default_factory=list)  # What this agent can do
    domain_agents_available: list[str] = Field(default_factory=list)  # Peer agents
```

### Schema Versioning

```python
CONTEXT_SCHEMA_VERSIONS = {
    "1.0.0": AgentContext_v1,
    "1.1.0": AgentContext_v1_1,  # Added knowledge retrieval scores
    "2.0.0": AgentContext_v2,    # Breaking: restructured session state
}

# Context version is set at assembly time
# Agents declare which schema versions they support
AGENT_SCHEMA_COMPATIBILITY = {
    "leave_management_agent": ["1.1.0", "2.0.0"],
    "policy_compliance_agent": ["1.1.0", "2.0.0"],
    "orchestrator_super_agent": ["2.0.0"],  # Latest only
}
```

**Verification**:
- All context components have Pydantic (or equivalent typed) schema definitions
- Context validation runs before agent invocation (never after)
- Schema validation failures are blocking — agent does not execute with invalid context
- Schemas are versioned — breaking changes increment major version
- Agents declare schema version compatibility
- Validation errors are logged with field-level detail for debugging

---

## Rule CTX-03: Context Propagation Rules

**Rule**: Context propagation between agents in a workflow MUST follow explicit rules. Each boundary (Super Agent → Agent, Agent → Tool, Agent → Agent) MUST have a defined propagation contract specifying what context crosses the boundary, what is transformed, and what is excluded.

### Propagation Boundaries

```
┌──────────────────────────────────────────────────────────────────────┐
│                    CONTEXT PROPAGATION CHAIN                          │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  [Request] ──→ [Super Agent Context] ──→ [Agent Context] ──→ [Tool] │
│                                                                      │
│  Boundary 1:         Boundary 2:           Boundary 3:               │
│  Request → SA        SA → Agent            Agent → Tool              │
│  (Full assembly)     (Scoped down)         (Minimal)                 │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

### Propagation Contracts

```python
class PropagationContract(BaseModel):
    """Defines what context crosses a boundary."""
    boundary: str                          # "request_to_super_agent", "super_agent_to_agent", "agent_to_tool"
    propagated_fields: list[str]           # Fields that cross this boundary
    excluded_fields: list[str]             # Fields explicitly blocked
    transformed_fields: dict[str, str]     # field → transformation rule
    added_fields: list[str]               # Fields added at this boundary
    pii_allowed: bool                     # Whether PII crosses this boundary

# Contract: Super Agent → Agent
SA_TO_AGENT_CONTRACT = PropagationContract(
    boundary="super_agent_to_agent",
    propagated_fields=[
        "identity.user_id",
        "identity.tenant_id",
        "identity.roles",
        "identity.channel",
        "session.session_id",
        "session.session_state",
        "session.gathered_fields",
        "session.pending_fields",
        "conversation.summary",
        "conversation.recent_messages",
        "conversation.last_user_message",
        "enrichment.tenant_config",
        "enrichment.available_tools",
    ],
    excluded_fields=[
        "identity.permissions",          # Agent doesn't need full permission set
        "enrichment.domain_agents_available",  # Agent doesn't need peer awareness
        "knowledge.total_candidates",    # Internal metric, not needed by agent
    ],
    transformed_fields={
        "conversation.recent_messages": "limit_to_last_10",   # Agent gets fewer messages
        "knowledge.retrieved_documents": "filter_by_agent_domain",  # Only relevant docs
    },
    added_fields=[
        "delegation.delegated_by",       # Which Super Agent delegated
        "delegation.delegated_at",       # When delegation happened
        "delegation.expected_output",    # What the Super Agent expects back
    ],
    pii_allowed=True,  # Agent may need PII for task execution
)

# Contract: Agent → Tool
AGENT_TO_TOOL_CONTRACT = PropagationContract(
    boundary="agent_to_tool",
    propagated_fields=[
        "identity.user_id",
        "identity.tenant_id",
        "session.session_id",
        "correlation_id",
    ],
    excluded_fields=[
        "conversation.*",               # Tools don't need conversation history
        "knowledge.*",                  # Tools don't need domain knowledge
        "enrichment.*",                 # Tools don't need config
        "identity.roles",              # Tools check auth via gateway, not context
        "identity.permissions",
    ],
    transformed_fields={},
    added_fields=[
        "tool_input",                   # Specific input for this tool call
        "tool_timeout",                 # Timeout for this invocation
    ],
    pii_allowed=False,  # Tools get PII only via explicit tool_input (minimized)
)
```

### Propagation Enforcement

```python
class ContextPropagator:
    """Enforces propagation contracts at boundaries."""
    
    async def propagate(
        self,
        source_context: AgentContext,
        contract: PropagationContract,
        additional_fields: dict = None,
    ) -> AgentContext:
        """
        Create a new context by applying propagation contract.
        Only propagated_fields cross the boundary.
        """
        target_context = AgentContext(
            correlation_id=source_context.correlation_id,
            assembled_at=now(),
            context_version=source_context.context_version,
        )
        
        # Copy propagated fields
        for field_path in contract.propagated_fields:
            value = get_nested_field(source_context, field_path)
            set_nested_field(target_context, field_path, value)
        
        # Apply transformations
        for field_path, transform_rule in contract.transformed_fields.items():
            value = get_nested_field(target_context, field_path)
            transformed = apply_transform(value, transform_rule)
            set_nested_field(target_context, field_path, transformed)
        
        # Add boundary-specific fields
        if additional_fields:
            for field, value in additional_fields.items():
                set_nested_field(target_context, field, value)
        
        # Validate: ensure no excluded fields leaked
        for field_path in contract.excluded_fields:
            if has_field(target_context, field_path):
                raise PropagationViolation(f"Excluded field '{field_path}' leaked through boundary")
        
        # PII check
        if not contract.pii_allowed and target_context.contains_pii():
            raise PropagationViolation("PII crossed a no-PII boundary")
        
        target_context.freeze()
        return target_context
```

**Verification**:
- Every agent boundary has a defined propagation contract
- Excluded fields NEVER appear in downstream context (blocking violation)
- PII does not cross boundaries where `pii_allowed=False`
- Transformations are applied consistently (e.g., message limiting)
- Propagation events are logged with source/target and field counts
- No context is informally passed (bypassing the propagation contract)
- Tools receive minimal context — only identity, session_id, and tool_input

---

## Rule CTX-04: Cross-Channel Context Continuity

**Rule**: When a user switches channels mid-conversation (e.g., starts on WhatsApp, continues on Web), the system MUST maintain context continuity. Core context MUST transfer seamlessly. Channel-specific formatting MUST be adapted without losing semantic content.

### Cross-Channel Context Architecture

```
┌────────────┐     ┌────────────────────┐     ┌────────────┐
│  WhatsApp  │────→│                    │←────│    Web     │
│  Channel   │     │  Context Continuity │     │  Channel   │
│  Adapter   │     │       Store         │     │  Adapter   │
└────────────┘     │                    │     └────────────┘
                   │  (Channel-Agnostic  │
┌────────────┐     │   Context State)    │     ┌────────────┐
│   Voice    │────→│                    │←────│   Email    │
│  Channel   │     └────────────────────┘     │  Channel   │
│  Adapter   │                                │  Adapter   │
└────────────┘                                └────────────┘
```

### Context Continuity Schema

```python
class ChannelAgnosticContext(BaseModel):
    """The channel-independent context that persists across channel switches."""
    
    # Core identity (always preserved)
    user_id: str
    tenant_id: str
    session_id: str
    
    # Conversation state (always preserved)
    active_intent: Optional[str] = None          # Current business intent
    active_workflow: Optional[str] = None         # Workflow in progress
    workflow_position: Optional[str] = None       # Step in workflow
    gathered_fields: dict = Field(default_factory=dict)  # Data collected
    pending_fields: list[str] = Field(default_factory=list)
    
    # Case context (always preserved)
    active_case_id: Optional[str] = None
    case_status: Optional[str] = None
    
    # Conversation summary (preserved, channel formatting stripped)
    conversation_summary: Optional[str] = None
    total_turns: int = 0
    
    # Channel metadata (updated on switch)
    originating_channel: str                     # Where conversation started
    current_channel: str                         # Current active channel
    channel_history: list[ChannelSwitch] = Field(default_factory=list)
    
class ChannelSwitch(BaseModel):
    """Records a channel transition."""
    from_channel: str
    to_channel: str
    switched_at: datetime
    reason: Optional[str] = None  # "user_initiated", "failover", "escalation"
    context_fields_transferred: int
    context_fields_lost: int  # Should always be 0
```

### Channel Switch Protocol

```python
class ChannelContextTransfer:
    """Manages context transfer when user switches channels."""
    
    async def transfer(
        self,
        user_id: str,
        from_channel: str,
        to_channel: str,
    ) -> TransferResult:
        """
        Transfer context from one channel to another.
        
        1. Load channel-agnostic context from persistence store
        2. Adapt any channel-specific elements to new channel
        3. Generate channel-appropriate greeting acknowledging continuity
        4. Log the transfer for audit
        """
        # Load persistent context
        context = await self.context_store.load_agnostic(user_id)
        
        if not context:
            return TransferResult(success=False, reason="no_active_context")
        
        # Adapt channel-specific elements
        adapted_context = await self.adapt_for_channel(context, to_channel)
        
        # Update channel metadata
        adapted_context.current_channel = to_channel
        adapted_context.channel_history.append(ChannelSwitch(
            from_channel=from_channel,
            to_channel=to_channel,
            switched_at=now(),
            reason="user_initiated",
            context_fields_transferred=count_fields(adapted_context),
            context_fields_lost=0,
        ))
        
        # Generate continuity acknowledgment
        greeting = self.generate_continuity_message(adapted_context, to_channel)
        
        # Persist updated context
        await self.context_store.save_agnostic(adapted_context)
        
        return TransferResult(
            success=True,
            context=adapted_context,
            continuity_message=greeting,
        )
    
    def generate_continuity_message(
        self,
        context: ChannelAgnosticContext,
        channel: str,
    ) -> str:
        """Generate channel-appropriate 'welcome back' message."""
        if context.active_intent and context.workflow_position:
            return (
                f"I see you were working on {context.active_intent}. "
                f"We're at the step where {context.workflow_position}. "
                f"Would you like to continue?"
            )
        return "Welcome back! I have your previous conversation context ready."
```

### Channel-Specific Adaptations

| Element | WhatsApp | Voice | Web | Email |
|---------|----------|-------|-----|-------|
| Message length | Truncate to 4096 chars | Spoken-length summaries | Full content | Full + formatting |
| Rich content | Links only (no embeds) | Read aloud, skip visual | Full rich UI | HTML formatted |
| File handling | Link to secure portal | Describe, offer follow-up | Inline preview | Attachment |
| Multi-step forms | One field per message | One field per turn | Full form render | Structured sections |
| Context summary | 2-3 sentences max | Brief verbal recap | Expandable panel | Summary paragraph |

**Verification**:
- Channel-agnostic context is persisted independently of any single channel
- Channel switch preserves ALL core context fields (identity, workflow state, gathered data)
- Zero context fields are lost during channel transfer (`context_fields_lost` = 0 always)
- Channel switches are logged with full audit trail
- Continuity messages are generated acknowledging previous progress
- Channel-specific formatting is adapted without semantic loss
- User identity is re-verified on channel switch (security requirement)

---

## Rule CTX-05: Context Data Minimization

**Rule**: Agents MUST receive the minimum context necessary to perform their specific task. Context MUST follow the principle of least privilege — no agent receives data it does not need. Excessive context is a security risk and a performance cost.

### Data Minimization Matrix

```python
# Define what each agent type NEEDS vs. what it MUST NOT receive
AGENT_CONTEXT_NEEDS = {
    "orchestrator_super_agent": {
        "needs": [
            "identity.user_id", "identity.tenant_id", "identity.channel",
            "session.session_state", "session.workflow_position",
            "conversation.last_user_message", "conversation.summary",
            "enrichment.domain_agents_available",
        ],
        "must_not_receive": [
            "identity.employee_id",         # SA doesn't process employee data
            "session.gathered_fields.*",    # SA delegates, doesn't process fields
            "knowledge.retrieved_documents", # SA doesn't do domain reasoning
        ],
    },
    "leave_management_agent": {
        "needs": [
            "identity.user_id", "identity.tenant_id", "identity.employee_id",
            "session.gathered_fields", "session.pending_fields",
            "conversation.recent_messages", "conversation.last_user_message",
            "knowledge.retrieved_documents",  # Leave policies
            "enrichment.available_tools",
        ],
        "must_not_receive": [
            "identity.permissions",          # Agent checks via tool, not context
            "enrichment.domain_agents_available",  # Not an orchestrator
            "conversation.full_history",     # Only summary + recent
        ],
    },
    "classification_agent": {
        "needs": [
            "identity.tenant_id", "identity.channel",
            "conversation.last_user_message",
            "conversation.recent_messages",   # Last 3 for context
            "enrichment.domain_agents_available",  # Needs to know routing targets
        ],
        "must_not_receive": [
            "identity.employee_id",          # Classification doesn't need PII
            "session.gathered_fields",       # Classification doesn't process state
            "knowledge.*",                   # Classification uses intent, not knowledge
        ],
    },
}
```

### Minimization Enforcement

```python
class ContextMinimizer:
    """Strips context to minimum necessary for the target agent."""
    
    async def minimize(
        self,
        full_context: AgentContext,
        agent_type: str,
    ) -> AgentContext:
        needs = AGENT_CONTEXT_NEEDS[agent_type]
        
        minimized = AgentContext(
            correlation_id=full_context.correlation_id,
            assembled_at=full_context.assembled_at,
            context_version=full_context.context_version,
            agent_type=agent_type,
        )
        
        # Copy only what's needed
        for field_path in needs["needs"]:
            value = get_nested_field(full_context, field_path)
            if value is not None:
                set_nested_field(minimized, field_path, value)
        
        # Verify nothing prohibited leaked
        for field_path in needs["must_not_receive"]:
            if has_field(minimized, field_path):
                raise MinimizationViolation(
                    f"Agent '{agent_type}' must not receive field '{field_path}'"
                )
        
        # Log minimization stats
        original_size = count_tokens(full_context.json())
        minimized_size = count_tokens(minimized.json())
        self.metrics.gauge(
            "context.minimization.ratio",
            minimized_size / original_size,
            agent_type=agent_type,
        )
        
        return minimized
```

**Verification**:
- Every agent type has a defined needs/must_not_receive specification
- Context minimization runs before every agent invocation
- Agents do not receive fields listed in `must_not_receive` (blocking violation)
- PII-containing fields are only included when the agent explicitly needs them for task execution
- Minimization ratio is tracked (metric) — agents should receive << 100% of available context
- Super Agents do NOT receive agent-level detail context (orchestration, not execution)
- Tools receive absolute minimum (identity + tool_input only, per CTX-03)

---

## Rule CTX-06: Intent Transition Context

**Rule**: When user intent changes mid-conversation (routing to a different agent or workflow), the system MUST preserve relevant context from the previous intent while clearly delineating the transition. Previous intent context MUST NOT contaminate the new intent's reasoning.

### Intent Transition Scenarios

| Scenario | Example | Context Action |
|----------|---------|----------------|
| Clean transition | "Actually, I want to check my leave balance instead" | Archive current, start fresh with identity + summary |
| Related transition | "Now that leave is approved, can you update my address?" | Carry forward decisions, start new workflow |
| Escalation | "This isn't working, let me talk to someone" | Preserve full context for human handoff |
| Return | "Back to my leave request" | Restore previous workflow state |

### Intent Transition Context Package

```python
class IntentTransitionContext(BaseModel):
    """Context package created during intent transitions."""
    
    # Transition metadata
    transition_id: str
    from_intent: str
    to_intent: str
    transition_type: str        # "clean", "related", "escalation", "return"
    transitioned_at: datetime
    reason: Optional[str] = None
    
    # Preserved from previous intent (selective)
    preserved_identity: IdentityContext          # Always preserved
    preserved_summary: str                       # Compressed summary of previous interaction
    preserved_decisions: list[str]               # Key decisions/outcomes from previous intent
    preserved_gathered_data: dict                # Relevant data collected (if related)
    
    # Archived (available for recall, not in active context)
    archived_workflow_state: Optional[dict] = None
    archived_messages: Optional[list] = None
    
    # New intent initialization
    new_intent_context: Optional[dict] = None    # Fresh context for new intent

class IntentTransitionManager:
    """Manages context during intent transitions."""
    
    async def transition(
        self,
        current_context: AgentContext,
        new_intent: str,
        transition_type: str,
    ) -> IntentTransitionContext:
        
        # Generate summary of current conversation for preservation
        summary = await self.summarize_for_transition(current_context)
        
        # Extract decisions made (important for context continuity)
        decisions = await self.extract_key_decisions(current_context)
        
        # Determine what gathered data is relevant to new intent
        relevant_data = self.filter_relevant_data(
            current_context.session.gathered_fields,
            new_intent,
        )
        
        # Archive full state (for potential "return" transition)
        archived_state = self.archive_workflow_state(current_context)
        
        transition = IntentTransitionContext(
            transition_id=generate_id(),
            from_intent=current_context.session.active_intent,
            to_intent=new_intent,
            transition_type=transition_type,
            transitioned_at=now(),
            preserved_identity=current_context.identity,
            preserved_summary=summary,
            preserved_decisions=decisions,
            preserved_gathered_data=relevant_data,
            archived_workflow_state=archived_state,
        )
        
        # Persist for audit and potential return
        await self.persistence.save_transition(transition)
        
        return transition
```

### Transition Contamination Prevention

```python
# Anti-contamination rules during intent transition
TRANSITION_CONTAMINATION_RULES = {
    "clean": {
        # Clean break: new intent gets NO previous workflow state
        "carry_forward": ["identity", "summary"],
        "exclude": ["gathered_fields", "workflow_position", "pending_fields", "knowledge"],
        "reasoning_barrier": True,  # Previous intent reasoning MUST NOT influence new intent
    },
    "related": {
        # Related: carry forward decisions and relevant data only
        "carry_forward": ["identity", "summary", "decisions", "relevant_gathered_fields"],
        "exclude": ["workflow_position", "pending_fields", "knowledge"],
        "reasoning_barrier": True,  # Still separate reasoning
    },
    "escalation": {
        # Escalation: full context for human
        "carry_forward": ["identity", "summary", "gathered_fields", "workflow_position", "messages"],
        "exclude": [],
        "reasoning_barrier": False,  # Human needs full picture
    },
    "return": {
        # Return to previous: restore archived state
        "carry_forward": ["identity"],
        "restore_from_archive": True,  # Restore full previous state
        "exclude": [],
        "reasoning_barrier": False,
    },
}
```

**Verification**:
- Intent transitions are explicitly detected and handled (not implicit)
- Previous intent context does not contaminate new intent reasoning (reasoning barrier enforced)
- Identity always carries forward (user doesn't re-authenticate)
- Key decisions and relevant data are preserved for related transitions
- Full context is archived for potential "return" transitions
- Escalation to human includes complete context (no information loss)
- Transitions are logged with before/after context snapshots

---

## Rule CTX-07: Context Immutability

**Rule**: Once context is assembled and delivered to an agent, it MUST be immutable for the duration of that invocation. Agents MUST NOT mutate their received context. Output from agent execution creates NEW state — it does not modify input context.

### Immutability Enforcement

```python
class ImmutableContext:
    """Context that cannot be modified after freeze."""
    
    _frozen: bool = False
    _freeze_hash: Optional[str] = None
    
    def freeze(self) -> str:
        """Freeze context — no further modifications allowed."""
        self._freeze_hash = hashlib.sha256(
            self.json().encode()
        ).hexdigest()
        self._frozen = True
        return self._freeze_hash
    
    def verify_integrity(self) -> bool:
        """Verify context has not been tampered with since freeze."""
        current_hash = hashlib.sha256(
            self.json(exclude={"_freeze_hash", "_frozen"}).encode()
        ).hexdigest()
        return current_hash == self._freeze_hash
    
    def __setattr__(self, key, value):
        if key.startswith('_'):
            super().__setattr__(key, value)
            return
        if getattr(self, '_frozen', False):
            raise ContextMutationError(
                f"Cannot modify frozen context field '{key}'. "
                f"Agent output should create new state, not modify input context."
            )
        super().__setattr__(key, value)
```

### Context vs. Output Separation

```
┌──────────────────────────────────────────────────────────────┐
│                   AGENT EXECUTION MODEL                        │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  [Input Context] ──→ [Agent Logic] ──→ [Output/State Delta]  │
│   (IMMUTABLE)         (processing)      (NEW object)         │
│                                                              │
│  Context is READ-ONLY input.                                 │
│  Agent produces OUTPUT that becomes NEW STATE.               │
│  Original context is preserved for audit.                    │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

```python
class AgentOutput(BaseModel):
    """What an agent produces — separate from input context."""
    correlation_id: str                     # Links to input context
    agent_id: str
    executed_at: datetime
    
    # Results
    response_message: Optional[str] = None  # User-facing response
    tool_calls: list[ToolCall] = []         # Tools invoked
    tool_results: list[ToolResult] = []     # Tool outcomes
    
    # State delta (what changed — applied AFTER execution)
    state_updates: dict = {}               # Fields to update in session
    new_gathered_fields: dict = {}         # New data collected this turn
    resolved_pending_fields: list[str] = [] # Fields no longer pending
    
    # Routing decisions
    next_agent: Optional[str] = None       # Delegation target
    workflow_transition: Optional[str] = None  # Workflow position change
    requires_human_approval: bool = False
```

**Verification**:
- Context objects are frozen after assembly (freeze + hash)
- No agent code modifies input context fields (blocked by `__setattr__` override)
- Agent output is a separate object (AgentOutput, not context mutation)
- Context integrity can be verified post-execution (hash comparison)
- State updates from agent output are applied to session store (not to context directly)
- Audit trail preserves original frozen context alongside agent output

---

## Rule CTX-08: Context Enrichment Pipeline

**Rule**: Before delivering context to an agent, the system MUST run a configurable enrichment pipeline that augments raw context with derived information, resolved configurations, and runtime metadata. Enrichment MUST be declarative, ordered, and auditable.

### Enrichment Sources

```python
class ContextEnricher:
    """Enriches raw context with derived and runtime information."""
    
    ENRICHMENT_SOURCES = [
        {
            "name": "tenant_config",
            "source": "config_service",
            "provides": ["tenant_config", "feature_flags"],
            "cache_ttl": 300,  # 5 minutes
            "required": True,
        },
        {
            "name": "agent_capabilities",
            "source": "agent_registry",
            "provides": ["available_tools", "agent_capabilities", "domain_agents_available"],
            "cache_ttl": 60,   # 1 minute
            "required": True,
        },
        {
            "name": "user_preferences",
            "source": "user_preference_store",
            "provides": ["language_preference", "timezone", "communication_style"],
            "cache_ttl": 600,  # 10 minutes
            "required": False,  # Graceful degradation if unavailable
        },
        {
            "name": "active_cases",
            "source": "case_management_service",
            "provides": ["active_case_ids", "pending_approvals"],
            "cache_ttl": 30,   # 30 seconds
            "required": False,
        },
        {
            "name": "runtime_metadata",
            "source": "system",
            "provides": ["current_timestamp", "system_load", "degradation_mode"],
            "cache_ttl": 0,    # Never cached
            "required": True,
        },
    ]
    
    async def enrich(self, context: AgentContext) -> AgentContext:
        """Run all enrichment sources in priority order."""
        for source_config in self.ENRICHMENT_SOURCES:
            try:
                enrichment_data = await self.fetch_enrichment(
                    source_config, context
                )
                self.apply_enrichment(context, source_config, enrichment_data)
            except EnrichmentFailure as e:
                if source_config["required"]:
                    raise ContextEnrichmentError(
                        f"Required enrichment '{source_config['name']}' failed: {e}"
                    )
                else:
                    # Optional enrichment — log and continue
                    self.log_enrichment_skip(source_config, e)
        
        return context
```

### Enrichment Caching Strategy

```python
class EnrichmentCache:
    """Caches enrichment results to avoid repeated lookups."""
    
    async def get_or_fetch(
        self,
        cache_key: str,
        fetch_fn: callable,
        ttl: int,
    ) -> dict:
        # Check cache first
        cached = await self.redis.get(cache_key)
        if cached and not self.is_expired(cached):
            self.metrics.increment("context.enrichment.cache_hit")
            return cached
        
        # Fetch and cache
        self.metrics.increment("context.enrichment.cache_miss")
        result = await fetch_fn()
        await self.redis.set(cache_key, result, ex=ttl)
        return result
```

**Verification**:
- Enrichment sources are declared with explicit names, providers, and caching policies
- Required enrichments fail the pipeline if unavailable (blocking)
- Optional enrichments degrade gracefully (logged, not blocking)
- Enrichment results are cached with appropriate TTL (not re-fetched every invocation)
- Enrichment order is deterministic and documented
- Cache invalidation is handled (stale config does not persist indefinitely)
- Enrichment latency is tracked as a metric

---

## Rule CTX-09: Context Observability

**Rule**: All context operations MUST emit structured observability data — metrics, traces, and logs — for monitoring, debugging, and performance optimization.

### Required Context Metrics

| Metric | Type | Labels | Purpose |
|--------|------|--------|---------|
| `context.assembly.duration_ms` | Histogram | agent_type, pipeline_stage | Assembly performance |
| `context.assembly.stage_duration_ms` | Histogram | stage_name | Per-stage latency |
| `context.assembly.failures` | Counter | stage_name, error_type | Assembly failures |
| `context.size.tokens` | Histogram | agent_type | Context size distribution |
| `context.minimization.ratio` | Gauge | agent_type | How much context was stripped |
| `context.propagation.events` | Counter | boundary, direction | Cross-boundary propagations |
| `context.propagation.violations` | Counter | boundary, violation_type | Propagation rule violations |
| `context.channel_transfer.events` | Counter | from_channel, to_channel | Channel switches |
| `context.channel_transfer.duration_ms` | Histogram | — | Transfer latency |
| `context.enrichment.cache_hit_rate` | Gauge | source_name | Enrichment cache effectiveness |
| `context.enrichment.failures` | Counter | source_name, required | Enrichment fetch failures |
| `context.intent_transition.events` | Counter | transition_type | Intent transition frequency |
| `context.immutability.violations` | Counter | agent_type | Attempted context mutations |
| `context.schema.validation_failures` | Counter | agent_type, field | Schema validation errors |

### Context Tracing

```python
class ContextTracer:
    """Attaches trace spans to context operations."""
    
    async def trace_assembly(self, pipeline, request, agent_type):
        with tracer.start_span("context.assembly") as span:
            span.set_attribute("agent_type", agent_type)
            span.set_attribute("correlation_id", request.correlation_id)
            
            context = await pipeline.assemble(request, agent_type)
            
            span.set_attribute("context.token_count", count_tokens(context))
            span.set_attribute("context.stages_executed", len(pipeline.stages))
            span.set_attribute("context.pii_fields_present", context.pii_field_count())
            
            return context
```

### Context Audit Logging

Every context assembly MUST produce an audit entry:

```python
CONTEXT_AUDIT_ENTRY = {
    "event": "context_assembled",
    "correlation_id": "...",
    "timestamp": "ISO-8601",
    "agent_type": "...",
    "assembly_duration_ms": 45,
    "stages_executed": 7,
    "stages_failed": 0,
    "context_token_count": 4200,
    "minimization_applied": True,
    "minimization_ratio": 0.62,
    "pii_fields_included": 3,
    "enrichment_cache_hits": 4,
    "enrichment_cache_misses": 1,
    "schema_valid": True,
    "frozen_hash": "sha256:abc123...",
}
```

**Verification**:
- All listed metrics are emitted by context services
- Context assembly traces are attached to the parent request span
- Audit logs capture assembly outcomes without containing PII values
- Assembly latency is monitored with alerting on degradation
- Schema validation failures are tracked and alerted
- Context size trends are visible for token budget tuning

---

## Rule CTX-10: Context Failure Handling

**Rule**: Context assembly, propagation, and enrichment failures MUST be handled gracefully. No context failure SHALL result in an unhandled exception or complete agent failure. Degraded context delivery is preferred over no delivery.

### Failure Handling Matrix

| Failure Type | Stage | Severity | Handling |
|--------------|-------|----------|----------|
| Identity resolution failure | Stage 1 | Critical | Block — cannot proceed without identity |
| Session state unavailable | Stage 2 | High | Degrade — create fresh session, warn user |
| History retrieval failure | Stage 3 | Medium | Degrade — proceed without history, use last message only |
| Knowledge retrieval failure | Stage 4 | Medium | Degrade — proceed without RAG context |
| Enrichment source timeout | Stage 5 | Low-Medium | Use cached values or defaults |
| Schema validation failure | Stage 6 | High | Retry assembly; if persistent, block with error |
| Freeze failure | Stage 7 | Low | Log warning, proceed without integrity hash |

### Failure Recovery Patterns

```python
class ContextFailureHandler:
    """Handles failures during context assembly with graceful degradation."""
    
    RECOVERY_STRATEGIES = {
        "identity_resolution": {
            "retries": 2,
            "fallback": "block",  # Cannot proceed without identity
            "alert_severity": "critical",
        },
        "session_state_retrieval": {
            "retries": 1,
            "fallback": "create_fresh_session",
            "alert_severity": "high",
            "user_notification": "I'm starting a fresh session. Previous state may be unavailable.",
        },
        "conversation_history": {
            "retries": 1,
            "fallback": "last_message_only",
            "alert_severity": "medium",
            "user_notification": None,  # Silent degradation
        },
        "domain_knowledge_retrieval": {
            "retries": 1,
            "fallback": "skip_knowledge",
            "alert_severity": "medium",
            "user_notification": None,  # Agent may ask user for info instead
        },
        "enrichment": {
            "retries": 0,
            "fallback": "use_cached_or_defaults",
            "alert_severity": "low",
            "user_notification": None,
        },
        "schema_validation": {
            "retries": 1,  # Retry full assembly once
            "fallback": "block",  # Cannot deliver invalid context
            "alert_severity": "high",
        },
    }
    
    async def handle_failure(
        self,
        stage_name: str,
        error: Exception,
        partial_context: AgentContext,
    ) -> AgentContext:
        strategy = self.RECOVERY_STRATEGIES[stage_name]
        
        # Retry if configured
        if strategy["retries"] > 0:
            for attempt in range(strategy["retries"]):
                try:
                    return await self.retry_stage(stage_name, partial_context)
                except Exception:
                    continue
        
        # Apply fallback
        fallback = strategy["fallback"]
        if fallback == "block":
            raise ContextAssemblyFailure(
                f"Critical context stage '{stage_name}' failed: {error}"
            )
        
        # Degraded delivery
        partial_context.validation = ValidationResult(
            degraded=True,
            degraded_stages=[stage_name],
            degradation_reason=str(error),
        )
        
        # Alert
        await self.alert(stage_name, strategy["alert_severity"], error)
        
        # Notify user if configured
        if strategy.get("user_notification"):
            partial_context.system_notifications.append(
                strategy["user_notification"]
            )
        
        return partial_context
```

### Degradation Visibility

```python
class ValidationResult(BaseModel):
    """Records whether context was fully or partially assembled."""
    schema_valid: bool = True
    degraded: bool = False
    degraded_stages: list[str] = Field(default_factory=list)
    degradation_reason: Optional[str] = None
    assembly_warnings: list[str] = Field(default_factory=list)
```

Agents receiving degraded context MUST be aware:

```python
async def execute_agent(context: AgentContext):
    if context.validation.degraded:
        # Agent operates in reduced-capability mode
        logger.warning(
            f"Executing with degraded context. Missing: {context.validation.degraded_stages}"
        )
        # Adjust behavior — e.g., ask user for info that would normally come from knowledge retrieval
```

**Verification**:
- Every assembly stage has a defined failure handling strategy
- Critical stages (identity) block execution on failure — not silently skipped
- Non-critical stages degrade gracefully with logged warnings
- Agents are notified when operating with degraded context
- Users are informed only when degradation affects their experience
- Failure metrics and alerts are configured per severity level
- Retry logic has bounded attempts (no infinite retry loops)
- Degraded context is marked (validation.degraded = True) for observability

---

## Rule CTX-11: Context-to-Prompt Serialization

**Rule**: Every implementation MUST define a deterministic serialization contract that maps the assembled `AgentContext` object to the physical prompt structure consumed by the LLM provider. The mapping MUST be explicit, auditable, and consistent with the token budget allocation in MEM-03.

### Serialization Mapping

The assembled context (CTX-01) is an application-layer object. The LLM receives a prompt composed of distinct message slots. The serialization contract defines which context fields render into which prompt slot:

| Prompt slot | Content source (from AgentContext) | Budget slot (MEM-03) |
|---|---|---|
| **System message** | Agent persona + constraints (from SKILL.md per AGENTIC-FW-06/07), safety/compliance directives, active tool definitions | `system_prompt` + `skill_content` |

> **Note**: The system message slot is assembled by the Skill loader (per AGENTIC-FW-06/07), not by serializing AgentContext fields. Context fields populate the *other* slots. The system message is included in this mapping for budget-accounting purposes only.
| **Tool definitions** | `enrichment.available_tools` → rendered as provider-specific tool/function schema | Part of `system_prompt` budget |
| **Conversation history** | `conversation.summary` + `conversation.recent_messages` | `conversation_history` |
| **Retrieved knowledge** | `knowledge.retrieved_documents` → rendered as user or system messages depending on provider guidance | `retrieved_context` |
| **Working memory** | `session.gathered_fields`, `session.pending_fields`, current workflow position | `working_memory` |
| **Current user input** | `conversation.last_user_message` → always the final user message | Counted within `conversation_history` |
| **Tool results** | Results from prior tool calls in this turn | `tool_results` |

### Serialization Rules

- The mapping MUST be declared in a configuration artifact (not embedded in code logic) so it can be reviewed and versioned independently
- Each context field MUST map to exactly one prompt slot — no field appears in multiple slots
- The serialization layer MUST enforce the MEM-03 token budget per slot and apply the AGENTIC-FW-28 overflow strategy when a slot exceeds its allocation
- Per-slot budgets MUST NOT exceed the manifest budget defined for the Workflow Node (AGENTIC-FW-20) — the manifest is authoritative on maximum context contribution per source
- Provider-specific formatting (OpenAI message array, Anthropic message blocks, Google Gemini content parts) MUST be abstracted behind the serialization contract — switching providers changes the formatter, not the mapping
- Tool definitions MUST be serialized in the provider's native schema format (OpenAI function calling JSON, Anthropic tool_use blocks) and counted against the system_prompt budget

### Anti-patterns prohibited

- Concatenating all context into a single system message without structure
- Placing retrieved knowledge in the system message (biases model toward treating retrieval as instructions)
- Omitting tool results from context on subsequent turns (breaks tool-use continuity)
- Hardcoding provider-specific prompt formatting in the assembly pipeline (not the serialization layer)

**Verification**:
- A serialization mapping artifact exists and is versioned
- Each AgentContext field maps to exactly one prompt slot
- Token budget enforcement occurs at serialization time (not assembly time)
- Provider format is abstracted — switching providers does not change the mapping
- Tool definitions are rendered in provider-native format and budget-counted
- Serialized prompt can be reconstructed from the frozen AgentContext + mapping (deterministic)

---

## Rule CTX-12: Prompt-Level Context Caching

**Rule**: For multi-turn conversations where context is largely stable between turns, the system SHOULD implement prompt-level caching to avoid redundant re-serialization and re-transmission of unchanged context. Caching MUST be invalidation-safe — stale context MUST NEVER be delivered to the LLM.

### Caching Strategy

Context caching operates at the serialization layer (CTX-11), not the assembly layer (CTX-01). The frozen context snapshot (CTX-07) provides the cache key foundation.

**Cacheable prefix**: The portion of the serialized prompt that is unchanged between consecutive turns within the same session — typically system message + tool definitions + conversation summary + stable enrichment. This prefix can be reused without re-serialization.

**Non-cacheable suffix**: The portion that changes every turn — current user message, latest tool results, updated working memory. This is always re-serialized.

### Cache Invalidation Triggers

The cached prefix MUST be invalidated (and re-assembled from source) when any of these events occur:

| Trigger | Reason |
|---|---|
| Intent transition (CTX-06) | New agent, new system prompt, potentially new tools |
| Tool set change | Available tools modified (skill enabled/disabled at runtime per AGENTIC-FW-29) |
| Conversation summarization (MEM-04) | Summary content changed — replaces the old history prefix |
| Session state change affecting enrichment | Feature flag change, tenant config update, role change |
| Schema version change (CTX-02) | Context structure itself changed |
| Safety/compliance constraint update | RAI policy, content filter rules, or safety directives changed (prevents serving stale safety instructions) |
| Explicit cache flush | Operator-triggered via runtime control |

### Provider Integration

Where the LLM provider supports native prompt caching (e.g., prefix caching, cached tokens), the implementation SHOULD leverage it by structuring the serialized prompt with a stable prefix followed by per-turn content. This reduces both latency and cost without application-layer caching.

### Metrics

| Metric | Type | Purpose |
|---|---|---|
| `context.cache.hit_rate` | Gauge | Fraction of turns served from cached prefix |
| `context.cache.invalidations` | Counter (by trigger) | Why cache is being flushed |
| `context.cache.savings_tokens` | Counter | Tokens avoided by reuse |
| `context.cache.stale_delivery` | Counter | MUST be zero — alert if non-zero |

### Anti-patterns prohibited

- Caching context across different sessions or users (security violation)
- Caching context without a hash-based integrity check (stale delivery risk)
- Caching beyond an intent transition boundary (context contamination per CTX-06)
- Disabling cache invalidation for performance (correctness over speed)

**Verification**:
- Cache key includes the frozen context hash (CTX-07) — hash mismatch forces re-serialization
- Invalidation triggers are implemented for all events listed above
- Stale delivery metric exists and is alerted at threshold > 0
- Cache is scoped to a single user + session + agent (never shared across security boundaries)
- Provider-native caching is used where available (reducing application-layer responsibility)
- Cache hit rate is tracked for optimization

---

## Rule CTX-13: Multi-Modal Context Support

**Rule**: When the agent architecture processes non-text content (images, audio, documents, or structured data files), the context assembly pipeline (CTX-01) and schema (CTX-02) MUST support multi-modal payloads. Multi-modal content MUST be budget-accounted, propagation-governed, and security-scanned like text content.

### Extended Schema

The `MessageEntry` and `RetrievedDocument` schemas (CTX-02) MUST include a content type discriminator:

| Field | Type | Purpose |
|---|---|---|
| `content_type` | enum: `text`, `image`, `audio`, `document`, `structured_data` | Identifies payload format |
| `content` | string | Text content or a URI/reference to binary content (never inline binary in the context object) |
| `content_size_bytes` | int | Raw payload size for budget accounting |
| `token_equivalent` | int | Estimated token consumption when serialized for the LLM (provider-specific) |
| `mime_type` | string (optional) | MIME type for binary content (e.g., `image/png`, `audio/wav`, `application/pdf`) |

### Budget Accounting

Non-text content consumes token budget differently than text:
- **Images**: Token equivalent depends on resolution and provider pricing (e.g., tile-based or pixel-based counting). The implementation MUST query or estimate the provider's token cost for the image at serialization time.
- **Audio**: Transcribed to text before context inclusion (audio itself is not passed to text-only models). Token count is the transcription length.
- **Documents**: Extracted text or summary is included. Raw binary (PDF bytes) is NEVER placed in context — only extracted content.

Multi-modal content MUST be counted against the `retrieved_context` or `working_memory` budget slot (MEM-03) based on its role in the assembly.

### Propagation Rules

| Boundary | Multi-modal handling |
|---|---|
| Request → Super Agent | Images/documents accepted; stored by reference (URI), not inline |
| Super Agent → Agent | Only relevant modalities propagate (e.g., leave agent doesn't receive uploaded images unless the task requires them) |
| Agent → Tool | Binary content passed by reference (secure URI) in `tool_input`, never inline in context |

### Security Requirements

- All images MUST pass PII redaction (ENCRYPT-01) before inclusion in context
- Document content MUST be scanned for malicious payloads before extraction
- Audio MUST be transcribed in a secure pipeline; raw audio MUST NOT persist in context beyond the transcription step
- Multi-modal URIs MUST be time-limited (signed URLs) and tenant-scoped

### Anti-patterns prohibited

- Embedding base64-encoded binary directly in the context JSON object (bloats context, bypasses budget)
- Passing raw binary to agents that don't need multi-modal content (violates CTX-05 minimization)
- Counting images as zero tokens (underestimates budget, causes overflow)
- Skipping PII scan on images because "it's not text" (ENCRYPT-01 applies to all modalities)

**Verification**:
- `MessageEntry` and `RetrievedDocument` schemas include `content_type` and `token_equivalent` fields
- Multi-modal content is budget-accounted at serialization time (not ignored)
- Binary content is stored by reference (URI), never inline in the context object
- PII redaction runs on images before context inclusion (ENCRYPT-01)
- Propagation contracts (CTX-03) explicitly state which modalities cross each boundary
- Agents that don't require multi-modal content never receive it (CTX-05 minimization)

> **Applicability**: This rule is OPTIONAL until the project deploys agents that process non-text input. When the opt-in answer (CTX-01) is "Full" and the architecture includes vision, audio, or document-processing agents, this rule becomes MANDATORY.
