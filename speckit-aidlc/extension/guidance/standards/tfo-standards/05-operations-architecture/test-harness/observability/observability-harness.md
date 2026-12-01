# Observability Test Harness Specification

## Purpose

Validate operational visibility across the AIDLC platform including structured logging, metrics exposure, distributed tracing, correlation ID propagation, and audit event generation. This harness ensures that deployed services produce the telemetry data required for monitoring, debugging, and compliance.

## Reference

Part of [Master Test Harness](../steering/master-test-harness.md)

## Coverage Areas

| Area | Description |
|------|-------------|
| **Logging** | Structured JSON logging with required fields present |
| **Metrics** | Prometheus-format metrics exposed on /metrics endpoint |
| **Tracing** | Distributed trace propagation across service boundaries |
| **Correlation IDs** | Unique request ID propagated through entire call chain |
| **Audit Events** | Security-relevant operations logged for compliance |

## Test Categories

| Category | Scope | Execution Frequency |
|----------|-------|-------------------|
| **Unit** | Log format validation, metric registration | Every commit |
| **Integration** | Trace propagation, correlation ID flow | Every PR |
| **Compliance** | Audit event generation, PII masking | Every PR |
| **Performance** | Observability overhead measurement | Pre-release |

## Test Scenarios

| Scenario | Category | Priority | Pass Criteria |
|----------|----------|----------|---------------|
| Log entries are structured JSON | Unit | P0 | All log lines parse as valid JSON |
| Correlation ID in all log entries | Integration | P0 | Every log for a request shares same correlation ID |
| /metrics returns Prometheus format | Unit | P0 | Endpoint parseable by Prometheus scraper |
| Key metrics present (latency, errors) | Unit | P0 | Required metric names registered and incrementing |
| Trace propagation (traceparent header) | Integration | P0 | Child spans reference parent trace ID |
| No secrets in logs | Security | P0 | Grep for known patterns returns zero matches |
| No PII in logs (or properly masked) | Security | P0 | PII fields masked with *** or [REDACTED] |
| Log levels correct | Unit | P1 | Errors logged at ERROR, not INFO or WARN |
| Health probes not polluting logs | Unit | P1 | /health requests excluded from main log stream |
| Audit events for auth operations | Compliance | P0 | Login/logout/permission changes generate events |

## Rules

| Rule | Description | Enforcement |
|------|-------------|-------------|
| OBSTH-001 | Structured JSON logging format validated (all entries parse as JSON) | Blocking |
| OBSTH-002 | Correlation ID present in all log entries for a given request | Blocking |
| OBSTH-003 | Metrics endpoint (/metrics) returns valid Prometheus exposition format | Blocking |
| OBSTH-004 | Key metrics tracked: latency histograms, error counters, tool invocation counts | Blocking |
| OBSTH-005 | Trace propagation: traceparent header forwarded across service calls | Blocking |
| OBSTH-006 | No secrets in logs (API keys, tokens, passwords grep-checked) | Blocking |
| OBSTH-007 | No PII in logs (or properly masked with [REDACTED] or ***) | Blocking |
| OBSTH-008 | Log levels correct (errors at ERROR, warnings at WARN, not misclassified) | Warning |
| OBSTH-009 | Health probe logs not polluting main log stream (filtered or separate) | Warning |
| OBSTH-010 | Audit events generated for security-relevant operations | Blocking |
| OBSTH-011 | Metrics include container/service labels for proper aggregation | Warning |
| OBSTH-012 | Alert rules validated (promtool check rules passes) | Warning |
| OBSTH-013 | Dashboard definitions valid (Grafana JSON schema validation) | Informational |
| OBSTH-014 | Log volume within expected bounds (no log storms) | Warning |
| OBSTH-015 | Trace spans cover all cross-container calls (no gaps in trace) | Blocking |
| OBSTH-016 | Observability doesn't impact performance >5% (overhead measurement) | Warning |
| OBSTH-017 | Log rotation/retention configured (not unbounded growth) | Warning |
| OBSTH-018 | Metrics cardinality within bounds (< 10,000 unique time series per service) | Warning |
| OBSTH-019 | Error logs include stack traces for debugging | Warning |
| OBSTH-020 | Correlation ID consistent across agent→MCP→response (end-to-end verified) | Blocking |

## Quality Gates

| Gate | Criteria | Enforcement |
|------|----------|-------------|
| **Logging Gate** | Structured format, correlation IDs, no secrets/PII | Blocking |
| **Metrics Gate** | /metrics endpoint valid, key metrics present | Blocking |
| **Tracing Gate** | End-to-end trace propagation verified | Blocking |
| **Compliance Gate** | Audit events for all security operations | Blocking |
| **Performance Gate** | Observability overhead < 5% of request latency | Warning |

## Reporting Requirements

- Every observability test run MUST generate a structured JSON report
- Report MUST include: checks performed, pass/fail status, sample log entries
- Failed tests MUST include: specific violation (e.g., missing correlation ID, PII found)
- Metrics validation MUST list all expected metrics and their presence status
- Trace validation MUST show span hierarchy and any gaps detected
- Reports linked to git commit SHA and stored as CI/CD artifacts

## Failure Handling

| Failure Type | Response | Escalation |
|--------------|----------|------------|
| Secrets in logs | Block release immediately | Security incident process |
| PII in logs | Block release immediately | Privacy team notified |
| Missing correlation ID | Block PR merge | Developer adds correlation middleware |
| Metrics endpoint failure | Block deployment | SRE team notified |
| Trace gaps detected | Warning on PR | Must be resolved before production |
| Alert rule invalid | Warning | SRE team reviews alert definitions |

## Validation Methods

| Check | Method | Tool |
|-------|--------|------|
| JSON log format | Parse all log output during test execution | Custom validator |
| Secret detection | Regex patterns for known secret formats | grep + custom rules |
| Metrics format | Prometheus client library parser | promtool |
| Trace propagation | Inject test request, verify span hierarchy | OpenTelemetry collector |
| Overhead measurement | Compare latency with/without observability | k6 load test |

---

*Last Updated: 2025*
*Version: 1.0.0*
*Owner: AIDLC Platform Engineering*
