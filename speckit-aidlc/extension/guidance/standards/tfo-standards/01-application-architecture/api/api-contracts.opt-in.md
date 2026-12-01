# API Versioning & Contracts — Opt-In

**Extension**: API Versioning & Contracts

**Enforcement**: MANDATORY for production. Can be simplified for prototypes.

## Opt-In Prompt

```markdown
## Question: API Contract Management
How should API contracts between containers be managed?

A) Full — OpenAPI spec + tool schemas + breaking change detection in CI (production)
B) Docs only — maintain OpenAPI/tool schemas as documentation (no CI enforcement)
C) Skip — no formal contract management (early prototype only)

[Answer]:
```

## Rules Enforced

| Rule | Full | Docs Only | Skip |
|------|:---:|:---:|:---:|
| API-01 (OpenAPI spec for Agent) | ✓ | ✓ | ✗ |
| API-02 (MCP tool schema registry) | ✓ | ✓ | ✗ |
| API-03 (Versioning strategy) | ✓ | ✓ | ✗ |
| API-04 (Breaking change detection in CI) | ✓ | ✗ | ✗ |
| API-05 (Contract testing) | ✓ | ✗ | ✗ |
| API-06 (API Gateway routing) | ✓ | ✗ | ✗ |
| API-07 (Deprecation policy) | ✓ | ✓ | ✗ |
| API-08 (RESTful resource naming) | ✓ | ✓ | ✗ |
| API-09 (Error response schema) | ✓ | ✓ | ✗ |
| API-10 (Payload validation & size limits) | ✓ | ✓ | ✗ |
| API-11 (Pagination response standard) | ✓ | ✓ | ✗ |
| API-12 (Health check contract) | ✓ | ✓ | ✗ |
| API-13 (CORS policy) | ✓ | ✗ | ✗ |
| API-14 (Auth enforcement contract) | ✓ | ✓ | ✗ |
| API-15 (Bulk/batch endpoint design) | ✓ | ✓ | ✗ |
