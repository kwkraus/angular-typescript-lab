---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "integration-patterns", "opt_in": "tfo-standards/01-application-architecture/integration/integration-patterns.opt-in.md", "phases": ["inception", "plan"], "triggers": ["integration between systems or external services"]}}
---
# Integration Patterns Extension

## Overview

Architectural rules governing how services communicate with each other — pattern selection, protocol standards, event schema governance, batch processing, and mandatory resilience controls. These complement the API design standards (APIDESIGN-08) with broader cross-service integration governance beyond HTTP request-response.

**Enforcement**: Applied during Application Design, Infrastructure Design, NFR Design, and Code Generation stages when inter-service communication is being designed or implemented.

---

## Rule INTEGRATION-01: Pattern Selection Decision Matrix

**Rule**: Architects MUST select the appropriate integration pattern based on interaction characteristics. The following decision matrix is MANDATORY:

### Synchronous Patterns

| Pattern | Use When | Avoid When | Recommended Tech |
|---------|----------|------------|------------------|
| REST API | Direct query/response, low latency, consumer needs immediate result | Long-running ops, fire-and-forget, unreliable targets | FastAPI, ASP.NET Core, Express |
| gRPC | Internal service-to-service, high throughput, bi-directional streaming | Browser clients (use REST), simple CRUD (overkill) | gRPC-Python, gRPC-dotnet |

### Real-Time Push Patterns

| Pattern | Use When | Avoid When | Recommended Tech |
|---------|----------|------------|------------------|
| Server-Sent Events (SSE) | Server-to-client streaming (agent responses, progress updates, live feeds), unidirectional real-time push over HTTP | Bidirectional communication needed, binary data streaming, client needs to send frequent messages | FastAPI StreamingResponse, ASP.NET Core SSE, Express event-stream |
| WebSocket | Bidirectional real-time communication (chat, collaborative editing, interactive agent sessions), high-frequency client-to-server messages | Unidirectional server push (use SSE — simpler), simple request-response (use REST), environments where long-lived connections are problematic (proxies, load balancers without sticky sessions) | FastAPI WebSocket, SignalR (.NET), Socket.IO (Node.js) |

### Asynchronous Patterns

| Pattern | Use When | Avoid When | Recommended Tech |
|---------|----------|------------|------------------|
| Message Queue (P2P) | Decoupled processing, work distribution, guaranteed delivery | Real-time response needed, consumer needs to query result | Azure Service Bus Queues, SQS, RabbitMQ |
| Pub/Sub (Fan-Out) | Multiple consumers for same event, event-driven architecture, loose coupling | Ordered processing needed, single consumer scenario | Azure Service Bus Topics, Event Grid, SNS |
| Event Streaming | High-throughput ingestion (>100 events/sec), event sourcing, real-time analytics | Low volume (<100 events/sec), simple request-response | Azure Event Hubs, Kafka |

### Batch Patterns

| Pattern | Use When | Avoid When | Recommended Tech |
|---------|----------|------------|------------------|
| Scheduled ETL | Bulk data transfer, nightly sync, report generation | Real-time sync needed | Airflow, Azure Data Factory, Celery Beat |

> The **Recommended Tech** entries above are illustrative of each pattern. Approval status for any specific technology is governed by `approved-tech-stack.md`, which remains authoritative on selection.

**Rules**:
- Pattern selection MUST be documented in the architecture design with justification
- Selection criteria MUST reference the matrix above — ad-hoc pattern choices are not permitted
- When multiple patterns are viable, prefer the simpler pattern unless non-functional requirements demand otherwise
- Mixing patterns within a single service is acceptable when different interactions have different characteristics

**Verification**:
- Architecture documentation includes pattern selection with justification per integration point
- No integration uses a pattern that contradicts the "Avoid When" criteria without documented exception
- Pattern selection references this decision matrix
- Simpler patterns are preferred when multiple patterns meet the requirements

---

## Rule INTEGRATION-02: gRPC and Protocol Buffers Standards

