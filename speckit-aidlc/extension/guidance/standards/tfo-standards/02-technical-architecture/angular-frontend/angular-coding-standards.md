---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "angular-coding-standards", "opt_in": "tfo-standards/02-technical-architecture/angular-frontend/angular-coding-standards.opt-in.md", "phases": ["inception", "plan"], "triggers": ["Angular application coding standards"]}}
---
# Angular Coding Standards Extension

## Overview

Practitioner-level Angular development rules governing component design, service patterns, TypeScript enforcement, SCSS styling, security controls, performance optimization, accessibility, and explicit anti-patterns. These complement the Angular Frontend Tech Stack rules (TECH-NG-01 through TECH-NG-08) with day-to-day coding standards that developers follow when writing Angular code.

**Enforcement**: Applied during Application Design, Functional Design, and Code Generation stages when Angular components, services, or templates are being designed or implemented.

---

## Rule NGCODE-01: Zoneless Change Detection (Angular 21+)

**Rule**: All Angular 21+ applications MUST use zoneless change detection. Zone.js is no longer bundled by default.

**Mandatory Configuration** (`app.config.ts`):
```typescript
import { ApplicationConfig, provideBrowserGlobalErrorListeners, provideZonelessChangeDetection } from '@angular/core';
import { provideRouter } from '@angular/router';
import { provideHttpClient } from '@angular/common/http';
import { provideAnimationsAsync } from '@angular/platform-browser/animations/async';
import { routes } from './app.routes';

export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    provideZonelessChangeDetection(),  // MANDATORY
    provideRouter(routes),
    provideHttpClient(),
    provideAnimationsAsync()
  ]
};
```

**Rules**:
- MUST use `provideZonelessChangeDetection()` from `@angular/core`
- NEVER use `provideZoneChangeDetection()` — causes NG0908 runtime error in Angular 21+
- NEVER use deprecated `provideExperimentalZonelessChangeDetection()`
- This rule is non-negotiable for all greenfield and brownfield Angular 21+ projects

**Verification**:
- `app.config.ts` contains `provideZonelessChangeDetection()`
- No import of `provideZoneChangeDetection` exists in the codebase
- No import of `provideExperimentalZonelessChangeDetection` exists
- Application boots without NG0908 runtime error

---

## Rule NGCODE-02: Signal-Based Component APIs

**Rule**: Components MUST use Angular's signal-based APIs instead of decorators for inputs, outputs, and view queries.

**Mandatory APIs**:
- `input()` instead of `@Input()`
- `output()` instead of `@Output()`
- `viewChild()` instead of `@ViewChild()`
- `viewChildren()` instead of `@ViewChildren()`
- `contentChild()` instead of `@ContentChild()`
- `contentChildren()` instead of `@ContentChildren()`

**Exception**: Decorators are permitted ONLY for backward compatibility with legacy libraries that require them.

```typescript
// ❌ WRONG — decorator-based (legacy)
@Input() title: string = '';
@Output() clicked = new EventEmitter<void>();
@ViewChild('myRef') myRef!: ElementRef;

// ✅ CORRECT — signal-based (modern)
title = input<string>('');
clicked = output<void>();
myRef = viewChild<ElementRef>('myRef');
```

**Verification**:
- No `@Input()`, `@Output()`, `@ViewChild()`, `@ViewChildren()`, `@ContentChild()`, or `@ContentChildren()` decorators without documented legacy justification
- Signal-based APIs are used for all new component inputs, outputs, and queries
- Existing components migrated to signal-based APIs when modified

---

## Rule NGCODE-03: Component Property and Method Organization

**Rule**: Component classes MUST follow a consistent property and method ordering convention:

**Ordering** (top to bottom):
1. Signal-based inputs and outputs
2. Public properties
3. Private properties (prefixed with underscore)
4. Injected services (via `inject()`)
5. Getters and setters
6. Lifecycle hooks (`ngOnInit`, `ngOnDestroy`)
7. Public methods
8. Private methods

