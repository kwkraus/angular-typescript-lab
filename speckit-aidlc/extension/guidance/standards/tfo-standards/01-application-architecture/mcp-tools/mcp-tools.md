---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "mcp-tools", "opt_in": "tfo-standards/01-application-architecture/mcp-tools/mcp-tools.opt-in.md", "phases": ["inception", "plan"], "triggers": ["agent tools, MCP servers, or external agent integrations"]}}
---
# MCP & Tools Extension

## Overview

Architecture, governance, and implementation patterns for Model Context Protocol (MCP) gateways and tool management in multi-agent enterprise systems. Governs the full lifecycle — from tool discovery and registration through invocation, error handling, and retirement.

**Relationship to Existing Rules**: This extension COMPLEMENTS and DOES NOT replace:
- **AGENTIC-FW-10** (MCP Gateway Isolation) — this provides implementation detail
- **AGENTIC-FW-11** (Tool Statelessness) — this adds lifecycle, governance, and operational rules
- **RESILIENCE-02/03** (MCP Error Format / Circuit Breaker) — this adds deeper patterns

**Enforcement**: Applied during Application Design, Infrastructure Design, NFR Design, and Code Generation stages when MCP servers, tools, or agent-to-tool interactions are being designed or implemented.

---

## Rule MCP-01: Gateway Architecture

**Rule**: All MCP communication MUST pass through a defined Gateway layer that provides routing, security, and observability. No agent SHALL directly invoke an MCP server endpoint.

### Gateway Responsibilities

| Concern | Implementation |
|---------|---------------|
| Routing | Route tool requests to correct MCP server based on tool name/domain |
| Authentication | Validate agent identity before forwarding requests |
| Authorization | Check tool access permissions per agent role |
| Schema validation | Validate request against tool input schema before invocation |
| Rate limiting | Enforce per-tool and per-agent rate limits |
| Circuit breaker | Track tool health, open circuit on repeated failures |
| Audit logging | Log every tool invocation (who, what, when, result status) |
| Protocol translation | Abstract transport (HTTP/SSE, stdio) from agents |

### Gateway Architecture Pattern

```python
class MCPGateway:
    """Central gateway for all MCP tool invocations."""

    def __init__(
        self,
        server_registry: MCPServerRegistry,
        auth_service: ToolAuthorizationService,
        circuit_breaker: CircuitBreakerManager,
        schema_validator: ToolSchemaValidator,
        audit_logger: AuditLogger,
    ):
        self.server_registry = server_registry
        self.auth_service = auth_service
        self.circuit_breaker = circuit_breaker
        self.schema_validator = schema_validator
        self.audit_logger = audit_logger

    async def invoke_tool(
        self,
        tool_name: str,
        arguments: dict,
        agent_context: AgentContext,
    ) -> ToolResult:
        """
        Gateway entry point for all tool invocations.
        Enforces auth, validation, circuit breaker, and audit.
        """
        # 1. Resolve server
        server = self.server_registry.resolve(tool_name)
        if not server:
            raise ToolNotFoundError(tool_name)

        # 2. Authorize
        if not self.auth_service.is_authorized(
            agent_id=agent_context.agent_id,
            agent_role=agent_context.agent_role,
            tool_name=tool_name,
        ):
            raise ToolAuthorizationError(tool_name, agent_context.agent_id)

        # 3. Validate input schema
        self.schema_validator.validate_input(tool_name, arguments)

        # 4. Check circuit breaker
        if self.circuit_breaker.is_open(tool_name):
            return ToolResult.circuit_open(tool_name)

        # 5. Invoke
        try:
            result = await server.call_tool(tool_name, arguments)
            self.circuit_breaker.record_success(tool_name)
        except Exception as e:
            self.circuit_breaker.record_failure(tool_name)
            raise

        # 6. Validate output schema
        self.schema_validator.validate_output(tool_name, result)

        # 7. Audit log
        await self.audit_logger.log_invocation(
            tool_name=tool_name,
            agent_id=agent_context.agent_id,
            correlation_id=agent_context.correlation_id,
            success=True,
            duration_ms=result.duration_ms,
        )

        return result
```

**Verification**:
- No agent directly imports or calls MCP server SDKs — all calls route through the gateway
- Gateway handles authentication, authorization, validation, and circuit breaking
- Every invocation is audit-logged with correlation ID
- Transport protocol is abstracted — agents don't know if the server uses HTTP, SSE, or stdio
- Gateway is a singleton service, not instantiated per-agent

