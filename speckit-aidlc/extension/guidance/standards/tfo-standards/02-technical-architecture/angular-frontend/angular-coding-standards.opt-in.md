# Angular Coding Standards Extension

## Opt-In Prompt

Would you like to enable **Angular Coding Standards** for this project?

This extension enforces practitioner-level Angular development rules including:
- Zoneless change detection (Angular 21+) and signal-based component APIs
- Component property ordering, lifecycle cleanup, and service interaction patterns
- Service state management with Signals (guard flags, request cancellation, debouncing)
- Strict TypeScript enforcement (explicit `any` ban, readonly interfaces, typed API responses)
- SCSS styling prohibitions (rem over px, no max-width, no hardcoded colors, no `::ng-deep`, no `@import`)
- In-house Master Library and table component selection gates
- Security controls (RBAC directive, token storage, CSP, no secrets in code)
- Performance patterns (debounce inputs, cancel obsolete requests, computed signal optimization)
- Accessibility (keyboard navigation, focus indicators, skip links)
- 25+ explicit anti-patterns ("NEVER do" reference list)

**Enable if**: Your project uses Angular and you want consistent, implementation-level coding standards enforced during design and code generation stages.

**Skip if**: Your project does not use Angular, or you rely on a different Angular coding standard already documented elsewhere.

---

**Options**:
- **A)** Yes — Enable Angular Coding Standards
- **B)** No — Skip this extension

