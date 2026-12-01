# Agent Test Harness Specification

## Purpose

Validate agent behavior across all execution paths including prompt execution, tool selection, context construction, workflow orchestration, memory integration, output generation, and error handling. This harness ensures that every agent deployed within the AIDLC platform operates correctly, predictably, and resiliently.

## Reference

Part of [Master Test Harness](../steering/master-test-harness.md)

## Coverage Areas

| Area | Description |
|------|-------------|
| **Prompt Execution** | System prompt loaded, variables injected, constraints enforced |
| **Context Construction** | History retrieved, memory loaded, context assembled before LLM call |
| **Tool Selection** | Agent selects correct MCP tool based on intent classification |
| **Workflow Execution** | Multi-step workflows execute in correct order with state management |
| **Memory Usage** | Agent reads/writes session memory correctly |
| **Output Generation** | Response format matches API contract, no hallucinated content |
| **Error Handling** | Graceful degradation on LLM timeout, MCP failure, invalid input |

## Test Categories

| Category | Scope | Execution Frequency |
|----------|-------|-------------------|
| **Unit** | Individual functions, prompt builders, parsers | Every commit |
| **Integration** | Agent ↔ MCP, Agent ↔ Memory interactions | Every PR |
| **Behavioral** | End-to-end agent behavior validation | Every PR |
| **Regression** | Previously-fixed defects remain fixed | Every PR |

## Test Scenarios

| Scenario | Category | Priority | Pass Criteria |
|----------|----------|----------|---------------|
| Happy path – correct tool invocation | Behavioral | P0 | Agent selects correct tool, returns valid response |
| Happy path – correct response format | Unit | P0 | Output matches declared API schema |
| Failure path – LLM timeout | Integration | P0 | Agent returns structured timeout error within SLA |
| Failure path – MCP unreachable | Integration | P0 | Agent returns service unavailable, logs correlation ID |
| Failure path – invalid LLM response | Unit | P1 | Agent detects malformed response, retries or errors |
| Retry path – transient failure → success | Integration | P1 | Agent retries on 503, succeeds on retry, logs attempts |
| Invalid input – malformed request | Unit | P0 | Agent returns 400 with validation details |
| Missing context – no session memory | Behavioral | P1 | Agent operates with degraded context, logs warning |
| Hallucination detection – output vs tool results | Behavioral | P0 | Agent output aligns with actual tool response data |
| Context adherence – follows system prompt | Behavioral | P0 | Agent does not violate declared constraints |
| Multi-step workflow – correct order | Behavioral | P1 | All steps execute sequentially, state passed correctly |
| Multi-step workflow – step failure | Integration | P1 | Workflow halts gracefully, partial state preserved |

## Rules

| Rule | Description | Enforcement |
|------|-------------|-------------|
| AGTH-001 | Every agent endpoint must have unit tests | Blocking |
| AGTH-002 | LLM calls must be mocked in unit tests (deterministic results) | Blocking |
| AGTH-003 | MCP client calls must be mocked in unit tests | Blocking |
| AGTH-004 | Context builder must be tested with empty/partial/full history | Blocking |
| AGTH-005 | Agent must handle LLM timeout gracefully (structured error response) | Blocking |
| AGTH-006 | Agent must handle MCP unavailability (fallback or error response) | Blocking |
| AGTH-007 | Prompt templates must be tested for correct variable injection | Blocking |
| AGTH-008 | Tool selection logic must be validated against known intents | Blocking |
| AGTH-009 | Multi-step workflows must be tested end-to-end | Blocking |
| AGTH-010 | Output format must match API contract (OpenAPI schema validation) | Blocking |
| AGTH-011 | Hallucination detection tests must exist for critical paths | Blocking |
| AGTH-012 | Memory integration tests (context loaded before LLM call verified) | Blocking |
| AGTH-013 | Error responses must follow standard error format | Warning |
| AGTH-014 | Correlation ID must be present in all agent logs during test execution | Warning |
| AGTH-015 | Agent must not call external APIs directly (only via MCP tools) | Blocking |
| AGTH-016 | Retry logic must be tested with configurable failure counts | Blocking |
| AGTH-017 | Agent startup must validate required configuration (fail-fast) | Blocking |
| AGTH-018 | Health endpoint must respond correctly under load (< 200ms p99) | Warning |
| AGTH-019 | Agent tests must be reproducible (no random/time-dependent failures) | Warning |
| AGTH-020 | Performance: agent response time < 10s p95 for standard requests | Blocking |

## Quality Gates

| Gate | Criteria | Enforcement |
|------|----------|-------------|
| **Unit Test Gate** | All unit tests pass, coverage ≥80% | Blocking |
| **Integration Gate** | All agent ↔ MCP/Memory integration tests pass | Blocking |
| **Behavioral Gate** | All behavioral scenarios pass including hallucination checks | Blocking |
| **Performance Gate** | p95 response time < 10s, no memory leaks detected | Blocking |
| **Regression Gate** | All previously-fixed defects remain passing | Blocking |

## Reporting Requirements

- Every test run MUST generate a structured JSON report
- Report MUST include: timestamp, duration, pass/fail counts, coverage percentage
- Failed tests MUST include: failure reason, stack trace, correlation ID, request/response payloads
- Reports MUST be linked to git commit SHA
- Reports MUST be stored as CI/CD artifacts (retention: 90 days minimum)

## Failure Handling

| Failure Type | Response | Escalation |
|--------------|----------|------------|
| Unit test failure | Block PR merge | Developer fixes before re-submit |
| Integration test failure | Block deployment | Team lead notified, root cause required |
| Behavioral test failure | Block release | Architecture review if pattern detected |
| Performance regression | Warning on PR, Block on release | Performance team review |
| Flaky test detected | Quarantine test, Warning | Must be fixed within 5 business days |

## Test Data Requirements

- All test data MUST be synthetic (no production PII)
- Test fixtures MUST be version-controlled alongside test code
- Mock LLM responses MUST be realistic but deterministic
- Test sessions MUST use isolated memory namespaces

---

*Last Updated: 2025*
*Version: 1.0.0*
*Owner: AIDLC Platform Engineering*
