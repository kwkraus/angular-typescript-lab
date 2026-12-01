# Integration Patterns Extension

## Opt-In Prompt

Would you like to enable **Integration Patterns** governance for this project?

This extension enforces architectural rules for how services communicate with each other, covering:
- Pattern selection criteria (when to use REST vs gRPC vs messaging vs streaming vs batch vs SSE/WebSocket)
- Real-time push patterns (SSE for server-to-client streaming, WebSocket for bidirectional communication)
- gRPC and Protobuf schema management standards
- Pub/Sub event-driven architecture (CloudEvents schema, transport bindings for Kafka/Event Hubs/RabbitMQ, topic naming, subscription filters)
- CloudEvents transport binding standards (binary vs structured content mode per transport protocol)
- Event streaming standards (Kafka/Event Hubs partition keys, consumer groups, schema registry)
- Batch/ETL job standards (idempotency, checkpointing, partial failure recovery)
- Mandatory resilience patterns with specific library guidance and threshold configuration
- Graceful degradation and fallback strategies for user-facing features

**Enable if**: Your project integrates with external services, uses messaging/eventing, has multiple microservices communicating, processes data in batch pipelines, or streams real-time data to clients (agent responses, live updates).

**Skip if**: Your project is a single self-contained service with no external integrations or inter-service communication.

---

**Options**:
- **A)** Yes — Enable Integration Patterns governance
- **B)** No — Skip this extension

