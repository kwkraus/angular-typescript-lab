# Test Harness Architecture — Standalone Execution Model

## Principle

The test harness is a **SEPARATE project** from the application code. It runs AFTER the dev team creates code, validating it from outside. It is never embedded inside `src/agents/`, `src/mcp/`, or `src/ui/`.

```
┌────────────────────────────────┐     ┌─────────────────────────────────┐
│  APPLICATION CODE              │     │  TEST HARNESS (separate folder) │
│  (created by dev team)         │     │  (runs independently)           │
│                                │     │                                 │
│  specs/{name}/src/             │────▶│  specs/{name}/test-harness/     │
│    ├── agents/                 │     │    ├── unit/                    │
│    ├── mcp/                    │     │    ├── contract/                │
│    └── ui/                     │     │    ├── integration/             │
│                                │     │    ├── security/                │
└────────────────────────────────┘     │    ├── smoke/                   │
                                       │    ├── performance/             │
                                       │    ├── observability/           │
                                       │    ├── memory/                  │
                                       │    ├── reports/                 │
                                       │    └── harness.config.yaml      │
                                       └─────────────────────────────────┘
```

---

## Folder Structure (Per Spec)

```
specs/{spec-name}/
├── src/                              ← APPLICATION CODE (dev team creates this)
│   ├── agents/
│   ├── mcp/
│   └── ui/
│
├── test-harness/                     ← TEST HARNESS (separate, runs independently)
│   ├── harness.config.yaml           ← Master config: what to test, thresholds, targets
│   │
│   ├── unit/                         ← Unit tests (per container)
│   │   ├── agents/
│   │   │   ├── test_orchestrator.py
│   │   │   ├── test_mcp_client.py
│   │   │   ├── test_context_builder.py
│   │   │   └── conftest.py           ← Fixtures, mocks
│   │   ├── mcp/
│   │   │   ├── test_tools.js
│   │   │   ├── test_router.js
│   │   │   ├── test_validation.js
│   │   │   └── jest.config.js
│   │   └── ui/
│   │       └── test_agent_client.py
│   │
│   ├── contract/                     ← Contract tests (cross-container boundaries)
│   │   ├── agent-mcp-contract.py     ← Agent expects what MCP provides
│   │   ├── ui-agent-contract.py      ← UI expects what Agent provides
│   │   ├── schemas/
│   │   │   ├── agent-api.schema.json ← Expected Agent API shape
│   │   │   ├── mcp-tools.schema.json ← Expected MCP tool registry
│   │   │   └── mcp-invoke.schema.json ← Expected invoke request/response
│   │   └── conftest.py
│   │
│   ├── integration/                  ← Integration tests (containers talking to each other)
│   │   ├── test_agent_calls_mcp.py   ← Agent → MCP tool invocation works
│   │   ├── test_ui_calls_agent.py    ← UI → Agent API works
│   │   ├── test_memory_flow.py       ← Memory load → LLM → save cycle
│   │   ├── test_end_to_end.py        ← Full flow: UI → Agent → MCP → response
│   │   ├── docker-compose.test.yml   ← Spins up all 3 containers for integration
│   │   └── conftest.py
│   │
│   ├── security/                     ← Security scanning and validation
│   │   ├── scan-images.sh            ← Trivy scan all 3 container images
│   │   ├── scan-secrets.sh           ← TruffleHog scan codebase
│   │   ├── scan-dependencies.sh      ← pip-audit + npm audit
│   │   ├── validate-dockerfiles.sh   ← Hadolint lint
│   │   ├── check-base-images.sh      ← No :latest, all pinned
│   │   ├── generate-sbom.sh          ← SBOM for each image
│   │   └── security.config.yaml      ← Thresholds, blocklist
│   │
│   ├── smoke/                        ← Smoke tests (run after deployment)
│   │   ├── test_agent_health.py      ← GET /health returns 200
│   │   ├── test_mcp_health.py        ← GET /health returns 200
│   │   ├── test_ui_health.py         ← GET /health returns 200
│   │   ├── test_mcp_tools_list.py    ← GET /tools returns tool catalog
│   │   ├── test_agent_basic_flow.py  ← POST /invoke with simple request works
│   │   └── smoke.config.yaml         ← Endpoint URLs, timeouts
│   │
│   ├── performance/                  ← Load and performance tests
│   │   ├── load_agent.js             ← k6 load test against agent
│   │   ├── load_mcp.js              ← k6 load test against MCP
│   │   ├── benchmark_memory.py       ← Memory read/write latency
│   │   ├── sla_validation.py         ← Compare p95/p99 against SLA
│   │   └── performance.config.yaml   ← SLA targets, duration, concurrency
│   │
│   ├── observability/                ← Observability validation
│   │   ├── validate_log_format.py    ← All logs are structured JSON
│   │   ├── validate_correlation.py   ← Correlation ID flows through chain
│   │   ├── validate_metrics.py       ← /metrics endpoint returns Prometheus format
│   │   ├── validate_no_secrets.sh    ← Grep logs for secret patterns
│   │   └── observability.config.yaml
│   │
│   ├── memory/                       ← Memory-specific tests
│   │   ├── test_session_isolation.py ← Session A can't see Session B
│   │   ├── test_ttl_expiry.py        ← Expired entries cleaned
│   │   ├── test_context_builder.py   ← History loaded before LLM
│   │   ├── test_backend_swap.py      ← Same tests pass on file/redis
│   │   └── memory.config.yaml
│   │
│   ├── reports/                      ← Report generation
│   │   ├── generate_report.py        ← Aggregates all harness results
│   │   ├── templates/
│   │   │   ├── unit_report.md.j2
│   │   │   ├── contract_report.md.j2
│   │   │   ├── security_report.md.j2
│   │   │   └── consolidated_report.md.j2
│   │   ├── output/                   ← Generated reports land here
│   │   └── reporting.config.yaml
│   │
│   ├── Makefile                      ← Run any harness with `make` commands
│   ├── requirements.txt              ← Python deps for harness (pytest, httpx, etc.)
│   ├── package.json                  ← Node deps for harness (jest, k6, etc.)
│   └── README.md                     ← How to run the harness
```

