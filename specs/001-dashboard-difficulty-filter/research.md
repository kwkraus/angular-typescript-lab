# Research: Dashboard Difficulty Filter

**Date**: 2026-11-30
**Scope**: Repository-grounded design decisions; no unresolved technical clarification remains.

## 1. State Ownership

**Decision**: Use a component-local selection signal and a computed visible collection in the existing `LessonList`.

**Rationale**: [LessonStore](../../src/app/lessons/lesson-store.ts) already demonstrates `signal`, `computed`, and immutable shared progress updates. [LessonList](../../src/app/lessons/lesson-list.ts) already injects that store. The filter belongs to the dashboard visit, not shared progress. A computed filter preserves order and avoids independently maintained result state.

**Alternatives considered**: A root-provided filter signal would outlive the visit and need explicit resets. A copied mutable result list risks stale state. RxJS, forms libraries, and a new state service are unnecessary for one native control.

## 2. Metadata and Exact Matching

**Decision**: Define the three difficulty literals, All-inclusive filter type, and fixed options alongside [Lesson and LESSONS](../../src/app/lessons/lesson.ts). Add optional typed metadata; explicitly assign every current lesson.

**Rationale**: Optional metadata models the clarified missing-value behavior without duplicating lesson data. Exact equality excludes missing, empty, whitespace-padded, differently capitalized, and unknown runtime values from specific filters. All bypasses the predicate, so no card becomes inaccessible. Production type safety remains narrow even though malformed runtime inputs are defensively covered.

**Alternatives considered**: Arbitrary string types weaken valid authoring. Lowercasing, trimming, or defaulting malformed data contradicts FR-013. Separate difficulty lookup maps duplicate stable lesson identities and create synchronization work. An external schema/validation package is unnecessary for this static catalog.

## 3. Navigation Lifecycle

**Decision**: Rely on default route component lifetime for resets. Do not persist filter state in the store, URL, or browser storage.

**Rationale**: [app.routes.ts](../../src/app/app.routes.ts) maps the dashboard and detail to separate components; [app.config.ts](../../src/app/app.config.ts) configures the default router with component-input binding and no custom reuse strategy. Leaving the dashboard destroys its local state; re-entry initializes All. Existing shared progress remains in the root-provided store.

**Alternatives considered**: Navigation event subscriptions, reset services, and custom reuse policies would introduce lifecycle complexity without a requirement. Session/local storage and query parameters contradict the chosen reset behavior.

## 4. Accessible Native Control and Result Feedback

**Decision**: Use label/select/option, keep focus on the select, and maintain a separate polite atomic results-status region.

**Rationale**: Native select supplies keyboard operation, role, and selected-state semantics without custom widget code. The clarified result feedback includes both count and selected difficulty, including zero. A stable status node enables updates without focusing results. The [existing header](../../src/app/app.html) has a distinct completion status that must remain unchanged.

**Alternatives considered**: A custom ARIA combobox adds substantial keyboard/focus work. Moving focus to results contradicts the clarification. Announcing the entire card grid is noisy. DOM attribute assertions alone do not prove actual screen-reader speech, so manual assistive-technology verification remains an acceptance check.

## 5. Screenshot Placement and Responsive Layout

**Decision**: Add a scoped intro/filter wrapper while preserving existing intro text constraints and card-grid rules. Reuse theme variables, native control styling, and the established focus outline.

**Rationale**: The supplied redline places the control above the cards at the right of the intro paragraph. [styles.css](../../src/styles.css) constrains `.intro` to 46rem and gives `.lesson-grid` an auto-fit layout. The wrapper can accommodate the new control without changing the card layout or adding a new styling system.

**Alternatives considered**: Absolute positioning and fixed screenshot coordinates risk overlap at smaller widths. Placing the control inside a card or in the site header departs from the placement guidance. Changing grid columns would violate responsive preservation.

## 6. Tests and Quality Gates

**Decision**: Add colocated list component tests and extend [app.spec.ts](../../src/app/app.spec.ts). Use the existing Angular builder, Vitest, jsdom, and TestBed, followed by browser/manual acceptance checks.

**Rationale**: [package.json](../../package.json) defines `npm test` as `ng test --watch=false` and `npm run build` as `ng build`; [angular.json](../../angular.json) selects the Angular unit-test builder and production build by default. The installed builder schema supports repeated `--include` filters relative to the source root. The current [compiler configuration](../../tsconfig.json) enables strict TypeScript and template checks. No lint script or lint target exists.

**Alternatives considered**: Adding another test runner, browser dependency, lint stack, or dependency upgrades would broaden this feature. jsdom-only acceptance would leave geometry, native popup keyboard operation, and spoken feedback unverified.

## Resolution Summary

All decisions are supported by local source/configuration and the accepted specification. No external API contract, migration, infrastructure change, package installation, or unresolved research item is required. Application execution is deferred to implementation because this phase changes documentation only.
