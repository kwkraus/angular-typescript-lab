# MCP Test Harness Specification

## Purpose

Validate MCP (Model Context Protocol) protocol compliance, tool registration, discovery, invocation, authorization, timeout handling, schema validation, health monitoring, and correlation ID propagation. This harness ensures that the MCP layer operates as a reliable, stateless tool execution gateway.

## Reference

Part of [Master Test Harness](../steering/master-test-harness.md)

## Coverage Areas

| Area | Description |
|------|-------------|
| **Tool Registration** | Tools registered with complete schemas, discoverable via /tools endpoint |
| **Tool Discovery** | /tools endpoint returns accurate, up-to-date tool catalog |
| **Tool Invocation** | Tools execute correctly with valid input, return structured output |
| **Authorization** | Unauthorized callers rejected in modes C/D |
| **Timeout Handling** | Tools respect declared timeout_ms, return structured timeout errors |
| **Schema Validation** | Input validated against declared JSON schema, extra properties rejected |
| **Health Monitoring** | Health endpoint reflects actual dependency availability |
| **Correlation** | Correlation ID propagates from agent request through tool execution |

## Test Categories

| Category | Scope | Execution Frequency |
|----------|-------|-------------------|
| **Unit** | Individual tool handlers, schema validators | Every commit |
| **Integration** | Agent ↔ MCP contract, MCP ↔ backend service calls | Every PR |
| **Contract** | API schema compliance between agent and MCP | Every PR |
| **Performance** | Concurrent invocations, latency under load | Pre-release |

## Test Scenarios

| Scenario | Category | Priority | Pass Criteria |
|----------|----------|----------|---------------|
| Valid tool invocation | Unit | P0 | Tool returns correct result matching output schema |
| Invalid input rejected | Unit | P0 | Structured validation error returned with field details |
| Unknown tool requested | Unit | P1 | 404 with structured error, tool name in message |
| Tool timeout exceeded | Integration | P0 | Structured timeout error within timeout_ms + buffer |
| Unauthorized caller (mode C/D) | Integration | P0 | 403 returned, audit event logged |
| Concurrent invocations | Performance | P1 | No interference between parallel calls |
| Health endpoint accuracy | Integration | P1 | Reports unhealthy when dependency is down |
| SSE streaming (mode B/D) | Integration | P1 | Chunked results delivered incrementally |
| Correlation ID propagation | Integration | P0 | ID present in tool execution logs and response |
| /tools endpoint accuracy | Contract | P0 | Endpoint output matches registered tool catalog |
| Rate limiting (mode D) | Integration | P1 | Requests beyond limit return 429 |
| Audit log capture (mode D) | Integration | P1 | Every invocation logged with caller, tool, timestamp |

## Rules

| Rule | Description | Enforcement |
|------|-------------|-------------|
| MCPTH-001 | Every registered tool must have input/output schema tests | Blocking |
| MCPTH-002 | Tool registry must return all tools with complete schemas via /tools | Blocking |
| MCPTH-003 | Invalid input must return structured validation error with field details | Blocking |
| MCPTH-004 | Tool timeout must trigger structured timeout error (not hang) | Blocking |
| MCPTH-005 | Authorization must reject unauthorized callers in modes C/D | Blocking |
| MCPTH-006 | Correlation ID must propagate through entire tool execution chain | Blocking |
| MCPTH-007 | Health endpoint must reflect actual dependency status (not always 200) | Blocking |
| MCPTH-008 | Tools must be stateless (consecutive calls with same input = same output) | Blocking |
| MCPTH-009 | Tool errors must use standard error codes (defined in common rules) | Warning |
| MCPTH-010 | Audit log must capture every invocation in mode D (caller, tool, timestamp, result) | Blocking |
| MCPTH-011 | Rate limiter must enforce configured limits in mode D | Warning |
| MCPTH-012 | SSE streaming must deliver chunked results correctly in modes B/D | Warning |
| MCPTH-013 | No LLM imports allowed in MCP codebase (validated via static analysis) | Blocking |
| MCPTH-014 | Tool execution must not exceed declared timeout_ms value | Blocking |
| MCPTH-015 | Schema validation must reject extra/unknown properties (strict mode) | Blocking |
| MCPTH-016 | Concurrent tool invocations must not interfere with each other | Blocking |
| MCPTH-017 | /tools endpoint response must match actual registered tools (no drift) | Blocking |
| MCPTH-018 | MCP must start and respond to health check within 5 seconds | Blocking |
| MCPTH-019 | Structured error format required for all failure cases | Warning |
| MCPTH-020 | Contract tests between agent and MCP must pass (shared schema validation) | Blocking |

## Quality Gates

| Gate | Criteria | Enforcement |
|------|----------|-------------|
| **Schema Gate** | All tool schemas validated, no drift from /tools endpoint | Blocking |
| **Contract Gate** | Agent ↔ MCP contract tests pass | Blocking |
| **Security Gate** | Authorization tests pass, no LLM imports found | Blocking |
| **Performance Gate** | All tools respond within declared timeout_ms | Blocking |
| **Compliance Gate** | Audit logging verified, rate limiting functional | Warning |

## Reporting Requirements

- Every MCP test run MUST generate a structured JSON report
- Report MUST include: tool name, invocation count, pass/fail, latency percentiles
- Failed tests MUST include: input payload, expected output, actual output, error details
- Schema drift MUST be highlighted in report summary
- Reports linked to git commit SHA and stored as CI/CD artifacts

## Failure Handling

| Failure Type | Response | Escalation |
|--------------|----------|------------|
| Schema validation failure | Block PR merge | Developer fixes schema or implementation |
| Contract test failure | Block deployment | Agent and MCP teams coordinate fix |
| Authorization failure | Block release | Security team review required |
| Performance timeout | Warning on PR, Block on release | Performance investigation required |
| LLM import detected | Block PR merge | Immediate removal required |

---

*Last Updated: 2025*
*Version: 1.0.0*
*Owner: AIDLC Platform Engineering*
