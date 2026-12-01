# Application Design Questionnaire

## Purpose

Collect layer-specific inputs AFTER requirements are approved but BEFORE the four-layer design is produced. These questions directly feed into the Layer 3/Layer 4 split decision — the most critical output of the design phase.

## When to Execute

- **After** Requirements Analysis is approved
- **Before** Four-Layer Design begins
- Load `project-context.md` from Phase 0 to avoid re-asking general questions
- Load approved requirements to reference functional scope

## Prerequisites

Before asking these questions, confirm:
1. `aidlc-docs/inception/project-context.md` exists (from Phase 0)
2. Requirements Analysis stage is marked COMPLETED in aidlc-state.md
3. Functional requirements document is approved

## Execution Rules

1. Present questions one section at a time (one section per layer)
2. Reference approved requirements when asking — connect questions to specific features/stories
3. If UI/UX design assets exist in `design-assets/`, reference them in Layer 3/4 questions
4. Accept "TBD" for non-critical items but flag them as design risks
5. Store all answers in `aidlc-docs/inception/application-design/design-inputs.md`

---

## Section 1 — Layer 1: Standards & Guardrails

**Context to load**: Project constraints from `project-context.md` (Q14-Q17), compliance answers (Q16), extension registry from AIDLC rule details.

Present the following, pre-populated with initial recommendations based on Phase 0 answers:

```
LAYER 1 — STANDARDS & GUARDRAILS QUESTIONS:

Based on your project context, I've identified these potentially applicable standards.
Please confirm, adjust, or add to this list.

Q1. Review the following standards assessment. For each, confirm Mandatory, Optional, 
    or Not Applicable:

    | # | Standard/Guardrail | Recommended | Your Decision |
    |---|-------------------|-------------|---------------|
    | a | Security Auth (SSO, JWT, RBAC) | [auto from Q16] | |
    | b | Security Baseline (input validation, secrets) | [auto] | |
    | c | Security Encryption (data at rest/transit) | [auto from Q16] | |
    | d | Observability (structured logging, tracing) | [auto] | |
    | e | Error Handling (structured errors, resilience) | [auto] | |
    | f | Multi-Tenancy Isolation | [auto from Q19] | |
    | g | CI/CD Governance | [auto from Q17] | |
    | h | API Design Standards | [auto] | |
    | i | Performance Standards | [auto from Q4] | |
    | j | Responsible AI Governance | [if AI/LLM involved] | |
    | k | Database Standards | [auto] | |
    | l | Testing / Quality Assurance | [auto] | |
    | m | Globalization / Localization | [auto from Q3, Q19] | |

Q2. Are there additional enterprise or organizational standards not listed above 
    that this project must comply with?
    [Answer]:

Q3. Are there any standards from the list that you want to DEFER to a later phase 
    (not skip entirely, but not enforce in Sprint 0)?
    [Answer]:

Q4. For mandatory standards — should they be enforced in Layer 3 foundation only, 
    or also validated per-feature in Layer 4 workstream packages?
    A) Layer 3 only — trust that the foundation handles compliance
    B) Both — validate at Layer 3 AND per-feature in Layer 4
    C) Depends on the standard — [specify which need per-feature validation]
```

---

## Section 2 — Layer 2: Domain Knowledge

**Context to load**: Business functions from `project-context.md` (Q19), integrations (Q20), documentation availability (Q21), approved requirements.

```
LAYER 2 — DOMAIN KNOWLEDGE QUESTIONS:

Based on your requirements, I need to understand what business knowledge 
the project requires.

Q5. For each business function involved, what domain knowledge is needed?
    (Answer per function — I'll organize Layer 2 by function)

    Function: [from Q19 answers]
    a) Key business rules that must be encoded:
    b) Critical terminology the system must understand:
    c) Workflows or approval chains involved:
    d) Compliance/regulatory context specific to this function:
    e) Data concepts and entities specific to this domain:
    f) Reference documents or knowledge sources available:

    [Repeat for each business function from Q19]

Q6. Which domain knowledge MUST be provided by SMEs vs can be derived 
    from existing documentation?
    
    | Knowledge Area | Source | SME Required? | Availability |
    |---------------|--------|---------------|--------------|
    | [area] | [doc/SME/both] | [Yes/No] | [Available/Pending] |

Q7. Are there industry-specific data standards or formats the system must 
    support? (e.g., HL7 for healthcare, SWIFT for finance, EDI for supply chain)
    [Answer]:

Q8. Are there existing business rules engines, policy systems, or knowledge 
    bases this project should consume or integrate with?
    [Answer]:

Q9. Is there seasonality, event-driven business logic, or time-sensitive 
    workflows that affect the design?
    [Answer]:
```

