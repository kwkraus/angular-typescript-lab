---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "react-frontend-stack", "opt_in": "tfo-standards/02-technical-architecture/react-frontend/react-frontend-stack.opt-in.md", "phases": ["inception", "plan"], "triggers": ["React explicitly confirmed as the frontend framework"]}}
---
# React Frontend Tech Stack Rules

## Overview

These rules define the **mandatory technology choices** for React-based frontend applications. When React is selected as the frontend framework, these technology constraints are enforced as blocking rules across all applicable AI-DLC stages.

React (Vite) + Redux is the **Recommended** TfO frontend (see `02-technical-architecture/stack/approved-tech-stack.md`). Angular remains an accepted alternative where teams have existing Angular expertise — where a project uses Angular, see `02-technical-architecture/angular-frontend/angular-frontend-stack.md` instead.

**Enforcement**: These rules apply from the Design stage onward. The model MUST verify compliance with these technology choices before presenting the stage completion message to the user.

### Topology Applicability

| Rule Group | Topology A (AI/Agentic) | Topology B (Standard Web App) | Topology C (Backend Only) |
|---|:---:|:---:|:---:|
| Core Rules (TECH-REACT-01 to TECH-REACT-05) | UI container only | ✓ | N/A |
| Quality & Delivery Rules (TECH-REACT-06 to TECH-REACT-08) | UI container only | ✓ | N/A |

- React rules apply wherever a SPA frontend is part of the solution (Topology A UI container, Topology B bundled SPA).
- Topology C (Backend Service Only) has no frontend — these rules are N/A.

### Blocking Tech Stack Finding Behavior

A **blocking tech stack finding** means:
1. The finding MUST be listed in the stage completion message under a "Tech Stack Findings" section with the TECH-REACT rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the TECH-REACT rule ID, description, and stage context

### Cross-Referenced Standards

These React rules build on, and MUST be read together with, the following always-relevant standards. Where both apply, satisfy the **stricter** requirement:

| Concern | Authoritative Rules | Referenced By |
|---|---|---|
| **Approved Tech Stack** | `02-technical-architecture/stack/approved-tech-stack.md` (Frontend, Testing sections) | TECH-REACT-01, -06, -07 |
| **API Security (SPA Auth)** | `06-security-architecture/auth/security-auth.md` (AUTH-01 to AUTH-17) | TECH-REACT-05 |
| **Testing** | `05-operations-architecture/quality/quality-assurance.md` (QA-01 to QA-10) | TECH-REACT-07 |
| **API Performance** | `04-development-architecture/performance/api-performance-common.md` (PERF-01 to PERF-18) | TECH-REACT-05, -08 |
| **Globalization** | `04-development-architecture/globalization/globalization-standards.md` (G11N-01 to G11N-15) | TECH-REACT-01 |

---

## Core Rules

---

## Rule TECH-REACT-01: Framework, Build Tool & Language

**Rule**: The application SHALL use **React** (latest stable) with **Vite** as the build tool. The team SHALL choose between **TypeScript** or **JavaScript** as the development language during the design stage. No alternative frontend framework or bundler SHALL be used for new React projects.

Mandatory conventions:
- Use Vite (`vite`) for project creation, development server, and production builds
- Use functional components exclusively — class components are prohibited for new code
- Use React concurrent features where applicable (Suspense, transitions, `useTransition`, `useDeferredValue`). React 19+ introduces the React Compiler (automatic memoization), Actions, the `use()` hook, and improved Suspense — adopt these when the project targets React 19+
- Follow a feature-based or domain-driven folder structure (not flat file-type grouping at scale)
- Use `react-i18next` for internationalization (per approved-tech-stack i18n policy)

**If TypeScript is selected**:
- Use TypeScript with strict configuration (`"strict": true` in `tsconfig.json`)
- Use `.ts`/`.tsx` extensions for all application code
- Define explicit interfaces/types for props, state, and API responses
- Use typed hooks (`useAppSelector`, `useAppDispatch`) from a central `hooks.ts` file
- `any` type is prohibited — always use explicit interfaces or `unknown` with type narrowing

**If JavaScript is selected**:
- Use JSDoc annotations for documenting props, function signatures, and complex data structures
- Use PropTypes (`prop-types`) for runtime prop validation in all shared/reusable components
- Use `.js`/`.jsx` extensions for application code
- Configure ESLint with a strict ruleset (e.g., `eslint-config-airbnb` or equivalent) to compensate for lack of static typing
- Consider using `jsconfig.json` with `"checkJs": true` for basic type inference in IDE

Anti-patterns prohibited:
- Using Angular, Vue, Svelte, or other frontend frameworks
- Using Create React App (CRA) — deprecated, use Vite
- Using Webpack directly for new projects (Vite is mandatory)
- Using class components for new development
- File-type folder structure (`/components`, `/hooks`, `/utils` at root level) for applications with more than a handful of features
- (TypeScript only) Disabling strict mode (`"strict": false`) or using `any` type
- (JavaScript only) Missing PropTypes on shared components or missing JSDoc on exported functions

