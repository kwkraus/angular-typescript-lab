---
description: "Executable implementation tasks for the dashboard difficulty filter"
---

# Tasks: Dashboard Difficulty Filter

**Input**: Design documents from `specs/001-dashboard-difficulty-filter/`.

**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [UI contract](./contracts/dashboard-filter.md), and [quickstart.md](./quickstart.md).

**Tests**: Component tests were explicitly requested during planning and are required by the constitution for behavior changes. Use existing Angular TestBed/Vitest/jsdom tooling; add no test dependencies.

**Organization**: Tasks are grouped by user story. This file schedules implementation; unchecked tasks do not indicate completed work.

## Format: `[ID] [P?] [Story] Description`

- Every executable task starts with an unchecked checkbox and a sequential task ID.
- `[P]` identifies tasks that can overlap after their listed prerequisites are complete, on different files.
- `[US1]`, `[US2]`, and `[US3]` map to the stories in the specification.
- Paths are repository-relative. Use Windows path separators when executing filesystem commands in PowerShell.
- Dependencies below, not task numbering alone, determine readiness. Never edit the same file concurrently.

## Phase 1: Setup (Existing Project)

**Purpose**: Confirm the existing setup without scaffolding or installing unnecessary tooling.

- [X] T001 Confirm the declared runtime, existing scripts, strict compiler settings, and TestBed conventions in package.json, angular.json, tsconfig.json, and src/app/app.spec.ts against specs/001-dashboard-difficulty-filter/plan.md; reuse installed packages, restore only after missing-dependency failure, and record that lint has no configured script or target.

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Establish the shared metadata and fixed choices before story implementation.

- [X] T002 Add LessonDifficulty, DifficultyFilter, the readonly fixed options, and optional readonly difficulty metadata in src/app/lessons/lesson.ts; preserve the data-model constraints "optional readonly LessonDifficulty", "New metadata; recognized values are exactly Beginner, Intermediate, Advanced.", and "Exactly All, Beginner, Intermediate, Advanced, in that order; labels and values match exactly."; assign startup and components to Beginner, routing to Intermediate, and services to Advanced without changing existing IDs, titles, summaries, source references, exercises, or catalog order.

**Checkpoint**: Types/options exist and all four existing lessons have confirmed metadata. No route, store, dependency, or bootstrap change is needed.

## Phase 3: User Story 1 - Find Lessons by Difficulty (Priority: P1, MVP)

**Goal**: Select a fixed difficulty and see exactly matching cards in their existing order, with All restoring the complete collection.

**Independent Test**: Select All, Beginner, Intermediate, and Advanced through the native control and compare exact titles/links and ordering with the UI contract. Expected counts are 4, 2, 1, and 1. Verify malformed metadata and empty-result recovery using isolated fixtures.

### Tests for User Story 1

- [X] T003 [US1] Create src/app/lessons/lesson-list.spec.ts using existing TestBed/Vitest patterns; test initial All, exact option labels and values, the confirmed title/link sequences for every choice, transitions between difficulties and back to All, repeated selections, and relative ordering with interleaved fixture records; exercise native select change events rather than private component state.
- [X] T004 [US1] Extend src/app/lessons/lesson-list.spec.ts with fresh per-test store/catalog overrides for missing, empty, lowercase, whitespace-padded, and unknown runtime difficulty values, proving All preserves their original positions and every specific filter excludes them; cover no matching lessons and an empty catalog, visible explanatory feedback, retained selection, and recovery via All; keep production types narrow and LESSONS unchanged, then run the combined US1 cases and confirm feature assertions fail before T005.

### Implementation for User Story 1

- [X] T005 [US1] Implement component-local signal selection and computed visibleLessons in src/app/lessons/lesson-list.ts using the shared typed options; preserve "Initializes to All for each dashboard instance." and "Derived from the full catalog and selectedDifficulty; never sorted or mutated."; return the full catalog for All, otherwise use strict difficulty equality without trimming or case folding, and narrow native select strings against the fixed options with an explicit error for impossible choices rather than a silent default.
- [X] T006 [US1] Add the native select with an associated visible Difficulty label and fixed option bindings in src/app/lessons/lesson-list.html; use a template reference for the value, render computed results through the existing tracked @for and unchanged card/completion bindings, and show an explanatory no-matching-lessons message for zero cards while keeping the control usable.
- [X] T007 [US1] Run the focused component cases in src/app/lessons/lesson-list.spec.ts with npm test -- --include="app/lessons/lesson-list.spec.ts"; resolve only feature-related failures in src/app/lessons/lesson.ts, src/app/lessons/lesson-list.ts, or src/app/lessons/lesson-list.html and record the actual red/green outcomes in the implementation handoff.

