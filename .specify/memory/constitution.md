<!--
Sync Impact Report
Version change: uninitialized scaffold -> 1.0.0
Modified principles: principle placeholders 1-5 -> the five principles below
Added sections: Technology and Scope Constraints; Development Workflow
Removed sections: none
Follow-up TODO: confirm the original ratification date
-->

# Angular TypeScript Lab Constitution

## Core Principles

### I. Preserve Angular Structure and Routing
Changes MUST preserve the existing Angular application structure and routing
behavior unless an explicitly approved feature requirement calls for a change.
This keeps the lab coherent and its examples aligned with the application users
already understand.

### II. Follow Established Angular Patterns
Components, templates, styling, and state MUST follow the standalone component,
template, styling, and signal/state patterns already present in the repository.
This makes new examples consistent with the codebase and easier to learn from.

### III. Keep Components Focused and Accessible
Components MUST have focused responsibilities, and user-facing behavior MUST
remain accessible. Implementations MUST use appropriate semantic elements,
labels, and interaction patterns so the application can be used and understood
across input methods and assistive technologies.

### IV. Test Every Behavior Change
Every behavior change MUST include tests that exercise the changed behavior and
its relevant edge cases. Tests MUST follow the repository's existing testing
patterns so regressions are caught at the level where the behavior is defined.

### V. Reuse Dependencies
Changes MUST reuse existing dependencies. A new dependency may be introduced
only when the implementation plan explains why existing capabilities are
insufficient and justifies the added maintenance cost.

## Technology and Scope Constraints

Changes MUST remain within the scope of the approved feature and preserve the
Angular and TypeScript application approach. Avoid unrelated restructuring or
new tooling; any necessary exception MUST be justified in the implementation
plan.

## Development Workflow

Before completing a change, run the established lint, unit-test, and build
checks. If a check is not configured in the repository, report it as
unavailable rather than claiming it passed or introducing replacement tooling
without justification. The current npm scripts provide unit tests through
`npm test` and a production build through `npm run build`.

## Governance

This constitution governs feature planning, implementation, and review.
Amendments MUST document their rationale, be reviewed with the change they
govern, and update this document's version and last-amended date. Changes that
remove or materially redefine a principle require a MAJOR version increment;
new principles or materially expanded guidance require MINOR; clarifications
and non-semantic refinements require PATCH.

Every implementation review MUST check the change against the principles above,
confirm that required behavior tests are present, and verify the applicable
configured quality checks. Any exception MUST be explicitly justified in the
change proposal and accepted during review.

**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE): original adoption date unavailable | **Last Amended**: 2026-11-30
