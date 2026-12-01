# Security Authentication & Authorization — Opt-In

**Extension**: Security Authentication & Authorization

## Opt-In Prompt

The following question is automatically included in the Requirements Analysis clarifying questions when this extension is loaded:

```markdown
## Question: Authentication & Authorization Security Extension

Should the Authentication & Authorization security extension rules be enforced for this project? This extension covers enterprise-grade authentication architecture and access control standards including:

- SSO integration via OIDC/SAML 2.0 (AUTH-01)
- Authentication abstraction layer for IdP portability (AUTH-02)
- OAuth 2.0 Authorization Code Flow with PKCE (AUTH-03)
- Managed identity for cloud services (AUTH-04)
- Service-to-service authentication (AUTH-05)
- Authentication event logging (AUTH-06)
- API gateway enforcement (AUTH-07)
- Role-Based Access Control (RBAC) (AUTH-08)
- Least privilege data access (AUTH-09)
- Memory and context access control (AUTH-10)
- Rate limiting and abuse prevention (AUTH-11)
- Token validation (AUTH-12)
- Session management for sensitive data (AUTH-13)
- Delegation and impersonation controls (AUTH-14)
- Agent identity and trust propagation (AUTH-15)
- Consent-based access control for employee data (AUTH-16)
- SQL ingestion pattern governance (AUTH-17)

A) Yes — enforce all AUTH rules as blocking constraints (recommended for production-grade applications handling sensitive data, multi-tenant systems, or agentic AI applications)
B) No — skip all AUTH rules (suitable for PoCs, prototypes, internal tools without sensitive data, or projects where the Security Baseline extension already provides sufficient auth coverage)
X) Other (please describe after [Answer]: tag below)

[Answer]: 
```

## Relationship to Security Baseline

This extension **extends** the Security Baseline's code-level rules (SECURITY-01 through SECURITY-15) with deeper, more prescriptive authentication and authorization rules. The baseline's governance gates (SECURITY-16 through SECURITY-20) are process controls — threat modeling, SAST/DAST, pre-production assessment, runtime scanning, and legal/privacy review — and are **not** extended here. The SECURITY-01..15 range is therefore intentional, not a stale reference.

If both extensions are enabled:
- Security Baseline provides foundational security hygiene (SECURITY-08: Application-Level Access Control, SECURITY-12: Authentication and Credential Management)
- This extension provides enterprise-specific, HR-domain-aware authentication architecture with SSO, managed identity, agent trust propagation, and consent-based access control

Projects MAY enable both extensions — rules are complementary and non-conflicting.