**Rule**: Services using gRPC MUST follow these protocol and schema management standards:

**Protocol Standards**:
- Use Protocol Buffers (proto3) as the IDL — no JSON-over-gRPC
- All `.proto` files MUST be stored in a shared schema registry or dedicated contracts directory
- Service definitions MUST include comments documenting purpose, input/output, and error semantics
- Use deadlines (timeouts) on all gRPC calls — never allow unbounded waits

**Schema Evolution**:
- Field numbers are immutable — NEVER reuse or reassign a field number
- Adding new fields is non-breaking (assign new field numbers)
- Removing fields: mark as `reserved` — do not delete the field number
- Renaming fields is allowed (wire format uses field numbers, not names)
- Changing field types is a BREAKING CHANGE — requires new service version
- Use `oneof` for mutually exclusive fields, not optional booleans

**Performance**:
- Use streaming RPCs for large payloads or real-time data feeds
- Use unary RPCs for simple request-response operations
- Configure keep-alive pings for long-lived connections
- Set maximum message size limits (default: 4MB — increase only with justification)

```
src/{service}/contracts/
├── protos/
│   ├── service_name.proto    ← Service definitions
│   ├── common/
│   │   └── types.proto       ← Shared message types
│   └── README.md             ← Schema evolution log
```

**Verification**:
- All `.proto` files are stored in version control alongside service code
- No reused or reassigned field numbers in proto definitions
- Removed fields are marked `reserved` (not deleted)
- All gRPC calls have explicit deadline/timeout configuration
- Service definitions include documentation comments
- Maximum message size is explicitly configured

---

## Rule INTEGRATION-03: Pub/Sub and Event-Driven Architecture Standards

**Rule**: Event-driven integrations MUST follow these standards for event format, topic management, and consumer design:

**Event Schema — CloudEvents MANDATORY**:
- All events MUST conform to the CloudEvents v1.0 specification
- Required attributes: `specversion`, `id`, `source`, `type`, `time`
- `type` follows reverse-DNS naming: `com.{org}.{domain}.{event}` (e.g., `com.example.orders.order-placed`)
- `source` identifies the producing service (e.g., `/services/order-service`)
- Event payload (`data`) MUST use a versioned schema

```json
{
  "specversion": "1.0",
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "source": "/services/order-service",
  "type": "com.example.orders.order-placed",
  "time": "2025-01-15T10:30:00Z",
  "datacontenttype": "application/json",
  "dataschema": "https://schemas.example.com/orders/order-placed/v1.json",
  "data": {
    "orderId": "ORD-12345",
    "customerId": "CUST-67890",
    "totalAmount": 149.99
  }
}
```

**CloudEvents Transport Binding**:
- All event-capable transports MUST use the CloudEvents protocol binding appropriate to their wire protocol
- **Binary content mode** is RECOMMENDED for production (CE attributes in transport metadata, data in body) — enables broker-level routing/filtering without payload deserialization
- **Structured content mode** (full CE JSON in message body) is acceptable for development, debugging, or when the transport does not support headers/metadata

| Transport | Protocol Binding | CE Attribute Location (Binary Mode) | Content Type Header |
|-----------|-----------------|--------------------------------------|---------------------|
| Kafka | CloudEvents Kafka Binding | Kafka record headers (prefixed `ce_`) | `ce_datacontenttype` header |
| Azure Event Hubs | CloudEvents AMQP Binding | AMQP application-properties (prefixed `cloudEvents:`) | `cloudEvents:datacontenttype` property |
| RabbitMQ | CloudEvents AMQP Binding | AMQP application-properties (prefixed `cloudEvents:`) | `cloudEvents:datacontenttype` property |
| Kafka Connect | CloudEvents Kafka Binding (inherited) | Kafka record headers — connectors MUST preserve CE headers on produce/consume | Same as Kafka |

