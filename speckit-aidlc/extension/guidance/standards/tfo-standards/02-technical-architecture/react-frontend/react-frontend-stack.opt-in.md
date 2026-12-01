# React Frontend Tech Stack — Opt-In

**Extension**: React Frontend Tech Stack

## Opt-In Prompt

This extension presents questions across **two stages** when React has been identified as the frontend framework:
- **Requirements Analysis** — State management and styling/UI library decisions (architectural constraints that influence requirements)
- **Application Design** — Language, testing framework, and remaining technology choices

---

## Part 1: Requirements Analysis Stage Questions

### Trigger Condition

These questions SHALL be presented **ONLY** when ALL of the following conditions are met:
- The current stage is **Requirements Analysis**
- **React has been explicitly confirmed as the frontend framework by the user** — this means one of:
  - The user explicitly stated React in their initial request (e.g., "build a React app", "use React for the frontend")
  - A prior question in this Requirements Analysis session asked which frontend framework to use, and the user answered React
- **Workspace/brownfield detection alone is NOT sufficient** — if the existing codebase contains React but the user has not explicitly confirmed React as the framework choice for this change request, the model MUST ask a framework confirmation question first (e.g., "The existing codebase uses React. Should this change request continue with React as the frontend framework? A) Yes B) No — use a different framework"). Only after the user explicitly confirms React should Part 1 questions be presented.
- If the frontend framework has NOT yet been determined during Requirements Analysis, these questions MUST NOT be presented. Instead, include a framework-selection question first. Only after React is confirmed should Part 1 questions be appended to the same question set.
- If Angular or another non-React framework is identified, skip this extension entirely — it does not apply.

**CRITICAL — Question Batch Behavior**:
- These React-specific questions MUST NOT appear in the initial question batch presented to the user. They are NOT conditional questions shown "in case" — they are gated questions that only exist after a precondition is met.
- Do NOT include these questions with a "applies only if React is selected" caveat. If React has not been confirmed yet, these questions DO NOT EXIST in the question set.
- The correct flow is: (1) present all non-framework-dependent questions + the framework selection question, (2) wait for the user's answer, (3) if the user selects React, THEN present the React-specific follow-up questions in a SUBSEQUENT question batch or append them to the requirements document.
- If the model cannot split question presentation into two rounds, then these questions MUST be deferred entirely to the Application Design stage (see Part 2 Late Detection Fallback).

### Requirements-Level Technology Questions

```markdown
## Question: React Frontend — State Management & UI Decisions (Requirements Analysis)

React has been identified as the frontend framework. The following decisions affect requirements scope, NFR assessments, and downstream design. Please confirm:

### Mandatory (enforced automatically when React frontend is selected):
- **Framework**: React (latest stable) with Vite
- **State Management**: Redux Toolkit + RTK Query (global state); React hooks (local state)
- **Routing**: React Router (latest stable) with lazy loading and data loaders
- **Authentication**: MSAL React (Authorization Code Flow + PKCE)
- **Error Handling**: Error Boundaries + centralized error reporting
- **Effect Lifecycle**: Cleanup functions, AbortController, exhaustive dependency arrays
- **i18n**: react-i18next

### Decisions Required:

**1. UI Component Library** — Which UI component library should be used?

A) TfO Groove 2.0 (tfo-groove) — organization's in-house component library. Note: JavaScript-only, does not support TypeScript. Selecting Groove constrains the Language choice to JavaScript.
B) Material UI (MUI) — comprehensive component library with TypeScript support, theming engine, and accessibility (recommended for enterprise apps)
C) React Bootstrap — Bootstrap components rebuilt for React with TypeScript support, familiar grid system, and responsive utilities (recommended for teams with Bootstrap experience)

[UI Library Answer]: 

---

**2. Styling Approach** — How should custom component styling be handled (beyond the chosen UI library)?

A) CSS Modules (recommended — scoped CSS, zero-runtime, build-time extraction)
B) Tailwind CSS (utility-first, rapid prototyping, design-token integration via tailwind.config)
C) CSS-in-JS (Emotion/styled-components) — only recommended if the chosen UI library requires it (e.g., MUI uses Emotion internally)

[Styling Answer]: 
```

### Requirements-Level Enforcement

Based on the user's answers at Requirements Analysis:
- **UI Library**: The selected library becomes the enforced standard under TECH-REACT-06. If Groove is selected (A), the Language question in Part 2 is constrained to JavaScript only.
- **Styling**: The selected approach becomes the enforced styling method under TECH-REACT-06.
- These decisions are recorded in the requirements document and carry forward as blocking constraints for all subsequent stages.

---

## Part 2: Application Design Stage Questions

### Trigger Condition

These questions SHALL be presented when:
- The project has been confirmed to use **React** as the frontend framework
- The current stage is **Application Design** (first design stage)
- Part 1 answers from Requirements Analysis are already recorded

