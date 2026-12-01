# Test Harness — Opt-In

**Extension**: Test Harness Specification Pack

**Enforcement**: MANDATORY — testing rules always apply. This opt-in configures depth, coverage targets, and which harnesses are active.

---

## Opt-In Questions

### Question TH-01: Test Harness Scope

```markdown
## Question: Test Harness Scope
Which test harnesses should be active for this project?

A) Full — all 7 harnesses active (Agent + MCP + Memory + Observability + CI/CD + Validation + Reporting)
B) Core — Agent + MCP + CI/CD + Reporting only (standard for most projects)
C) Minimal — CI/CD + Reporting only (prototype, early-stage MVP)
D) Custom — select specific harnesses (list which: Agent, MCP, Memory, Observability, CI/CD, Validation, Reporting)

[Answer]:
```

---

### Question TH-02: Enforcement Level

```markdown
## Question: Test Enforcement Level
How strictly should test rules be enforced?

A) Strict — all rules are Blocking (cannot release until every rule passes)
B) Standard — Critical/High rules are Blocking, Medium/Low are Warning (production-ready default)
C) Relaxed — only Critical rules are Blocking, everything else is Warning (prototype/MVP)

[Answer]:
```

---

### Question TH-03: Coverage Targets

```markdown
## Question: Coverage Targets
What test coverage thresholds should be enforced?

A) Enterprise — Unit ≥90%, Integration ≥75%, Contract 100%, Branch ≥85%
B) Standard — Unit ≥80%, Integration ≥60%, Contract 100%, Branch ≥70%
C) Minimum — Unit ≥60%, Integration ≥40%, Contract 100%
D) Custom — specify your own thresholds

[Answer]:
```

---

### Question TH-04: Performance Testing

```markdown
## Question: Performance Testing
What performance validation does this project need?

A) Full load testing — latency SLAs, throughput targets, stress testing before release
B) Basic benchmarks — p95 latency tracked, no formal load test required
C) None — no performance testing at this stage

[Answer]:
```

---

### Question TH-05: Security Testing

```markdown
## Question: Security Testing Depth
What security testing level is required?

A) Full — vulnerability scan + secret detection + SBOM + license compliance + DAST
B) Standard — vulnerability scan (Trivy) + secret detection (TruffleHog) + SBOM
C) Basic — vulnerability scan only (Trivy, block HIGH/CRITICAL)
D) None — no security scanning at this stage

[Answer]:
```

---

## Harness Activation Matrix

Based on TH-01 answer, these harnesses are loaded:

| Harness | Full (A) | Core (B) | Minimal (C) |
|---------|:---:|:---:|:---:|
| Agent Harness (AGTH-001 to 020) | ✓ | ✓ | |
| MCP Harness (MCPTH-001 to 020) | ✓ | ✓ | |
| Memory Harness (MEMTH-001 to 020) | ✓ | | |
| Observability Harness (OBSTH-001 to 020) | ✓ | | |
| CI/CD Harness (CICDTH-001 to 020) | ✓ | ✓ | ✓ |
| Validation Harness (VALTH-001 to 020) | ✓ | | |
| Reporting Harness (REPTH-001 to 020) | ✓ | ✓ | ✓ |

---

## Enforcement Mapping (TH-02)

| Enforcement Answer | Blocking Rules | Warning Rules | Informational |
|---|---|---|---|
| A (Strict) | ALL rules in active harnesses | None | None |
| B (Standard) | Rules marked Blocking in harness files | Rules marked Warning | Rules marked Informational |
| C (Relaxed) | Only Critical severity rules | High + Medium = Warning | Low = Informational |

---

## Coverage Thresholds (TH-03)

| Metric | Enterprise (A) | Standard (B) | Minimum (C) |
|--------|:-:|:-:|:-:|
| Unit Test Coverage | ≥ 90% | ≥ 80% | ≥ 60% |
| Integration Coverage | ≥ 75% | ≥ 60% | ≥ 40% |
| Contract Coverage | 100% | 100% | 100% |
| Branch Coverage | ≥ 85% | ≥ 70% | — |

---

## What Gets Generated

Based on answers, the AI generates:

### Test infrastructure (always generated):
- Test directory structure per container (`src/agents/tests/`, `src/mcp/tests/`, `src/ui/tests/`)
- Test configuration files (pytest.ini, jest.config.js, .coveragerc)
- CI/CD pipeline test stages (from active harnesses)

### Per active harness:
| Harness | Generates |
|---------|-----------|
| Agent | `tests/unit/`, `tests/integration/`, mock LLM/MCP fixtures, behavioral test templates |
| MCP | `tests/tools/`, schema validation tests, contract test stubs |
| Memory | `tests/memory/`, session isolation tests, TTL validation |
| Observability | Log format validation script, correlation ID assertion helpers |
| CI/CD | Pipeline stages: lint → test → scan → build → deploy with gates |
| Validation | Config validation tests, K8s manifest dry-run, schema diff checks |
| Reporting | Report generation in CI, JSON report schema, consolidated report template |

---

## How This Connects

```
core-workflow.md
    │
    ├── Build & Test stage (construction)
    │       → Loads test-harness.opt-in.md
    │       → Asks TH-01 to TH-05
    │       → Activates selected harnesses
    │       → Enforces rules during code generation + build
    │
    └── After all code gen completes:
        → test-harness/steering/master-test-harness.md governs release decision
        → Consolidated report determines GO/NO-GO
```

---

## Rules Always Active (Regardless of Scope)

These master rules from `steering/master-test-harness.md` always apply:

| Rule | Name | Why |
|------|------|-----|
| TH-001 | Unit test coverage minimum | Every project needs tests |
| TH-008 | Audit trail | Test runs must be logged |
| TH-009 | PII protection | Test data must be safe |
| TH-016 | Release approval | Cannot bypass quality gate |
| TH-017 | Regression tests on every PR | Prevent re-introducing bugs |