**Rules**:
- Declare public properties before private properties
- Group related properties together
- Use TypeScript access modifiers (`public`, `private`, `protected`) explicitly
- Prefix private properties with underscore for clarity
- Document complex properties with JSDoc comments
- Keep methods focused and single-purpose
- Extract complex logic into separate services — components MUST NOT contain business logic
- Injected dependencies (`inject()`) are `private readonly` but are NOT underscore-prefixed — they form their own ordering group, separate from private properties

**Verification**:
- Component properties follow the declared ordering convention
- No business logic exists directly in component classes
- Complex methods are extracted to services
- JSDoc comments exist for non-obvious properties

---

## Rule NGCODE-04: Component Lifecycle and Cleanup

**Rule**: Components MUST properly manage lifecycle hooks and clean up resources on destruction.

**Rules**:
- Always implement `OnDestroy` for components that subscribe to observables or create timers
- Track subscriptions in an array for batch cleanup
- Unsubscribe from ALL observables in `ngOnDestroy`
- Clean up `setInterval`, `setTimeout`, and event listeners in `ngOnDestroy`
- Initialize data in `ngOnInit`, NEVER in the constructor
- Use `inject()` for dependency injection (see NGCODE-14); the constructor is reserved for injection context only — NO initialization logic
- Use `effect()` for signal-based side effects (preferred over manual subscriptions)

```typescript
export class MyComponent implements OnInit, OnDestroy {
  private readonly myService = inject(MyService);
  private subscriptions: Subscription[] = [];

  // No constructor needed — dependencies use inject()

  ngOnInit(): void {
    // Initialization logic here
    const sub = this.myService.data$.subscribe(data => this.processData(data));
    this.subscriptions.push(sub);
  }

  ngOnDestroy(): void {
    this.subscriptions.forEach(sub => sub.unsubscribe());
  }
}
```

**Verification**:
- Components with subscriptions implement `OnDestroy`
- All subscriptions are unsubscribed in `ngOnDestroy`
- No initialization logic exists in constructors
- Timers and event listeners are cleaned up on destroy
- Signal effects are preferred over manual subscriptions for new code

---

## Rule NGCODE-05: Service Interaction Pattern

**Rule**: Components MUST follow a standardized pattern for interacting with services:

**Rules**:
- Use `private readonly` for all injected services
- Use async/await pattern for API calls (not `.subscribe()` for one-shot requests)
- Show/hide loader during long operations (`LoaderService`)
- Log operations using `LoggerService`
- Notify users using `ToasterService` (success/error messages)
- Wrap all service calls in try-catch blocks
- Hide loader in `finally` block to prevent stuck loaders

```typescript
private async saveData(): Promise<void> {
  try {
    this.loggerService.info('Starting save operation');
    this.loaderService.show('Saving...');

    const result = await this.myService.saveData(this.formData);

    this.toasterService.showSuccess('Data saved successfully');
  } catch (error) {
    this.loggerService.error('Save operation failed', error);
    this.toasterService.showError('Failed to save data');
  } finally {
    this.loaderService.hide();
  }
}
```

**Verification**:
- Injected services use `private readonly`
- One-shot API calls use async/await (not `.subscribe()`)
- Loader is shown during operations and hidden in `finally`
- Errors are logged and user-friendly messages displayed
- No unhandled promise rejections from service calls

---

## Rule NGCODE-06: Service State Management with Signals

**Rule**: Services MUST use Angular Signals for state management with proper encapsulation:

**Rules**:
- Use `signal()` for mutable service state
- Expose signals as readonly to consumers — NEVER expose writable signals publicly
- Use `computed()` for derived state
- Use `effect()` sparingly and only for side effects
- Implement guard flags to prevent duplicate API calls
- Debounce rapid API calls
- Implement request cancellation for obsolete requests

