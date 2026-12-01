# API Design Standards Extension

## Opt-In Prompt

Would you like to enable **API Design Standards** for this project?

This extension enforces practitioner-level REST API design rules including:
- RESTful resource naming conventions (nouns, plural, kebab-case, max 2-level nesting)
- HTTP method semantics and idempotency
- Standard HTTP status codes with specific usage guidance
- RFC 7807 ProblemDetails error response format
- Request/Response DTO standards (typed IDs, ISO 8601 dates, decimal for money)
- Pagination envelope standard (offset-based and cursor-based)
- Contract-first development process
- Integration patterns (sync with retry/circuit-breaker, async with messaging, async job pattern)
- API-specific security (anti-enumeration, Content-Type validation, path sanitisation)
- API design review checklist (12 items)
- Detailed breaking vs non-breaking change classification with deprecation policy

**Enable if**: Your project exposes REST API endpoints and you want consistent, standards-compliant API design enforced during design and code generation stages.

**Skip if**: Your project has no API surface, or you rely on a different API design standard already documented elsewhere.

---

**Options**:
- **A)** Yes — Enable API Design Standards
- **B)** No — Skip this extension
