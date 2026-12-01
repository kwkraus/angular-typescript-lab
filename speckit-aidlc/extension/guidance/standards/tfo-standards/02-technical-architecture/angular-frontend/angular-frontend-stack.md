---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "angular-frontend-stack", "opt_in": "tfo-standards/02-technical-architecture/angular-frontend/angular-frontend-stack.opt-in.md", "phases": ["inception", "plan"], "triggers": ["Angular confirmed as the frontend framework"]}}
---
# Angular Frontend Tech Stack Rules

## Overview

These rules define the **mandatory technology choices and conventions** for Angular-based frontend applications. When Angular is selected as the frontend framework, these constraints are enforced as blocking rules across all applicable AI-DLC stages.

**Enforcement**: These rules apply from the Design stage onward. The model MUST verify compliance with these technology choices before presenting the stage completion message to the user.

### Blocking Tech Stack Finding Behavior

A **blocking tech stack finding** means:
1. The finding MUST be listed in the stage completion message under a "Tech Stack Findings" section with the TECH-NG rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the TECH-NG rule ID, description, and stage context

---

## Rule TECH-NG-01: Framework Version and CLI

**Rule**: The application SHALL use **Angular** (latest LTS or project-specified version) with the Angular CLI for project scaffolding, builds, and code generation.

Mandatory conventions:
- Use Angular CLI (`ng`) for project creation, component generation, and builds
- Follow Angular's standalone components pattern (Angular 14+) unless legacy module architecture is justified
- Use strict TypeScript configuration (`strict: true`)
- Use Angular's built-in signals and reactive patterns where applicable (Angular 16+)
- Follow Angular's official style guide for file naming, folder structure, and coding conventions

Anti-patterns prohibited:
- Using React, Vue, Svelte, or other frontend frameworks
- Manual project setup without Angular CLI
- Disabling TypeScript strict mode
- Using AngularJS (1.x) patterns in modern Angular

**Verification**:
- `angular.json` exists with valid Angular CLI configuration
- `tsconfig.json` has `strict: true` enabled
- Project uses Angular CLI for build and serve commands
- No alternative frontend framework dependencies exist in `package.json`

---

## Rule TECH-NG-02: State Management

**Rule**: Application state management SHALL use a declared strategy appropriate to the application complexity. The chosen state management approach SHALL be consistently applied across the application.

Supported state management options (user selects during design):
- **NgRx** — for complex applications with significant shared state (recommended for enterprise apps)
- **Angular Signals** — for simpler reactive state without heavy boilerplate (Angular 16+)
- **RxJS + Services** — for moderate complexity with observable-based state

Mandatory conventions:
- State management strategy SHALL be declared and documented
- State SHALL be immutable — no direct mutation of state objects
- Side effects SHALL be isolated (NgRx Effects, or dedicated service methods)
- Component-local state vs. global state SHALL be clearly distinguished

Anti-patterns prohibited:
- Mixed state management approaches without clear boundaries
- Direct state mutation
- Business logic in components instead of services or state management layer
- Unmanaged shared mutable state between components

**Verification**:
- A single state management strategy is documented and consistently applied
- State mutations go through defined patterns (actions/reducers, signals, or service methods)
- Side effects are isolated from pure state transitions
- Components do not contain business logic — they delegate to services or store

---

## Rule TECH-NG-03: Component Architecture

**Rule**: The application SHALL follow a well-defined component architecture with clear separation between smart (container) and presentational (dumb) components.

Mandatory conventions:
- Use standalone components (Angular 14+) as the default pattern
- Separate container components (data-fetching, state-connected) from presentational components (input/output only)
- Use `OnPush` change detection strategy for presentational components
- Use Angular's dependency injection for service consumption
- Follow single-responsibility principle — one component, one purpose

Anti-patterns prohibited:
- God components handling multiple responsibilities
- Direct HTTP calls in presentational components
- Tight coupling between components via shared mutable references
- Missing `OnPush` on leaf/presentational components without justification

**Verification**:
- Components are classified as container or presentational with clear separation
- Presentational components use `ChangeDetectionStrategy.OnPush`
- No direct HTTP or state management calls in presentational components
- Dependency injection is used for all service consumption
- Component files follow Angular style guide naming conventions

---

## Rule TECH-NG-04: Routing and Navigation

**Rule**: Application routing SHALL use Angular Router with lazy-loaded feature modules or standalone component routes.

Mandatory conventions:
- Use Angular Router for all navigation
- Implement lazy loading for feature areas to optimize bundle size
- Use route guards for authentication and authorization checks
- Define route resolvers for pre-fetching critical data
- Use typed route parameters where possible

Anti-patterns prohibited:
- Eager loading of all feature modules without justification
- Missing route guards on protected routes
- Navigation via direct DOM manipulation instead of Router
- Deeply nested route configurations without modularization

**Verification**:
- Routes are defined using Angular Router configuration
- Feature areas use lazy loading (`loadComponent` or `loadChildren`)
- Route guards protect authenticated/authorized routes
- Route structure is modular and maintainable
- No manual `window.location` navigation for internal routes

---

## Rule TECH-NG-05: HTTP Communication

**Rule**: All HTTP communication SHALL use Angular's `HttpClient` with proper interceptors for cross-cutting concerns.

Mandatory conventions:
- Use `HttpClient` from `@angular/common/http` for all API calls
- Implement HTTP interceptors for: authentication token injection, error handling, loading indicators, and request/response transformation
- Use typed responses with interfaces or classes
- Centralize API base URL configuration (environment files or injection tokens)
- Implement proper error handling with user-friendly error messages

Anti-patterns prohibited:
- Using `fetch()` API directly instead of HttpClient
- Duplicated authentication header logic across services
- Untyped HTTP responses (`any` type)
- Hardcoded API URLs in service files
- Missing error handling on HTTP calls