---

## How It Runs (Execution Model)

```
Dev team finishes code → pushes to git
                              │
                              ▼
              ┌───────────────────────────────────┐
              │        CI/CD PIPELINE              │
              │                                   │
              │  Stage 1: UNIT HARNESS            │
              │    cd test-harness/unit            │
              │    pytest agents/ mcp/ ui/         │
              │                                   │
              │  Stage 2: CONTRACT HARNESS        │
              │    cd test-harness/contract        │
              │    pytest agent-mcp-contract.py    │
              │                                   │
              │  Stage 3: SECURITY HARNESS        │
              │    cd test-harness/security        │
              │    ./scan-images.sh                │
              │    ./scan-secrets.sh               │
              │    ./validate-dockerfiles.sh       │
              │                                   │
              │  Stage 4: BUILD IMAGES            │
              │    docker build ...                │
              │                                   │
              │  Stage 5: INTEGRATION HARNESS     │
              │    cd test-harness/integration     │
              │    docker-compose -f ...test.yml up│
              │    pytest test_end_to_end.py       │
              │                                   │
              │  Stage 6: DEPLOY TO DEV           │
              │    kubectl apply ...               │
              │                                   │
              │  Stage 7: SMOKE HARNESS           │
              │    cd test-harness/smoke           │
              │    pytest test_*_health.py         │
              │                                   │
              │  Stage 8: OBSERVABILITY HARNESS   │
              │    cd test-harness/observability   │
              │    pytest validate_*.py            │
              │                                   │
              │  Stage 9: MEMORY HARNESS          │
              │    cd test-harness/memory          │
              │    pytest test_session_*.py        │
              │                                   │
              │  Stage 10: PERFORMANCE HARNESS    │
              │    cd test-harness/performance     │
              │    k6 run load_agent.js            │
              │                                   │
              │  Stage 11: REPORT HARNESS         │
              │    cd test-harness/reports         │
              │    python generate_report.py       │
              │    → GO / NO-GO decision           │
              │                                   │
              └───────────────────────────────────┘
```

---

## Makefile (Run Locally or in CI)