**Cross-References** (enforced by existing rules — not restated here):
- **AUTH-05** (Service-to-Service Authentication) — the gateway-to-MCP-server hop MUST use a machine identity (client credentials, mTLS, or workload identity); the gateway is a service, not a user
- **ENCRYPT-09** (Prompt Injection Prevention) — tool responses carrying free-text from external sources MUST be scanned for embedded injection attempts before reaching the agent's context

---

## Rule MCP-02: Tool Registration and Catalog

**Rule**: All tools MUST be registered in a central catalog before they can be invoked. The catalog is the single source of truth for available tools, their capabilities, and their metadata.

### Tool Catalog Entry

```python
class ToolCatalogEntry(BaseModel):
    """Single tool registered in the catalog."""
    tool_id: str                          # Unique identifier
    tool_name: str                        # Human-readable name
    description: str                      # What the tool does
    server_id: str                        # Which MCP server hosts this tool
    domain: str                           # Business domain (hr, ticketing, dms, etc.)
    version: str                          # Semantic version
    status: str                           # "active", "deprecated", "retired"
    input_schema: dict                    # JSON Schema for input
    output_schema: dict                   # JSON Schema for output
    authorized_roles: list[str]           # Which agent roles can use this tool
    timeout_ms: int                       # Maximum execution time
    retry_policy: RetryPolicy             # Retry configuration
    tags: list[str]                       # Searchable tags
    registered_at: datetime
    deprecated_at: Optional[datetime] = None
    retirement_date: Optional[datetime] = None

class ToolCatalog:
    """Central registry of all available tools."""

    async def register(self, entry: ToolCatalogEntry) -> None:
        """Register a new tool. Rejects duplicates."""
        if await self.exists(entry.tool_name, entry.version):
            raise ToolAlreadyRegisteredError(entry.tool_name, entry.version)
        await self.store.save(entry)

    async def discover(
        self,
        domain: Optional[str] = None,
        tags: Optional[list[str]] = None,
        agent_role: Optional[str] = None,
    ) -> list[ToolCatalogEntry]:
        """Discover tools by domain, tags, or authorized role."""
        query = {"status": "active"}
        if domain:
            query["domain"] = domain
        if agent_role:
            query["authorized_roles__contains"] = agent_role
        results = await self.store.query(query)
        if tags:
            results = [t for t in results if set(tags) & set(t.tags)]
        return results

    async def deprecate(self, tool_name: str, retirement_date: datetime) -> None:
        """Mark a tool as deprecated with planned retirement date."""
        entry = await self.store.get(tool_name)
        entry.status = "deprecated"
        entry.deprecated_at = now()
        entry.retirement_date = retirement_date
        await self.store.save(entry)
```

**Verification**:
- All tools are registered in the catalog before first invocation
- Catalog entries include input/output schemas, authorized roles, and timeout
- Tool discovery supports filtering by domain, tags, and agent role
- No tool can be invoked if its status is "retired"
- Deprecated tools emit warnings in logs but remain invocable until retirement_date

---

## Rule MCP-03: Tool Schema Governance

**Rule**: Every tool MUST have a validated input schema and output schema. Schemas are enforced at invocation time — requests with invalid input are rejected BEFORE reaching the MCP server.

### Schema Validation

```python
class ToolSchemaValidator:
    """Validates tool inputs and outputs against registered schemas."""

    async def validate_input(self, tool_name: str, arguments: dict) -> None:
        """Validate arguments against tool's input schema. Raises on failure."""
        schema = await self.catalog.get_input_schema(tool_name)
        errors = jsonschema.validate(arguments, schema)
        if errors:
            raise ToolInputValidationError(tool_name, errors)

    async def validate_output(self, tool_name: str, result: dict) -> None:
        """Validate result against tool's output schema. Logs warning on mismatch."""
        schema = await self.catalog.get_output_schema(tool_name)
        errors = jsonschema.validate(result, schema)
        if errors:
            logger.warning(f"Tool '{tool_name}' output schema mismatch: {errors}")
            # Output validation is warning-level (not blocking) to avoid breaking on API changes
```

### Schema Evolution Rules

