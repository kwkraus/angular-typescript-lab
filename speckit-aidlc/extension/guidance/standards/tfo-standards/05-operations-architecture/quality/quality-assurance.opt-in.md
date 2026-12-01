# Quality Assurance Testing — Opt-In

**Extension**: Quality Assurance Testing

## Opt-In Prompt

The following question is automatically included in the Requirements Analysis clarifying questions when this extension is loaded:

```markdown
## Question: Quality Assurance Testing Extension

Should QA testing rules be enforced for this use case? This extension ensures that every use case produces comprehensive testing artifacts that manual and automation testers can use to validate the delivered functionality, including:

- E2E validation plan with user journey test scenarios (QA-01)
- Manual test cases with step-by-step tester instructions (QA-02)
- Automated conversation/API test scripts (QA-03)
- Anti-criteria and false-positive definitions (QA-04)
- Unit test coverage targets and gap analysis (QA-05)
- Regression test markers for change-impact tracking (QA-06)
- Test data specifications and seed fixtures (QA-07)
- Validation report template with evidence capture format (QA-08)
- Performance/load test scenarios for SLO verification (QA-09)
- Integration test specifications for external system connections (QA-10)

A) Yes — enforce all QA rules as blocking constraints (recommended for all production use cases — ensures testing team receives complete, executable test artifacts at every stage)
B) Partial — enforce only E2E validation plan and manual test cases (suitable for simple use cases with few user journeys)
C) No — skip all QA rules (suitable for internal tooling, prototypes, or use cases not going through formal QA)
X) Other (please describe after [Answer]: tag below)

[Answer]: 
```

## Relationship to Property-Based Testing Extension

This extension is **complementary** to the Property-Based Testing extension:
- PBT focuses on algorithmic correctness at the code level (round-trips, invariants, idempotency)
- QA Testing focuses on use-case-level validation from the tester's perspective (user journeys, business flow correctness, acceptance criteria verification)

Projects SHOULD enable both extensions — PBT ensures code quality; QA ensures the use case works correctly end-to-end from a tester's perspective.

## Partial Enforcement Mode

If the user selected **Partial** enforcement during opt-in, only rules QA-01, QA-02, QA-04, and QA-08 are enforced. All other rules are treated as advisory (non-blocking). Log the enforcement mode in `aidlc-docs/aidlc-state.md` under `## Extension Configuration`.
