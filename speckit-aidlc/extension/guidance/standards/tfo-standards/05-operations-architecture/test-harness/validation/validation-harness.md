# Validation Test Harness Specification

## Purpose

Provide a common validation framework for configuration, contract, schema, and dependency validation across all AIDLC platform components. This harness ensures that deployments are structurally sound, contracts are consistent, and infrastructure configurations are valid before any code reaches a running environment.

## Reference

Part of [Master Test Harness](../steering/master-test-harness.md)

## Coverage Areas

| Area | Description |
|------|-------------|
| **Configuration Validation** | All required config values present and correctly formatted at startup |
| **Contract Validation** | Cross-service API contracts consistent (OpenAPI, JSON Schema) |
| **Schema Validation** | Tool schemas, message formats, and data models validated |
| **Dependency Validation** | All dependencies pinned, resolvable, and free of known vulnerabilities |

## Test Categories

| Category | Scope | Execution Frequency |
|----------|-------|-------------------|
| **Static** | Config files, manifests, schemas (no runtime needed) | Every commit |
| **Contract** | Cross-service schema agreement | Every PR |
| **Infrastructure** | K8s manifests, network policies, resource limits | Every PR |
| **Runtime** | Startup validation, health probes, DNS resolution | Every deployment |

## Test Scenarios

| Scenario | Category | Priority | Pass Criteria |
|----------|----------|----------|---------------|
| Config validation at startup | Runtime | P0 | App fails fast with clear error if config missing |
| OpenAPI spec matches implementation | Contract | P0 | No drift between spec and actual endpoints |
| Tool schemas match actual behavior | Contract | P0 | Schema-declared inputs/outputs match reality |
| K8s manifests valid (dry-run) | Infrastructure | P0 | kubectl apply --dry-run succeeds |
| All env vars documented | Static | P1 | Every env var used in code has documentation |
| Required secrets present | Runtime | P0 | Existence check passes (not value check) |
| Dependency versions pinned | Static | P0 | No floating versions (^, ~, latest) |
| Cross-container contracts consistent | Contract | P0 | Agent expects what MCP provides (and vice versa) |
| No circular dependencies | Static | P1 | Dependency graph is acyclic |
| API versioning enforced | Contract | P1 | All endpoints include version prefix |
| Breaking changes detected | Contract | P0 | Schema diff flags incompatible changes |
| Resource limits defined | Infrastructure | P0 | All deployments have CPU/memory limits |
| Health probes configured | Infrastructure | P0 | Liveness and readiness probes present |
| NetworkPolicy matches communication paths | Infrastructure | P1 | Only declared paths allowed |

## Rules

| Rule | Description | Enforcement |
|------|-------------|-------------|
| VALTH-001 | Config validation at startup — app must fail fast with clear error if required config missing | Blocking |
| VALTH-002 | OpenAPI spec matches implementation — no endpoint drift allowed | Blocking |
| VALTH-003 | Tool schemas match actual tool behavior — input/output validated | Blocking |
| VALTH-004 | K8s manifests valid (kubectl apply --dry-run=server must succeed) | Blocking |
| VALTH-005 | Environment variables all documented in env.md or README | Warning |
| VALTH-006 | Required secrets present (existence check, not value validation) | Blocking |
| VALTH-007 | Dependency versions pinned (no ^, ~, latest, or * ranges) | Blocking |
| VALTH-008 | Cross-container contracts consistent (shared schema validates both sides) | Blocking |
| VALTH-009 | No circular dependencies in service dependency graph | Warning |
| VALTH-010 | API versioning enforced (all endpoints include /v1/, /v2/ prefix) | Warning |
| VALTH-011 | Breaking changes detected via schema diff (flagged before merge) | Blocking |
| VALTH-012 | Resource limits defined in all K8s deployments (CPU and memory) | Blocking |
| VALTH-013 | Health probes configured correctly (liveness + readiness, correct paths) | Blocking |
| VALTH-014 | NetworkPolicy matches declared communication paths (no extra egress) | Warning |
| VALTH-015 | ConfigMap values match expected format (validated against schema) | Warning |
| VALTH-016 | Docker images scannable (not distroless that blocks vulnerability scanning) | Warning |
| VALTH-017 | Ingress rules valid (hostnames resolve, TLS configured) | Blocking |
| VALTH-018 | TLS certificates valid (not expired, correct SAN entries) | Blocking |
| VALTH-019 | DNS resolution for all declared service names succeeds | Blocking |
| VALTH-020 | Secrets template has no real values (only placeholders or references) | Blocking |

## Quality Gates

| Gate | Criteria | Enforcement |
|------|----------|-------------|
| **Config Gate** | All startup config validated, fail-fast tested | Blocking |
| **Contract Gate** | OpenAPI/schema agreement between all services | Blocking |
| **Infrastructure Gate** | K8s manifests valid, resources/probes configured | Blocking |
| **Security Gate** | TLS valid, secrets templated, no hardcoded values | Blocking |
| **Dependency Gate** | All versions pinned, no circular deps, no CVEs | Blocking |

## Reporting Requirements

- Every validation run MUST generate a structured JSON report
- Report MUST include: checks performed, pass/fail per rule, specific violations
- Failed checks MUST include: file path, line number (if applicable), expected vs actual
- Contract drift MUST include: diff between expected and actual schema
- Infrastructure validation MUST list all resources checked and their status
- Reports linked to git commit SHA and stored as CI/CD artifacts

## Failure Handling

| Failure Type | Response | Escalation |
|--------------|----------|------------|
| Config missing at startup | Block deployment | Developer adds missing config |
| Contract drift | Block PR merge | Teams coordinate schema update |
| K8s manifest invalid | Block deployment | Developer fixes manifest |
| TLS certificate expired | Block deployment | Platform team renews certificate |
| Breaking change detected | Block PR merge | Architecture review required |
| Circular dependency | Warning | Tech debt ticket created |

## Validation Tools

| Check | Tool | Configuration |
|-------|------|---------------|
| K8s manifest validation | kubectl --dry-run=server | Cluster access required |
| OpenAPI validation | openapi-diff, spectral | Rulesets in .spectral.yml |
| Schema validation | ajv-cli | JSON Schema Draft 7+ |
| Dependency check | npm audit, pip-audit | CVSS threshold configured |
| Dockerfile lint | Hadolint | .hadolint.yaml config |
| Secret scanning | TruffleHog | Custom regex patterns |
| TLS validation | openssl s_client | Certificate chain verified |

---

*Last Updated: 2025*
*Version: 1.0.0*
*Owner: AIDLC Platform Engineering*