**Verification**:
- `vite.config.ts` (or `vite.config.js`) exists with valid Vite + React plugin configuration (`@vitejs/plugin-react`)
- If TypeScript: `tsconfig.json` has `"strict": true`; `package.json` lists `typescript`
- If JavaScript: ESLint is configured with strict ruleset; PropTypes are used on shared components; JSDoc annotations exist on exported functions
- `package.json` lists `react`, `react-dom`, and `vite` as dependencies
- No class component definitions exist in new code
- No Create React App (`react-scripts`) dependency exists in `package.json`
- No alternative frontend framework dependencies exist

---

## Rule TECH-REACT-02: State Management — Redux Toolkit

**Rule**: Global application state SHALL use **Redux Toolkit (RTK)** with **RTK Query** for server-state management. Local component state uses React's built-in hooks.

Mandatory conventions:
- Use **Redux Toolkit** (`@reduxjs/toolkit`) for global/shared application state
- Use **RTK Query** (`createApi` / `fetchBaseQuery`) for server state management (data fetching, caching, synchronization, optimistic updates)
- Use `createSlice` for defining reducers — never write plain Redux reducers with switch statements
- Use `createAsyncThunk` for side effects that are not data-fetching (RTK Query covers fetching)
- Use React's `useState` for simple local component state; `useReducer` for complex local state
- State SHALL be immutable — Redux Toolkit enforces this via Immer internally
- Use typed hooks (`useAppSelector`, `useAppDispatch`) from a central `hooks.ts` file for type safety
- Normalize entity state with `createEntityAdapter` where applicable

Anti-patterns prohibited:
- Using plain Redux without Redux Toolkit (excessive boilerplate, manual immutability)
- Using MobX, Zustand, Jotai, Recoil, or other global state libraries without documented ARB justification
- Direct state mutation outside of RTK slice reducers
- Business logic in components instead of slices, thunks, or service modules
- Using `useContext` + `useReducer` as a global state replacement for complex shared state
- Prop drilling through more than 2-3 levels without state lift, composition, or Redux
- Manual data fetching with `useEffect` + `fetch/axios` for CRUD that RTK Query should handle

**Verification**:
- `@reduxjs/toolkit` is listed in `package.json` as the global state management library
- RTK Query (`createApi`) is used for all primary data fetching and caching
- Reducers are defined with `createSlice`; no hand-written switch-case reducers
- Typed hooks (`useAppSelector`, `useAppDispatch`) are used for store access
- No alternative global state management libraries exist without documented justification

---

## Rule TECH-REACT-03: Component Architecture & Patterns

**Rule**: The application SHALL follow a well-defined component architecture with functional components, custom hooks, and clear separation of concerns.

Mandatory conventions:
- Use functional components with hooks exclusively
- Separate container components (state-connected, data-fetching) from presentational components (props-only, pure rendering)
- Encapsulate reusable logic in custom hooks (`useXxx` naming convention)
- Use `React.memo()` for expensive presentational components that receive stable props
- Use `useMemo` and `useCallback` judiciously — only where profiling shows unnecessary re-renders or expensive computations. Note: if the project enables the **React Compiler** (React 19+), manual `useMemo`/`useCallback`/`React.memo` are largely unnecessary — the compiler handles memoization automatically. In that case, remove manual memoization wrappers unless the compiler explicitly opts out of a component.
- Follow single-responsibility principle — one component, one purpose
- Co-locate related files (component, styles, tests, types) in feature folders
- Use composition patterns (children, render props) over Higher-Order Components (HOCs)

Anti-patterns prohibited:
- God components handling multiple responsibilities (>200 lines of JSX is a strong signal)
- Direct API calls or side effects in presentational components
- Prop drilling through more than 2-3 component levels without composition or state management
- Inline anonymous functions in JSX passed to memoized children (defeats memoization)
- Deeply nested ternary expressions in JSX — extract to named components or early returns
- Logic-heavy `useEffect` hooks that should be extracted into custom hooks or thunks

**Verification**:
- Components follow container/presentational separation
- Custom hooks encapsulate reusable business logic
- No direct API calls exist in presentational components
- `React.memo()` is applied to expensive leaf components receiving stable props
- Component files follow feature-based folder organization
- No prop drilling beyond 2-3 levels without composition or Redux

---

## Rule TECH-REACT-04: Routing and Navigation

**Rule**: Application routing SHALL use **React Router** (latest stable version) with lazy-loaded route components and data loaders.

Mandatory conventions:
- Use React Router (latest stable) with the data router API (`createBrowserRouter` / `RouterProvider`). Always target the latest stable release — currently v7 (the Remix merge) with its framework mode, route modules, and enhanced data APIs.
- Implement lazy loading for route components via `React.lazy()` + `<Suspense>` for code splitting
- Use route loaders and actions for data pre-fetching and mutations (data APIs)
- Implement authentication guards via loader functions (redirect if unauthenticated) or a `<ProtectedRoute>` wrapper
- Use error boundaries (`errorElement`) for route-level error handling
- Organize routes in a dedicated routes file/folder; use nested routes for layout inheritance

Anti-patterns prohibited:
- Eager loading of all route components without code splitting (single monolithic bundle)
- Missing authentication checks on protected routes
- Navigation via direct `window.location` manipulation for internal routes
- Using legacy React Router patterns (`<Switch>`, `component` prop) from older versions in new projects
- Deeply nested route configurations without modular route files
- Data fetching in `useEffect` inside route components when route loaders would be cleaner