---

## Section 3 — Layer 3: Application Core (Shared Foundation)

**Context to load**: Tech stack from `project-context.md` (Q15), team familiarity (Q11), lead dev count (Q7), approved requirements for technical scope.

```
LAYER 3 — APPLICATION CORE QUESTIONS:

These questions determine what the lead developers build as the shared 
foundation that ALL Layer 4 developers will build upon.

Q10. What is the primary architecture pattern for this application?
    A) Monolithic with modular structure
    B) Microservices
    C) Event-driven / CQRS
    D) Serverless functions
    E) Agentic / LLM-orchestrated
    F) Hybrid: [specify]

Q11. What are the core data entities that span multiple features?
    (These become the shared database schema in Layer 3)
    [Answer]: (list entities — e.g., User, Tenant, Order, Employee, etc.)

Q12. What integration patterns are needed? (select all that apply)
    A) REST API calls to external services
    B) GraphQL federation
    C) Message queue / event bus (async)
    D) Webhook consumption
    E) Database-to-database sync
    F) File/batch processing
    G) Real-time streaming (WebSocket, SSE)
    H) LLM/AI service calls
    I) Other: [specify]

Q13. What shared technical capabilities must Layer 3 provide?
    (confirm each — these become the "extension points" Layer 4 hooks into)

    | Capability | Needed? | Notes |
    |-----------|---------|-------|
    | Auth middleware + RBAC framework | | |
    | Multi-tenant data scoping | | |
    | API framework with error handling | | |
    | Database access layer + migrations | | |
    | Event publishing / subscription | | |
    | External service client base | | |
    | Caching layer | | |
    | File storage abstraction | | |
    | Background job framework | | |
    | Feature flag system | | |
    | Audit logging | | |
    | Rate limiting | | |
    | Data validation framework | | |
    | Notification service | | |

Q14. For the FRONTEND shared foundation (if frontend workstream exists):
    a) Component library approach:
       A) Build custom design system from Figma tokens
       B) Extend existing component library (specify: Material, Ant, etc.)
       C) Headless components + custom styling
    b) State management:
       A) Centralized store (Redux, NgRx, etc.)
       B) Distributed / per-feature state
       C) Server-state focused (React Query, SWR, etc.)
       D) Hybrid
    c) What shared UI patterns must Layer 3 establish?
       (e.g., form handling, data tables, navigation, error boundaries)
       [Answer]:

Q15. For the TEST FRAMEWORK shared foundation (if testing workstream exists):
    a) What testing levels are required?
       A) Unit tests
       B) Integration tests
       C) Contract tests (API contracts)
       D) E2E tests
       E) Performance tests
       F) Security tests
    b) What test data strategy?
       A) Factories / fixtures per feature
       B) Shared test database with seeded data
       C) Mock services / test doubles
       D) Combination: [specify]
    c) What CI integration is needed for tests?
       [Answer]:

Q16. What API contracts must be defined in Layer 3 BEFORE Layer 4 begins?
    (These are the interfaces Layer 4 devs implement against)
    [Answer]: (list key API groups or contract areas)

Q17. Are there cross-cutting concerns that affect ALL features?
    (e.g., audit trail on every mutation, tenant header on every request,
     correlation IDs on every log entry)
    [Answer]:
```

---

## Section 4 — Layer 4: Parallel Delivery Scope

**Context to load**: Approved requirements/user stories, team size from `project-context.md` (Q8-Q9), design assets if available.

