# Architectural Best Practices — Opt-In

**Extension**: Architectural Best Practices

**Enforcement**: MANDATORY — This extension cannot be skipped. The opt-in prompt below determines the enforcement level only.

## Opt-In Prompt

The following question is automatically included in the Requirements Analysis clarifying questions when this extension is loaded:

```markdown
## Question: Architectural Best Practices Extension
Architectural best practices rules WILL be enforced for this project. Select the enforcement level:

A) Full — enforce ALL ARCH rules as blocking constraints (recommended for production systems, microservices, and enterprise applications)
B) Partial — enforce only core principles (ARCH-01: Separation of Concerns, ARCH-02: Dependency Management, ARCH-03: API Consistency, ARCH-08: Modularity) — skip advanced patterns like resilience, observability, and data architecture (suitable for smaller applications or MVPs)

NOTE: Skipping this extension is not permitted. All projects must comply with at minimum the partial rule set.

[Answer]: 
```