- Adding optional output fields is NON-BREAKING
- Removing required output fields is BREAKING — requires version bump
- Adding required input fields is BREAKING — requires version bump
- Adding optional input fields is NON-BREAKING
- Schema changes MUST be backward-compatible within a major version
- Breaking changes require a new tool version registered in catalog

**Verification**:
- Every tool has input_schema and output_schema in its catalog entry
- Input validation runs before every tool invocation (blocking on failure)
- Output validation runs after invocation (warning-level, not blocking)
- Schema evolution follows backward-compatibility rules
- Breaking schema changes result in a new tool version

---

## Rule MCP-04: Tool Authorization Matrix

**Rule**: Tool access MUST be controlled through an authorization matrix mapping agent roles to permitted tools. No agent can invoke a tool it is not authorized for.

### Authorization Matrix

```python
# Role-based tool authorization
TOOL_AUTHORIZATION_MATRIX = {
    "orchestrator_super_agent": [
        "classify_intent",
        "route_to_agent",
        "get_agent_capabilities",
    ],
    "leave_management_agent": [
        "get_leave_balance",
        "submit_leave_request",
        "get_leave_policies",
        "search_knowledge_base",
    ],
    "policy_agent": [
        "search_knowledge_base",
        "get_policy_document",
    ],
    "notification_agent": [
        "send_email",
        "send_sms",
        "send_push_notification",
    ],
}

class ToolAuthorizationService:
    """Enforces tool access control based on agent role."""

    def is_authorized(
        self,
        agent_id: str,
        agent_role: str,
        tool_name: str,
    ) -> bool:
        permitted_tools = TOOL_AUTHORIZATION_MATRIX.get(agent_role, [])
        return tool_name in permitted_tools
```

**Rules**:
- Authorization is checked at the gateway BEFORE invocation
- Unauthorized tool calls are rejected with a clear error (not silently dropped)
- Authorization matrix is configuration-driven (not hardcoded in agent logic)
- Matrix changes require review and are audit-logged
- Wildcard access (`"*"`) is PROHIBITED — every role has an explicit tool list

**Verification**:
- Every agent role has an explicit list of permitted tools
- No wildcard (`*`) tool access exists
- Unauthorized invocations are rejected at the gateway
- Authorization matrix is stored as configuration (not embedded in code)
- Matrix updates are audit-logged

---

## Rule MCP-05: Tool Invocation Lifecycle

**Rule**: Every tool invocation MUST follow a defined lifecycle with pre-execution, execution, and post-execution phases. Each phase has defined responsibilities.

### Lifecycle Phases

```
┌─────────────────────────────────────────────────────────────┐
│                 TOOL INVOCATION LIFECYCLE                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  PRE-EXECUTION                                              │
│  ├── Resolve server (from catalog)                          │
│  ├── Authorize (check role matrix)                          │
│  ├── Validate input (schema check)                          │
│  ├── Check circuit breaker state                            │
│  ├── Apply rate limiting                                    │
│  └── Start trace span                                       │
│                                                             │
│  EXECUTION                                                  │
│  ├── Serialize request                                      │
│  ├── Send to MCP server (with timeout)                      │
│  ├── Await response (or SSE stream)                         │
│  └── Deserialize response                                   │
│                                                             │
│  POST-EXECUTION                                             │
│  ├── Validate output (schema check — warning level)         │
│  ├── Transform result (normalize format)                    │
│  ├── Update circuit breaker state                           │
│  ├── Persist result (if tool is stateful, per MCP-11)       │
│  ├── Emit metrics (latency, success/failure)                │
│  ├── Close trace span                                       │
│  └── Audit log entry                                        │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Rules**:
- All three phases are MANDATORY — no shortcutting the lifecycle
- Pre-execution failures (auth, validation, circuit open) abort before touching the MCP server
- Execution timeout is configured per-tool (from catalog entry)
- Post-execution runs regardless of success/failure (cleanup is guaranteed)
- Tools are stateless — the lifecycle is the only state management

**Verification**:
- Gateway implementation includes all three lifecycle phases
- Pre-execution checks prevent invalid requests from reaching MCP servers
- Timeout is enforced per-tool based on catalog configuration
- Post-execution (metrics, audit, circuit breaker update) runs on both success and failure paths

**Cross-References** (enforced by existing rules — not restated here):
- **AGENTIC-FW-09** (Human-in-the-Loop Governance) / **AGENTIC-FW-26** (LLM Output Execution Boundary) — where a tool performs a destructive action (delete, overwrite, revoke, terminate, or send an external communication), a human approval gate MUST be inserted in the pre-execution phase before the request reaches the MCP server

---

## Rule MCP-06: Tool Result Handling

**Rule**: Tool results MUST be normalized into a standard response format before returning to the agent. Both success and error results follow a consistent structure.

### Standard Result Format

```python
class ToolResult(BaseModel):
    """Standardized tool result returned to agents."""
    tool_name: str
    success: bool
    duration_ms: int
    correlation_id: str

    # Success fields
    data: Optional[dict] = None           # Tool output payload

    # Error fields
    error_code: Optional[str] = None      # Structured error code
    error_message: Optional[str] = None   # Human-readable error
    retryable: bool = False               # Whether the caller should retry

    @classmethod
    def ok(cls, tool_name: str, data: dict, duration_ms: int, correlation_id: str):
        return cls(tool_name=tool_name, success=True, data=data,
                   duration_ms=duration_ms, correlation_id=correlation_id)

    @classmethod
    def error(cls, tool_name: str, error_code: str, error_message: str,
              retryable: bool, duration_ms: int, correlation_id: str):
        return cls(tool_name=tool_name, success=False, error_code=error_code,
                   error_message=error_message, retryable=retryable,
                   duration_ms=duration_ms, correlation_id=correlation_id)

    @classmethod
    def circuit_open(cls, tool_name: str):
        return cls(tool_name=tool_name, success=False,
                   error_code="CIRCUIT_OPEN",
                   error_message=f"Tool '{tool_name}' is temporarily unavailable",
                   retryable=True, duration_ms=0, correlation_id="")
