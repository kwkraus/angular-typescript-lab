# Security Encryption & Data Protection — Opt-In

**Extension**: Security Encryption & Data Protection

## Opt-In Prompt

The following question is automatically included in the Requirements Analysis clarifying questions when this extension is loaded:

```markdown
## Question: Encryption & Data Protection Security Extension

Should the Encryption & Data Protection security extension rules be enforced for this project? This extension covers enterprise encryption standards, secrets management, and AI/LLM-specific data protection including:

- PII anonymization before LLM transmission (ENCRYPT-01)
- Secrets storage in managed vault services (ENCRYPT-02)
- Generic secrets vault connector abstraction (ENCRYPT-03)
- PII/sensitive data filtering before context injection (ENCRYPT-04)
- Encryption standards for data at rest and in transit (ENCRYPT-05)
- Data classification and sensitivity labeling (ENCRYPT-06)
- Data residency and sovereignty (ENCRYPT-07)
- Data retention and right to erasure (ENCRYPT-08)
- Prompt injection prevention for sensitive data (ENCRYPT-09)
- LLM output validation and data leakage prevention (ENCRYPT-10)
- Vector store and embedding security (ENCRYPT-11)

A) Yes — enforce all ENCRYPT rules as blocking constraints (recommended for production-grade applications processing PII, employee data, or integrating with LLM/AI services)
B) No — skip all ENCRYPT rules (suitable for PoCs, prototypes, or projects without PII, sensitive data, or LLM integrations)
X) Other (please describe after [Answer]: tag below)

[Answer]: 
```

## Relationship to Security Baseline

This extension **extends** the Security Baseline's code-level rules (SECURITY-01 through SECURITY-15) with deeper, AI/LLM-aware encryption and data protection rules. The baseline's governance gates (SECURITY-16 through SECURITY-20) are process controls — threat modeling, SAST/DAST, pre-production assessment, runtime scanning, and legal/privacy review — and are **not** extended here. The SECURITY-01..15 range is therefore intentional, not a stale reference.

If both extensions are enabled:
- Security Baseline provides foundational encryption requirements (SECURITY-01: Encryption at Rest and in Transit, SECURITY-10: Software Supply Chain Security)
- This extension provides enterprise-specific rules for PII handling in LLM pipelines, secrets vault abstraction, data classification, residency/sovereignty compliance, prompt injection prevention, and vector store security

Projects MAY enable both extensions — rules are complementary and non-conflicting.
