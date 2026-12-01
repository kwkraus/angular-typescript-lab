---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "quality-assurance", "opt_in": "tfo-standards/05-operations-architecture/quality/quality-assurance.opt-in.md", "phases": ["inception", "plan"], "triggers": ["test strategy, quality assurance, or acceptance testing"]}}
---
# Quality Assurance Testing Rules

## Overview

These QA testing rules are cross-cutting constraints that apply across applicable AI-DLC phases. They ensure that every use case built through AIDLC produces comprehensive, tester-ready artifacts — enabling both manual and automation testers to validate the delivered functionality without needing to reverse-engineer requirements or implementation details.

The testing team (manual testers, automation testers, QA leads) receives structured deliverables at each phase that are directly executable — test cases they can run, E2E plans they can automate, coverage targets they can track, and report templates they can fill.

**Enforcement**: At each applicable stage, the model MUST verify compliance with these rules before presenting the stage completion message to the user.

### Blocking QA Finding Behavior

A **blocking QA finding** means:
1. The finding MUST be listed in the stage completion message under a "QA Findings" section with the QA rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the QA rule ID, description, and stage context

If a QA rule is not applicable to the current use case (e.g., QA-09 when no SLOs are defined), mark it as **N/A** in the compliance summary — this is not a blocking finding.

### Default Enforcement

All rules in this document are **blocking** by default. If any rule's verification criteria are not met, it is a blocking QA finding — follow the blocking finding behavior defined above.

### Partial Enforcement Mode

If the user selected **Partial** enforcement during opt-in, only rules QA-01, QA-02, QA-04, and QA-08 are enforced. All other rules are treated as advisory (non-blocking). Log the enforcement mode in `aidlc-docs/aidlc-state.md` under `## Extension Configuration`.

### Verification Criteria Format

Verification items in this document are plain bullet points describing compliance checks. Each item should be evaluated as compliant or non-compliant during review.

---

## Rule QA-01: E2E Validation Plan

**Rule**: Every use case MUST produce an E2E validation plan that testers can execute to verify the use case works correctly from end to end. The plan MUST be structured, executable, and cover all user journeys identified in user stories.

The E2E validation plan MUST include:
- **Prerequisites**: What must be true before testing starts (services running, data seeded, user accounts available)
- **Health checks**: Platform/service availability verification steps
- **User journey checks**: For each user story, a sequence of user actions with expected system responses
- **State transition checks**: Verification that system state changes correctly at each step (workflow status, data updates, notifications sent)
- **Anti-criteria**: Conditions that look like success but are actually failures (false positives the tester must watch for)
- **Edge case scenarios**: Error paths, timeout handling, concurrent access, invalid inputs

The plan MUST be written from the **tester's perspective** — using user-facing language, not implementation details. A tester who has never seen the code should be able to execute this plan.

**Output artifact**: `aidlc-docs/testing/e2e-validation-plan.md`

**Verification**:
- E2E validation plan exists and covers every user story from the User Stories stage
- Each user journey has numbered, sequential steps with clear expected outcomes
- Anti-criteria are defined (at least 3 per use case)
- Prerequisites are explicitly listed (not assumed)
- A tester can execute the plan without reading source code

---

## Rule QA-02: Manual Test Cases

**Rule**: Every use case MUST produce structured manual test cases that testers can execute step-by-step. Test cases MUST follow a consistent format and cover happy paths, error paths, edge cases, and boundary conditions.

Each test case MUST include:
- **Test Case ID**: Unique identifier (TC-{usecase}-{NNN})
- **Title**: One-line description of what is being tested
- **Priority**: P1 (critical path), P2 (important), P3 (edge case), P4 (nice-to-have)
- **Preconditions**: What must be true before execution
- **Test Data**: Specific data values to use (not "enter valid data" — give actual values)
- **Steps**: Numbered step-by-step instructions (user action + expected system response per step)
- **Expected Result**: Final expected state after all steps complete
- **Postconditions**: What should be true after the test (data state, notifications, audit trail)
- **Linked User Story**: Traceability to the requirement being validated
- **Pass/Fail Criteria**: Explicit definition of what constitutes pass vs fail