**Verification**:
- Routes are defined using React Router (latest stable) `createBrowserRouter`
- Route components use `React.lazy()` with `<Suspense>` for code splitting
- Route loaders handle data pre-fetching for route transitions
- Authentication guards redirect unauthenticated users
- `errorElement` handles route-level errors gracefully
- No `window.location` assignments for internal navigation

---

## Rule TECH-REACT-05: Authentication — MSAL / OAuth2 with PKCE

**Rule**: SPA authentication SHALL use **MSAL React** (`@azure/msal-react`) with **Authorization Code Flow + PKCE**. The application MUST NOT use implicit flow or store tokens in `localStorage`.

Mandatory conventions:
- Use `@azure/msal-browser` + `@azure/msal-react` for authentication with the configured Identity Provider
- Configure **Authorization Code Flow with PKCE** (`responseType: "code"`) — implicit flow is prohibited
- Store tokens in-memory (MSAL's default) or `sessionStorage` — NEVER in `localStorage` (XSS-accessible)
- Use MSAL's `acquireTokenSilent` for token renewal with fallback to `acquireTokenRedirect`/`acquireTokenPopup`
- Protect routes with `<MsalAuthenticationTemplate>` or custom auth-guard logic in route loaders
- Include the access token in API requests via an HTTP interceptor or RTK Query `prepareHeaders`
- Implement proper logout (clear session, revoke tokens at IdP)

Anti-patterns prohibited:
- Implicit flow (`response_type=token`) — security risk, prohibited
- Storing tokens in `localStorage` (XSS attack vector)
- Custom authentication flows without MSAL (session cookies, homegrown JWT management)
- API keys for user-facing authentication
- Hardcoded client secrets in frontend code (SPA is a public client — no secrets)
- Missing token refresh logic (users experience unexpected logouts)

**Verification**:
- `@azure/msal-browser` and `@azure/msal-react` are in `package.json`
- MSAL configuration uses Authorization Code Flow + PKCE
- No tokens stored in `localStorage`
- Protected routes enforce authentication before rendering
- API requests include bearer tokens via interceptor/`prepareHeaders`
- No client secrets exist in frontend source code

---

## Rule TECH-REACT-06: Styling and UI Component Library

**Rule**: The application SHALL declare a consistent styling approach and UI component library. The team chooses whether to use **TfO Groove 2.0** or an alternative library during the design stage. Note: Groove 2.0 is JavaScript-only and does not support TypeScript.

**Option A — TfO Groove 2.0 (`tfo-groove`)**:
- Use Groove 2.0 as the primary UI component library
- Groove is JavaScript-only.
- Pair with CSS Modules for custom styling beyond Groove's components
- Follow Groove's design tokens for theming consistency

**Option B — Alternative UI Component Library** (when Groove is not selected):

Supported alternatives (user selects during design):
- **Material UI (MUI)** — comprehensive component library with built-in TypeScript support, theming engine, and accessibility. Best for enterprise apps requiring a polished design system out of the box.
- **React Bootstrap** — Bootstrap components rebuilt for React with full TypeScript support. Best for teams familiar with Bootstrap's grid system, utility classes, and responsive patterns.

**Mandatory conventions (regardless of choice)**:
- A single UI component library SHALL be chosen and documented — no mixing without clear domain boundaries
- Consistent theming via CSS custom properties, design tokens, or the library's theming system
- Responsive design using CSS Grid, Flexbox, and the chosen framework's responsive utilities
- Accessibility (WCAG 2.1 AA) SHALL be maintained across all components
- Use `rem` units for sizing (not `px`) to support browser zoom and accessibility scaling
- Colors SHALL reference design tokens or CSS custom properties — no hardcoded hex/rgb values in component files

**Styling approach (paired with the chosen UI library)**:
- **CSS Modules** (`.module.css` / `.module.scss`) — scoped CSS, zero-runtime, recommended for most projects
- **Tailwind CSS** — utility-first, rapid prototyping, design-token integration via `tailwind.config`
- **CSS-in-JS** (styled-components, Emotion) — permitted only if the selected UI library requires it (e.g., MUI uses Emotion internally); avoid adding standalone CSS-in-JS if not library-mandated

Anti-patterns prohibited:
- Mixing multiple UI component libraries without clear domain boundaries
- Inline styles for layout or theming (except dynamic computed values from JS)
- Global CSS that leaks between components (use CSS Modules or library-scoped styles)
- Hardcoded color values — use design tokens or CSS custom properties
- `!important` overrides without documented justification
- Adding Groove 2.0 to a TypeScript project without documenting the type-safety trade-off
- Using CSS-in-JS runtime libraries when CSS Modules or Tailwind would suffice (unnecessary runtime overhead)

**Verification**:
- The chosen UI library is listed in `package.json` with documented justification
- A single styling strategy is documented and consistently applied
- Components are responsive across defined breakpoints
- Accessibility audit passes WCAG 2.1 AA criteria for custom components
- No unscoped global CSS that could affect other components
- Colors reference design tokens or CSS custom properties
- If Groove is selected with TypeScript: type-safety trade-off is documented

---

## Rule TECH-REACT-07: Testing Strategy

**Rule**: The application SHALL implement a comprehensive testing strategy covering unit, component, and end-to-end tests using approved tools.

Mandatory conventions:
- Unit tests using **Vitest** (recommended — Vite-native, fast) or **Jest** (established alternative)
- Component tests using **React Testing Library** (`@testing-library/react`) — test behavior, not implementation
- User interaction simulation with `@testing-library/user-event`
- End-to-end tests using **Playwright** (see approved-tech-stack.md)
- Minimum code coverage thresholds defined in project configuration (per QA-05 target)
- Test files co-located with source files (`.test.tsx` or `.spec.tsx` convention)
- Use MSW (`msw`) for API mocking in component and integration tests
- Tests MUST be deterministic and reproducible (no flakiness from timing or ordering)

Anti-patterns prohibited:
- Using Enzyme (deprecated, incompatible with modern React)
- Testing implementation details (internal state, instance methods)
- Snapshot-heavy testing without behavioral assertions
- Missing tests for custom hooks and complex utility functions
- Hardcoded test data without factories or builders
- E2E tests that depend on specific backend state without setup/teardown
- `render` + manual DOM queries instead of Testing Library's accessible queries (`getByRole`, `getByLabelText`)

**Verification**:
- Vitest or Jest is configured in `vite.config.ts` or dedicated config
- React Testing Library is used for component tests (no Enzyme)
- MSW is configured for API mocking in tests
- Test files exist for custom hooks, complex components, and utility functions
- E2E framework (Playwright) is configured with baseline tests
- Code coverage thresholds are defined and enforced in CI
- Tests use accessible queries (`getByRole`, `getByLabelText`, `getByText`)

---

## Rule TECH-REACT-08: Build, Bundle & Deployment

**Rule**: The application SHALL use **Vite** for builds with environment-based configuration, production optimization, code splitting, and bundle monitoring.

Mandatory conventions:
- Use Vite's production build (`vite build`) with default optimizations (tree-shaking, minification, code splitting via Rollup)
- Configure environment variables via `.env` files with `VITE_` prefix (required for client exposure). **SECURITY WARNING**: Any variable prefixed with `VITE_` is statically embedded in the client bundle at build time and is publicly readable by anyone who inspects the page source or bundle. NEVER put secrets, API keys, credentials, or tokens in `VITE_` variables.
- Use `React.lazy()` + dynamic imports for route-level code splitting
- Configure bundle size budgets (via `rollup-plugin-visualizer` or a CI size-check step)
- Use content-hashed filenames for long-term caching (`[name].[hash].js`)
- Configure proper cache headers in deployment (immutable for hashed assets, no-cache for `index.html`)
- Enable Gzip/Brotli compression at the CDN/reverse-proxy level
- Docker multi-stage builds: build stage (Node) + serve stage (Nginx Alpine or similar static server)

Anti-patterns prohibited:
- Using Webpack, Parcel, or other bundlers for new React projects (Vite is mandatory)
- Environment-specific values hardcoded in source files
- Missing code splitting (single monolithic bundle for large apps)
- Missing production build optimizations
- Ignoring bundle size growth without monitoring
- Serving uncompressed assets in production
- Using `REACT_APP_` prefix (CRA convention — use `VITE_` with Vite)
- Storing secrets, API keys, credentials, or tokens in `VITE_` environment variables — they are embedded in the client bundle and publicly visible

**Verification**:
- `vite build` produces optimized production output with code splitting
- Environment variables use `VITE_` prefix and `.env` files
- Route-level code splitting is implemented via `React.lazy()`
- Bundle size is monitored (visualizer, CI budget check, or both)
- Production output uses content-hashed filenames
- Dockerfile uses multi-stage build (build + serve)
- No alternative bundler configuration exists

---

## Rule TECH-REACT-09: Error Handling & Error Boundaries

**Rule**: The application SHALL implement a comprehensive, layered error handling strategy using React Error Boundaries for rendering errors, try-catch for async operations, and a centralized error reporting mechanism.

Mandatory conventions:

**Error Boundaries (rendering errors)**:
- Implement a global `<ErrorBoundary>` component at the application root to catch unhandled rendering errors and display a graceful fallback UI
- Implement route-level error boundaries (React Router `errorElement`) so a failure in one route does not crash the entire application
- Implement feature-level error boundaries around critical sections (dashboards, forms, third-party widgets) to isolate failures
- Error boundaries MUST log the error (component stack + error message) to a centralized error reporting service
- Fallback UI MUST be user-friendly — provide a clear message, retry action, and navigation to a safe state

**Async Error Handling (data fetching, side effects)**:
- All async operations (API calls, thunks, RTK Query error states) MUST handle errors explicitly
- RTK Query endpoints MUST handle `isError` state in consuming components with user-friendly feedback
- Async thunks MUST use try-catch with `rejectWithValue` to return structured error payloads
- Errors from API calls MUST be mapped to user-friendly messages — never expose raw server errors, status codes, or stack traces to users
- Implement a centralized error-to-message mapping utility (maps HTTP status codes and error codes to localized user-facing messages)

**Global Error Reporting**:
- Implement a centralized error logging service (wrapper around the team's monitoring tool — e.g., Application Insights, Sentry, Datadog)
- ALL unhandled errors (from error boundaries and unhandled promise rejections) MUST be reported with context: user ID (anonymized), route, component stack, timestamp, and correlation ID
- Register a global `window.onerror` and `window.onunhandledrejection` handler as a safety net for errors that escape React's tree
- Error reports MUST NOT include sensitive data (tokens, PII, credentials)

**Notification and Recovery**:
- Show user-friendly error messages via a toast/notification system — never show raw technical errors
- Provide recovery actions where possible (retry button, refresh, navigate back)
- Implement optimistic update rollback for failed mutations (RTK Query handles this via `onQueryStarted`)
- Track error frequency — if a component errors repeatedly, degrade gracefully rather than retry infinitely

Anti-patterns prohibited:
- Missing error boundaries — unhandled rendering errors crash the entire app with a white screen
- Empty catch blocks that swallow errors silently without logging or user feedback
- Exposing raw API error messages, HTTP status codes, or stack traces in the UI
- Using `console.error` as the only error reporting mechanism in production
- Missing error state handling for RTK Query hooks (`isError` ignored)
- Retrying failed operations infinitely without backoff or circuit-breaking
- Catch-all error handlers that hide the root cause (e.g., showing "Something went wrong" for every error without logging specifics)

**Verification**:
- A global `<ErrorBoundary>` exists at the application root with a user-friendly fallback
- Route-level error handling is implemented via React Router `errorElement`
- All RTK Query hook usages handle `isError` with user feedback
- Async thunks use try-catch with `rejectWithValue`
- A centralized error logging/reporting service is configured and receives error reports
- `window.onerror` and `window.onunhandledrejection` handlers are registered
- No raw error messages or stack traces are visible to end users
- Error reports exclude sensitive data (tokens, PII)

---

## Rule TECH-REACT-10: Effect Lifecycle & Resource Cleanup

**Rule**: Every `useEffect` that creates a subscription, timer, event listener, or in-flight request MUST return a cleanup function that tears down the resource. Components MUST NOT leak resources on unmount.

Mandatory conventions:

**Cleanup return function**:
- Every `useEffect` that registers an event listener (`addEventListener`) MUST return a function that calls `removeEventListener` with the same reference
- Every `useEffect` that starts a timer (`setInterval`, `setTimeout`) MUST return a function that calls `clearInterval` / `clearTimeout`
- Every `useEffect` that subscribes to a WebSocket, EventSource, or observable MUST return a function that closes/unsubscribes
- Every `useEffect` that initiates a fetch or async operation MUST use an `AbortController` and call `abort()` in the cleanup to cancel in-flight requests on unmount or dependency change

**Dependency arrays**:
- All `useEffect` hooks MUST specify a dependency array — an effect without a dependency array re-runs on every render and is almost always a bug
- Dependencies MUST be exhaustive — include every reactive value referenced inside the effect (ESLint `react-hooks/exhaustive-deps` rule MUST be enabled and enforced)
- Use empty dependency array `[]` ONLY for one-time setup/teardown effects (mount/unmount)

**Effect discipline**:
- Keep effects focused and single-purpose — one effect per concern (don't combine unrelated subscriptions in a single `useEffect`)
- Do NOT use `useEffect` for derived state computation — use `useMemo` or compute inline during render
- Do NOT use `useEffect` to synchronize state that could be computed from existing state/props — this causes unnecessary re-renders
- Do NOT use `useEffect` for event handlers — attach handlers directly to JSX elements or use callback refs
- Prefer route loaders (React Router) or RTK Query over `useEffect` + `fetch` for data fetching

**AbortController pattern (mandatory for async effects)**:
```javascript
useEffect(() => {
  const controller = new AbortController();

  async function fetchData() {
    try {
      const response = await fetch(url, { signal: controller.signal });
      const data = await response.json();
      setData(data);
    } catch (error) {
      if (error.name !== 'AbortError') {
        // Handle real errors — ignore abort
        setError(error);
      }
    }
  }

  fetchData();

  return () => controller.abort(); // Cleanup: cancel on unmount or dep change
}, [url]);
```

Anti-patterns prohibited:
- `useEffect` without a cleanup function when the effect creates subscriptions, timers, or in-flight requests — causes memory leaks
- Missing dependency array on `useEffect` — causes the effect to re-run every render
- Incomplete dependency arrays with `// eslint-disable-next-line react-hooks/exhaustive-deps` to suppress warnings without justification
- Using `useEffect` for derived state (`useEffect` + `setState` that could be a `useMemo` or inline computation)
- Using `useEffect` as an event handler (running logic "when X changes" instead of attaching to the actual user event)
- Fetch calls inside `useEffect` without `AbortController` — causes race conditions and "state update on unmounted component" warnings
- Multiple unrelated concerns combined in a single `useEffect` — makes cleanup error-prone

**Verification**:
- Every `useEffect` that creates a subscription or timer returns a cleanup function
- Every async `useEffect` uses `AbortController` with cleanup
- All `useEffect` hooks have explicit dependency arrays
- ESLint `react-hooks/exhaustive-deps` rule is enabled and has zero suppressions without justification
- No `useEffect` + `setState` patterns that should be `useMemo` or inline computation
- Effects are single-purpose — one concern per `useEffect`
- No resource leaks detectable via React StrictMode double-invocation (StrictMode SHOULD be enabled in development)

---

## Rule TECH-REACT-11: Frontend Performance Optimization

**Rule**: The application SHALL implement frontend performance best practices covering rendering efficiency, asset optimization, input responsiveness, and runtime measurement. Performance MUST be treated as a feature — regressions are blocking findings.

Mandatory conventions:

**Rendering Performance**:
- Use list virtualization (`react-window`, `@tanstack/react-virtual`, or equivalent) for lists/tables rendering more than 50 items — never render unbounded DOM nodes
- Colocate state as close to where it's used as possible — avoid lifting state higher than necessary, which causes unnecessary subtree re-renders
- Use stable `key` props on list items — keys MUST be unique, persistent identifiers (not array indices unless the list is static and never reordered)
- Avoid creating new object/array references in render (inline `style={{}}`, inline `options={[...]}` as props) when those values are passed to memoized children
- Use `React.lazy()` + `Suspense` for heavy below-the-fold components (charts, editors, maps) — not just routes
- Use `startTransition` / `useTransition` for non-urgent state updates (search filtering, tab switches) to keep the UI responsive during expensive renders
- Use `useDeferredValue` for expensive derived computations that can lag behind user input

**Asset & Loading Performance**:
- Implement lazy loading for images below the fold (`loading="lazy"` attribute or Intersection Observer)
- Use responsive images (`srcSet`, `<picture>` element) with appropriate sizes for different viewports
- Prefer modern image formats (WebP, AVIF) with fallback for older browsers
- Preload critical assets (fonts, hero images) via `<link rel="preload">`
- Avoid loading third-party scripts synchronously in the critical path — use `async` or `defer`
- Implement skeleton screens or meaningful loading states instead of empty whitespace during data fetches

**Input & Interaction Performance**:
- Debounce user input that triggers API calls or expensive computation (search fields, filters) — minimum 300ms debounce for network calls, 150ms for local filtering
- Throttle scroll and resize event handlers to prevent excessive callback execution
- Use passive event listeners for scroll/touch events (`{ passive: true }`) to avoid blocking the main thread
- Avoid synchronous layout reads (`offsetHeight`, `getBoundingClientRect`) inside loops or rapid event handlers — batch DOM reads before writes to prevent layout thrashing

**CPU-Intensive Operations**:
- Offload heavy computation (data transformation >16ms, large JSON parsing, complex sorting/filtering on 10k+ records) to Web Workers to keep the main thread free for rendering
- Use `requestAnimationFrame` for visual updates that must sync with the browser paint cycle
- Break long-running synchronous tasks into smaller chunks using `scheduler.yield()` (if available) or `setTimeout(fn, 0)` patterns to avoid blocking the event loop

Anti-patterns prohibited:
- Rendering unbounded lists without virtualization (>50 items in the DOM)
- Array index as `key` in dynamic, reorderable, or filterable lists
- Eagerly loading heavy components/libraries that are below the fold or rarely used
- Unthrottled/undebounced event handlers that trigger API calls on every keystroke
- Synchronous heavy computation on the main thread that causes jank (>16ms blocks)
- Relying solely on `React.memo` / `useMemo` / `useCallback` as performance silver bullets without profiling to confirm the bottleneck (measure first, optimize second)
- Loading all images eagerly regardless of viewport position

**Verification**:
- Lists/tables with >50 items use virtualization
- Images below the fold use lazy loading; critical images use `<link rel="preload">`
- Search/filter inputs debounce before triggering network calls
- Skeleton loading states exist for async data fetches
- No array-index keys in dynamic lists
- React DevTools Profiler is used during development; known expensive components are documented

---

## Rule TECH-REACT-12: Refs, Escape Hatches & External System Integration

**Rule**: When components need to interact with systems outside React's rendering model (browser DOM APIs, third-party non-React libraries, WebSockets, media players, canvas, maps), they SHALL use React's escape hatch APIs (`useRef`, `forwardRef`, `useImperativeHandle`) following strict discipline to keep imperative code isolated, testable, and safe.

Mandatory conventions:

**Refs for DOM access (`useRef`)**:
- Use `useRef` to obtain references to DOM elements when declarative props are insufficient (focusing inputs, measuring layout, scrolling into view, integrating with non-React DOM libraries)
- Access refs ONLY inside event handlers, effects, or callbacks — NEVER during render (the ref may not be attached yet, and reading it during render breaks concurrent features)
- Refs MUST be initialized to `null` and null-checked before use (`if (ref.current) { ... }`)
- Use callback refs (`ref={node => {...}}`) when you need to react to a ref being attached/detached (e.g., observing element resize, registering Intersection Observer)

**Forwarding refs (`forwardRef` / `ref` prop)**:
- Reusable components that wrap a native element (custom Input, Button, Modal) MUST forward the ref to the underlying DOM node so parent components can access it
- In React 19+, use the `ref` prop directly (no `forwardRef` wrapper needed). In React 18, use `React.forwardRef`.
- Document which DOM element the ref points to in the component's JSDoc or prop types

**Imperative handles (`useImperativeHandle`)**:
- Use `useImperativeHandle` to expose a limited, controlled API from a child component to its parent — NEVER expose the full DOM node when only specific methods are needed
- Keep the imperative API surface minimal (e.g., `{ focus, scrollToTop, reset }`) — expose only what consumers actually need
- Document the imperative API contract with types (TypeScript interface) or JSDoc

**Third-party non-React library integration (maps, charts, video players, canvas)**:
- Wrap third-party imperative libraries in a dedicated React component that manages the library's lifecycle via `useRef` + `useEffect`
- Initialize the library instance in a `useEffect` with empty dependency array; destroy/dispose it in the cleanup return function
- Synchronize React props to the library via a separate `useEffect` that watches relevant props and calls the library's update methods
- NEVER let third-party libraries directly mutate DOM that React also controls — give them a dedicated container `<div ref={containerRef} />` that React treats as opaque
- Isolate third-party library code into its own file/module — keep it out of general component code for testability and replaceability

**WebSocket / EventSource / real-time connections**:
- Manage connection lifecycle in a custom hook (e.g., `useWebSocket`) that handles connect, reconnect, disconnect, and message dispatch
- Open connections in `useEffect`; close them in the cleanup function
- Implement reconnection logic with exponential backoff
- Dispatch received messages into Redux (via `dispatch`) or local state — never mutate shared state directly from the message handler
- Clean up subscriptions on unmount to prevent memory leaks and ghost handlers

**`flushSync` usage**:
- `flushSync` forces React to flush state updates synchronously — use ONLY when you must read a DOM measurement immediately after a state update (e.g., scrolling to a newly added element)
- NEVER use `flushSync` inside effects, event handlers, or state updates as a general practice — it defeats React's batching and degrades performance
- Document every `flushSync` usage with a comment explaining why it's necessary

Anti-patterns prohibited:
- Reading or writing `ref.current` during render (breaks concurrent mode, causes stale reads)
- Using `document.getElementById` / `document.querySelector` instead of refs to access DOM elements React controls
- Exposing full DOM nodes via `useImperativeHandle` when only specific methods are needed
- Third-party libraries directly mutating React-managed DOM (causes reconciliation mismatches and crashes)
- WebSocket/EventSource connections without cleanup on unmount (ghost connections, memory leaks)
- Multiple `useRef` calls to track mutable values that should be state (if the value affects rendering, it should be state — not a ref)
- Using refs to "skip" re-renders by mutating `.current` when the value should trigger a re-render — refs are for values that DON'T affect visual output
- Overusing `flushSync` as a pattern — indicates a design problem (restructure to avoid needing synchronous flushes)

**Verification**:
- `useRef` is used (not `document.querySelector`) for all DOM access in React-controlled trees
- Refs are null-checked before access; never read during render
- Reusable wrapper components forward refs to their root DOM element
- `useImperativeHandle` exposes a minimal, documented API (not the full DOM node)
- Third-party libraries are wrapped in dedicated components with proper init/destroy lifecycle
- Third-party libraries operate on their own container ref, not on React-managed DOM
- WebSocket/EventSource connections are managed in custom hooks with cleanup
- Every `flushSync` usage has a justifying comment

---

## Enforcement Integration

### Stage Applicability

| Stage | Applicable Rules | Enforcement Focus |
|---|---|---|
| Application Design | TECH-REACT-01 through TECH-REACT-12 | Technology selection, architecture patterns |
| Functional Design | TECH-REACT-02, TECH-REACT-03, TECH-REACT-04, TECH-REACT-05, TECH-REACT-09, TECH-REACT-10, TECH-REACT-12 | State management, component design, routing, authentication, error handling, lifecycle, escape hatches |
| NFR Design | TECH-REACT-05, TECH-REACT-06, TECH-REACT-07, TECH-REACT-08, TECH-REACT-09, TECH-REACT-10, TECH-REACT-11 | Security, accessibility, testing strategy, performance, resilience, cleanup |
| Infrastructure Design | TECH-REACT-08 | Build pipeline, deployment topology, CDN/caching |
| Code Generation | TECH-REACT-01 through TECH-REACT-12 | All constraints enforced in generated code |
| Build and Test | TECH-REACT-07, TECH-REACT-08, TECH-REACT-11 | Test execution, build validation, bundle analysis, performance checks |

### Technology Choice Summary

| Component | Technology | Category |
|---|---|---|
| Framework | React (latest stable) | Core |
| Build Tool | Vite (mandatory) | Tooling |
| Language | TypeScript (strict) OR JavaScript (with ESLint + PropTypes) — user choice | Core |
| State Management | Redux Toolkit + RTK Query (mandatory for global state) | State |
| Authentication | MSAL React + Auth Code Flow with PKCE (mandatory) | Security |
| UI Library | TfO Groove 2.0 OR MUI / React Bootstrap — user choice | Styling |
| Testing | Vitest (recommended) or Jest + React Testing Library + Playwright (E2E) | Quality |
| Error Handling | Error Boundaries + centralized error reporting (mandatory) | Resilience |
| i18n | react-i18next (mandatory) | Globalization |

### Dependency Summary

| Purpose | Library | License | Notes |
|---|---|---|---|
| UI framework | `react` + `react-dom` | MIT | Core framework |
| Build tool | `vite` + `@vitejs/plugin-react` | MIT | Development and production builds |
| Language (if TS) | `typescript` | Apache 2.0 | Optional — only if TypeScript is selected |
| State management | `@reduxjs/toolkit` + `react-redux` | MIT | Global state + RTK Query |
| Routing | `react-router-dom` | MIT | Client-side routing (latest stable) |
| Authentication | `@azure/msal-browser` + `@azure/msal-react` | MIT | OAuth2/OIDC with PKCE |
| UI component library | `tfo-groove` OR `@mui/material` / `react-bootstrap` | Varies (MIT/Internal) | User choice at design stage |
| Internationalization | `react-i18next` + `i18next` | MIT | i18n framework |
| Error reporting | Project-specific (e.g., `@sentry/react`, Application Insights SDK) | Varies | Centralized error logging |
| Testing (unit) | `vitest` + `@testing-library/react` + `@testing-library/user-event` | MIT | Unit and component tests |
| Testing (API mocking) | `msw` | MIT | Mock Service Worker for test API mocking |
| Testing (E2E) | `@playwright/test` | Apache 2.0 | End-to-end browser testing |
| Prop validation (if JS) | `prop-types` | MIT | Optional — only if JavaScript is selected |

> **OSS Compliance Note**: All third-party npm packages used in production MUST be scanned via **Black Duck** to confirm license compliance before deployment. Packages with copyleft licenses (GPL, LGPL, AGPL, SSPL) are prohibited unless an explicit EA/ARB exception is granted. Prefer MIT, BSD, or Apache 2.0 licensed packages.

---

## Appendix: Anti-Pattern Quick Reference

| Anti-Pattern | Violated Rule | Description |
|---|---|---|
| Angular/Vue Usage | TECH-REACT-01 | Using non-React frontend framework |
| Create React App | TECH-REACT-01 | Using deprecated CRA instead of Vite |
| Webpack Bundler | TECH-REACT-01 | Using Webpack for new React projects |
| Class Components | TECH-REACT-01 | Using class components for new code |
| TS strict disabled | TECH-REACT-01 | Disabling strict mode when TypeScript is selected |
| Missing PropTypes | TECH-REACT-01 | Missing PropTypes on shared components when JavaScript is selected |
| Plain Redux | TECH-REACT-02 | Using Redux without Redux Toolkit |
| Zustand/Jotai/Recoil | TECH-REACT-02 | Alternative state libraries without justification |
| useEffect + fetch | TECH-REACT-02 | Manual data fetching instead of RTK Query |
| God Component | TECH-REACT-03 | Component handling multiple responsibilities |
| Prop Drilling | TECH-REACT-03 | Passing props through many levels without composition |
| No Code Splitting | TECH-REACT-04 | Eagerly loading all routes without lazy loading |
| Implicit Flow | TECH-REACT-05 | Using deprecated implicit OAuth flow |
| localStorage Tokens | TECH-REACT-05 | Storing auth tokens in localStorage |
| Mixed UI Libraries | TECH-REACT-06 | Mixing multiple UI libraries without boundaries |
| Hardcoded Colors | TECH-REACT-06 | Not using design tokens or CSS custom properties |
| Enzyme | TECH-REACT-07 | Using deprecated testing library |
| Snapshot-only Tests | TECH-REACT-07 | Snapshots without behavioral assertions |
| No Bundle Budget | TECH-REACT-08 | No monitoring of bundle size growth |
| Secrets in VITE_ vars | TECH-REACT-08 | Putting API keys/secrets in VITE_ env vars (publicly embedded in bundle) |
| No Error Boundary | TECH-REACT-09 | Missing error boundaries — white screen on render error |
| Swallowed Errors | TECH-REACT-09 | Empty catch blocks without logging or user feedback |
| Raw Error Display | TECH-REACT-09 | Showing stack traces or HTTP codes to end users |
| console.error Only | TECH-REACT-09 | Using console.error as sole production error reporting |
| Missing Cleanup | TECH-REACT-10 | useEffect without cleanup for subscriptions/timers/fetches |
| No Dep Array | TECH-REACT-10 | useEffect without dependency array (re-runs every render) |
| useEffect for Derived State | TECH-REACT-10 | useEffect + setState that should be useMemo or inline |
| No AbortController | TECH-REACT-10 | Async fetch in useEffect without abort on unmount |
| No Virtualization | TECH-REACT-11 | Rendering 50+ list items without virtualization |
| Index as Key | TECH-REACT-11 | Using array index as key in dynamic lists |
| No Debounce | TECH-REACT-11 | Unthrottled input triggering API calls on every keystroke |
| No Lazy Images | TECH-REACT-11 | Loading all images eagerly regardless of viewport |
| querySelector in React | TECH-REACT-12 | Using document.querySelector instead of useRef for React-managed DOM |
| Ref Read in Render | TECH-REACT-12 | Reading ref.current during render (breaks concurrent mode) |
| 3rd-party DOM Mutation | TECH-REACT-12 | Third-party library mutating React-controlled DOM |
| No WS Cleanup | TECH-REACT-12 | WebSocket connection without cleanup on unmount |