```makefile
# test-harness/Makefile

.PHONY: all unit contract security integration smoke observability memory performance report

all: unit contract security integration smoke observability memory performance report

unit:
	cd unit/agents && pytest -v --cov
	cd unit/mcp && npx jest --coverage
	cd unit/ui && pytest -v --cov

contract:
	cd contract && pytest -v

security:
	cd security && ./scan-images.sh
	cd security && ./scan-secrets.sh
	cd security && ./validate-dockerfiles.sh
	cd security && ./scan-dependencies.sh

integration:
	cd integration && docker-compose -f docker-compose.test.yml up -d
	cd integration && pytest -v
	cd integration && docker-compose -f docker-compose.test.yml down

smoke:
	cd smoke && pytest -v

observability:
	cd observability && pytest -v

memory:
	cd memory && pytest -v

performance:
	cd performance && k6 run load_agent.js
	cd performance && python sla_validation.py

report:
	cd reports && python generate_report.py

clean:
	cd integration && docker-compose -f docker-compose.test.yml down -v
	rm -rf reports/output/*
```

---

## Key Principle: Harness Is NOT Inside Application Code

| What | Where | Why |
|------|-------|-----|
| Application code | `specs/{name}/src/agents/` | Dev team writes this |
| Unit tests for app logic | `specs/{name}/test-harness/unit/` | Tests live OUTSIDE src/ |
| Contract tests | `specs/{name}/test-harness/contract/` | Validates boundaries between containers |
| Security scans | `specs/{name}/test-harness/security/` | Scans images/code from outside |
| Integration tests | `specs/{name}/test-harness/integration/` | Spins up all containers, tests E2E |
| Smoke tests | `specs/{name}/test-harness/smoke/` | Hits deployed endpoints |
| Performance tests | `specs/{name}/test-harness/performance/` | Load tests against running services |
| Observability tests | `specs/{name}/test-harness/observability/` | Validates log/metric format |
| Memory tests | `specs/{name}/test-harness/memory/` | Tests session isolation, TTL |
| Reports | `specs/{name}/test-harness/reports/` | Aggregates all results → GO/NO-GO |

**The harness NEVER modifies application code. It only reads, calls, scans, and reports.**

---

## MANDATORY: run-harness.py — Single Entry Point Runner

**Rule**: Every plugin's `test-harness/` MUST include a `run-harness.py` file that:
1. Runs ALL test layers in sequence (unit → contract → smoke → security)
2. Collects results from each layer (pass/fail, duration, coverage)
3. Generates a consolidated report in 3 formats:
   - `reports/harness-report.json` — machine-readable (for CI/CD gates)
   - `reports/harness-report.md` — human-readable markdown summary
   - `reports/harness-report.html` — visual HTML dashboard
4. Exits with code 0 (all pass) or 1 (any failure) for CI/CD integration

### Usage

```bash
cd plugins/{plugin-name}/test-harness

# Run ALL layers and generate report
python run-harness.py

# Run specific layers only
python run-harness.py --unit          # Unit tests only
python run-harness.py --contract      # Contract tests only
python run-harness.py --smoke         # Smoke tests only
python run-harness.py --security      # Security scan only

# Regenerate report from last run (no test execution)
python run-harness.py --report-only
```

### Report Format

```json
{
  "plugin": "leave-balance-check",
  "timestamp": "2026-06-18T10:00:00Z",
  "total_duration_s": 45.2,
  "summary": { "total": 5, "passed": 4, "failed": 1, "skipped": 0 },
  "results": [
    { "layer": "unit/agent", "status": "pass", "duration_s": 12.3, "coverage": 82.5 },
    { "layer": "unit/mcp", "status": "pass", "duration_s": 8.1, "coverage": 85.0 },
    { "layer": "contract", "status": "fail", "duration_s": 15.0, "details": "..." },
    { "layer": "smoke", "status": "pass", "duration_s": 5.2 },
    { "layer": "security", "status": "pass", "duration_s": 4.6 }
  ]
}
```

### CI/CD Integration

In the pipeline, the harness runner replaces individual test commands:

```yaml
# Instead of multiple test stages, run the harness once:
- script: |
    cd plugins/leave-balance-check/test-harness
    python run-harness.py
  displayName: "Run Test Harness"

# The JSON report can be parsed for CI gates:
- script: |
    python -c "
    import json, sys
    r = json.load(open('plugins/leave-balance-check/test-harness/reports/harness-report.json'))
    if r['summary']['failed'] > 0: sys.exit(1)
    "
  displayName: "Harness Gate Check"
```

### Generation Rule

When generating `test-harness/` for a new plugin, the AI MUST:
1. Create `run-harness.py` as the FIRST file in `test-harness/`
2. Configure it to discover and run all test layers present in the harness
3. Ensure it produces all 3 report formats (JSON, Markdown, HTML)
4. Ensure exit code reflects pass/fail for CI/CD gates
