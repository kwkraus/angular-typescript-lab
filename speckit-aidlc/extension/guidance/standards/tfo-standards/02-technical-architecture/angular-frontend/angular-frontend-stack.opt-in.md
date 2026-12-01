# Angular Frontend Tech Stack — Opt-In

**Extension**: Angular Frontend Tech Stack

## Opt-In Prompt

The following question is presented during the **Application Design stage** (NOT during Requirements Analysis). This extension is triggered ONLY when Angular has been identified as the frontend framework.

### Trigger Condition

This opt-in question SHALL be presented when:
- The project has been confirmed to use **Angular** as the frontend framework
- The current stage is **Application Design** (first design stage)

### Technology Choice Question

```markdown
## Question: Angular Frontend Technology Choices

Angular has been identified as the frontend framework. The following technology choices need to be made for your project. Please select your preferences:

### Mandatory (enforced automatically when Angular is selected):
- **Framework**: Angular with Angular CLI
- **Language**: TypeScript (strict mode)
- **HTTP**: Angular HttpClient with interceptors
- **Routing**: Angular Router with lazy loading

### Technology Choices Required:

**1. State Management** — How should application state be managed?

A) NgRx (recommended for complex enterprise applications with significant shared state)
B) Angular Signals (simpler reactive state, less boilerplate, Angular 16+)
C) RxJS + Services (moderate complexity, observable-based patterns)

[State Management Answer]: 

---

**2. UI Component Library** — Which UI component library should be used?

A) Angular Material (Google Material Design, well-integrated with Angular)
B) PrimeNG (rich component library with extensive widget set)
C) Custom Design System (in-house component library with defined design tokens)
D) Tailwind CSS + Headless UI (utility-first CSS with unstyled accessible components)

[UI Library Answer]: 

---

**3. Testing Framework** — Which testing tools should be used?

A) Vitest for unit tests + Cypress for E2E (recommended — fast, modern, Angular CLI default for new projects)
B) Vitest for unit tests + Playwright for E2E
C) Jest for unit tests + Cypress for E2E
D) Jest for unit tests + Playwright for E2E

Note: Karma is deprecated as of Angular 16 and removed from Angular CLI defaults in Angular 17+.

[Testing Answer]: 
```

### Enforcement Behavior

Based on the user's answers:
- **State Management**: The selected approach (NgRx, Signals, or RxJS+Services) becomes the enforced pattern under TECH-NG-02
- **UI Component Library**: The selected library becomes the enforced standard under TECH-NG-06
- **Testing Framework**: The selected tools become the enforced testing stack under TECH-NG-07
- TECH-NG-01, TECH-NG-03, TECH-NG-04, TECH-NG-05, and TECH-NG-08 are **always enforced** regardless of choices when Angular is selected


### Post-Selection Constraint

Once technology choices are made, they become blocking constraints. Mixing in alternative technologies for the same concern (e.g., adding PrimeNG when Angular Material was selected) triggers a blocking TECH-NG finding.