**Checkpoint**: A working filtering increment exists, with label/native control and zero-result handling. This is the functional MVP, not final release acceptance; preservation, accessible announcements, responsive placement, and final gates remain below.

## Phase 4: User Story 2 - Restore All Lessons Without Changing Them (Priority: P2)

**Goal**: Preserve card content, navigation, global progress, and ordering while enforcing selection resets on dashboard re-entry.

**Independent Test**: Complete a visible lesson, hide/show it through filtering, open its detail, and return via lesson navigation, site navigation, and browser Back. All must be selected on every re-entry, progress must remain intact until reload, and the header total must stay four.

### Tests for User Story 2

- [X] T008 [US2] Extend src/app/app.spec.ts with observable regressions for completing a filtered card, hiding/showing it, restoring all four cards in original order, and preserving summaries, links, completion controls, and header progress against the full catalog; scope header-status assertions explicitly so the later results status cannot collide with them.
- [X] T009 [US2] Extend src/app/app.spec.ts to activate a filtered card link and verify reset to All after lesson-return and site-navigation links and location/history Back; verify a hidden lesson remains directly addressable and retain existing root redirect, route-parameter, missing-lesson, and unknown-page coverage without modifying the route map.

### Integration for User Story 2

- [X] T010 [US2] Run src/app/app.spec.ts with npm test -- --include="app/app.spec.ts" and verify that src/app/lessons/lesson-list.ts owns only visit-local filter state while src/app/lessons/lesson-store.ts, src/app/lessons/lesson-card.ts, src/app/lessons/lesson-card.html, and src/app/app.routes.ts retain their intended behavior; fix only regressions introduced by this feature if a new assertion fails, without adding persistence, router subscriptions, or progress resets.

**Checkpoint**: US2 is independently verified against the filtering increment. No speculative store, card, or routing rewrite is expected; preserving those components is the intended integration outcome.

## Phase 5: User Story 3 - Use the Filter Across Screen Sizes and Input Methods (Priority: P2)

**Goal**: Follow the supplied screenshot's placement guidance while keeping native keyboard access, visible focus, and polite count/selection feedback.

**Independent Test**: At 320, 768, and 1024 CSS pixels, locate and operate the filter without clipping or overlap. With keyboard and a screen reader, change every option, retain focus, hear count and difficulty including zero results, and continue to a visible lesson link.

### Tests for User Story 3

- [X] T011 [US3] Extend src/app/lessons/lesson-list.spec.ts to assert the visible Difficulty label's association, exposed selected value, focused-select retention after changes, and a persistent results-status element with role="status", aria-live="polite", aria-atomic="true", and updated count/choice text; include same-count Intermediate-to-Advanced changes and zero matches, scope to the dashboard, and confirm the new announcement assertions fail before T012.

### Implementation for User Story 3

- [X] T012 [P] [US3] Add the intro/filter layout wrapper and persistent polite atomic results-status element in src/app/lessons/lesson-list.html, outside conditional results; include count and selected difficulty on each change including zero, keep document order intro then filter then cards, preserve card content, and never move focus or announce the entire grid.
- [X] T013 [P] [US3] Update src/styles.css with scoped intro/filter layout and native select styling using existing theme variables, preserve the intro text width and existing .lesson-grid/.card rules, align the control right/bottom near the paragraph at wide widths and stack it below text on narrow widths, extend focus-visible styling to select, and add an accessible visually-hidden helper only if the status needs it.
- [X] T014 [US3] Run src/app/lessons/lesson-list.spec.ts and src/app/app.spec.ts together with npm test -- --include="app/lessons/lesson-list.spec.ts" --include="app/app.spec.ts"; resolve feature-related failures without weakening types or replacing native semantics, and distinguish DOM assertions from the browser and screen-reader checks they cannot prove.
- [X] T015 [US3] Execute the real-browser scenarios in specs/001-dashboard-difficulty-filter/quickstart.md against src/app/lessons/lesson-list.html and src/styles.css: verify server responsiveness, screenshot-guided placement and no overlap/clipping/horizontal overflow at 320/768/1024 pixels, unchanged grid behavior including one card, all native keyboard choices and visible focus, results settling within one second, and reset/progress behavior for browser Back and full reload; report measured outcomes and stop any helper started solely for validation.
- [ ] T016 [US3] Verify the spoken-feedback contract in specs/001-dashboard-difficulty-filter/contracts/dashboard-filter.md using a real screen reader: identify Difficulty and its selection, confirm polite count/choice updates for every option including equal-count and zero-result transitions, and confirm no focus movement or interrupted speech; use only disposable local fixtures for zero matches, restore any temporary data, and explicitly report a blocked manual check rather than marking it verified when assistive technology is unavailable.

