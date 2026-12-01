# Repository context

Angular TypeScript Lab is a small, browser-only learning app for tracing Angular concepts end to end. It uses Angular/CLI 22.3, TypeScript 6.0, and npm (`package-lock.json`). The lesson catalog is static; completion is intentionally in memory and resets on refresh.

For Spec Kit work, consult the constitution at `.specify/memory/constitution.md` when present. Project principles belong there; this file documents repository mechanics.

## Commands

Run from the repository root with Node.js matching `package.json` engines (`^22.22.3 || ^24.15.0 || ^26.0.0`); CI uses Node 24.

| Task | Command |
| --- | --- |
| Install locked dependencies | `npm ci` |
| Development server (localhost:4200) | `npm start` |
| Production build and strict template checking | `npm run build` |
| Full test suite, without watching | `npm test` |
| One test file (glob relative to `src`) | `npm test -- --include "**/app.spec.ts"` |
| One named test | `npm test -- --filter "updates when a route parameter changes"` |

Test file and name selectors can be combined. Tests use Angular's `@angular/build:unit-test` builder with Vitest and jsdom; run them through `npm test` so Angular compilation and TestBed setup are applied. `.github/workflows/check.yml` runs `npm ci`, `npm run build`, and `npm test` on pushes and pull requests.

## Architecture

- `src/main.ts` bootstraps the standalone `App` with `appConfig`. `app.config.ts` owns application-wide providers. The app shell in `app.html` keeps navigation and completion status mounted while `RouterOutlet` swaps pages.
- `app.routes.ts` redirects `/` to `/lessons`, then matches the list, `/lessons/:id`, and finally the wildcard page. `withComponentInputBinding()` maps `:id` to `LessonDetail.id`; its `computed` lookup reacts when the router reuses the component for a different ID. A missing lesson is a detail-page state, distinct from the wildcard "Page not found" page.
- `lessons/lesson.ts` defines the readonly `Lesson` contract and `LESSONS` catalog. Adding a catalog entry automatically supplies a list card and detail URL; no per-lesson route is needed. Keep its source-file reference and exercise aligned with the actual code.
- The root-provided `LessonStore` is shared by the shell, list, and detail page. It exposes the catalog and lookups, stores completed IDs in a private signal, and derives the header count with `computed`. Update the signal with a new `Set`, not an in-place mutation.
- `LessonCard` is presentational: required signal inputs receive the lesson and completion state, and `output<Lesson>()` emits the selected lesson. The list owns the call to `store.toggle`; the detail page calls the same store directly.

## Codebase conventions

- Components are standalone with explicit template dependencies in `imports`, `lab-` selectors, and short filenames/classes such as `lesson-detail.ts` / `LessonDetail` rather than `*.component.ts`. Templates are adjacent HTML files except the small inline not-found page.
- Use the existing signal APIs (`input`, `output`, `signal`, `computed`) and `inject`. Template-only component members are `protected readonly`; input/output members are `readonly`. Templates use `@if` with an alias to narrow optional data and `@for` tracked by `lesson.id`.
- TypeScript and Angular template/injection checks are strict in `tsconfig.json`. Keep the readonly lesson model and typed input/output boundaries intact.
- Shared layout and component styles live in `src/styles.css`. Theme tokens (`--cp-*`) and early theme selection live in `src/index.html`: `scoutTheme` overrides the system color-scheme preference via `data-theme`. Use those tokens so light and dark styling stay consistent.
- `src/app/app.spec.ts` exercises the real app and router through `TestBed.configureTestingModule(appConfig)`, `Router.navigateByUrl`, and `fixture.whenStable()`. Tests select completion buttons by their `Complete: <title>` accessible label, check `aria-pressed`, and read the header's `role="status"`. Catalog changes affect hard-coded totals and titles in these tests.
- Direct visits to client routes require the deployment host to serve `index.html` as the SPA fallback.
