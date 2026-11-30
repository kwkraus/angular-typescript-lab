<!--
Sync Impact Report
Version change: unversioned scaffold -> 1.0.0 (initial adoption)
Modified principles: all five placeholder principles replaced with:
- I. Preserve Application Structure and Routing
- II. Follow Established Angular Patterns
- III. Keep Components Focused and Accessible
- IV. Test Every Behavior Change
- V. Reuse Dependencies and Pass Quality Gates
Added sections: Engineering Constraints; Development Workflow; concrete Governance rules.
Removed sections: none; scaffold examples and placeholder text removed.
Follow-up TODOs:
- No lint script or Angular lint target is currently configured. Establish the lint
  command in a separately approved tooling change; until then, report this gate as unavailable.
Template and command files: unchanged; they read the constitution at runtime.
Review note: remove this temporary report before committing the amended constitution.
-->

# Angular TypeScript Lab Constitution

## Core Principles

### I. Preserve Application Structure and Routing

Changes MUST preserve the existing application layout, bootstrap and provider configuration,
and routing behavior unless an approved feature specification explicitly requires a change.
The root redirect to `/lessons`, lesson list and detail navigation, route-parameter binding,
missing-lesson handling, and wildcard not-found handling MUST remain intact for unrelated
work. This keeps the small learning application readable and existing URLs reliable.

### II. Follow Established Angular Patterns

Implementation MUST follow the repository's standalone components, explicit component
imports, typed signal inputs and outputs, dependency injection, template bindings, and
existing styling conventions. Templates MUST use the established Angular control-flow
patterns. Shared state MUST follow the existing injectable store and signal pattern, with
`computed` values for derived state and immutable updates for collection signals.
Changes MUST NOT introduce a parallel component or state architecture without an approved
plan explaining why the existing patterns cannot satisfy the requirement.

### III. Keep Components Focused and Accessible

Each component MUST have a single UI responsibility. Presentational components MUST expose
typed inputs and outputs rather than taking ownership of shared application state.
Interactive UI MUST use semantic elements, keyboard-operable controls, accessible names,
and programmatically exposed state where applicable. Changes MUST preserve visible focus
indicators and MUST NOT communicate essential information through color alone.
Review MUST verify these requirements so that the learning app remains usable and easy to follow.

### IV. Test Every Behavior Change

Every behavior change MUST include automated tests that demonstrate the new or corrected
behavior and cover relevant edge cases. A regression test MUST fail against the previous
behavior and pass with the fix. Routing changes MUST test affected navigation and fallback
cases; shared-state changes MUST test affected consumers and derived values. Tests MUST
follow the existing Angular test setup and assert observable behavior rather than private
implementation details. Documentation-only changes do not require application tests.

### V. Reuse Dependencies and Pass Quality Gates

Changes MUST reuse existing dependencies unless the implementation plan explicitly justifies
a new dependency, explains why existing capabilities are insufficient, and records its
maintenance and compatibility impact. Code changes MUST pass the established lint, unit-test,
and production-build checks before acceptance. A missing or failing check MUST be reported
explicitly and MUST NOT be represented as passing.

## Engineering Constraints

- The existing Angular and TypeScript application and its standalone architecture are the
  baseline; changes MUST remain compatible with the repository's declared runtime and
  compiler constraints.
- TypeScript and template type safety MUST be preserved. Plans MUST NOT weaken compiler
  checks to accommodate an implementation.
- Existing template and shared stylesheet conventions MUST be reused. New abstractions
  MUST have a concrete requirement rather than speculative future use.
- Lesson progress MUST remain shared in-memory state that resets on refresh unless an
  approved feature explicitly changes persistence behavior.
- Changes MUST remain scoped to the approved requirement and update directly affected
  documentation when behavior or contributor commands change.

## Development Workflow

1. Before implementation, the specification and plan MUST identify affected routes,
   components, templates, styles, state, tests, and any proposed dependency additions.
   The plan MUST include a constitution compliance check and justify any requested exception.
2. Implementation MUST preserve unrelated behavior and include focused automated tests for
   every behavior change. UI review MUST verify keyboard interaction, accessible names,
   exposed state, and focus visibility where applicable.
3. Before accepting code changes, contributors MUST run `npm test` and `npm run build`,
   plus the established lint command when configured. The current repository has no lint
   script or Angular lint target; contributors MUST report lint as unavailable until a
   separately approved tooling change establishes it, not invent a successful lint result.
4. Review MUST record the checks run and their outcomes, assess compliance with all five
   principles, and resolve failures or explicitly document blocking gaps. Documentation-only
   amendments require document validation, not application lint, tests, or builds.

## Governance

This constitution governs project specifications, plans, implementation, and review.
Contributors MUST resolve conflicts with it before accepting a change. Feature-specific
exceptions MUST be explicit in the plan, include their rationale and impact, and receive
maintainer approval; they MUST NOT silently redefine a principle.

Amendments MUST document the proposed rule changes, rationale, compatibility impact, and
any migration work, and receive maintainer approval before acceptance. Each amendment MUST
update the version and last-amended date while preserving the original ratification date.
Versions MUST follow semantic versioning: MAJOR for incompatible principle removals or
redefinitions, MINOR for new principles or materially expanded guidance, and PATCH for
non-semantic clarifications and corrections.

Every implementation plan and pull-request review MUST check constitution compliance.
Constitution amendments MUST be validated for complete values, consistent version metadata,
ISO-formatted dates, and testable rules. Dependent templates and commands consume this
document at runtime and MUST NOT be modified as part of the constitution-only workflow.

**Version**: 1.0.0 | **Ratified**: 2026-11-30 | **Last Amended**: 2026-11-30