**Checkpoint**: All three stories are functionally complete and independently verifiable. Browser or assistive-technology gaps must be reported, not treated as passing.

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Update directly related guidance, run acceptance gates, and confirm scoped changes.

- [X] T017 [P] Update README.md to explain the four difficulty choices, exact matching and All behavior for missing/unexpected metadata, dashboard-visit selection resets versus shared progress, and the new component-test coverage; keep existing learning/navigation instructions accurate and do not add dependencies or unrelated documentation.
- [X] T018 [P] Run the existing npm test and npm run build gates from package.json against the final implementation, record actual outcomes, preserve strict TypeScript/template checks, and report lint as unavailable because package.json and angular.json define no lint command/target; do not install new tooling to manufacture a lint result.
- [ ] T019 Review the completed changes against specs/001-dashboard-difficulty-filter/spec.md, specs/001-dashboard-difficulty-filter/plan.md, and specs/001-dashboard-difficulty-filter/quickstart.md; report requirement coverage, task completion, measured validation evidence and any blocked checks, verify no unintended catalog/card/route/provider/dependency changes, and remove only temporary fixtures or helpers created for this feature.

## Dependencies & Execution Order

### Phase and Story Graph

```text
Setup T001
  -> Foundation T002
    -> US1 T003-T007 (functional MVP)
      |-> US2 T008-T010
      `-> US3 tests T011 -> markup T012 + styles T013
                              |
                  US2 done ---+-> T014 -> T015 -> T016

