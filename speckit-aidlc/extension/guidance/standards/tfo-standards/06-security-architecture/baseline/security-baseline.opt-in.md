# Security Baseline — Opt-In

**Extension**: Security Baseline

## Opt-In Prompt

The following questions are automatically included in the Requirements Analysis clarifying questions when this extension is loaded:

```markdown
## Question: Security Extensions
Should security extension rules be enforced for this project?

A) Yes — enforce all SECURITY rules as blocking constraints (recommended for production-grade applications)
B) No — skip all SECURITY rules (suitable for PoCs, prototypes, and experimental projects)
X) Other (please describe after [Answer]: tag below)

[Answer]: 

## Question: Security Governance Gate Scope
The security baseline includes five governance gates (SECURITY-16 Threat Modeling,
SECURITY-17 SAST/DAST, SECURITY-18 Pre-Production Assessment, SECURITY-19 Runtime
Scanning, SECURITY-20 Legal/Privacy Review). These require human-produced artifacts
and sign-offs. How should they be handled for this project?

A) In scope — generate the artifacts (threat model, assessment checklist) into
   aidlc-docs and treat them as blocking until reviewed
B) Tracked externally — mark SECURITY-16 to SECURITY-20 as N/A in the compliance
   summary and record the external owner
C) Deferred — enforce SECURITY-01 to SECURITY-15 now, defer the governance gates
   to a pre-production gate outside this AI-DLC run
X) Other (please describe after [Answer]: tag below)

[Answer]: 
```

**Note**: This question is only asked when the answer to *Security Extensions* is A (or an "Other" response that enables the extension). If SECURITY rules are skipped entirely, the governance gate question is not applicable.
