# Common Testing Rules and Standards

## Purpose

Shared definitions, classifications, thresholds, and standards used by all AIDLC test harnesses. This document is the single source of truth for terminology and criteria referenced across agent, MCP, memory, observability, CI/CD, validation, and reporting harnesses.

## Reference

Part of [Master Test Harness](../steering/master-test-harness.md)

## Severity Definitions

| Severity | Definition | Release Impact | Resolution Timeline |
|----------|------------|----------------|-------------------|
| **Critical** | Blocks release — system non-functional or security breach | Cannot release | Immediate fix required |
| **High** | Must fix before production — significant functionality broken | Cannot release to production | Fix before next deployment |
| **Medium** | Fix in next sprint — degraded experience or missing validation | Warning, tracked | Resolve within current sprint |
| **Low** | Fix when convenient — cosmetic or minor improvement | Informational only | Backlog prioritization |

## Test Classifications

| Classification | Scope | Dependencies | Speed | Frequency |
|---------------|-------|--------------|-------|-----------|
| **Unit** | Single function/class, isolated logic | None (all mocked) | < 5s per test | Every commit |
| **Integration** | Cross-component interaction | Real dependencies or containers | < 30s per test | Every PR |
| **Contract** | API schema agreement between services | Schema files only | < 10s per test | Every PR |
| **End-to-End** | Full user journey through system | All services running | < 60s per test | Pre-release |
| **Performance** | Latency, throughput, resource usage | Load generation tools | < 5min per suite | Pre-release |
| **Security** | Vulnerability scanning, auth validation | Scanning tools | < 10min per suite | Every build |
| **Smoke** | Critical path verification post-deploy | Live environment | < 30s per test | Every deployment |

## Coverage Thresholds

| Coverage Type | Minimum Threshold | Target | Enforcement |
|--------------|-------------------|--------|-------------|
| **Unit Test Coverage** | ≥ 80% | 90% | Blocking (below minimum) |
| **Integration Test Coverage** | ≥ 60% | 75% | Blocking (below minimum) |
| **Contract Coverage** | 100% of boundaries | 100% | Blocking |
| **Branch Coverage** | ≥ 70% | 85% | Warning (below minimum) |
| **Critical Path Coverage** | 100% | 100% | Blocking |

## Pass/Fail Criteria

| Criteria | Description |
|----------|-------------|
| **All Blocking Rules Pass** | Every rule with "Blocking" enforcement must pass for release approval |
| **No Unhandled Failures** | Every failure must have a diagnostic context and be actionable |
| **Reproducible Results** | Running the same tests on the same commit produces consistent results |
| **Coverage Meets Threshold** | Unit ≥80%, Integration ≥60%, Contract 100% of boundaries |
| **No Critical/High Severity Open** | No unresolved Critical or High severity findings at release time |

## Naming Conventions

### Test Files

```
test_{module}_{scenario}_{expected_outcome}.{ext}

Examples:
  test_agent_happy_path_returns_valid_response.py
  test_mcp_invalid_input_returns_400.py
  test_memory_session_isolation_blocks_cross_access.py
  test_observability_correlation_id_propagates.py
```

### Test Functions

```
test_{action}_{condition}_{expected_result}

Examples:
  test_invoke_tool_with_valid_input_returns_result()
  test_invoke_tool_with_timeout_returns_structured_error()
  test_load_context_with_empty_history_returns_system_prompt_only()
```

### Test Suites

```
{Harness}_{Category}Suite

Examples:
  Agent_UnitSuite
  MCP_ContractSuite
  Memory_IntegrationSuite
  Observability_ComplianceSuite
```

## Report Standards

### JSON Report Schema

```json
{
  "report_id": "uuid-v4",
  "harness": "string (agent|mcp|memory|observability|cicd|validation)",
  "timestamp": "ISO-8601 datetime",
  "git_sha": "40-char hex string",
  "branch": "string",
  "triggered_by": "string (CI|manual|PR-merge)",
  "duration_ms": "integer",
  "summary": {
    "total": "integer",
    "passed": "integer",
    "failed": "integer",
    "skipped": "integer",
    "flaky": "integer"
  },
  "coverage": {
    "unit": "float (percentage)",
    "integration": "float (percentage)",
    "branch": "float (percentage)"
  },
  "failures": [
    {
      "test_name": "string",
      "rule_id": "string",
      "severity": "critical|high|medium|low",
      "message": "string",
      "stack_trace": "string (optional)",
      "diagnostic_context": "object"
    }
  ],
  "recommendation": "GO|NO-GO",
  "blocking_failures": ["rule_id list"]
}
```

## Audit Standards

Every test run MUST be logged with:

| Field | Description | Required |
|-------|-------------|----------|
| **Who Triggered** | User ID or CI system identity | Yes |
| **When** | ISO-8601 timestamp of execution start | Yes |
| **What Passed** | List of passing test IDs/names | Yes |
| **What Failed** | List of failing test IDs with reasons | Yes |
| **Git SHA** | Commit hash under test | Yes |
| **Branch** | Source branch name | Yes |
| **Duration** | Total execution time in milliseconds | Yes |
| **Environment** | Target environment (dev/staging/prod) | Yes |
| **Artifacts** | Links to generated report files | Yes |

## Environment Standards

| Standard | Description |
|----------|-------------|
| **Production Mirror** | Test environment must mirror production configuration (same K8s resources, same env vars, same network policies) |
| **Mocked External Services** | All external services (3rd party APIs, LLM providers) must be mocked in test environments |
| **Isolation Per Run** | Each test run gets isolated namespaces/databases to prevent cross-contamination |
| **Deterministic Seeds** | Any random/generated test data must use deterministic seeds for reproducibility |
| **No Production Data** | Test environments must never contain production data or PII |
| **Ephemeral by Default** | Test environments should be created on demand and destroyed after use |
| **Configuration Parity** | Environment variables, feature flags, and timeouts must match production values |

## Error Code Standards

All test harnesses MUST use consistent error codes:

| Code Range | Category | Example |
|------------|----------|---------|
| 1000-1099 | Validation errors | 1001: Required field missing |
| 1100-1199 | Schema errors | 1101: Type mismatch |
| 1200-1299 | Timeout errors | 1201: Tool execution timeout |
| 1300-1399 | Authorization errors | 1301: Unauthorized caller |
| 1400-1499 | Configuration errors | 1401: Missing required config |
| 1500-1599 | Infrastructure errors | 1501: Service unreachable |
| 1600-1699 | Data errors | 1601: Serialization failure |
| 1700-1799 | Performance errors | 1701: SLA threshold exceeded |

## Cross-References

- [Master Test Harness](../steering/master-test-harness.md) — Orchestration and governance
- [Agent Test Harness](../agent/agent-harness.md) — Agent behavior validation
- [MCP Test Harness](../mcp/mcp-harness.md) — MCP protocol compliance
- [Memory Test Harness](../memory/memory-harness.md) — Memory layer testing
- [Observability Test Harness](../observability/observability-harness.md) — Telemetry validation
- [CI/CD Test Harness](../cicd/cicd-harness.md) — Pipeline and deployment testing
- [Validation Test Harness](../validation/validation-harness.md) — Config and contract validation
- [Reporting Test Harness](../reports/reporting-harness.md) — Report format and governance

---

*Last Updated: 2025*
*Version: 1.0.0*
*Owner: AIDLC Platform Engineering*