```

**Rules**:
- All tool results (success and error) use `ToolResult` format — no raw dicts or unstructured responses
- Error results include `error_code` for programmatic handling and `retryable` flag
- Agents MUST NOT parse raw MCP server responses — gateway normalizes before return
- Timeout results use error_code `TIMEOUT` with `retryable=True`
- Circuit-open results use error_code `CIRCUIT_OPEN` with `retryable=True`

**Verification**:
- All tool invocations return `ToolResult` (or equivalent typed response)
- No raw MCP server responses are passed to agents
- Error responses include structured error_code and retryable flag
- Agents handle `ToolResult.success=False` cases explicitly

**Cross-References** (enforced by existing rules — not restated here):
- **RESILIENCE-01** (Retry Logic with Exponential Backoff) — the `retryable` flag governs whether a caller may retry; when it does, retries MUST use bounded exponential backoff with jitter (max 3–5 attempts, capped delay) and MUST NOT retry non-retryable errors (4xx, validation, auth)

---

## Rule MCP-07: Tool Health and Circuit Breaker

**Rule**: Every tool endpoint MUST be monitored for health. Repeated failures MUST trigger a circuit breaker to prevent cascading failures and wasted resources.

### Circuit Breaker Configuration

```python
class ToolCircuitBreakerConfig(BaseModel):
    """Per-tool circuit breaker settings."""
    failure_threshold: int = 5            # Failures before opening
    failure_window_seconds: int = 30      # Window for counting failures
    half_open_after_seconds: int = 60     # Time before testing recovery
    success_threshold: int = 3            # Successes in half-open before closing
    monitored_errors: list[str] = [       # Error types that count as failures
        "TIMEOUT", "CONNECTION_ERROR", "SERVER_ERROR",  # 5xx
    ]
    excluded_errors: list[str] = [        # Errors that DON'T count
        "VALIDATION_ERROR", "NOT_FOUND", "UNAUTHORIZED",  # 4xx (client errors)
    ]
```

### Health Check

```python
class ToolHealthMonitor:
    """Monitors tool availability and reports health status."""

    async def check_health(self, tool_name: str) -> HealthStatus:
        """Probe tool endpoint for availability."""
        server = self.registry.resolve(tool_name)
        try:
            await server.ping(timeout=5)
            return HealthStatus(tool_name=tool_name, status="healthy")
        except Exception as e:
            return HealthStatus(tool_name=tool_name, status="unhealthy", reason=str(e))

    async def check_all(self) -> list[HealthStatus]:
        """Health check all registered tools."""
        tools = await self.catalog.list_active()
        return await asyncio.gather(*[self.check_health(t.tool_name) for t in tools])
