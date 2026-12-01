---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "domain-knowledge-baseline", "opt_in": "application-context/domain-knowledge-baseline.opt-in.md", "phases": ["inception", "plan"], "triggers": ["project-specific business rules or domain collateral"]}}
---
# Domain Knowledge — Project Context

> **PURPOSE**: Tell the AI what is unique about YOUR project that TfO standards cannot know.
>
> **RELATIONSHIP TO TFO STANDARDS**: This file does NOT replace or override any TfO standard.
> TfO standards (01–07 architecture domains) define HOW to build. This file defines WHAT you're
> building and the project-specific context that shapes decisions. When generating code, the AI
> applies TfO standards as mandatory constraints and uses this file as contextual input.
>
> **RULE**: Do NOT re-state anything already covered by a TfO standard rule. For example:
> - Do NOT write "use TLS 1.2" here (that's SECURITY-01)
> - Do NOT write "use RFC 7807 errors" here (that's APIDESIGN-04)
> - DO write "our error code ORDER_EXPIRED means the order was not fulfilled within 24h"
>
> **STATUS: TEMPLATE** — Teams must populate sections below with project-specific content.

---

## DOMKN-01: Domain Terminology

Define terms unique to your business domain. The AI uses these for naming variables, classes,
endpoints, and documentation consistently.

| Term | Definition | Context |
|------|-----------|---------|
| _Example: Leave Balance_ | _Remaining paid time off hours for an employee in the current fiscal year_ | _Core entity_ |
| _Example: Approval Chain_ | _Ordered list of managers who must approve a leave request based on duration_ | _Workflow_ |
| | | |

---

## DOMKN-02: Entity Model

Describe your core domain entities and their relationships. The AI uses this to generate
correct data models, DTOs, and API resource structures.

```
Example:
  Employee (1) --< LeaveRequest (N)
  LeaveRequest (N) >-- LeavePolicy (1)
  LeaveRequest (1) --< Approval (N)
  Approval (N) >-- Manager (1) [via Approval Chain]
```

Key constraints:
- _Example: An Employee can only have one active LeaveRequest per date range_
- _Example: A LeaveRequest cannot exceed the Employee's available balance_

---

## DOMKN-03: Business Rules

Rules specific to your domain logic — things the AI must enforce in generated code that
no TfO standard covers (because they're unique to your business).

| ID | Rule | When Applied |
|----|------|-------------|
| _BR-01_ | _Leave requests > 5 days require VP approval regardless of direct manager_ | _Approval workflow_ |
| _BR-02_ | _Negative leave balance allowed only for exempt employees with HR override_ | _Balance calculation_ |
| _BR-03_ | _All monetary values are in the employee's home currency, converted at posting date rate_ | _Payroll integration_ |
| | | |

---

## DOMKN-04: Integration Contracts

External systems your project integrates with. The AI uses this to generate correct
client code, error handling, and data mapping.

| System | Direction | Protocol | Key Endpoints / Topics | Auth | SLA |
|--------|-----------|----------|----------------------|------|-----|
| _Workday HR_ | _Inbound (we call them)_ | _REST_ | _GET /workers/{id}, GET /time-off/balance_ | _OAuth2 client credentials_ | _99.5%, 2s p95_ |
| _ServiceNow_ | _Outbound (they call us)_ | _Webhook_ | _POST /api/v1/notifications_ | _HMAC signature_ | _N/A_ |
| | | | | | |

---

## DOMKN-05: Domain Events & Workflows

Key business workflows and domain events that drive your system's behavior. The AI
uses this to understand operation sequences, side effects, and async boundaries.

| Event / Workflow | Trigger | Steps | Side Effects |
|-----------------|---------|-------|-------------|
| _Leave Submitted_ | _Employee submits request_ | _1. Validate balance → 2. Create request → 3. Notify approver chain_ | _Email notification, audit log entry_ |
| _Leave Approved_ | _Final approver approves_ | _1. Deduct balance → 2. Sync to Workday → 3. Notify employee_ | _Balance update, calendar block_ |
| | | | |

---

## DOMKN-06: Project-Specific Data Sensitivity

Identify which fields in YOUR domain are sensitive. The AI uses this to apply correct
masking, encryption, and access controls (per SECURITY-01, SECURITY-03, ENCRYPT rules).

> Note: The handling rules (encrypt, mask, etc.) come from TfO Security standards.
> This section only identifies WHICH of your fields need that treatment.

| Field / Entity | Classification | Notes |
|---------------|---------------|-------|
| _Employee.ssn_ | _PII — Restricted_ | _Never log, never return in API unless explicitly requested with elevated scope_ |
| _Employee.salary_ | _Confidential_ | _Visible only to HR and direct manager chain_ |
| _LeaveRequest.reason_ | _Internal_ | _Can appear in logs (no PII), visible to approvers_ |
| | | |

---

## DOMKN-07: External Interfaces

Who calls your system, or what does your system call? The AI uses this to generate correct
contracts, client code, response formats, versioning, and backwards-compatibility decisions.

> Fill in the table that matches your topology. Both may apply (e.g., a BFF that exposes
> an API AND consumes backend services).

**If your app exposes an API (backend / BFF):**

| Consumer | Type | Version Pinned? | Notes |
|----------|------|----------------|-------|
| _Employee Portal (React SPA)_ | _Internal frontend_ | _Always latest_ | _Deployed together, can break freely_ |
| _Workday Integration Service_ | _External system_ | _Pinned to v1_ | _6-month deprecation required per API-07_ |
| _Mobile App (iOS/Android)_ | _Internal, slow update cycle_ | _Pinned to v1_ | _Users on old versions for 3-6 months_ |
| | | | |

**If your app is a frontend consuming APIs:**

| API / Service | Owner | Base URL (per env) | Auth Method | Contract Location |
|--------------|-------|-------------------|-------------|-------------------|
| _Leave API_ | _HR Backend Team_ | _`/api/v1/leaves`_ | _Bearer token (MSAL)_ | _`contracts/leave-api.yaml`_ |
| _Employee API_ | _Core Platform_ | _`/api/v1/employees`_ | _Bearer token (MSAL)_ | _`contracts/employee-api.yaml`_ |
| _Notification Service_ | _Platform Team_ | _SignalR hub at `/hubs/notify`_ | _Connection token_ | _N/A (event-driven)_ |
| | | | | |

---

## DOMKN-08: Naming Conventions (Project-Specific)

Conventions unique to your project that go beyond what TfO tech-stack standards define.

> Note: General naming (PascalCase for C# classes, kebab-case for URLs, etc.) is already
> covered by TECH-NET/TECH-PY/APIDESIGN rules. Only add project-specific patterns here.

| Scope | Convention | Example |
|-------|-----------|---------|
| _API resource prefix_ | _All resources prefixed with domain abbreviation_ | _`/api/v1/hr-leaves`, `/api/v1/hr-employees`_ |
| _Event names_ | _PastTense.Entity.Action_ | _`LeaveRequest.Submitted`, `Balance.Adjusted`_ |
| _Feature flags_ | _`FF_{TEAM}_{FEATURE}` format_ | _`FF_HR_NEGATIVE_BALANCE_OVERRIDE`_ |
| | | |

---

## DOMKN-09: Known Constraints & Tech Debt

Things the AI should work around when generating code. Prevents generating ideal-world
code that conflicts with current system limitations.

| Constraint | Impact | Workaround |
|-----------|--------|-----------|
| _Workday API rate-limited to 100 req/min_ | _Bulk employee sync must batch_ | _Queue + rate-limiter, process in 100-item chunks_ |
| _Legacy payroll DB uses VARCHAR for dates_ | _Cannot use native date comparisons_ | _Parse to DateTime in application layer_ |
| _Shared staging DB with other teams_ | _Cannot run destructive migrations freely_ | _Use feature-flagged schema changes_ |
| | | |

---

## Notes for Teams

1. **Only add project-unique content** — if a TfO standard already covers it, don't repeat it here
2. **Remove the italic example rows** once you add real content
3. **Add new DOMKN-NN sections** if your domain has unique aspects not covered above
4. **Keep it concise** — this file loads into AI context; every token matters
5. **Review quarterly** — update as your domain evolves, integrations change, or constraints are resolved
6. **Test compliance** — if your entry seems to contradict a TfO rule, the TfO rule wins; rewrite your entry to complement it instead
