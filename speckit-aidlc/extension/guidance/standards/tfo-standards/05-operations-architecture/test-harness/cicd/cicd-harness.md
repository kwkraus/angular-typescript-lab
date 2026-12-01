# CI/CD Test Harness Specification

## Purpose

Validate deployment readiness across the entire CI/CD pipeline including build validation, test execution, security scanning, quality gates, environment promotion, and release governance. This harness ensures that only validated, secure, and properly-tested artifacts reach production.

## Reference

Part of [Master Test Harness](../steering/master-test-harness.md)

## Coverage Areas

| Area | Description |
|------|-------------|
| **Build Validation** | Source compiles, dependencies resolve, artifacts generated |
| **Test Execution** | All test suites run and pass within time budget |
| **Security Scanning** | Vulnerability scan, secret detection, SBOM generation |
| **Quality Gates** | Coverage thresholds, lint rules, contract compliance |
| **Release Gates** | Approval workflows, promotion rules, rollback readiness |

## Test Categories

| Category | Scope | Execution Frequency |
|----------|-------|-------------------|
| **Pipeline** | Pipeline configuration validation | Every pipeline change |
| **Security** | Image scanning, secret detection | Every build |
| **Promotion** | Environment promotion rules | Every deployment |
| **Governance** | Approval workflows, audit trails | Every release |

## Test Scenarios

| Scenario | Category | Priority | Pass Criteria |
|----------|----------|----------|---------------|
| Build succeeds before tests run | Pipeline | P0 | Compilation completes without errors |
| All unit tests pass | Pipeline | P0 | Zero test failures, coverage ≥80% |
| Security scan clean | Security | P0 | No HIGH/CRITICAL CVEs in image |
| No hardcoded secrets | Security | P0 | TruffleHog scan returns zero findings |
| Dockerfile lint passes | Pipeline | P1 | Hadolint reports zero errors |
| Image tagged with git SHA | Pipeline | P0 | Image tag matches current commit SHA |
| Environment promotion enforced | Promotion | P0 | Cannot deploy to prod without staging success |
| Manual approval for production | Governance | P0 | Deployment blocked until approver signs off |
| Smoke test after dev deploy | Pipeline | P0 | Critical endpoints respond after deployment |
| Deploy order enforced | Promotion | P1 | MCP deploys before Agent, Agent before UI |

## Rules

| Rule | Description | Enforcement |
|------|-------------|-------------|
| CICDTH-001 | Build must succeed before tests run (fail-fast on compilation error) | Blocking |
| CICDTH-002 | All unit tests must pass with coverage ≥ threshold | Blocking |
| CICDTH-003 | All contract tests must pass (agent ↔ MCP schema agreement) | Blocking |
| CICDTH-004 | Security scan (Trivy) must pass — no HIGH/CRITICAL vulnerabilities | Blocking |
| CICDTH-005 | Dockerfile lint (Hadolint) must pass with zero errors | Blocking |
| CICDTH-006 | No :latest base images — all base images must use pinned digest or version | Blocking |
| CICDTH-007 | No hardcoded secrets in codebase (TruffleHog scan returns zero findings) | Blocking |
| CICDTH-008 | Image tagged with git SHA (not latest, not arbitrary string) | Blocking |
| CICDTH-009 | Environment promotion order enforced (dev → staging → prod) | Blocking |
| CICDTH-010 | Manual approval required for production deployment | Blocking |
| CICDTH-011 | Rollout health check after deploy (readiness probe passes within 60s) | Blocking |
| CICDTH-012 | Smoke test after dev deployment (critical endpoints respond 200) | Blocking |
| CICDTH-013 | Deploy order enforced (MCP → Agent → UI) — dependencies first | Blocking |
| CICDTH-014 | Pipeline secrets not exposed in logs (masked in CI output) | Blocking |
| CICDTH-015 | SBOM generated for all production images (CycloneDX or SPDX format) | Warning |
| CICDTH-016 | Test coverage meets threshold (unit ≥80%, integration ≥60%) | Blocking |
| CICDTH-017 | All harness validations pass before release gate opens | Blocking |
| CICDTH-018 | Release notes generated (changelog from commits since last release) | Warning |
| CICDTH-019 | Rollback tested and documented (procedure verified in staging) | Warning |
| CICDTH-020 | Pipeline execution time within budget (< 15 minutes for PR, < 30 for release) | Warning |

## Quality Gates

| Gate | Stage | Criteria | Enforcement |
|------|-------|----------|-------------|
| **Build Gate** | Build | Compilation succeeds, linting passes | Blocking |
| **Test Gate** | Test | All tests pass, coverage meets threshold | Blocking |
| **Security Gate** | Scan | No HIGH/CRITICAL CVEs, no secrets, SBOM generated | Blocking |
| **Contract Gate** | Validate | Cross-service contracts verified | Blocking |
| **Promotion Gate** | Deploy | Previous environment validated successfully | Blocking |
| **Approval Gate** | Release | Manual sign-off from designated approver | Blocking |
| **Health Gate** | Post-Deploy | Readiness probes pass, smoke tests succeed | Blocking |

## Pipeline Stages

```
┌─────────┐   ┌──────────┐   ┌──────────┐   ┌─────────────┐   ┌──────────┐
│  Build  │──▶│   Test   │──▶│   Scan   │──▶│   Deploy    │──▶│  Verify  │
│         │   │          │   │          │   │  (dev/stg)  │   │          │
└─────────┘   └──────────┘   └──────────┘   └─────────────┘   └──────────┘
                                                                      │
                                                                      ▼
                                              ┌─────────────┐   ┌──────────┐
                                              │  Approve    │──▶│  Release  │
                                              │  (manual)   │   │  (prod)  │
                                              └─────────────┘   └──────────┘
```

## Reporting Requirements

- Every pipeline run MUST generate a structured execution report
- Report MUST include: stage timings, pass/fail per gate, security findings summary
- Failed stages MUST include: error output, failing test names, remediation hints
- Security scan reports MUST list all findings with severity and CVE IDs
- SBOM MUST be attached as pipeline artifact for production builds
- Reports linked to git commit SHA and accessible via CI/CD UI

## Failure Handling

| Failure Type | Response | Escalation |
|--------------|----------|------------|
| Build failure | Block pipeline, notify developer | Auto-comment on PR |
| Test failure | Block pipeline, show failing tests | Developer fixes required |
| Security finding (HIGH/CRITICAL) | Block pipeline | Security team review |
| Secret detected | Block pipeline immediately | Security incident process |
| Promotion rule violation | Block deployment | Release manager notified |
| Pipeline timeout | Cancel run, Warning | DevOps investigates |
| Smoke test failure | Rollback dev deployment | On-call team notified |

## Environment Promotion Rules

| From | To | Requirements |
|------|----|-------------|
| Build | Dev | Build gate + Test gate + Security gate pass |
| Dev | Staging | Smoke tests pass in dev + Contract tests pass |
| Staging | Production | All harness validations pass + Manual approval |

---

*Last Updated: 2025*
*Version: 1.0.0*
*Owner: AIDLC Platform Engineering*