```typescript
@Injectable({ providedIn: 'root' })
export class OrderService {
  // Private writable signals
  private readonly _orders = signal<Order[]>([]);
  private readonly _loading = signal<boolean>(false);
  private _ordersLoading = false; // Guard flag

  // Public readonly accessors
  readonly orders = this._orders.asReadonly();
  readonly loading = this._loading.asReadonly();
  readonly orderCount = computed(() => this._orders().length);

  async loadOrders(): Promise<void> {
    if (this._ordersLoading) return; // Prevent duplicate calls

    try {
      this._ordersLoading = true;
      this._loading.set(true);
      const result = await this.apiService.get<Order[]>('/api/v1/orders');
      this._orders.set(result);
    } finally {
      this._ordersLoading = false;
      this._loading.set(false);
    }
  }
}
```

**Verification**:
- No writable signals are exposed publicly from services
- Readonly accessors exist for all public signals
- Guard flags prevent duplicate concurrent API calls
- `computed()` is used for derived state (not manual recalculation)
- API calls use async/await with proper loading state management

---

## Rule NGCODE-07: TypeScript Strict Typing

**Rule**: The codebase MUST enforce strict typing with no usage of the `any` type:

**Rules**:
- `any` type is PROHIBITED — always use explicit interfaces or types
- Define `readonly` properties for immutable data in interfaces
- Create separate interfaces for API request and response payloads
- Use union types for limited value sets (not `string` for status fields)
- Use generic types where reusability applies
- Export interfaces from service or dedicated model files
- Use optional chaining (`?.`) and nullish coalescing (`??`) instead of manual null checks

```typescript
// ❌ WRONG
let data: any;
const response: any = await this.apiService.get(url);

// ✅ CORRECT
interface OrderResponse {
  readonly orderId: string;
  readonly status: 'pending' | 'processing' | 'completed' | 'cancelled';
  readonly items: readonly OrderItem[];
  readonly totalAmount: number;
  readonly createdAt: string; // ISO 8601
}

const response = await this.apiService.get<OrderResponse>(url);
```

**Verification**:
- No `any` type exists in the codebase (except where explicitly justified and commented)
- All API responses are typed with defined interfaces
- Interfaces use `readonly` for immutable properties
- Status/enum fields use union types, not bare `string`
- Optional chaining and nullish coalescing are used instead of manual null checks

---

## Rule NGCODE-08: SCSS Styling Standards

**Rule**: All component styling MUST follow these mandatory SCSS conventions:

**Units and Sizing**:
- MUST use `rem` instead of `px` for all sizes — `px` is prohibited
- NEVER use `max-width` on any component, container, or wrapper — layouts must be fully fluid with `width: 100%`
- NEVER hardcode fixed pixel widths from Figma frames (e.g., `width: 1280px`) — Figma dimensions are reference measurements only

**Colors and Fonts**:
- NEVER hardcode color values — use SCSS variables or CSS custom properties
- All `font-family` declarations MUST use the organization's font variable (e.g., `$graphik-regular`, `$graphik-bold`)
- Do NOT append fallback fonts (e.g., `, sans-serif`) to font-family declarations
- Always import the shared variables file at the top of SCSS files

**Syntax and Structure**:
- NEVER use `@import` — always use `@use` (SCSS module system)
- NEVER use `::ng-deep` — it is deprecated. Use parent wrapper class with `ViewEncapsulation.None` instead
- NEVER use `!important` unless absolutely necessary (and document why)
- NEVER use inline styles unless values are dynamic and cannot be set via class binding
- Use component-level CSS encapsulation (`ViewEncapsulation.Emulated` default, or `None` when global override needed)
- Prefer SCSS for styling — use Flexbox and CSS Grid for responsive layouts

```scss
// ❌ WRONG
.container {
  max-width: 1280px;     // No max-width
  font-size: 16px;       // No px
  color: #333333;        // No hardcoded colors
  font-family: 'Graphik', sans-serif; // No fallbacks
}

// ✅ CORRECT
@use '../shared/variables' as vars;

.container {
  width: 100%;
  font-size: 1rem;
  color: vars.$text-primary;
  font-family: vars.$graphik-regular;
}
```

**Verification**:
- No `px` units in SCSS files (use `rem`)
- No `max-width` on containers or wrappers
- No hardcoded color values — all colors reference variables
- No `@import` statements — only `@use`
- No `::ng-deep` usage
- No hardcoded Figma pixel dimensions
- Font-family uses organization variables without fallbacks

