# API Performance (Common) — Opt-In

**Extension**: API Performance — Common Rules (All Languages)

## Opt-In Prompt

The following questions are automatically included in the Requirements Analysis clarifying questions when this extension is loaded:

```markdown
## Question: API Performance (Common) Extension
Should cross-cutting API performance rules (PERF-01 to PERF-18) be enforced for this project? This extension applies to all backend API code regardless of language:

- Async programming enforcement (detect blocking calls)
- Redis/distributed cache for stable data (cache-aside with TTL)
- Secret and configuration caching (no per-request fetches)
- Parameterized queries (SQL plan reuse + injection prevention)
- Structured logging (no string concatenation, no payload logging in loops)
- Response compression (Gzip/Brotli middleware)
- No sleep/artificial delays (async signaling instead)
- Pagination for large result sets (server-side enforcement)
- Connection pooling (reuse DB/HTTP pools)
- Optimized timeouts (explicit per-call-type thresholds)
- Avoid returning unnecessary data (DTOs/projections)
- HTTP response caching headers, N+1 query prevention, batch operations
- ORM loading strategy declaration, background task offloading, streaming responses

A) Yes — enforce all PERF rules; High-severity findings are blocking (recommended for any project with backend API endpoints)
B) No — skip all PERF rules (suitable for frontend-only projects, or projects with no API backend)
X) Other (please describe after [Answer]: tag below)

[Answer]: 

## Question: API Rate Limit Tiers
PERF-12 requires application-level rate limiting with limits configurable per endpoint
or endpoint group, but does not fix the numeric limits. How should tiers be set for
this project?

A) Derived from documented tenant / API consumer contracts — record the agreed limits
   in the NFR requirements and treat those as authoritative (recommended where such
   contracts exist)
B) Differentiated by endpoint group and authentication state — values set during
   Application Design and expressed in the rate limiting configuration, with stricter
   limits on authentication endpoints
C) Single flat limit across all endpoints (only appropriate for internal-only APIs
   with uniform traffic patterns)
X) Other (please describe after [Answer]: tag below)

[Answer]: 
```

**Note**: The rate limit tiers question is only asked when the answer to *API Performance (Common) Extension* is A (or an "Other" response that enables the extension). If PERF rules are skipped entirely, PERF-12 does not apply and the tiers question is not applicable.

**Impact**:
- A → PERF-01 to PERF-18 applied during Code Generation and Code Review; High-severity findings block stage completion
- B → All PERF rules marked N/A in the compliance summary
- Tiers A → limits sourced from consumer contracts and recorded in the NFR requirements; PERF-12 verification checks the configuration matches the agreed values
- Tiers B → limits differentiated per endpoint group and authentication state, satisfying both PERF-12 and AUTH-11 where the security/auth extension is also enabled
- Tiers C → a single flat limit narrows PERF-12's per-endpoint-group configurability requirement; this MUST be recorded as a documented deviation with justification

---

## Note on Performance Targets

Performance targets — response time, throughput, concurrent users, latency — are **not** asked here. They are captured during **NFR Requirements** and **NFR Design**, and this extension reads them from those artifacts. See "Performance Targets — Source of Truth" in `api-performance-common.md` for the mapping.

Do not add latency or throughput questions to this opt-in; doing so would duplicate the NFR stage and create two sources of truth.