**Late Detection Fallback**: If React was NOT confirmed during Requirements Analysis (e.g., framework decision was deferred or the request was ambiguous), and React is first confirmed during Application Design, then:
- Part 1 questions (UI Library + Styling) MUST be presented FIRST at the start of Application Design, BEFORE Part 2 questions
- Both Part 1 and Part 2 are presented together as a single combined question set in Application Design
- The answers carry the same enforcement weight as if they had been asked during Requirements Analysis
- Record in `aidlc-docs/audit.md`: *"React extension Part 1 questions deferred from Requirements Analysis to Application Design — framework was not confirmed until this stage."*

### Design-Level Technology Questions

```markdown
## Question: React Frontend — Language & Testing Choices (Application Design)

The UI library and styling decisions were confirmed during Requirements Analysis. Please confirm the remaining technology choices:

### Decisions Required:

**1. Language** — Which language should the project use?

**If Groove 2.0 was selected as UI library (Part 1, Answer 1 = A):**

A) JavaScript with ESLint + PropTypes + JSDoc (required — Groove does not support TypeScript)

Note: TypeScript is not available because TfO Groove 2.0 does not provide TypeScript type definitions.

**If MUI or React Bootstrap was selected (Part 1, Answer 1 = B or C):**

A) TypeScript with strict mode (recommended — static typing, better IDE support, catch errors at compile time)
B) JavaScript with ESLint + PropTypes + JSDoc (suitable for teams more comfortable with JS)

[Language Answer]: 

---

**2. Testing Framework** — Which testing tools should be used?

A) Vitest + React Testing Library + Playwright (recommended — Vite-native, fastest feedback loop)
B) Jest + React Testing Library + Playwright (established alternative if team has existing Jest expertise)

Note: Both options use React Testing Library for component tests, MSW for API mocking, and Playwright for E2E. Enzyme is deprecated and incompatible with React 18+.

[Testing Answer]: 
```

### Design-Level Enforcement

Based on the user's answers at Application Design:
- **Language**: If TypeScript (A), TECH-REACT-01 enforces strict mode, typed hooks, and no `any`. If JavaScript (B or forced by Groove), TECH-REACT-01 enforces ESLint strict ruleset, PropTypes on shared components, and JSDoc on exported functions.
- **Testing**: The selected unit test runner (Vitest or Jest) becomes the enforced test framework under TECH-REACT-07.
- TECH-REACT-02, TECH-REACT-03, TECH-REACT-04, TECH-REACT-05, TECH-REACT-08, TECH-REACT-09, TECH-REACT-10, TECH-REACT-11, and TECH-REACT-12 are **always enforced** regardless of choices when React is selected.

---

## Post-Selection Constraint

Once technology choices are made (at either stage), they become blocking constraints. Mixing in alternative technologies for the same concern (e.g., adding Zustand when Redux Toolkit is mandatory, or adding a second UI library without domain boundary justification) triggers a blocking TECH-REACT finding.

Decisions made at Requirements Analysis CANNOT be changed at Application Design without re-visiting Requirements Analysis and obtaining explicit approval.

---

## Conflict Resolution: Generic Requirements vs Extension Rules

**Problem**: During Requirements Analysis, the model may generate generic technology-choice questions (e.g., "How should the app manage state? A) Context API, B) Redux Toolkit, C) No preference") BEFORE the React extension's opt-in questions are presented. The user's generic answers may conflict with the extension's mandatory constraints.

**Resolution Protocol**:

1. **When this extension's Part 1 questions are presented during Requirements Analysis**, the model MUST first check if any prior generic questions in the same session already addressed state management or styling. If so:
   - Flag the overlap to the user: *"Note: Question [N] from earlier asked about state management/styling. This extension-specific question supersedes that answer with the approved options for React projects."*
   - The extension-specific answer becomes the binding constraint
   - The requirements document MUST be updated to reflect the extension-approved choice (not the generic answer)

2. **If a prior generic answer conflicts with a mandatory constraint** (e.g., user chose "Context API" generically, but TECH-REACT-02 mandates Redux Toolkit):
   - Inform the user: *"Your earlier answer selected [X], but TECH-REACT-02 mandates Redux Toolkit for global state in React projects. Redux Toolkit will be enforced. Context API is permitted only for theme/locale/compound components (not as a global state replacement)."*
   - Record the override in `aidlc-docs/audit.md`
   - The mandatory constraint wins — user cannot opt out of mandatory rules

3. **If a prior generic answer picked an option not in the approved list** (e.g., "Plain CSS" without modules, or "Chakra UI"):
   - Inform the user: *"Your earlier answer selected [X], which is not in the approved options for React frontends. Please choose from the approved alternatives below."*
   - Present only the approved options from this opt-in
   - Record the correction in `aidlc-docs/audit.md`

4. **Prevention (preferred)**: The model SHOULD detect that React is the frontend framework early in Requirements Analysis and present the extension-specific questions (Part 1) INSTEAD OF generic tech-choice questions. This avoids conflicts entirely. Generic questions about state management and styling SHOULD NOT be generated separately when this extension is active.

**Rule**: Extension-specific opt-in questions ALWAYS take precedence over generic requirements questions on the same topic. The model MUST NOT generate generic alternatives for topics covered by an active extension's opt-in.