---

## Rule NGCODE-09: Security Controls

**Rule**: Angular applications MUST implement frontend security controls:

**Authentication and Authorization**:
- Use role-based access control (RBAC) with a custom `appRoleBasedAccess` directive
- Apply RBAC directive to components/elements to control visibility based on user roles
- Secure sensitive routes with route guards
- Implement token refresh mechanism for session continuity
- Handle unauthorized access gracefully (redirect to login, show appropriate message)

**Data Security**:
- NEVER store sensitive data (tokens, secrets, PII) in `localStorage` — use `sessionStorage` or secure cookie with `HttpOnly` flag
- NEVER expose API keys, secrets, or credentials in frontend code
- Sanitize all user inputs using Angular's built-in `DomSanitizer`
- NEVER use `innerHTML` without sanitization
- Implement Content Security Policy (CSP) headers

**API Security**:
- Use HTTPS for all API calls — no exceptions
- Include authentication tokens via HTTP interceptor (not manual per-request)
- Validate API responses before processing
- Do not expose sensitive data in URL query parameters
- Implement request throttling for user-triggered actions

**Verification**:
- RBAC directive is applied to all role-restricted UI elements
- No sensitive data stored in `localStorage`
- No API keys or secrets in source code
- All user-generated content is sanitized before rendering
- HTTP interceptor handles token injection (no manual auth headers)
- CSP headers are configured in the deployment

---

## Rule NGCODE-10: Performance Optimization

**Rule**: Components and services MUST implement performance best practices:

**Component Performance**:
- Use `ChangeDetectionStrategy.OnPush` for presentational/leaf components
- Use `@for` with a mandatory `track` expression for all loops
- Avoid complex expressions in templates — compute in component class or use `computed()` signals
- Debounce user input events before triggering API calls or expensive operations
- Lazy load heavy components that are not immediately visible

**Service Performance**:
- Implement guard flags to prevent duplicate concurrent API calls
- Cancel obsolete/stale HTTP requests when new ones supersede them (use `AbortController` or RxJS `switchMap`)
- Cache API responses when data doesn't change frequently (`shareReplay` or signal-based cache)
- Use pagination for large datasets — never fetch unbounded lists
- Use `signal.update()` instead of `signal.set()` when computing new value from current value
- Avoid expensive computations inside `computed()` signals — pre-compute and cache

**Bundle Performance**:
- Lazy load all feature routes
- Configure bundle size budgets in `angular.json`
- Use `ng build --configuration production` with AOT, tree-shaking, and minification
- Monitor and enforce maximum initial bundle size

**Verification**:
- Presentational components use `OnPush` change detection
- All `@for` loops have a `track` expression (legacy `*ngFor` retains `trackBy`)
- No complex expressions exist in templates
- Guard flags prevent duplicate API calls
- Large datasets use server-side pagination
- Bundle size budgets are configured and enforced in CI

---

## Rule NGCODE-11: Accessibility Standards

**Rule**: All Angular applications MUST meet WCAG 2.1 AA compliance:

**Keyboard Navigation**:
- All interactive elements MUST be focusable (use native elements or `tabindex="0"`)
- Implement logical tab order that follows visual layout
- Support standard keyboard shortcuts: Enter/Space for activation, Escape for closing dialogs/modals
- Provide visible focus indicators on all focusable elements (no `outline: none` without replacement)
- Implement skip navigation links for content-heavy pages

**Semantic HTML and ARIA**:
- Use semantic HTML elements (`<nav>`, `<main>`, `<article>`, `<button>`) before ARIA attributes
- Add `aria-label` or `aria-labelledby` to interactive elements without visible text labels
- Use `aria-live` regions for dynamic content updates (toasts, notifications, loading states)
- Ensure proper heading hierarchy (`h1` → `h2` → `h3`, no skipped levels)
- Form inputs MUST have associated `<label>` elements

**Visual Accessibility**:
- Ensure minimum 4.5:1 color contrast ratio for normal text, 3:1 for large text
- Do not rely on color alone to convey information — use icons, patterns, or text labels as supplementary indicators
- Support browser zoom up to 200% without layout breaking
- Provide text alternatives for all non-decorative images