```

**Verification**:
- Circuit breaker is configured for every external tool
- Only transient errors (timeout, 5xx) count toward circuit breaker threshold
- Client errors (4xx) do NOT trip the circuit breaker
- Health status is exposed via a monitoring endpoint
- Circuit breaker state changes are logged and alerted

---

## Rule MCP-08: Multi-Server Routing

**Rule**: When multiple MCP servers exist, the gateway MUST route tool requests to the correct server based on a defined routing strategy.

### Routing Configuration

```python
class MCPServerRegistry:
    """Registry of MCP servers with routing information."""

    servers: dict[str, MCPServerConfig] = {
        "hrms-server": MCPServerConfig(
            server_id="hrms-server",
            url="http://mcp-hrms:3000",
            domain="hr",
            tools=["get_leave_balance", "submit_leave_request", "get_employee_profile"],
            protocol="http_sse",
        ),
        "ticketing-server": MCPServerConfig(
            server_id="ticketing-server",
            url="http://mcp-ticketing:3001",
            domain="ticketing",
            tools=["create_ticket", "update_ticket", "get_ticket_status"],
            protocol="http_sse",
        ),
        "knowledge-server": MCPServerConfig(
            server_id="knowledge-server",
            url="http://mcp-knowledge:3002",
            domain="knowledge",
            tools=["search_knowledge_base", "get_policy_document"],
            protocol="http_sse",
        ),
    }

    def resolve(self, tool_name: str) -> MCPServerConfig:
        """Resolve which server hosts a given tool."""
        for server in self.servers.values():
            if tool_name in server.tools:
                return server
        raise ToolNotFoundError(f"No server registered for tool '{tool_name}'")
```

**Rules**:
- Each tool is hosted on exactly one server (no ambiguous routing)
- Server registry is configuration-driven (not hardcoded in gateway logic)
- Server health is independently tracked — one unhealthy server does not affect others
- New servers can be added without gateway code changes (config-only deployment)
- Server URLs are loaded from environment/config (never hardcoded)
- Each MCP server SHOULD follow the Single Responsibility Principle — one domain per server. Monolithic multi-domain MCP servers are an anti-pattern that reduces fault isolation, complicates scaling, and increases blast radius on failure

**Verification**:
- Every tool maps to exactly one server in the registry
- Server registry is externalized configuration
- Adding a new MCP server requires only config change (no code modification)
- Server URLs come from environment variables or config service
- Independent circuit breakers exist per server
- No single MCP server hosts tools spanning unrelated business domains (e.g., HR + Ticketing + DMS on one server)

---

## Rule MCP-09: Tool Versioning and Deprecation

**Rule**: Tools MUST be versioned. Breaking changes require a new version. Deprecated tools follow a sunset policy.

### Versioning Rules

- Tools use semantic versioning: `major.minor.patch`
- **Major**: Breaking changes (input/output schema incompatibility)
- **Minor**: New optional capabilities (backward-compatible)
- **Patch**: Bug fixes, no schema changes
- Multiple versions of the same tool CAN coexist in the catalog
- Agents declare which tool version they require

### Deprecation Policy

```python
class ToolDeprecationPolicy:
    """Governs tool retirement."""

    MINIMUM_DEPRECATION_PERIOD_DAYS = 30  # Minimum notice before retirement

    async def deprecate_tool(self, tool_name: str, version: str, retirement_date: datetime):
        """Mark a tool version as deprecated."""
        if (retirement_date - now()).days < self.MINIMUM_DEPRECATION_PERIOD_DAYS:
            raise PolicyViolation("Retirement date must be at least 30 days from now")

        entry = await self.catalog.get(tool_name, version)
        entry.status = "deprecated"
        entry.deprecated_at = now()
        entry.retirement_date = retirement_date
        await self.catalog.save(entry)

        # Notify consuming agents
        await self.notify_consumers(tool_name, version, retirement_date)
