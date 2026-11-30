# Implementation Plan: Dashboard Difficulty Filter

**Branch**: `001-dashboard-difficulty-filter` | **Date**: 2026-11-30 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-dashboard-difficulty-filter/spec.md`, including the three accepted clarifications.

**Scope**: Planning and design only. Application changes and task generation occur in subsequent phases.

## Summary

Add a labeled native difficulty dropdown above the lesson cards, following the supplied redlined screenshot: right-aligned near the introductory paragraph on wide screens and before the cards on narrow screens. Reuse existing lesson data, card components, styles, and completion store. Add typed difficulty metadata to the catalog and keep a component-local selection signal with a computed, order-preserving visible collection.

The fixed options are All, Beginner, Intermediate, Advanced. All includes every lesson; specific choices require exact metadata equality. Missing or unexpected metadata is visible only under All. The selection starts at All on every dashboard visit and reload. Filtering never changes shared progress, lesson URLs, or card content. A persistent polite status region announces result count and selection without moving focus.

## Technical Context

**Language/Version**: TypeScript ~6.0.0 with strict compiler and template checks; HTML and CSS.

**Primary Dependencies**: Existing Angular 22.3.0 standalone components, core signals/computed, RouterLink, and router providers. No dependency additions.

**Storage**: Static readonly lesson catalog and existing root-provided in-memory progress store. Filter state is component-local, with no URL, browser-storage, or backend persistence.

**Testing**: Existing Angular unit-test builder with Vitest ^4 and jsdom ^28; TestBed component and router integration tests. Browser keyboard, layout, and screen-reader validation supplements DOM tests.

**Target Platform**: Browser-based responsive application; validation widths are 320, 768, and 1024 CSS pixels. Node runtime must satisfy the existing engines: ^22.22.3, ^24.15.0, or ^26.0.0.

**Project Type**: Single frontend learning application; no backend or public data API.

**Performance Goals**: Selection results settle within one second, without a reload or apply action. One linear filter of the current four-item catalog; no caching or indexing layer.

**Constraints**: Preserve routing, catalog order, existing card content and grid rules, and progress semantics. Exact case-sensitive metadata matching; native keyboard access and visible focus; polite result announcements. No compiler weakening, broad casts, custom dropdown framework, or new state service.

**Scale/Scope**: Four existing lessons, one dashboard, three difficulty values and All. Changes are limited to metadata, list component/template, related global CSS, focused tests, and directly affected README guidance.

## Constitution Check

*Pre-research and post-design gates are both evaluated below. Design compliance does not claim implementation tests have passed.*

| Principle | Before research | After design |
|-----------|-----------------|--------------|
| I. Preserve application structure and routing | Pass: change the existing list, not the route map or bootstrap. | Pass: routes/providers, card/detail components, and global progress source remain unchanged; integration checks cover re-entry and existing fallbacks. |
| II. Follow established Angular patterns | Pass: standalone components, injected store, and core signals/computed already exist. | Pass: list owns its selection signal and computed view; existing typed card inputs/outputs and tracked control flow are reused. |
| III. Focused and accessible components | Pass: native label/select fits the list's responsibility. | Pass: explicit label, native selected state, visible focus, stable polite status, no focus movement, and responsive wrapper; browser and assistive-technology checks are specified. |
| IV. Test every behavior change | Pass: existing TestBed/Vitest setup can cover the change. | Pass: focused list tests and existing app integration tests cover filtering, malformed metadata, empty state, progress, and navigation; real browser checks cover DOM-test limitations. |
| V. Reuse dependencies and quality gates | Pass: no additional package is needed. | Pass: no manifest/config changes; implementation must pass npm test and npm run build. Lint is explicitly unavailable because no script or target exists. |

No constitution exceptions or unresolved design gates. This documentation-only phase requires artifact validation, not application test execution.

## Project Structure

### Documentation (this feature)

```text
specs/001-dashboard-difficulty-filter/
|-- spec.md
|-- plan.md
|-- research.md
|-- data-model.md
|-- quickstart.md
|-- checklists/requirements.md
|-- contracts/dashboard-filter.md
`-- tasks.md                      # Future /speckit-tasks output; not created here
```

### Source Code (repository root)