**Verification**:
- All HTTP calls use Angular `HttpClient`
- Interceptors handle authentication, errors, and common transformations
- API responses are typed with defined interfaces
- API base URLs are configured via environment files or injection tokens
- Error handling provides meaningful feedback to users

---

## Rule TECH-NG-06: Styling and UI Component Library

**Rule**: The application SHALL declare a consistent styling approach and UI component library. The choice SHALL be made during the design stage and applied uniformly.

Supported options (user selects during design):
- **Angular Material** — Google's Material Design components for Angular
- **PrimeNG** — rich UI component library
- **Custom Design System** — in-house component library with defined tokens
- **Tailwind CSS + Headless UI** — utility-first CSS with unstyled accessible components

Mandatory conventions:
- A single UI component library SHALL be chosen and documented
- Consistent theming via CSS custom properties or design tokens
- Responsive design using the chosen framework's responsive utilities
- Accessibility (WCAG 2.1 AA) SHALL be maintained across all components

Anti-patterns prohibited:
- Mixing multiple UI component libraries without clear boundaries
- Inline styles for layout or theming
- Missing responsive design considerations
- Inaccessible custom components without ARIA attributes

**Verification**:
- A single UI component library or styling strategy is documented
- Theming is implemented via design tokens or CSS custom properties
- Components are responsive across defined breakpoints
- Accessibility audit passes WCAG 2.1 AA criteria for custom components

---

## Rule TECH-NG-07: Testing Strategy

**Rule**: The application SHALL implement a comprehensive testing strategy covering unit, integration, and end-to-end tests.

Mandatory conventions:
- Unit tests using **Vitest** (recommended, Angular CLI default for new projects) or **Jest** (established alternative)
- Component tests using Angular `TestBed` with proper mocking
- End-to-end tests using **Playwright** (see approved-tech-stack.md)
- Minimum code coverage thresholds defined in project configuration
- Test files co-located with source files (`.spec.ts` convention)

Anti-patterns prohibited:
- Missing unit tests for services and complex components
- Testing implementation details instead of behavior
- Hardcoded test data without factories or builders
- E2E tests that depend on specific backend state without setup

**Verification**:
- Unit test files exist for services and complex components
- Test configuration (Vitest or Jest) is properly set up in `angular.json` or project config
- E2E test framework is configured and has baseline tests
- Code coverage thresholds are defined and enforced in CI

---

## Rule TECH-NG-08: Build and Deployment

**Rule**: The application SHALL use Angular CLI build pipeline with the esbuild-based application builder, environment-based configuration, and production optimization.

Mandatory conventions:
- Use Angular CLI `ng build` for production builds
- Use the Angular CLI `application` builder (`@angular-devkit/build-angular:application`) — the esbuild/Vite-based default for Angular 17+ (the legacy webpack `browser` builder is permitted only for documented brownfield cases not yet migrated)
- Configure environment files for environment-specific settings
- Enable production optimizations (AOT compilation, tree-shaking, minification)
- Use budgets in `angular.json` to enforce bundle size limits
- Configure proper caching headers and service worker if PWA

Anti-patterns prohibited:
- Using the legacy webpack `browser` builder for new projects without justification
- Custom builder/bundler configurations that bypass the Angular CLI without justification
- Missing production build optimizations
- Environment-specific values hardcoded in source files
- Missing bundle size budgets

**Verification**:
- `ng build --configuration production` produces optimized output
- `angular.json` uses the `application` builder (for new projects or documents a brownfield exception)
- Environment files separate dev/staging/production configurations
- Bundle size budgets are configured in `angular.json`
- AOT compilation is enabled for production builds

---

## Enforcement Integration

### Stage Applicability

| Stage | Applicable Rules | Enforcement Focus |
|---|---|---|
| Application Design | TECH-NG-01 through TECH-NG-08 | Technology selection, architecture patterns |
| Functional Design | TECH-NG-02, TECH-NG-03, TECH-NG-04, TECH-NG-05 | State management, component design, routing, API integration |
| NFR Design | TECH-NG-06, TECH-NG-07, TECH-NG-08 | Accessibility, testing strategy, performance |
| Infrastructure Design | TECH-NG-08 | Build pipeline, deployment topology |
| Code Generation | TECH-NG-01 through TECH-NG-08 | All constraints enforced in generated code |
| Build and Test | TECH-NG-07, TECH-NG-08 | Test execution, build validation |

### Technology Choice Summary

| Component | Options (Selected at Design Stage) | Category |
|---|---|---|
| Framework | Angular (mandatory) | Core |
| State Management | NgRx / Angular Signals / RxJS + Services | State |
| UI Library | Angular Material / PrimeNG / Custom / Tailwind | Styling |
| Testing | Vitest (recommended) or Jest (unit) + Playwright (E2E) | Quality |
| Build | Angular CLI (mandatory) | Tooling |

---

## Appendix: Anti-Pattern Quick Reference

| Anti-Pattern | Violated Rule | Description |
|---|---|---|
| React/Vue Usage | TECH-NG-01 | Using non-Angular frontend framework |
| Mixed State | TECH-NG-02 | Multiple state management approaches without boundaries |
| God Component | TECH-NG-03 | Component handling multiple responsibilities |
| Eager Load All | TECH-NG-04 | Loading all routes eagerly without lazy loading |
| Direct Fetch | TECH-NG-05 | Using fetch() instead of HttpClient |
| Mixed UI Libraries | TECH-NG-06 | Combining Angular Material + PrimeNG without separation |
| No Tests | TECH-NG-07 | Missing test coverage for services and components |
| No Budgets | TECH-NG-08 | Missing bundle size budgets in build config |
