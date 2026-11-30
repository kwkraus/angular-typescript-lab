# Validation Guide: Dashboard Difficulty Filter

This is the implementation acceptance guide, not a claim that the feature is already implemented. Expected choices and results are in the [UI contract](./contracts/dashboard-filter.md); test data and lifecycle rules are in the [data model](./data-model.md).

## Prerequisites

- Use the existing repository and a Node version satisfying `^22.22.3 || ^24.15.0 || ^26.0.0`.
- Run commands from the repository root in PowerShell.
- Reuse installed dependencies. On a fresh checkout, or after a missing-dependency failure, restore the lockfile dependencies with `npm ci`; no new package is required for this feature.
- Use a real browser for layout and native keyboard checks, and a screen reader for spoken-feedback checks. jsdom assertions are not a substitute for these checks.

## Automated Checks After Implementation

Start with the focused component and app integration tests:

```powershell
npm test -- --include="app/lessons/lesson-list.spec.ts" --include="app/app.spec.ts"
```

The Angular unit-test builder resolves include patterns relative to `src`. The list test file is to be created during implementation; it does not exist at planning time.

Before acceptance, run the established gates:

```powershell
npm test
npm run build
```

Expected: all tests pass, and the production build passes TypeScript and strict template checks. Lint is unavailable: the repository has no lint script or Angular lint target. Do not install lint tooling for this feature or describe lint as passing.

### Required Automated Scenarios

| Area | Observable assertions |
|------|-----------------------|
| Default and options | Associated visible Difficulty label; native select defaults to All; all four labels and values appear in exact order/case; all four existing cards render in order. |
| Each selection | Dispatch actual native select change events; compare exact rendered title/link sequences with the UI contract for every choice; return to All and verify restoration. |
| Ordering | Use a fresh fixture with interleaved matching/nonmatching records; verify source order is preserved and repeated changes do not duplicate cards. |
| Malformed metadata | Fresh fixtures with missing, empty, lowercase, whitespace-padded, and unrecognized difficulty appear only under All, in original positions; valid exact values still match. |
| Empty results | Override the catalog with a small typed fixture lacking a selected difficulty; assert zero cards, explanatory message, selected option retained, zero-result feedback, and recovery via All. Include an empty catalog boundary. |
| Accessibility structure | Label association, native select semantics, retained focused element after change, persistent polite/atomic status containing count and choice, including same-count Intermediate-to-Advanced transitions and zero results. |
| Completion | Complete a visible lesson, hide/show it, and verify state; toggle completion while filtered and verify header remains based on all four lessons. |
| Navigation | Activate a filtered card link, return via detail and header links, and verify All on each re-entry with progress retained. Exercise location/history back behavior and preserve existing root/fallback/parameter tests. |

Use the existing TestBed, Vitest, and app-config conventions. Override the injected store's catalog with fresh per-test data before component creation rather than mutating `LESSONS`, exposing private signals, or weakening production types. Unexpected runtime metadata can be placed on fresh test fixtures at a runtime property boundary without broad casts.

## Browser Acceptance

Start the existing development server:

```powershell
npm start
```

Open `http://localhost:4200/lessons`. Verify the server is responsive before browser validation.

1. Compare every option's card count/title order with the [UI contract](./contracts/dashboard-filter.md). Confirm each change finishes within one second, with no apply step or reload.
2. Select Beginner, complete a lesson, switch away and back, and confirm the state is retained. The header must report completion against four lessons throughout.
3. Open a filtered card, return using Back to lessons, then repeat using site navigation and browser Back. Each dashboard re-entry must show All, without losing progress.
4. Choose a specific difficulty and reload. All must be selected and progress must reset as it did before this feature. Test both direct `/lessons` entry and the existing root redirect.
5. At viewport widths 320, 768, and 1024 CSS pixels, inspect the label, select, intro, and cards. Confirm no overlap or clipped control text and no horizontal page overflow. At 1024 the filter should be right-aligned beside the intro near the paragraph; at 320 it should sit below the text and before cards.
6. Confirm the card grid still uses its existing auto-fit behavior, including the single-match case, and the existing links/buttons and card text remain unchanged.
7. With keyboard only, Tab to the select, confirm visible focus, use the platform's native selection keys to choose every option, then Tab onward to a visible card link. Focus must not jump to results on change.
8. With a screen reader, verify the control is announced as Difficulty with its current selection. Change filters, including Intermediate to Advanced, and confirm the new count and difficulty are announced politely without moving focus or interrupting current speech.
9. Verify missing lesson and unknown-page behavior remains unchanged by visiting `/lessons/missing` and `/missing`.

Use isolated component fixtures for zero matches and malformed metadata; do not add a production debug switch or leave the real catalog modified. If manual assistive-technology verification of zero results is needed, temporarily use a disposable local test catalog and restore it before acceptance.

## Record Evidence

Record command outcomes, browser/viewport checks, selection-update timing, and screen-reader observations with implementation results. Report any unavailable browser or assistive-technology checks explicitly; DOM tests prove structure and updates but not spoken delivery or visual geometry. This planning phase runs no application quality gates because it changes documentation only.
