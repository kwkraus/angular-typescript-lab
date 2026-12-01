# Reporting Test Harness Specification

## Purpose

Standardize test reporting across all AIDLC test harnesses, ensuring consistent format, machine-parseability, traceability, and actionable release recommendations. This harness defines how test results are captured, aggregated, stored, and used for release governance decisions.

## Reference

Part of [Master Test Harness](../steering/master-test-harness.md)

## Coverage Areas

| Area | Description |
|------|-------------|
| **Test Execution Summary** | Pass/fail counts, duration, timestamp for every test run |
| **Pass/Fail Metrics** | Per-module, per-harness, and aggregate pass rates |
| **Coverage Metrics** | Code coverage percentages by module and type |
| **Defect Summary** | Failed test categorization, severity, and trend data |
| **Release Recommendation** | Auto-generated GO/NO-GO based on quality gate results |

## Standard Reports

| Report | Source Harness | Contents |
|--------|---------------|----------|
| Unit Test Report | All harnesses | Unit test pass/fail, coverage, duration |
| Agent Test Report | Agent Harness | Behavioral scenarios, hallucination checks, performance |
| MCP Test Report | MCP Harness | Schema validation, contract tests, tool execution results |
| Memory Test Report | Memory Harness | Isolation tests, consistency, performance metrics |
| Observability Report | Observability Harness | Log validation, metrics check, trace propagation |
| CI/CD Report | CI/CD Harness | Pipeline stages, security scan, gate results |
| Consolidated Release Report | Master Harness | Aggregate of all harness reports + GO/NO-GO |

## Report Format

```json
{
  "report_id": "uuid",
  "harness": "agent|mcp|memory|observability|cicd|validation",
  "timestamp": "ISO-8601",
  "git_sha": "commit-hash",
  "duration_ms": 12345,
  "summary": {
    "total": 100,
    "passed": 95,
    "failed": 3,
    "skipped": 2
  },
  "coverage": {
    "unit": 85.2,
    "integration": 72.1
  },
  "failures": [...],
  "recommendation": "GO|NO-GO",
  "blocking_failures": [...]
}
```

## Rules

| Rule | Description | Enforcement |
|------|-------------|-------------|
| REPTH-001 | Every test run generates a report (no silent executions) | Blocking |
| REPTH-002 | Reports include timestamp, duration, pass/fail counts per suite | Blocking |
| REPTH-003 | Coverage numbers included per module (unit, integration, branch) | Blocking |
| REPTH-004 | Failed tests include failure reason and diagnostic context | Blocking |
| REPTH-005 | Reports are machine-parseable (JSON) AND human-readable (markdown summary) | Blocking |
| REPTH-006 | Consolidated report aggregates all harness results into single view | Blocking |
| REPTH-007 | Release recommendation (GO/NO-GO) auto-generated from blocking rule results | Blocking |
| REPTH-008 | Historical trend tracked (pass rate over time, stored per git SHA) | Warning |
| REPTH-009 | Flaky test detection (test that passes/fails intermittently flagged) | Warning |
| REPTH-010 | Report retention: 90 days minimum for all environments | Warning |
| REPTH-011 | Reports linked to git commit SHA (traceability to source) | Blocking |
| REPTH-012 | Defect density metrics tracked (failures per module per sprint) | Warning |
| REPTH-013 | Performance regression detection (compare p95 against baseline) | Warning |
| REPTH-014 | Security finding summary included (CVE count by severity) | Blocking |
| REPTH-015 | Report format consistent across all harnesses (shared schema) | Blocking |
| REPTH-016 | Approval signature required on consolidated release report | Blocking |
| REPTH-017 | Reports accessible via CI/CD artifact storage (downloadable) | Blocking |
| REPTH-018 | Dashboard visualization of key metrics (pass rate, coverage, latency) | Warning |
| REPTH-019 | Notification on quality gate failure (Slack/email/webhook) | Warning |
| REPTH-020 | Report generation must not add >30 seconds to pipeline execution | Warning |

## Consolidated Release Report Structure

```
┌─────────────────────────────────────────────────────────┐
│              CONSOLIDATED RELEASE REPORT                  │
├─────────────────────────────────────────────────────────┤
│ Release: v1.2.3                                          │
│ Git SHA: abc1234                                         │
│ Timestamp: 2025-01-15T10:30:00Z                         │
│ Recommendation: GO ✅ / NO-GO ❌                         │
├─────────────────────────────────────────────────────────┤
│ HARNESS SUMMARY                                          │
│ ┌──────────────────┬────────┬────────┬─────────────┐    │
│ │ Harness          │ Pass   │ Fail   │ Status      │    │
│ ├──────────────────┼────────┼────────┼─────────────┤    │
│ │ Agent            │ 45/45  │ 0      │ ✅ PASS     │    │
│ │ MCP              │ 38/40  │ 2      │ ❌ FAIL     │    │
│ │ Memory           │ 30/30  │ 0      │ ✅ PASS     │    │
│ │ Observability    │ 20/20  │ 0      │ ✅ PASS     │    │
│ │ CI/CD            │ 15/15  │ 0      │ ✅ PASS     │    │
│ │ Validation       │ 25/25  │ 0      │ ✅ PASS     │    │
│ └──────────────────┴────────┴────────┴─────────────┘    │
├─────────────────────────────────────────────────────────┤
│ BLOCKING FAILURES                                        │
│ - MCPTH-015: Schema validation not rejecting extras      │
│ - MCPTH-020: Contract test drift detected                │
├─────────────────────────────────────────────────────────┤
│ APPROVAL: __________ Date: __________                    │
└─────────────────────────────────────────────────────────┘
```

## Quality Gates

| Gate | Criteria | Enforcement |
|------|----------|-------------|
| **Completeness Gate** | All harnesses generated reports (no missing) | Blocking |
| **Format Gate** | All reports pass schema validation | Blocking |
| **Traceability Gate** | All reports linked to git SHA | Blocking |
| **Retention Gate** | Reports stored in artifact storage | Blocking |
| **Timeliness Gate** | Report generation < 30s overhead | Warning |

## Reporting Requirements

- Consolidated report MUST be generated automatically after all harness tests complete
- Individual harness reports MUST be available as separate downloadable artifacts
- GO/NO-GO recommendation MUST be based solely on blocking rule results
- Any single blocking failure MUST result in NO-GO recommendation
- Historical data MUST be queryable for trend analysis (API or database)
- Flaky tests MUST be flagged if they alternate pass/fail in last 5 runs

## Failure Handling

| Failure Type | Response | Escalation |
|--------------|----------|------------|
| Report generation failure | Pipeline warns, manual report required | DevOps team investigates |
| Missing harness report | NO-GO recommendation (incomplete data) | Harness owner notified |
| Flaky test detected | Quarantine test, Warning in report | Must be fixed within 5 days |
| Performance regression | Highlighted in report, Warning | Performance team review |
| Security finding | Block release, detailed CVE list in report | Security team review |

## Dashboard Metrics

| Metric | Source | Visualization |
|--------|--------|---------------|
| Overall pass rate | All harnesses | Line chart (trend over time) |
| Coverage by module | Unit/Integration reports | Stacked bar chart |
| Defect density | Failure reports | Heatmap by module |
| Pipeline duration | CI/CD harness | Line chart with budget line |
| Security findings | Security scan | Severity breakdown pie chart |
| Flaky test count | Historical data | Counter with trend indicator |

---

*Last Updated: 2025*
*Version: 1.0.0*
*Owner: AIDLC Platform Engineering*