**Verification**:
- All interactive elements are keyboard-accessible
- Tab order follows logical reading order
- Focus indicators are visible on all focusable elements
- Skip navigation link exists on content-heavy pages
- Heading hierarchy is sequential (no skipped levels)
- Form inputs have associated labels
- Color contrast meets WCAG AA minimum ratios
- Dynamic content changes use `aria-live` regions

---

## Rule NGCODE-12: Table Component Selection Gate

**Rule**: When a table or data grid is required, the developer MUST explicitly choose between table implementations before generating code:

**Options**:
- **Angular Material Table (`mat-table`)** — from `@angular/material/table`. Best for simple to moderately complex tables with sorting, pagination, and filtering.
- **ag-Grid (`ag-grid-angular`)** — from `ag-grid-community` or `ag-grid-enterprise`. Best for complex, data-heavy tables requiring virtual scrolling, column grouping, row selection, inline editing, and high-performance rendering.

**Rules**:
- NEVER default to either option without explicit user/architect decision
- NEVER use raw HTML `<table>` elements for data display — always use a component library
- Document the choice with rationale in the design artifacts
- Once chosen, use the selected table component consistently across the application (no mixing without justification)

**Verification**:
- Table implementation choice is documented with rationale
- No raw HTML `<table>` elements used for data grids
- Consistent table component used across the application
- Complex data requirements (virtual scroll, inline editing) use ag-Grid

---

## Rule NGCODE-13: Error Handling Standards

**Rule**: Components and services MUST implement standardized error handling:

**Component Error Handling**:
- Use try-catch blocks for ALL async operations
- Log errors using `LoggerService` with operation context
- Show user-friendly error messages via `ToasterService` — NEVER show technical details to users
- Prevent cascading errors (catch at appropriate boundary)
- Provide recovery options when possible (retry button, navigation to safe state)

