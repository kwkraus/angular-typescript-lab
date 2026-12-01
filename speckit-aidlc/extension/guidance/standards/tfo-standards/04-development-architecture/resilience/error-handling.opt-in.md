# Error Handling & Resilience — Opt-In

**Extension**: Error Handling & Resilience

**Enforcement**: MANDATORY for production deployments. Can be partial for prototypes/MVPs.

## Opt-In Prompt

```markdown
## Question: Resilience Level
What level of error handling and resilience does this project need?

A) Full — retry logic, circuit breakers, graceful degradation, structured errors, idempotency, and recovery objectives (production)
B) Standard — retry logic, structured errors, and graceful degradation (internal services, non-critical production)
C) Basic — structured error formats and timeouts only (MVP/prototype)

[Answer]:
```

## Rules Enforced

| Rule | Full | Standard | Basic |
|------|:---:|:---:|:---:|
| RESILIENCE-01 (Retry with backoff) | ✓ | ✓ | Timeout only |
| RESILIENCE-02 (Structured error responses) | ✓ | ✓ | ✓ |
| RESILIENCE-03 (Circuit breaker) | ✓ | ✗ | ✗ |
| RESILIENCE-04 (Graceful degradation) | ✓ | ✓ | ✗ |
| RESILIENCE-05 (BIA & recovery objectives) | ✓ | ✗ | ✗ |
| RESILIENCE-06 (Idempotency) | ✓ | ✓ | ✗ |
