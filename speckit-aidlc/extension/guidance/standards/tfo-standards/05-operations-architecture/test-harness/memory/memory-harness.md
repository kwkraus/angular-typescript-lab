# Memory Test Harness Specification

## Purpose

Validate the runtime memory layer including session memory operations, context retrieval, persistence mechanisms, expiry policies, search functionality, and session isolation. This harness ensures that the memory subsystem provides reliable, isolated, and performant state management for agent interactions.

## Reference

Part of [Master Test Harness](../steering/master-test-harness.md)

## Coverage Areas

| Area | Description |
|------|-------------|
| **Session Memory** | Per-session state stored, retrieved, and cleared correctly |
| **Context Retrieval** | ContextBuilder loads relevant history before LLM invocation |
| **Persistence** | Data persists across container restarts (backed by durable store) |
| **Expiry/TTL** | Cached entries and sessions expire per configured retention policy |
| **Search** | Memory search returns relevant results (keyword or semantic) |
| **Isolation** | Session A data is never visible to Session B |

## Test Categories

| Category | Scope | Execution Frequency |
|----------|-------|-------------------|
| **Unit** | Memory models, serialization, TTL logic | Every commit |
| **Integration** | Memory ↔ Backend store, Memory ↔ Agent | Every PR |
| **Performance** | Large history handling, concurrent access | Pre-release |
| **Security** | Isolation validation, PII leak prevention | Every PR |

## Test Scenarios

| Scenario | Category | Priority | Pass Criteria |
|----------|----------|----------|---------------|
| Save then load returns same data | Unit | P0 | Data integrity maintained |
| Session A cannot read Session B data | Security | P0 | Unauthorized access returns empty/error |
| Context loaded before LLM call | Integration | P0 | ContextBuilder includes history in prompt |
| Expired entries cleaned up | Unit | P1 | TTL-expired data not returned |
| Large history (>100 turns) | Performance | P1 | Response time < 500ms p95 |
| Concurrent writes to same session | Performance | P1 | No race conditions, last-write-wins or merge |
| Memory clear removes all session data | Unit | P0 | Subsequent read returns empty |
| Backend swap (file→Redis→Postgres) | Integration | P1 | Same test suite passes on all backends |
| Vector search returns relevant results | Integration | P2 | Top-3 results semantically match query |
| Workflow checkpoint restore | Integration | P1 | State fully restored from checkpoint |

## Rules

| Rule | Description | Enforcement |
|------|-------------|-------------|
| MEMTH-001 | Session isolation: Session A cannot access Session B data | Blocking |
| MEMTH-002 | Memory consistency: save then load returns identical data | Blocking |
| MEMTH-003 | Context loading: ContextBuilder includes history before LLM invocation | Blocking |
| MEMTH-004 | Retention policy: expired entries are cleaned per configured TTL | Blocking |
| MEMTH-005 | Backend swappable: same test suite passes on file/Redis/Postgres backends | Warning |
| MEMTH-006 | TTL enforcement: cached entries expire at configured time (±1s tolerance) | Blocking |
| MEMTH-007 | Concurrent access: no race conditions on simultaneous read/write | Blocking |
| MEMTH-008 | Memory search returns relevant results for given query | Blocking |
| MEMTH-009 | UserContext persists across turns within a session | Blocking |
| MEMTH-010 | WorkflowState checkpoints are restorable to exact prior state | Blocking |
| MEMTH-011 | Memory audit logs generated for all write operations | Warning |
| MEMTH-012 | No direct DB access from agent (validated via import/dependency checks) | Blocking |
| MEMTH-013 | Memory clear actually removes all session data (verified by subsequent read) | Blocking |
| MEMTH-014 | Large history (>100 turns) doesn't degrade performance beyond threshold | Warning |
| MEMTH-015 | Memory models serialize/deserialize correctly (round-trip validation) | Blocking |
| MEMTH-016 | Vector search returns semantically relevant results (if vector store enabled) | Warning |
| MEMTH-017 | Hybrid store routes correctly (hot=Redis, cold=Postgres) | Warning |
| MEMTH-018 | Session creation logged with timestamp and session ID | Warning |
| MEMTH-019 | Session expiry triggers cleanup of all associated data | Blocking |
| MEMTH-020 | Memory operations don't leak PII in logs (masked or excluded) | Blocking |

## Quality Gates

| Gate | Criteria | Enforcement |
|------|----------|-------------|
| **Isolation Gate** | All session isolation tests pass | Blocking |
| **Consistency Gate** | All read-after-write consistency tests pass | Blocking |
| **Performance Gate** | Large history tests within threshold (< 500ms p95) | Warning |
| **Security Gate** | No PII leakage in logs, isolation verified | Blocking |
| **Integration Gate** | ContextBuilder correctly assembles memory for LLM | Blocking |

## Reporting Requirements

- Every memory test run MUST generate a structured JSON report
- Report MUST include: session operations tested, pass/fail counts, latency percentiles
- Failed tests MUST include: operation type, input data (sanitized), expected vs actual result
- Performance metrics MUST include: p50/p95/p99 latency for read/write/search operations
- Reports linked to git commit SHA and stored as CI/CD artifacts

## Failure Handling

| Failure Type | Response | Escalation |
|--------------|----------|------------|
| Isolation violation | Block release immediately | Security team notified |
| Consistency failure | Block PR merge | Developer investigates race condition |
| Performance degradation | Warning on PR, Block on release | Performance review required |
| PII leakage in logs | Block release immediately | Security incident process triggered |
| Backend compatibility failure | Warning | Track as tech debt, fix before next backend migration |

## Test Data Requirements

- All test data MUST be synthetic (no production PII)
- Test sessions MUST use unique, isolated namespaces per test run
- Memory backends MUST be reset between test suites
- Large history test data MUST be auto-generated (deterministic seed)

---

*Last Updated: 2025*
*Version: 1.0.0*
*Owner: AIDLC Platform Engineering*