- Producers MUST set `content-type` to `application/cloudevents+json` (structured mode) or set individual `ce_*` headers (binary mode) — never omit both
- Consumers MUST detect the content mode by checking for `content-type: application/cloudevents+json` (structured) or the presence of `ce_specversion` header/property (binary) and parse accordingly
- Schema registry integration: when using a schema registry (INTEGRATION-04), the `dataschema` CE attribute MUST reference the schema ID or URL in the registry — enabling consumers to resolve the correct deserializer

**Topic/Queue Naming Convention**:
- Format: `{domain}.{entity}.{event-type}` (e.g., `orders.order.placed`, `payments.payment.failed`)
- Use lowercase with dots as separators
- One topic per domain event — do not multiplex unrelated events on a single topic

**Subscription and Filtering**:
- Each consumer application MUST have its own subscription (no shared subscriptions)
- Use subscription filters to receive only relevant events — minimize noise
- Configure message TTL per subscription based on consumer SLA
- Dead letter sub-queues MUST be configured on every subscription

**Consumer Design**:
- All consumers MUST be idempotent — safe to process the same event multiple times
- Use event ID (`id` field) for deduplication when exactly-once semantics are required
- Consumers MUST NOT make synchronous HTTP calls that block message processing
- Maximum processing time per message MUST be configured (visibility timeout)
- Failed messages move to DLQ after max retry count (default: 3 attempts)

**Verification**:
- All published events conform to CloudEvents v1.0 specification
- Event types follow the reverse-DNS naming convention
- Each event includes a versioned `dataschema` reference
- CloudEvents transport binding is correctly applied per transport (Kafka headers, AMQP application-properties)
- Binary content mode is used in production; structured mode only where justified (debugging, transport limitation)
- Producers set either `content-type: application/cloudevents+json` (structured) or individual `ce_*` headers/properties (binary) — never omit both
- Consumers detect and handle both content modes (binary and structured) gracefully
- Topic names follow the `{domain}.{entity}.{event-type}` convention
- Each consumer has its own subscription (no shared subscriptions)
- Consumers are idempotent (reprocessing produces the same result)
- DLQ is configured on every subscription with monitoring/alerting
- No synchronous blocking calls inside event consumers

---

## Rule INTEGRATION-04: Event Streaming Standards (Kafka / Event Hubs)

**Rule**: High-throughput event streaming integrations MUST follow these standards:

**Partition Strategy**:
- Choose partition key based on ordering requirements (e.g., `customerId` for per-customer ordering)
- Events with the same partition key are guaranteed in-order within a partition
- Avoid hot partitions — ensure partition key has sufficient cardinality
- Document partition key choice and rationale in architecture design

**Consumer Groups**:
- One consumer group per consuming application — NEVER share consumer groups across services
- Consumer group ID naming: `{service-name}-{purpose}` (e.g., `order-service-analytics`)
- Handle partition rebalancing gracefully — commit offsets before releasing partitions
- Use cooperative rebalancing protocol when available

**Schema Registry**:
- All event schemas MUST be registered in a schema registry (Confluent Schema Registry, Azure Schema Registry, or equivalent)
- Schema compatibility mode: BACKWARD (consumers can read new + old schemas)
- Schema evolution follows the same rules as Protocol Buffers (additive changes only)
- Schema ID is embedded in the message header — consumers resolve schema from registry

**Retention and Compaction**:
- Configure retention period based on replay requirements (default: 7 days)
- Use log compaction for entity-state topics (latest value per key retained indefinitely)
- Document retention policy per topic with business justification
- Never use infinite retention without explicit approval and cost analysis

**Performance Tuning**:
- Configure batch size and linger time for producers (balance latency vs throughput)
- Set `acks=all` for critical data streams (durability over throughput)
- Set `acks=1` for high-volume telemetry where occasional loss is acceptable
- Consumer poll interval MUST be less than session timeout to avoid unnecessary rebalancing