```

**Rules**:
- Deprecated tools remain functional until retirement_date
- Invocations of deprecated tools emit a warning log
- Retired tools are removed from the catalog and cannot be invoked
- Minimum 30-day deprecation notice before retirement
- Breaking changes MUST NOT be made to an existing version — create a new major version

**Verification**:
- Tools have semantic version in their catalog entry
- Deprecated tools have a retirement_date set (minimum 30 days out)
- Invocations of deprecated tools generate warning logs
- Retired tools are not discoverable or invocable
- No in-place breaking changes to existing tool versions

---

## Rule MCP-10: Tool Observability

**Rule**: Every tool invocation MUST emit structured observability data for monitoring, debugging, and capacity planning.

**Relationship to OBS-15 (Baseline Metrics)**: The Observability Baseline extension (OBS-15) mandates Tier 2 agent/tool metrics (`tool.execution_time`, `tool.usage_count`, `tool.error_count`) for every component containing tool-using logic. Those metrics are the **baseline** and MUST be implemented regardless of whether MCP-10 is enabled. The metrics defined below are **supplementary gateway-level metrics** that provide additional MCP-specific visibility (circuit breaker state, rate limit rejections, per-server health). When both extensions are enabled, implementations MUST emit both the OBS-15 Tier 2 tool metrics (at the application/agent layer) AND the MCP-10 metrics below (at the gateway layer).

### Required Metrics (Supplementary to OBS-15 Tier 2)

| Metric | Type | Labels | Purpose |
|--------|------|--------|---------|
| `mcp.tool.invocations_total` | Counter | tool_name, agent_id, status | Invocation volume (gateway-level — complements OBS-15 `tool.usage_count`) |
| `mcp.tool.duration_ms` | Histogram | tool_name, status | Latency distribution (gateway-level — complements OBS-15 `tool.execution_time`) |
| `mcp.tool.errors_total` | Counter | tool_name, error_code | Error categorization by code (complements OBS-15 `tool.error_count` with error_code granularity) |
| `mcp.tool.circuit_breaker_state` | Gauge | tool_name | Circuit state (0=closed, 1=open, 0.5=half-open) — **MCP-specific, no OBS-15 equivalent** |
| `mcp.tool.rate_limit_rejections` | Counter | tool_name, agent_id | Rate limit enforcement — **MCP-specific, no OBS-15 equivalent** |
| `mcp.server.health_status` | Gauge | server_id | Server health (1=healthy, 0=unhealthy) — **MCP-specific, no OBS-15 equivalent** |

### Required Trace Spans

Every tool invocation creates a trace span with:
- `tool.name`: Tool being invoked
- `tool.server_id`: Target MCP server
- `tool.agent_id`: Invoking agent
- `tool.input_size_bytes`: Request payload size
- `tool.output_size_bytes`: Response payload size
- `tool.duration_ms`: End-to-end latency
- `tool.status`: success/failure
- `tool.error_code`: (on failure) Error classification

**Verification**:
- All listed metrics are emitted by the MCP gateway
- Trace spans are created for every tool invocation
- Metrics include tool_name label for per-tool monitoring
- Dashboards/alerts exist for tool latency and error rates
- Circuit breaker state changes are visible in metrics
- Alerting thresholds are configured for error rate spikes and sustained circuit breaker open states
- OBS-15 Tier 2 metrics (`tool.execution_time`, `tool.usage_count`, `tool.error_count`) are ALSO emitted at the application layer — MCP-10 metrics do not replace them

**Cross-References** (enforced by existing rules — not restated here):
- **AGENTIC-FW-30** (Agentic Threat Monitoring and Incident Runbooks) — the metrics emitted here are the data source for the mandated threat dashboards; anomalous tool-usage patterns (call-volume spikes, tool misuse, data-leakage sequences) MUST be alerted on and have an incident runbook, per AGENTIC-FW-30

---

## Rule MCP-11: Tool-Memory Integration

**Rule**: Tool results that produce state (creation of resources, status changes, data retrieval) MUST be integrated with the memory management system according to defined persistence rules.

### Persistence Classification

```python
# Tools classified by result persistence behavior
TOOL_PERSISTENCE_CONFIG = {
    "create_ticket": {
        "persist": True,
        "memory_tier": "T3_persistent",     # Long-term (case reference)
        "ttl_hours": None,                   # No expiry (case exists until closed)
        "persist_fields": ["ticket_id", "status", "created_at"],
    },
    "get_leave_balance": {
        "persist": True,
        "memory_tier": "T2_session",         # Session-level (changes frequently)
        "ttl_hours": 1,                      # Refresh after 1 hour
        "persist_fields": ["balance_days", "as_of_date"],
    },
    "search_knowledge_base": {
        "persist": False,                    # Ephemeral — re-retrieve as needed
        "memory_tier": "T1_working",
        "ttl_hours": None,
    },
}
```

**Rules**:
- Tool catalog marks each tool as persistent/ephemeral
- Persistent tool results are stored in the appropriate memory tier (per MEM-01)
- Persisted results include TTL when data has a freshness requirement
- Ephemeral results live in working memory only (discarded after turn)
- Memory writes from tool results follow MEM-02 lifecycle governance

**Verification**:
- Every tool in the catalog has a persistence classification
- Persistent results are stored with appropriate TTL
- Memory tier assignment aligns with MEM-01 tier definitions
- Ephemeral results are not accidentally persisted
- Tool-to-memory pipeline is tested (per MEMTH rules)

---

## Rule MCP-12: Tool-Context Integration

**Rule**: Tools MUST receive minimal context from the invoking agent — only what is required for execution. Context propagation to tools follows the boundary contract defined in CTX-03.

### Tool Context Contract

```python
class ToolInvocationContext(BaseModel):
    """Minimal context passed to a tool at invocation time."""
    correlation_id: str                   # For tracing
    user_id: str                          # For authorization at target system
    tenant_id: str                        # For multi-tenant routing
    session_id: str                       # For session-scoped operations
    tool_input: dict                      # The actual tool arguments