**Service Error Handling**:
- Create a standardized `handleError` method in services
- Log ALL errors with context (method name, parameters, timestamp)
- Use consistent error message format
- Return error information to the caller (don't swallow silently)
- Track error patterns for monitoring and alerting

```typescript
// Service error handling pattern
private handleError(operation: string, error: unknown): never {
  this.loggerService.error(`${this.constructor.name}.${operation} failed`, error);
  throw error;
}

async loadOrders(): Promise<Order[]> {
  try {
    return await this.apiService.get<Order[]>('/api/v1/orders');
  } catch (error) {
    this.handleError('loadOrders', error);
  }
}
```

**Verification**:
- All async operations are wrapped in try-catch
- Errors are logged with context (service name, method, parameters)
- User-facing error messages are friendly and non-technical
- No errors are silently swallowed (every catch either rethrows or handles explicitly)
- LoggerService and ToasterService are used consistently

---

## Rule NGCODE-14: Dependency Injection

**Rule**: All new code MUST use the `inject()` function for dependency injection. Constructor-based injection is permitted only in brownfield components not yet migrated.

**Rules**:
- Use `inject()` from `@angular/core` for all service injection in components, services, directives, and pipes
- Declare injected dependencies as `private readonly` class properties
- Use `inject()` in functional guards, resolvers, and interceptors (constructor injection is not available in functional APIs)
- Group injected services together at the top of the class
- Inject abstract classes or injection tokens for testability — avoid injecting concrete implementations when interfaces are defined
- Keep constructors empty or remove them entirely when all DI uses `inject()`
- Injected dependencies are `private readonly` but are NOT underscore-prefixed (they belong to the injected-dependencies group, not the private-properties group)

```typescript
// ❌ WRONG — constructor injection (legacy)
constructor(
  private readonly orderService: OrderService,
  private readonly router: Router,
  private readonly loggerService: LoggerService
) {}

// ✅ CORRECT — inject() function
private readonly orderService = inject(OrderService);
private readonly router = inject(Router);
private readonly loggerService = inject(LoggerService);
```

**Exception: Constructor injection is permitted ONLY when**:
- Extending a base class that requires super() calls with injected parameters
- A third-party library explicitly requires constructor-injected dependencies
- Document the justification with a code comment when using this exception

**Anti-patterns prohibited**:
- Using constructor parameters for DI in new components or services
- Mixing inject() and constructor injection in the same class
- Declaring injected services without private readonly (leaking internal dependencies)
- Using inject() outside an injection context (e.g., inside a setTimeout callback or after construction)
- Injecting services in component templates or lifecycle hooks instead of at class property level

**Verification**:
- No constructor parameters for DI in new components, services, directives, or pipes
- All injected services use private readonly with inject()
- No mixing of inject() and constructor injection within a single class
- Functional guards, resolvers, and interceptors use inject() (not class-based patterns)
- Constructor is empty or absent in new code
- Any constructor injection exception has a documented justification comment
- Existing code migrated to inject() when modified (incremental adoption)

---

## Explicit Anti-Pattern Reference

### Component Anti-Patterns (REJECT)
- NEVER use inline templates for complex components
- NEVER mix business logic in templates
- NEVER ignore lifecycle hooks (implement OnDestroy for cleanup)
- NEVER forget to unsubscribe from observables
- NEVER use BehaviorSubject when signals are more appropriate
- NEVER put initialization logic in constructors

### Template Anti-Patterns (REJECT)
- NEVER use raw HTML `<table>` — use ag-Grid or mat-table
- NEVER create custom buttons/inputs without checking the in-house component library first
- NEVER put complex expressions in templates — compute in component class
- NEVER use `*ngFor`/`*ngIf`/`*ngSwitch` in new templates — use `@for` (with `track`), `@if`, and `@switch`; legacy `*ngFor` must keep `trackBy`
- NEVER use `innerHTML` without sanitization

### Styling Anti-Patterns (REJECT)
- NEVER use `@import` — always use `@use`
- NEVER use `px` units — use `rem`
- NEVER hardcode colors — use SCSS variables or CSS custom properties
- NEVER use `!important` unless absolutely necessary (and document why)
- NEVER use inline styles unless dynamic
- NEVER use `::ng-deep` — deprecated
- NEVER use `max-width` on containers — use fluid `width: 100%`

### Service Anti-Patterns (REJECT)
- NEVER make services stateful without Signals
- NEVER forget error handling in API calls
- NEVER expose writable signals publicly — use readonly accessors
- NEVER make HTTP calls in constructors
- NEVER forget to log errors with context

### Security Anti-Patterns (REJECT)
- NEVER trust user input without sanitization
- NEVER store sensitive data in `localStorage`
- NEVER use `innerHTML` without `DomSanitizer`
- NEVER expose API keys or secrets in frontend code
- NEVER skip authorization checks on protected routes

---

## Stage Applicability Matrix

| NGCODE Rule | Requirements | App Design | Functional Design | NFR Design | Code Gen | Code Review |
|-------------|:---:|:---:|:---:|:---:|:---:|:---:|
| NGCODE-01 (Zoneless Detection) | N/A | ✓ | N/A | N/A | ✓ | ✓ |
| NGCODE-02 (Signal-Based APIs) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| NGCODE-03 (Property Organization) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| NGCODE-04 (Lifecycle Cleanup) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| NGCODE-05 (Service Interaction) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| NGCODE-06 (Service State Signals) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| NGCODE-07 (TypeScript Strict) | N/A | N/A | ✓ | N/A | ✓ | ✓ |
| NGCODE-08 (SCSS Styling) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| NGCODE-09 (Security Controls) | N/A | ✓ | ✓ | ✓ | ✓ | ✓ |
| NGCODE-10 (Performance) | N/A | N/A | N/A | ✓ | ✓ | ✓ |
| NGCODE-11 (Accessibility) | N/A | N/A | ✓ | ✓ | ✓ | ✓ |
| NGCODE-12 (Table Selection) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| NGCODE-13 (Error Handling) | N/A | N/A | ✓ | N/A | ✓ | ✓ |
| NGCODE-14 (Dependency Injection) | N/A | ✓ | N/A | N/A | ✓ | ✓ |