**Verification**:
- Partition key strategy is documented with rationale
- No hot partitions exist (key cardinality is sufficient)
- Each consuming service has its own consumer group
- All event schemas are registered in the schema registry
- Schema compatibility mode is set to BACKWARD
- Retention policy is documented per topic
- Producer `acks` configuration matches the criticality of the data stream
- Consumer group names follow the `{service-name}-{purpose}` convention

---

## Rule INTEGRATION-05: Batch and ETL Job Standards

**Rule**: Batch data processing and ETL jobs MUST follow these standards for reliability and operability:

**Idempotency**:
- All batch jobs MUST be idempotent — running the same job twice produces the same final state
- Use upsert (insert-or-update) instead of blind inserts
- Use transaction IDs or batch run IDs to detect duplicate executions
- Partial reruns MUST be safe — no data corruption from interrupted-then-restarted jobs

**Checkpointing and Progress Tracking**:
- Jobs processing large datasets MUST implement checkpointing (save progress periodically)
- On failure, jobs resume from the last checkpoint — not from the beginning
- Checkpoint frequency: at minimum every 1000 records or every 60 seconds, whichever comes first
- Checkpoint state MUST be stored durably (database or blob storage — not in-memory only)

**Error Handling**:
- Individual record failures MUST NOT abort the entire batch (partial failure tolerance)
- Failed records are logged with error details and written to an error/quarantine table
- Job completes with a status of `COMPLETED_WITH_ERRORS` when partial failures occur
- Alert threshold: if >5% of records fail, escalate to operations team
- Poison records (failing consistently across retries) MUST be quarantined and skipped

**Scheduling and Concurrency**:
- Use a dedicated scheduler (Airflow, Celery Beat, Azure Data Factory, cron with locking)
- Implement distributed locking — prevent the same job from running concurrently
- Jobs MUST have a maximum execution time (timeout) — default 4 hours for nightly jobs
- Long-running jobs MUST emit heartbeat signals for monitoring

**Observability**:
- Every job run MUST log: start time, end time, records processed, records failed, records skipped
- Expose job metrics: duration, throughput (records/sec), error rate, checkpoint count
- Alert on: job failure, job running longer than 2× expected duration, error rate >5%

```
# Example job execution log entry
{
  "jobId": "etl-orders-sync",
  "runId": "run-2025-01-15T02:00:00Z",
  "status": "COMPLETED_WITH_ERRORS",
  "startTime": "2025-01-15T02:00:00Z",
  "endTime": "2025-01-15T02:47:32Z",
  "recordsProcessed": 45230,
  "recordsFailed": 12,
  "recordsSkipped": 3,
  "lastCheckpoint": "offset:44000",
  "errorRate": "0.03%"
}
```

**Verification**:
- All batch jobs are idempotent (safe to re-run without data corruption)
- Checkpointing is implemented for jobs processing >1000 records
- Individual record failures do not abort the entire batch
- Failed records are written to an error/quarantine table with details
- Distributed locking prevents concurrent execution of the same job
- Job execution timeout is configured
- Job metrics (duration, throughput, error rate) are emitted and monitored
- Alerts are configured for job failure and excessive duration

---

## Rule INTEGRATION-06: Resilience Patterns (Mandatory for External Integrations)

**Rule**: All integrations with external or cross-team services MUST implement the following resilience patterns:

### Circuit Breaker

- **Purpose**: Prevent cascading failures when a dependency is unhealthy
- **Configuration**:
  - Open after 5 consecutive failures within 30 seconds
  - Half-open after 60 seconds (allow one test request)
  - Close after 3 successful requests in half-open state
- **Behavior when open**: Return cached result, default value, or graceful error — NEVER queue requests indefinitely
- **Recommended libraries**: tenacity + custom state (Python), Polly (.NET), resilience4j (Java)

### Retry with Exponential Backoff and Jitter

- **Scope**: Transient failures ONLY (5xx, timeout, network error, connection refused)
- **NEVER retry**: 4xx client errors (400, 401, 403, 404, 409, 422) — these are permanent failures
- **Configuration**: Max 3 retries with exponential backoff: 1s → 2s → 4s + random jitter (±500ms)
- **Jitter**: MANDATORY to prevent thundering herd on recovery