US2 done + T012/T013 done -> README T017
T014 done -> final automated gates T018
T015 + T016 + T017 + T018 done -> final scope/evidence review T019
```

US2 and US3 both need the working filter from US1; US3 does not require US2 implementation changes. Their early test work touches different files and can overlap. Final combined validation waits for both. Do not invent independent delivery of preservation tests before the filter exists.

### Exact Task Prerequisites

| Task | Prerequisites | Reason |
|------|---------------|--------|
| T001 | None | Inspect existing setup. |
| T002 | T001 | Use confirmed project/model constraints. |
| T003 | T002 | Test with the new typed choices and metadata. |
| T004 | T003 | Extend the same test file without concurrent edits. |
| T005 | T004 | Implement after the core/edge assertions demonstrate failure. |
| T006 | T005 | Bind the typed state and computed collection. |
| T007 | T006 | Verify the completed MVP. |
| T008 | T007 | Integrate preservation checks with working filtering. |
| T009 | T008 | Extend the same app test file sequentially. |
| T010 | T009 | Verify all preservation/navigation cases. |
| T011 | T007 | Extend the component test file after US1 has finished using it. |
| T012 | T011 | Implement the newly tested status/markup contract. |
| T013 | T011 | Style the agreed control/layout contract independently of markup edits. |
| T014 | T010, T012, T013 | Run both test files only after all implementation/test edits settle. |
| T015 | T014 | Check the tested build behavior in a real browser. |
| T016 | T015 | Avoid concurrent use of the same browser and temporary validation fixtures. |
| T017 | T010, T012, T013 | Describe stable behavior; can overlap remaining validation. |
| T018 | T014 | Run gates after implementation edits settle; can overlap README work. |
| T019 | T015, T016, T017, T018 | Review all evidence and cleanup before final handoff. |

If browser/manual validation requires a code fix, rerun affected focused tests and final gates after that fix. A blocked manual check remains incomplete in this file and must be identified in the handoff; report T019 as blocked for full acceptance if required evidence remains unavailable.

### Within Each Story

- Write behavior tests before the corresponding new implementation and verify a meaningful failure rather than relying on missing imports or syntax errors.
- Existing-behavior preservation tests may already pass; do not intentionally break working behavior to force red tests.
- Use fresh catalog fixtures and provider overrides before component creation; never mutate production LESSONS or widen the model for test convenience.
- Keep shared progress and route configuration unchanged unless a concrete feature-caused regression requires a surgical fix.
- Run the smallest relevant selector while iterating; the final full gates remain required.

## Parallel Execution Examples

### User Story 1

US1 changes a single model, component, template, and shared test file with a direct dependency chain; no safe same-story parallel edit is claimed. Execute T003 -> T004 -> T005 -> T006 -> T007. Do not split simultaneous edits to src/app/lessons/lesson-list.spec.ts.

### User Story 2

After T007, preservation tests T008-T009 in src/app/app.spec.ts can overlap US3 accessibility-test authoring T011 in src/app/lessons/lesson-list.spec.ts. US2's own two test tasks remain serial because they edit the same file; T010 waits for them both.

### User Story 3

After T011, these tasks can run together:

```text
T012: Implement wrapper and live-status markup in src/app/lessons/lesson-list.html.
T013: Implement responsive native-control and focus styling in src/styles.css.
```

Agree on wrapper/control class names before the pair starts; T014 integrates and validates both. Do not run browser acceptance and screen-reader fixture changes concurrently.

After their prerequisites complete, README work T017 can overlap final automated checks T018 because it edits only README.md, not the tested source files.

## Implementation Strategy

### MVP First

Complete T001-T007 to deliver US1: the four fixed choices, typed metadata, local signal/computed filtering, exact matching, source ordering, and empty-result recovery. Demonstrate and test this increment independently. It is not the final release until preservation and full accessibility/responsive requirements are verified.

### Incremental Delivery

1. Establish metadata without altering existing lesson content or navigation.
2. Deliver US1 and its component tests.
3. Verify US2 preservation/navigation while authoring US3's independent accessibility assertions.
4. Add and integrate US3 markup/styles; perform browser and screen-reader validation.
5. Update README, run final test/build gates, and report complete evidence or remaining blockers.

## Coverage Map

| Requirement or outcome | Tasks |
|------------------------|-------|
| FR-001: options, default, re-entry/reload reset | T002, T003, T005, T006, T009, T010, T015 |
| FR-002/FR-003/SC-001/SC-002: exact results, All, one-step updates | T003-T007, T015 |
| FR-004: confirmed difficulty assignments | T002, T003 |
| FR-005: original relative ordering | T002-T007, T008 |
| FR-006/FR-007/SC-003: unchanged content, controls, global progress | T006, T008, T010, T015 |
| FR-008: existing navigation and fallbacks | T009, T010, T015 |
| FR-009/FR-010/SC-004: screenshot-guided responsive placement | T012, T013, T015 |
| FR-011/SC-005/SC-007: label, keyboard, focus, spoken feedback | T006, T011-T016 |
| FR-012/SC-006: zero matches and recovery | T004, T006, T007, T011, T012, T016 |
| FR-013: missing/unexpected metadata and exact capitalization | T002, T004, T005, T007 |
| Constitution and directly affected documentation | T001, T017-T019 |

## Notes

- No application changes, test runs, package installations, or commits are performed by this task-generation phase.
- No new service, component, route, backend endpoint, persistence layer, dependency, or compiler exception is planned.
- Use the supplied redlined screenshot for placement only; preserve written behavior and accessibility requirements.
- Mark tasks complete only after their requested implementation or validation is actually finished.

## Implementation Evidence (2026-11-30)

- T001-T015 and T017-T018 completed. Existing Node v26.13.0 satisfies the runtime declaration; no dependency installation or manifest changes were needed. The existing ignore file was extended to exclude environment files.
- The initial seven filtering tests failed because the dropdown was absent, then passed after implementation. Both new announcement assertions failed before the persistent status region was added, then passed.
- The router-history integration test required the standard Angular location mocks and initial navigation to register history events; all three app tests now pass without application routing changes.
- Final `npm test`: 12 tests passed in two files. Final `npm run build`: passed, including strict template checking. Lint is unavailable, not passed.
- Browser acceptance: HTTP 200 on the temporary development server; all four choices exercised at 320, 768, and 1024 CSS pixels with no horizontal overflow or clipped select text. Wide placement is right-aligned near the introductory paragraph; narrow placement wraps below the text. Existing grid rules and single-card behavior are retained.
- Observed selection-to-results updates were 7-34 ms during viewport checks and 11-30 ms with native keyboard selection. Tab reaches the labeled select and continues to the first card link; focus remains visible on the select during changes, including equal-count Intermediate/Advanced transitions.
- Real-browser detail-return, header navigation, and browser Back reset selection to All while retaining completion. Reload resets selection and progress. Root redirect and both fallback pages passed.
- The temporary server was stopped before the final test/build gates. No production catalog modifications or disposable runtime fixtures were used during browser validation.
- T016 is blocked: available tools can inspect accessibility structure and status updates but cannot verify actual screen-reader speech or interruption behavior. The DOM tests cover zero-result feedback, but spoken delivery remains unverified.
- T019 remains blocked for full acceptance by T016. Required automated and browser evidence is recorded above; manual assistive-technology acceptance must be completed before claiming every task is finished.

## Phase 7: Convergence

Assessment: 2026-11-30. Current source inspection and execution of the two test files (12 passing tests) and production build confirm the implemented filtering, typed metadata, native control, derived state, and navigation/progress integration. No application-code defect was demonstrated. Two partial verification obligations remain; these tasks continue T016 and T019 rather than authorizing unrelated refactoring. DOM assertions do not establish spoken delivery.

- [ ] T020 Complete the real screen-reader verification of src/app/lessons/lesson-list.html and record the browser/screen-reader combination, observed announcements, focus behavior, and pass/fail evidence in specs/001-dashboard-difficulty-filter/tasks.md; cover the accessible Difficulty name and selection, every option, equal-count Intermediate-to-Advanced changes, zero matches, recovery via All, and polite result-count/difficulty announcements without interrupted speech or focus movement. Continue T016 per FR-011, SC-007, US3/AC5, and plan: real assistive-technology validation (partial). Severity: HIGH; finding F1. Arrange a human-assisted check if the execution environment cannot observe speech; keep this task and T016 incomplete until actual evidence is available, and do not substitute DOM tests or infer failure solely from missing evidence. Restore any disposable catalog fixture before final gates.
- [ ] T021 After T020 and restoration of all temporary fixtures, complete the final acceptance review in specs/001-dashboard-difficulty-filter/tasks.md against specs/001-dashboard-difficulty-filter/spec.md and specs/001-dashboard-difficulty-filter/plan.md, reconcile T016/T019 with the actual evidence, and run npm test and npm run build on the final source; report lint as unavailable under package.json and angular.json rather than passing, and record any remaining blocker without claiming full convergence. Continue T019 per task:T019 and plan: final validation and evidence handoff (partial). Severity: LOW; finding F2. Depends on T020; no new application behavior or refactoring is requested.

## Phase 8: Convergence

Assessment: 2026-11-30, following the second implementation pass. Current source inspection, npm test (12 passing tests across two files), and npm run build (passed with strict template checking) demonstrate no application-code defect. Lint remains unavailable. Human-assisted verification was requested, but the responses did not identify a browser/screen-reader combination or describe observed speech, focus, zero-result setup, or fixture restoration. Consequently, the existing two partial verification obligations remain open. The following tasks carry forward T020/T021; they do not require duplicate testing once adequate evidence satisfies the corresponding earlier tasks, and they authorize no new application behavior.

- [ ] T022 Record sufficient human-observed screen-reader evidence in specs/001-dashboard-difficulty-filter/tasks.md to complete T016/T020 per FR-011, SC-007, US3/AC5, and plan: real assistive-technology validation (partial). Severity: HIGH; finding F1. Identify the browser and screen reader; record the accessible Difficulty name/current selection, count/difficulty speech for every option including equal-count Intermediate-to-Advanced and zero-result transitions, recovery through All, retained dropdown focus, and noninterruption of ongoing speech. Document the disposable zero-result fixture and its restoration. Keep T016/T020/T022 incomplete until actual observations are available; do not infer a code defect or successful spoken delivery from DOM assertions.
- [ ] T023 After T022 and restoration of temporary fixtures, complete the final acceptance review and reconcile T019/T021/T023 in specs/001-dashboard-difficulty-filter/tasks.md per task:T019, task:T021, and plan: final validation and evidence handoff (partial). Severity: LOW; finding F2. Depends on T022. Verify the final source with npm test and npm run build, report lint as unavailable, and record requirement coverage, cleanup, and any remaining blockers without claiming full convergence. No unrelated refactoring or application behavior is requested.