```text
src/
|-- app/
|   |-- app.spec.ts                # Extend navigation/progress integration coverage
|   `-- lessons/
|       |-- lesson.ts             # Difficulty types, fixed options, catalog metadata
|       |-- lesson-list.ts        # Component-local signal and computed results
|       |-- lesson-list.html      # Label/select, status, empty state, existing cards
|       |-- lesson-list.spec.ts   # New focused component tests
|       |-- lesson-store.ts       # Reused unchanged
|       |-- lesson-card.ts        # Reused unchanged
|       `-- lesson-card.html      # Reused unchanged
|-- styles.css                    # Responsive intro/filter wrapper, select, focus
README.md                         # Explain filtering and state lifecycle
```

**Structure Decision**: Keep the current single-application layout and colocate component tests with the list. Add no new runtime components, services, endpoints, or model files.

## Phase 0: Research Decisions

See [research.md](./research.md). Repository evidence resolves the state, data, routing lifecycle, styling, and testing decisions without external research or a dependency evaluation project.

## Phase 1: Design

### Metadata and Derived State

- Add a `LessonDifficulty` union and readonly fixed `DifficultyFilter` options in the existing lesson model file; do not duplicate them in another state layer.
- Add optional, readonly, typed difficulty metadata to `Lesson` so missing values have an explicit supported representation. Assign all four current records according to the confirmed mapping. Unexpected runtime values are not accepted into the TypeScript union or normalized by filtering.
- Initialize a `signal<DifficultyFilter>` to All on each `LessonList` instance. Derive `visibleLessons` with `computed`: All returns the full catalog, otherwise filter by strict equality without mutation or sorting.
- Use a template reference to read the native select value without a template event-target cast. Narrow the string against the fixed options before updating the typed signal; an impossible unknown selection must raise an explicit error rather than silently defaulting.
- Keep the full catalog and completion state in the unchanged `LessonStore`. The existing router recreates the list after navigation away, naturally resetting selection. Do not reset progress or add router subscriptions, route-reuse configuration, or storage.

See [data-model.md](./data-model.md) for field and lifecycle details.

### Template, Accessibility, and Placement

- Wrap the existing intro and new filter in a dashboard-specific layout container. Preserve the current intro text width and the unchanged `.lesson-grid` rules. Align the filter to the right/bottom near the paragraph at wide widths; wrap it below the intro on narrower widths.
- Use a native select with an associated visible Difficulty label and the four fixed options. Reuse theme variables for control styling and extend the existing focus-visible rule to select.
- Continue rendering the existing card component and completion bindings with `@for` tracking lesson ID; change only the collection being rendered. Add a visible no-matching-lessons message for zero results.
- Keep one results-status element mounted outside conditional results, with `role="status"`, polite live updates, and atomic count/selection text. Make it visually hidden if needed to preserve the screenshot's layout. Include selected difficulty in the text so equal-count filter changes still update feedback.
- Never move focus after selection. Do not announce the entire grid or duplicate the existing header completion status. Scope new test selectors to the dashboard's results status.

See the observable [UI contract](./contracts/dashboard-filter.md).

### Validation Design

- Add focused `LessonList` tests using existing TestBed/Vitest conventions and real native select change events. Assert rendered card titles/links and order, not component-private signals.
- Cover default All and exact option labels/values; each difficulty; transitions back to All; repeated choices; empty matching results; missing and unexpected metadata; preserved input order; visible label association, focus retention, and updated status text/attributes.
- Provide small per-test catalog fixtures by overriding `LessonStore` through TestBed before component creation. Use fresh lesson copies; keep production catalog immutable. Missing metadata is a normal typed fixture. For invalid runtime metadata, define the property on a fresh fixture at the runtime boundary without `any` or double casts; do not widen the production model to arbitrary strings for tests.
- Extend the existing app integration tests for completion through hide/show, global total preservation, navigation through card/return/header links, and reset after route re-entry. Use the test location/history facilities for a browser-Back regression, with browser validation as well. Retain the current root redirect, parameter-change, missing-lesson, and unknown-page tests.
- jsdom can verify association, focus retention, status content, and route lifecycle; it cannot prove native popup keyboard behavior, CSS geometry, spoken announcements, or page reload semantics. Validate those in a real browser at all three required widths, including browser Back and a full reload.
- Run the focused component/integration selection while implementing, then `npm test` and `npm run build` before acceptance. Report lint as unavailable. Record actual outcomes, including any unperformed manual checks, rather than treating test presence as proof of accessibility.

The runnable acceptance guide is [quickstart.md](./quickstart.md). No task file is generated in this phase.