### Timeout

- **Every external call MUST have explicit timeouts**:
  - Connect timeout: 5 seconds (max)
  - Read/response timeout: 30 seconds (default), 120 seconds (long-running — requires justification)
  - Overall request timeout: connect + read + processing overhead
- **No infinite waits**: Any call without a timeout is a defect

### Bulkhead (Isolation)

- **Purpose**: Isolate external call resources so one failing dependency cannot exhaust resources for others
- **Implementation**: Separate connection pools / thread pools / semaphores per external dependency
- **Configuration**: Size pools based on expected concurrency × 1.5 (headroom)
- **Alert**: When pool utilization exceeds 80% capacity

### Fallback (Graceful Degradation)

- **Purpose**: Maintain user experience when a dependency is unavailable
- **Strategies** (in priority order):
  1. Return cached data (with staleness indicator if applicable)
  2. Return a sensible default value
  3. Return degraded functionality (fewer features, reduced data)
  4. Return a clear user-friendly error (last resort)
- **User-facing features MUST have a fallback** — backend-only operations may fail without fallback
- **Cache TTL for fallback**: Stale cache is acceptable if freshness indicator is included in the response

### Health Check Integration

- **Every external dependency MUST be included in the service health check**
- **Health check types**:
  - Liveness: service process is running (no dependency checks)
  - Readiness: service can accept requests (checks critical dependencies)
- **Degraded state**: If a non-critical dependency is down, report health as `DEGRADED` (not `UNHEALTHY`)

**Verification**:
- Circuit breaker is configured for every external HTTP/gRPC dependency
- Retry policies target transient failures only (never 4xx)
- Retry uses exponential backoff with jitter (not fixed intervals)
- All external calls have explicit connect and read timeouts
- Separate connection pools exist per external dependency (bulkhead)
- User-facing features have a documented fallback strategy
- Health check endpoint includes readiness checks for critical dependencies
- No external call exists without timeout configuration
- Recommended resilience libraries are used (not hand-rolled implementations)

---

## Rule INTEGRATION-07: Contract Testing for Critical Integrations

**Rule**: Critical integration points between services MUST have automated contract tests:

**When Contract Testing is MANDATORY**:
- Cross-team service dependencies (you don't control the provider)
- Services that multiple consumers depend on (provider with 3+ consumers)
- Integration points where breaking changes have caused production incidents

**Contract Testing Standards**:
- Use consumer-driven contract testing (Pact or equivalent)
- Contracts are versioned and stored in a broker (Pact Broker or equivalent)
- Provider verification runs in CI on every PR that modifies API endpoints
- Consumer contract generation runs in CI on every PR that modifies integration code
- Failed contract verification is a blocking CI check — cannot merge with broken contracts

**Deprecation Communication**:
- Provider MUST publish deprecation notice minimum 2 release cycles before removal
- Deprecated contracts are tagged in the broker and consumers are notified
- Provider CI warns (but does not block) when deprecated contracts are still verified

```
src/{service}/contracts/
├── consumer/
│   └── pacts/               ← Generated consumer contracts
├── provider/
│   └── verification/        ← Provider verification tests
└── README.md                ← Contract testing setup instructions
```

**Verification**:
- Contract tests exist for all critical cross-team integrations
- Consumer contracts are generated and published to a broker
- Provider verification runs in CI and blocks on failure
- Deprecated contracts have published deprecation notices
- Contract broker is accessible to all teams with integration dependencies

---

## Rule INTEGRATION-08: Inter-Agent Communication Security

**Rule**: All communication between AI agents in multi-agent systems MUST implement comprehensive security controls covering message authentication, payload protection, metadata governance, compromised agent containment, and security testing. Inter-agent communication is a critical security boundary.

### Scope

This rule applies to:
- **Super Agent ↔ Domain Agent** communication (orchestration, task delegation, result aggregation)
- **Domain Agent ↔ Domain Agent** communication (peer coordination, knowledge sharing)
- **Agent ↔ Tool/MCP Server** communication (tool invocation, response handling)
- **External Agent Integration** (third-party agent systems, cross-organization agents)

### Message Signing and Verification

All inter-agent messages MUST be cryptographically signed to ensure authenticity and integrity.

**Signing Requirements**:
- **Mandatory signing**: Every message sent between agents MUST include a cryptographic signature
- **Signature scope**: The signature MUST cover: `message_id`, `sender_agent_id`, `recipient_agent_id`, `timestamp`, `message_type`, and content hash (SHA-256 of the message payload)
- **Algorithm**: Use HMAC-SHA256 minimum for intra-system communication; use asymmetric signing (RSA-2048 or ECDSA P-256) for cross-system or cross-organization agent communication
- **Key management**: Signing keys MUST be stored in the platform's managed secrets vault (Azure Key Vault, AWS KMS, GCP Secret Manager per ENCRYPT-02)
- **Key rotation**: Signing keys MUST be rotated at least quarterly; agents MUST support graceful key rollover (accept signatures from current and previous key during rotation window)

**Verification Requirements**:
- **Verify before processing**: Every received message MUST have its signature verified before the message is processed or acted upon
- **Reject invalid signatures**: Messages with invalid or missing signatures MUST be rejected and logged as security incidents
- **Replay protection**: Messages MUST include a timestamp; reject messages older than a freshness window (default: 5 minutes for real-time, 24 hours for async)
- **Nonce for critical operations**: Critical inter-agent messages (approval requests, state transitions, delegation of privileged actions) MUST include a unique nonce that cannot be reused

**Message Envelope Schema**:

```python
class InterAgentMessage:
    """Secure envelope for inter-agent communication."""
    # Header (signed)
    message_id: str                      # UUID, globally unique
    sender_agent_id: str                 # Authenticated sender identity
    recipient_agent_id: str              # Intended recipient(s)
    timestamp: datetime                  # Message creation time (UTC)
    message_type: str                    # Message category (request, response, event, delegation)
    correlation_id: Optional[str]        # Links request-response pairs
    nonce: Optional[str]                 # Required for critical operations
    
    # Security metadata
    content_hash: str                    # SHA-256 hash of payload
    signature: str                       # Cryptographic signature
    signature_algorithm: str             # Algorithm used (HMAC-SHA256, RSA-SHA256, ECDSA-P256)
    signature_key_id: str                # Reference to signing key
    
    # Payload
    payload: dict                        # Message content (domain-specific)
    
    # Routing metadata (NOT included in signature - may be modified by brokers)
    routing_metadata: Optional[dict]     # Hop count, routing hints, priority
```

### Payload Protection and Metadata Filtering

Inter-agent message payloads MUST be protected against injection and information leakage.

**Payload Security**:
- **Content sanitization**: Message payloads MUST be sanitized before use in agent reasoning or prompt construction (links to ENCRYPT-09, Prompt Injection Prevention)
- **Schema validation**: Message payloads MUST conform to a predefined schema per message_type; reject malformed payloads
- **Size limits**: Message payloads MUST have maximum size limits (default: 1MB); reject oversized messages
- **Injection pattern scanning**: Scan payloads for embedded instruction patterns that could manipulate the receiving agent

**Metadata Filtering**:
- **Sensitive metadata stripping**: Before forwarding messages across trust boundaries, strip or redact sensitive metadata:
  - Internal system identifiers
  - Infrastructure details (hostnames, IP addresses, internal paths)
  - Debug/trace information not intended for external consumption
  - PII that should not traverse agent boundaries
- **Metadata allowlist**: Define an explicit allowlist of metadata fields permitted to cross each trust boundary
- **Downstream context isolation**: Agents MUST NOT blindly propagate upstream metadata to downstream agents; apply filtering at each hop

**Trust Boundary Classification**:

| Boundary Type | Trust Level | Required Controls |
|---------------|-------------|-------------------|
| Same-system agents (Super Agent ↔ Domain Agent) | High | HMAC signing, schema validation, size limits |
| Cross-system agents (different deployments) | Medium | Asymmetric signing, metadata filtering, enhanced logging |
| External agents (third-party, cross-org) | Low | Full envelope verification, strict metadata allowlist, content quarantine, human approval for sensitive actions |

### Compromised Agent Containment

Multi-agent systems MUST implement controls to detect and contain compromised or misbehaving agents.

**Detection Patterns**:
Monitor for the following indicators of a compromised agent:

| Indicator | Detection Method | Response |
|-----------|------------------|----------|
| Unusual message volume | Rate monitoring (>3× baseline) | Rate limit, alert |
| Messages to unauthorized recipients | Recipient validation against permissions | Reject, alert |
| Requests for elevated permissions | Permission request monitoring | Require human approval, alert |
| Deviation from expected behavior patterns | Behavioral baseline comparison | Quarantine, investigate |
| Repeated signature verification failures | Verification failure tracking | Block sender, alert |
| Attempts to bypass routing/orchestration | Direct communication detection | Reject, alert |
| Injection patterns in messages | Content scanning | Reject, quarantine message |
| Clock skew / timestamp manipulation | Timestamp validation | Reject, alert |

**Containment Actions**:
- **Automatic isolation**: When a compromised-agent indicator is triggered, the system MUST automatically:
  1. Revoke the agent's message signing credentials
  2. Block outbound messages from the agent
  3. Reject inbound messages addressed to the agent
  4. Alert the security team with full incident context
- **Blast radius limitation**: Each agent MUST operate with least-privilege permissions; compromising one agent MUST NOT grant access to all system capabilities
- **Session termination**: Active sessions involving the compromised agent MUST be terminated with user notification
- **Rollback capability**: Actions taken by a compromised agent MUST be identifiable and reversible where possible (links to AGENTIC-FW-08 Auto-Revert)

**Agent Permission Model**:
- **Permission boundaries**: Each agent MUST have explicitly defined permission boundaries:
  - Which other agents it can communicate with
  - Which message types it can send/receive
  - Which actions it can request/delegate
  - Which memory tiers it can read/write (links to MEM-02 Source Trust Verification)
- **Permission enforcement**: Permission checks MUST occur at the orchestration layer, not rely on agent self-enforcement
- **Permission registry**: Maintain a central Agent Permission Registry defining each agent's boundaries

```python
AGENT_PERMISSION_REGISTRY = {
    "leave-management-agent": {
        "can_communicate_with": ["super-agent", "policy-agent"],
        "permitted_message_types": ["request", "response", "event"],
        "permitted_actions": ["query_leave_balance", "submit_leave_request", "cancel_leave"],
        "memory_permissions": {"T1": "rw", "T2": "rw", "T3": "r", "T4": "r"},
        "max_delegation_depth": 1,  # Cannot delegate to agents that delegate further
    },
    "policy-agent": {
        "can_communicate_with": ["super-agent", "leave-management-agent", "hr-agent"],
        "permitted_message_types": ["request", "response"],
        "permitted_actions": ["query_policy", "validate_request"],
        "memory_permissions": {"T1": "rw", "T2": "r", "T4": "r"},
        "max_delegation_depth": 0,  # Cannot delegate
    },
}
```

### Security Testing Requirements

Before production deployment, inter-agent communication security MUST be tested for:

**Message Security Tests**:
- **Signature bypass**: Attempt to send messages without valid signatures; verify rejection
- **Signature tampering**: Modify signed messages and verify rejection on verification failure
- **Replay attacks**: Re-send previously valid messages; verify rejection based on timestamp/nonce
- **Key compromise simulation**: Revoke an agent's signing key; verify messages are rejected

**Payload Security Tests**:
- **Injection attacks**: Send messages with embedded instruction patterns; verify detection and rejection
- **Schema violation**: Send malformed payloads; verify rejection
- **Oversized messages**: Send messages exceeding size limits; verify rejection
- **Metadata leakage**: Verify sensitive metadata is stripped at trust boundaries

**Compromised Agent Tests**:
- **Permission boundary violation**: Have an agent attempt unauthorized communication; verify rejection
- **Elevated permission request**: Have an agent request permissions beyond its boundaries; verify human approval is required
- **Anomalous behavior simulation**: Simulate compromised-agent patterns; verify detection and containment
- **Isolation effectiveness**: After containment, verify the agent cannot send/receive messages

**Integration Security Tests**:
- **End-to-end message flow**: Verify messages traverse all security controls correctly
- **Key rotation**: Perform key rotation; verify continued operation with no message loss
- **Failure mode testing**: Simulate security component failures; verify graceful degradation

Test results MUST be documented and any failures resolved before deployment.

### Observability and Audit

- **Message audit log**: All inter-agent messages MUST be logged with: message_id, sender, recipient, message_type, timestamp, signature_valid, and outcome (delivered, rejected, quarantined)
- **Security event log**: All security events (signature failures, permission violations, containment actions) MUST be logged to tamper-evident storage
- **Metrics**: Emit metrics for: message volume per agent pair, signature verification failure rate, permission violation count, containment actions triggered
- **Alerting**: Alert on: signature verification failures >1% rate, permission violations, any containment action

### Cross-References

- Links to MEM-02 (Memory Lifecycle Governance) for source trust verification patterns
- Links to MEM-11 (Memory Poisoning Prevention) for content validation patterns
- Links to AGENTIC-FW-08 (Retry, Exception Policy, and Auto-Halt) for auto-revert capabilities
- Links to AGENTIC-FW-35 (Security Testing Requirements) for broader security testing framework
- Links to AGENTIC-FW-37 (Autonomy Level Classification) for autonomy boundaries in delegation
- Links to ENCRYPT-02 (Key Management) for signing key storage requirements
- Links to ENCRYPT-09 (Prompt Injection Prevention) for content sanitization patterns
- Links to SECURITY-14 (Alerting and Monitoring) for audit log requirements

**Verification**:
- All inter-agent messages are cryptographically signed
- Signature verification occurs before message processing; invalid signatures are rejected
- Replay protection is implemented via timestamps and/or nonces
- Message payloads are validated against schemas and scanned for injection patterns
- Metadata filtering is applied at trust boundaries
- Agent Permission Registry defines explicit boundaries for each agent
- Permission enforcement occurs at the orchestration layer
- Compromised-agent detection monitors all specified indicators
- Automatic isolation is triggered on compromised-agent detection
- Security testing covers all specified test categories before deployment
- Message audit logs capture all inter-agent communication
- Security metrics and alerts are configured

---

## Stage Applicability Matrix

| INTEGRATION Rule | Requirements | App Design | Infrastructure Design | NFR Design | Code Gen | Code Review |
|------------------|:---:|:---:|:---:|:---:|:---:|:---:|
| INTEGRATION-01 (Pattern Selection) | ✓ | ✓ | ✓ | N/A | ✓ | ✓ |
| INTEGRATION-02 (gRPC / Protobuf) | N/A | ✓ | N/A | N/A | ✓ | ✓ |
| INTEGRATION-03 (Pub/Sub / Events) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| INTEGRATION-04 (Event Streaming) | N/A | ✓ | ✓ | ✓ | ✓ | ✓ |
| INTEGRATION-05 (Batch / ETL) | N/A | ✓ | N/A | ✓ | ✓ | ✓ |
| INTEGRATION-06 (Resilience) | N/A | ✓ | N/A | ✓ | ✓ | ✓ |
| INTEGRATION-07 (Contract Testing) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| INTEGRATION-08 (Inter-Agent Security) | N/A | ✓ | ✓ | ✓ | ✓ | ✓ |