# Tools MUST NOT receive:
# - Conversation history
# - Domain knowledge / RAG results
# - Agent capabilities or peer agent list
# - User roles or permission sets (tools check via target system auth)
# - Full session state or gathered fields
```

**Rules**:
- Tools receive ONLY: correlation_id, user_id, tenant_id, session_id, and tool_input
- No conversation history, knowledge, or enrichment context crosses into tools
- PII is allowed in tool_input ONLY when the tool explicitly requires it for its function
- Tools check authorization at their target system — they don't rely on context-carried permissions
- Context propagation to tools follows CTX-03 Agent-to-Tool contract

**Verification**:
- Tool invocations pass only the minimal ToolInvocationContext
- No conversation history or knowledge context leaks into tool calls
- PII in tool_input is justified by the tool's function
- Tools do not receive agent roles, permissions, or peer awareness
- Context minimization is enforced at the gateway (per CTX-05)

**Cross-References** (enforced by existing rules — not restated here):
- **ENCRYPT-04** (PII/Sensitive Data Filtering Before Context Injection) — tool results (external API responses) that flow back into agent/LLM context MUST pass through the sensitive-data filtering pipeline before injection; context minimization on the way in (this rule) is complemented by PII filtering on the way out (ENCRYPT-04)

---

## Stage Applicability Matrix

| MCP Rule | Requirements | App Design | Functional Design | NFR Design | Infra Design | Code Gen | Code Review |
|----------|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| MCP-01 (Gateway Architecture) | N/A | ✓ | N/A | N/A | ✓ | ✓ | ✓ |
| MCP-02 (Tool Registration) | N/A | ✓ | ✓ | N/A | N/A | ✓ | ✓ |
| MCP-03 (Schema Governance) | N/A | ✓ | ✓ | N/A | N/A | ✓ | ✓ |
| MCP-04 (Authorization Matrix) | N/A | ✓ | N/A | ✓ | N/A | ✓ | ✓ |
| MCP-05 (Invocation Lifecycle) | N/A | ✓ | N/A | N/A | N/A | ✓ | ✓ |
| MCP-06 (Result Handling) | N/A | N/A | ✓ | N/A | N/A | ✓ | ✓ |
| MCP-07 (Health & Circuit Breaker) | N/A | N/A | N/A | ✓ | ✓ | ✓ | ✓ |
| MCP-08 (Multi-Server Routing) | N/A | ✓ | N/A | N/A | ✓ | ✓ | ✓ |
| MCP-09 (Versioning & Deprecation) | N/A | ✓ | N/A | N/A | N/A | ✓ | ✓ |
| MCP-10 (Tool Observability) | N/A | N/A | N/A | ✓ | N/A | ✓ | ✓ |
| MCP-11 (Tool-Memory Integration) | N/A | ✓ | ✓ | N/A | N/A | ✓ | ✓ |
| MCP-12 (Tool-Context Integration) | N/A | ✓ | N/A | N/A | N/A | ✓ | ✓ |