```
LAYER 4 — PARALLEL DELIVERY SCOPE QUESTIONS:

These questions determine how work is distributed to individual developers 
after the Layer 3 foundation is complete.

Q18. List the features/modules from your requirements that can be built 
     independently once the shared foundation exists:
    
    | # | Feature/Module | Backend? | Frontend? | Tests? | Dependencies |
    |---|---------------|----------|-----------|--------|--------------|
    | 1 | | | | | |
    | 2 | | | | | |
    | ... | | | | | |

Q19. Are there features that CANNOT be parallelized — they must be built 
     sequentially because one depends on another?
    [Answer]: (list dependencies between features)

Q20. For frontend features — are Figma designs available or expected before 
     development begins?
    A) Yes — designs will be ready before Sprint 1
    B) Partial — some features have designs, others don't yet
    C) No — frontend devs will work from requirements/wireframes only
    D) Iterative — designs arrive as sprints progress

Q21. How should features be sized for individual developers?
    A) One feature = one developer (full ownership)
    B) Large features split across multiple developers
    C) Mix — small features per person, large features shared
    D) Let the sprint plan determine based on complexity

Q22. What is the expected output from each Layer 4 developer's workstream?
    (select all that apply per workstream type)
    
    Backend developer produces:
    □ API endpoints (implementation)
    □ Database queries/repositories
    □ Business logic / service layer
    □ Integration with external services
    □ Background jobs / event handlers
    □ Other: [specify]

    Frontend developer produces:
    □ Feature pages / views
    □ Feature-specific components
    □ State management for feature
    □ API integration (calling backend)
    □ Form implementations
    □ Other: [specify]

    Test developer produces:
    □ Unit tests for the feature
    □ Integration tests
    □ E2E test scenarios
    □ Performance test scripts
    □ Test data / fixtures for the feature
    □ Other: [specify]

Q23. Are there shared services or modules that sit BETWEEN Layer 3 and Layer 4?
    (e.g., a "user management" module that multiple features depend on but 
     isn't quite a shared utility)
    [Answer]:

Q24. What is the definition of "done" for a Layer 4 workstream package?
    A) Code complete + unit tests passing
    B) Code complete + all tests + code review
    C) Code complete + tests + integrated with other workstreams
    D) Custom: [specify]
```

---

## Processing Answers

After all sections are answered, produce `design-inputs.md` with this structure:

```markdown
# Application Design Inputs — [Project Name]

**Generated**: [ISO timestamp]
**Based on requirements**: [reference to approved requirements document]
**Project context**: [reference to project-context.md]

## Layer 1 — Standards Decisions
| Standard | Decision | Enforcement Scope | Rationale |
|----------|----------|-------------------|-----------|
| [name] | Mandatory/Optional/Deferred/N/A | L3 only / L3+L4 | [reason] |

## Layer 2 — Domain Knowledge Map
### [Business Function 1]
- Business rules: [from Q5]
- Terminology: [from Q5]
- Workflows: [from Q5]
- SME source: [from Q6]
- Data standards: [from Q7]

### [Business Function 2]
...

## Layer 3 — Shared Foundation Scope
- Architecture pattern: [from Q10]
- Core data entities: [from Q11]
- Integration patterns: [from Q12]
- Shared capabilities: [from Q13]
- Frontend foundation: [from Q14]
- Test framework: [from Q15]
- API contracts to define: [from Q16]
- Cross-cutting concerns: [from Q17]

## Layer 4 — Delivery Distribution
- Feature list with workstream mapping: [from Q18]
- Sequential dependencies: [from Q19]
- Design asset availability: [from Q20]
- Sizing approach: [from Q21]
- Workstream outputs: [from Q22]
- Intermediate modules: [from Q23]
- Definition of done: [from Q24]

## Open Items & Risks
- [List any TBD answers that create design risk]
- [List any dependencies that could block sprint planning]

## Ready for Four-Layer Design
All inputs collected. Proceeding to produce the four-layer design document
with explicit Layer 3 / Layer 4 boundary.
```

---

## Completion Message

```
## Application Design Questionnaire Complete

### Summary of Key Design Inputs
- **Architecture**: [pattern from Q10]
- **Standards enforced**: [count] mandatory, [count] optional
- **Shared capabilities (Layer 3)**: [count] identified
- **Parallel features (Layer 4)**: [count] features across [count] workstreams
- **Sequential dependencies**: [count] (affects sprint sequencing)
- **Domain functions covered**: [list from Q5]

### Design Risks Identified
- [Any TBD items that could materially affect the design]

### Next Step
Proceeding to produce the **Four-Layer Application Design** with:
- Explicit Layer 3 / Layer 4 boundary
- Extension point contracts
- Workstream type mapping

**Ready to proceed, or would you like to adjust any answers?**
```

---

## Gate Rule

**DO NOT proceed to Four-Layer Design until:**
1. All Layer 3 questions (Q10-Q17) have definitive answers (these drive the critical split)
2. Layer 4 feature list (Q18) is populated with at least the major features
3. The `design-inputs.md` file has been generated
4. The user has confirmed readiness to proceed

**CRITICAL**: If Q13 (shared capabilities) or Q18 (feature list) are incomplete, the Layer 3/Layer 4 boundary CANNOT be determined accurately. Insist on answers before proceeding.