Test cases MUST be organized by:
1. **Smoke tests** (P1): Minimum checks that prove the use case works at all
2. **Happy path tests** (P1): Full successful user journeys
3. **Negative tests** (P2): Error handling, invalid inputs, unauthorized access
4. **Edge case tests** (P3): Boundary conditions, concurrent operations, timeouts
5. **Regression markers** (P2): Tests that verify existing functionality isn't broken

**Output artifact**: `aidlc-docs/testing/manual-test-cases.md`

**Verification**:
- Test cases exist for every acceptance criterion in user stories
- Each test case has all required fields filled (no TBD or placeholder values)
- Test data is concrete — actual values a tester can type/send
- At least 1 smoke test, 2 happy path tests, and 2 negative tests per user story
- Priority is assigned to every test case
- Steps are atomic — one user action per step, one expected response per step

---

## Rule QA-03: Automated Test Scripts

**Rule**: Every use case MUST produce automated test scripts that can be executed by the CI/CD pipeline or by automation testers on demand. These scripts validate the use case programmatically without manual intervention.

Automated test scripts MUST cover:
- **Conversation flow tests**: Simulate user messages through the platform, validate intent classification, response content, and workflow transitions
- **API contract tests**: Verify endpoint behavior against the OpenAPI spec (request/response schemas, status codes, error formats)
- **Integration tests**: Verify external system connections work correctly (with mocked/stubbed external services)
- **Workflow state tests**: Verify state transitions, halt/resume behavior, and approval gates

Script requirements:
- Written in the project's test framework (pytest for Python)
- Use fixtures for test data setup and teardown
- Mock external dependencies (MCP tools, LLM responses) for deterministic results
- Include both positive and negative scenarios
- Produce machine-readable results (JUnit XML or pytest output)
- Can run in isolation (no dependency on other test files)

**Output artifact**: Test files in the use case's `tests/` directory

**Verification**:
- Automated tests exist for every conversation flow in the E2E plan
- Tests are executable via `pytest` without manual setup beyond `poetry install`
- External dependencies are mocked (tests don't require live MCP/LLM connections)
- Tests cover both success and failure paths
- Test names clearly describe what they validate

---

## Rule QA-04: Anti-Criteria and False-Positive Definitions

**Rule**: Every use case MUST explicitly define anti-criteria — conditions that superficially look like success but are actually failures. Testers MUST know what to watch for beyond simple "did I get a 200 response?"

Anti-criteria MUST be defined at two levels:

**Use-case level anti-criteria** (apply across all tests):
- Generic/fallback responses that don't actually address the user's request
- Workflow completing without performing the required business action (e.g., status changes but no actual system update)
- Response containing hallucinated data not present in source systems
- Timeout masquerading as success (e.g., "request processed" when it actually timed out)
- Intent misclassification where the user gets routed to wrong functionality

**Per-scenario anti-criteria** (specific to individual test cases):
- For each happy path test, define at least one condition that looks right but is wrong
- For approval workflows: approval bypassed, wrong approver notified, approval recorded but action not taken
- For data updates: confirmation message shown but underlying system not updated
- For document processing: acknowledged but not validated/stored

**Output artifact**: Included in `aidlc-docs/testing/e2e-validation-plan.md` (Anti-Criteria section) and in each manual test case's Pass/Fail Criteria

**Verification**:
- At least 3 use-case-level anti-criteria are defined
- Each happy path test case has at least 1 per-scenario anti-criterion
- Anti-criteria are actionable — tester knows exactly what to check/verify
- Anti-criteria reference observable behaviors (not implementation internals)

---

## Rule QA-05: Unit Test Coverage Targets

**Rule**: Every use case MUST define minimum unit test coverage targets and produce a coverage analysis identifying gaps to be addressed. The coverage plan enables automation testers to systematically fill gaps.

Coverage requirements:
- **Overall target**: ≥ 80% line coverage for all use-case-specific code
- **Critical path target**: ≥ 90% branch coverage for business logic (validation, decision points, error handling)
- **Tool implementations**: ≥ 85% line coverage (tools interface with external systems — high risk)
- **Workflow logic**: ≥ 75% (conditional routing, state management — tested more effectively via integration tests)

The coverage analysis MUST:
- Run coverage and document the baseline
- Rank uncovered files by impact (business criticality × uncovered lines)
- Group files into prioritized batches (max 3 files per batch)
- Provide testing strategy notes per batch (what to mock, what patterns to use)
- Project cumulative coverage after each batch

**Output artifacts**:
- `aidlc-docs/testing/coverage-plan.md` — prioritized gap analysis and batch plan
- Unit test files in the use case's `tests/` directory

**Verification**:
- Coverage baseline is documented with actual metrics (not assumed)
- Files are ranked by impact score (not alphabetical or random order)
- Each batch has a clear strategy (mocking approach, fixtures needed)
- Coverage target is achievable with the planned batches
- Critical business logic paths (validation, decision points) are explicitly called out for ≥ 90% branch coverage

---

## Rule QA-06: Regression Test Markers

**Rule**: Every use case MUST identify and mark regression-sensitive areas — functionality that could break due to future changes. Regression markers enable testers to quickly identify what to re-test when changes are made to shared components.

Regression markers MUST document:
- **Shared dependencies**: Which core platform components this use case relies on (intent classifier, workflow engine, session manager, etc.)
- **Integration points**: Which MCP tools, external APIs, or shared services could break this use case if changed
- **Data dependencies**: Which database tables, schemas, or seed data this use case depends on
- **Configuration dependencies**: Which environment variables, feature flags, or client configs affect behavior
- **Cross-use-case impact**: If other use cases share agents, tools, or intents that could conflict

For each dependency, document:
- What to re-test if the dependency changes
- Which test cases (by TC-ID) cover this dependency
- Minimum regression suite (subset of tests to run for a quick confidence check)

**Output artifact**: `aidlc-docs/testing/regression-markers.md`

**Verification**:
- All shared dependencies are listed (core components used)
- All integration points are listed (MCP tools, external systems)
- Each dependency has a "what to re-test" entry
- A minimum regression suite is defined (testers can run it in <5 minutes for quick checks)
- Cross-use-case conflicts are identified (shared intents, shared tools)

---

## Rule QA-07: Test Data Specifications

**Rule**: Every use case MUST define the test data required for execution — both for manual testing and automated tests. Testers MUST NOT need to invent data on the fly or guess what values to use.

Test data specifications MUST include:
- **Seed data**: Data that must exist in the system before testing starts (users, configurations, reference data)
- **Input data sets**: Concrete values for each test scenario (valid data, invalid data, boundary data)
- **Expected output data**: What the system should produce for each input (not "correct response" — actual expected values)
- **Data state transitions**: How data should change after each workflow step
- **Cleanup instructions**: How to reset data between test runs

For automated tests, provide:
- Fixture definitions (pytest fixtures with concrete data)
- Factory patterns for generating test data variations
- Database seed scripts for integration tests

**Output artifacts**:
- `aidlc-docs/testing/test-data-spec.md` — human-readable data specifications for manual testers
- Test fixtures in the use case's `tests/conftest.py` or `tests/fixtures/`

**Verification**:
- Every test case in QA-02 references specific test data (no placeholder values)
- Seed data requirements are explicitly listed
- Input/output pairs are documented for at least the happy path and one error path
- Cleanup instructions are provided (testers know how to reset between runs)
- Automated test fixtures match the documented test data specifications

---

## Rule QA-08: Validation Report Template

**Rule**: Every use case MUST include a validation report template that testers fill out when executing the E2E plan. The template structures evidence capture and provides a clear pass/fail determination.

The validation report template MUST include:
- **Header**: Use case name, tester name, date, environment, build/version
- **Prerequisites check**: Checklist confirming all prerequisites were met before testing
- **Per-check results table**: For each E2E check — status (PASS/FAIL/BLOCKED), actual result, evidence reference, notes
- **Evidence section**: Where to attach captured evidence (response payloads, screenshots, logs)
- **Anti-criteria verification**: Explicit confirmation that anti-criteria were checked
- **Overall verdict**: PASS (all checks pass) / FAIL (any check fails) / BLOCKED (prerequisites not met)
- **Defect references**: Link to raised defects for any FAIL results
- **Sign-off**: Tester signature/approval

Grading rules (same philosophy as marketplace validate skill):
- **PASS**: Every check passes AND anti-criteria verified
- **FAIL**: Any single check fails
- **BLOCKED**: Prerequisites not met or dependency unavailable (counts as FAIL for overall verdict)
- No partial pass — binary outcome for clear go/no-go decision

**Output artifact**: `aidlc-docs/testing/validation-report-template.md`

**Verification**:
- Template exists with all required sections
- Template matches the E2E validation plan (same checks, same numbering)
- Grading rules are explicit (testers know exactly when to mark PASS vs FAIL)
- Evidence section specifies what to capture for each check type
- Template is fillable — testers can copy it and fill in results during execution

---

## Rule QA-09: Performance and Load Test Scenarios

**Rule**: If the use case has defined SLOs (from NFR Requirements), performance test scenarios MUST be produced that testers can execute to verify the system meets those targets under expected load.

Performance test scenarios MUST include:
- **Baseline scenario**: Single-user execution to establish performance floor
- **Expected load scenario**: Concurrent users at the level defined in NFRs
- **Peak load scenario**: 2× expected load to verify graceful degradation
- **Sustained load scenario**: Expected load sustained over a defined duration (minimum 5 minutes)

For each scenario, document:
- Number of concurrent users/requests
- Message patterns and frequency
- Expected response time (p50, p95, p99)
- Expected throughput
- Acceptable error rate
- What to monitor during execution (metrics, traces, resource utilization)

If no SLOs are defined for this use case, this rule is **N/A**.

**Output artifact**: `aidlc-docs/testing/performance-scenarios.md`

**Verification**:
- Performance scenarios exist for each defined SLO
- Scenarios specify concrete numbers (not "many users" — actual counts)
- Expected results reference the NFR targets directly
- Monitoring guidance is included (what dashboards/metrics to watch)
- If no SLOs defined, rule is marked N/A with rationale

---

## Rule QA-10: Integration Test Specifications

**Rule**: Every external system connection (MCP tools, APIs, databases) used by the use case MUST have integration test specifications that verify the connection works correctly. These specifications enable testers to validate integrations independently of the full use case flow.

For each integration point, document:
- **Connection details**: What system, what protocol, what authentication
- **Happy path test**: Call with valid data, verify expected response
- **Error handling test**: Call with invalid data, verify graceful error response
- **Timeout/unavailability test**: Simulate connection failure, verify fallback behavior
- **Data format test**: Verify request/response schemas match contract

Integration tests MUST:
- Be executable independently (not require the full workflow to run)
- Use stubs/mocks for the external system in CI (real connections for manual integration testing)
- Document how to test against real systems when available (connection details, credentials needed)
- Verify circuit breaker behavior when the external system is degraded

**Output artifact**: `aidlc-docs/testing/integration-test-spec.md` + test files in `tests/integration/`

**Verification**:
- Every MCP tool declared in the manifest has an integration test specification
- Each specification covers happy path, error path, and timeout scenarios
- Stub/mock instructions are provided for CI execution
- Real-system testing instructions are documented for manual integration testing
- Circuit breaker / retry behavior is covered

---

## Enforcement Integration

These rules are cross-cutting constraints that apply to the following AI-DLC stages:

| Stage | Applicable Rules | What Gets Produced |
|---|---|---|
| Requirements Analysis | QA-01 (initial), QA-09 (if SLOs discussed) | Initial test scope and approach questions |
| User Stories | QA-02, QA-04 | Test cases derived from acceptance criteria; anti-criteria per story |
| Application Design | QA-03, QA-06, QA-10 | Test architecture (what to automate, integration points, regression risks) |
| Functional Design | QA-04, QA-07 | Anti-criteria for business rules; test data derived from domain entities |
| NFR Design | QA-05, QA-09 | Coverage targets; performance test scenarios from SLOs |
| Code Generation | QA-03, QA-05, QA-07 | Automated test files, fixtures, coverage implementation |
| Build and Test | QA-01, QA-02, QA-06, QA-08, QA-10 | Final E2E plan, manual test cases, regression markers, report template, integration specs |

At each applicable stage:
- Evaluate all QA rule verification criteria against the artifacts produced
- Include a "QA Compliance" section in the stage completion summary listing each applicable rule as compliant, non-compliant, or N/A
- If any rule is non-compliant, this is a blocking QA finding — follow the blocking finding behavior defined in the Overview
- QA artifacts are **cumulative** — each stage adds to the testing documentation; later stages MUST NOT contradict or invalidate earlier QA artifacts

---

## QA Artifact Summary

All QA artifacts are produced inside the use case's documentation:

```
aidlc-docs/testing/
├── e2e-validation-plan.md          # QA-01: Full E2E plan testers execute
├── manual-test-cases.md            # QA-02: Step-by-step test cases
├── anti-criteria.md                # QA-04: False-positive definitions (or inline in e2e plan)
├── coverage-plan.md                # QA-05: Gap analysis and batch plan
├── regression-markers.md           # QA-06: Dependency map and minimum regression suite
├── test-data-spec.md               # QA-07: Concrete test data for all scenarios
├── validation-report-template.md   # QA-08: Template testers fill during execution
├── performance-scenarios.md        # QA-09: Load/perf test scenarios (if SLOs exist)
└── integration-test-spec.md        # QA-10: Per-integration-point test specs
```

Automated test code goes in the use case's `tests/` directory:
```
tests/
├── unit/                           # QA-05: Unit tests for coverage
├── integration/                    # QA-10: Integration test stubs
├── e2e/                            # QA-03: Automated E2E scripts
├── conftest.py                     # QA-07: Shared fixtures
└── fixtures/                       # QA-07: Test data factories
```

---

## How This Helps the Testing Team

| Tester Role | What They Receive | How They Use It |
|---|---|---|
| **Manual Tester** | E2E plan (QA-01) + Manual test cases (QA-02) + Test data (QA-07) + Report template (QA-08) | Execute tests step-by-step, fill in report, raise defects |
| **Automation Tester** | Automated scripts (QA-03) + Coverage plan (QA-05) + Integration specs (QA-10) | Run automated suite, extend coverage, validate integrations |
| **QA Lead** | Regression markers (QA-06) + Anti-criteria (QA-04) + Performance scenarios (QA-09) | Plan regression suites, review results, track quality metrics |
| **All Testers** | Validation report template (QA-08) | Consistent pass/fail reporting with evidence |

---

## Appendix: Example Artifacts

### Example E2E Validation Plan Entry (QA-01)

```markdown
## User Journey: Employee Updates Marital Status

### Prerequisites
- Platform running and healthy (GET /health/ready → 200)
- Test user "emp-test-001" exists with tenant "client-alpha"
- User has no active halted conversations

### Conversation Flow Checks

| # | Tester Action (Send Message) | Expected System Response | State Check |
|---|---|---|---|
| 1 | "I want to update my marital status" | Response asks for supporting document (marriage certificate) | Workflow: paused, node: document-validation |
| 2 | "I have my marriage certificate ready" | Response asks for effective date | Workflow: paused, node: collect-details |
| 3 | "The effective date is January 15, 2026" | Response confirms details and says request is submitted for approval | Workflow: paused, node: manager-approval |
| 4 | (Manager approves via admin) | Employee receives confirmation with case number | Workflow: completed |

### Anti-Criteria
- "I can help with that" without asking for document = FAIL (generic response)
- Workflow completing without actually calling Workday update = FAIL
- Response saying "updated" before manager approval = FAIL
```

### Example Manual Test Case (QA-02)

```markdown
## TC-MARITAL-001: Happy Path — Married Status Update

**Priority**: P1 (Critical Path)
**Linked Story**: US-001 — As an employee, I want to update my marital status so my benefits reflect my new situation
**Preconditions**: 
- User emp-test-001 is logged in on chat channel
- User's current marital status is "Single" in Workday
- Manager mgr-test-001 has approval permissions

**Test Data**:
- Employee ID: emp-test-001
- New Status: Married
- Effective Date: 2026-01-15
- Document: marriage-certificate-sample.pdf

**Steps**:
| # | User Action | Expected Response |
|---|---|---|
| 1 | Send: "I want to update my marital status" | System asks for marriage certificate |
| 2 | Send: "Here is my certificate" (attach document) | System acknowledges document, asks for effective date |
| 3 | Send: "January 15, 2026" | System confirms: "New status: Married, Effective: Jan 15, 2026. Submitting for manager approval." |
| 4 | (Wait for manager notification) | Manager mgr-test-001 receives approval request |
| 5 | Manager approves via admin portal | Employee receives: "Your marital status has been updated. Case #MSU-XXXX created." |

**Expected Final State**:
- Workday record updated to "Married" effective 2026-01-15
- ServiceNow case created with status "Resolved"
- Audit trail shows all steps with timestamps

**Pass/Fail Criteria**:
- PASS: All 5 steps produce expected responses AND final state is confirmed
- FAIL: Any step produces unexpected response OR final state check fails
- Anti-criteria: Response at step 3 says "updated" (premature — not yet approved) = FAIL
```
