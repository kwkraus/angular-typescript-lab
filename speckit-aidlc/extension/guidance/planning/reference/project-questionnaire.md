# Phase 0 â€” Project Questionnaire

## Purpose

Collect foundational project context BEFORE requirements analysis begins. This information shapes every subsequent stage â€” requirements depth, design approach, team distribution, and construction strategy.

## When to Execute

- **Always** â€” This is the FIRST interaction for any new project or change request.
- Runs BEFORE Workspace Detection and Requirements Analysis.
- Must be completed and answers stored before proceeding.

## Execution Rules

1. Ask questions in sections (one section at a time)
2. Wait for user answers before proceeding to the next section
3. If user provides partial answers, ask follow-up for missing critical items
4. Accept "unknown" or "TBD" for non-critical items â€” mark them as assumptions
5. Store all answers in `aidlc-docs/inception/project-context.md`

---

## Section A â€” Project Identity

Ask these questions first to establish the fundamental project nature:

```
PROJECT IDENTITY QUESTIONS:

Q1. Is this a new application (greenfield) or are you modernizing/extending 
    an existing application (brownfield)?
    A) Greenfield â€” building from scratch
    B) Brownfield â€” modernizing or migrating existing code

Q2. What is the business goal of this project? (one sentence)
    [Answer]:

Q3. Who are the target users?
    A) Internal employees only
    B) External customers only
    C) Both internal and external
    D) System-to-system (no direct users)
    E) Other: [specify]

Q4. What is the expected end-state?
    A) Proof of Concept / Prototype
    B) MVP â€” minimum viable for production
    C) Production-grade â€” full feature set
    D) Enterprise-scale â€” high availability, multi-region

Q5. [BROWNFIELD ONLY] Provide the repository URL for the existing application:
    [Answer]:

Q6. [BROWNFIELD ONLY] What is the primary goal of the brownfield effort?
    A) Full rewrite â€” replace entirely with new architecture
    B) Incremental migration â€” move piece by piece to new patterns
    C) Feature extension â€” add new features using current standards
    D) Modernization â€” update tech stack while preserving logic

Q7. Do you have existing prototypes (built for budget approval, demos, or validation)?
    A) Yes â€” Figma prototypes (screens, flows, design specs)
    B) Yes â€” HTML/code prototype (working clickable prototype)
    C) Yes â€” Both Figma and HTML prototypes
    D) No â€” no prototypes exist

Q8. [IF Q7 = A, B, or C] What do the prototypes cover?
    A) Full application â€” all major features and flows
    B) Partial â€” key features only (specify which)
    C) Key user journeys only (happy paths)
    D) Wireframes / low-fidelity concepts only

Q9. [IF Q7 = A, B, or C] What is the fidelity level of the prototypes?
    A) Wireframe â€” layout and structure only
    B) Low-fidelity â€” basic visuals, placeholder content
    C) High-fidelity â€” polished visuals, real-ish content, interaction details
    D) Production-ready â€” code/design suitable for direct use in build

Q10. [IF Q7 = A, B, or C] What is the sanctioned status of the prototypes?
    A) Approved â€” build exactly what was prototyped (stakeholders signed off)
    B) Approved directionally â€” follow the prototype but open to refinements
    C) Exploratory â€” prototype was for exploration, design can diverge
    D) Mixed â€” some parts approved, others exploratory (specify)

Q11. [IF Q7 = B or C] For the HTML prototype â€” what is the reuse intent?
    A) Adopt â€” migrate prototype code into the real application
    B) Reference â€” rebuild using proper patterns but match the prototype visually
    C) Hybrid â€” keep some prototype code, rebuild other parts
    D) Discard â€” prototype was throwaway, rebuild from scratch using the design only
```

**Prototype Trigger**: If Q7 = A, B, or C â†’ Prototype Analysis stage will execute after Workspace Detection.

---

## Section B â€” Team Structure

Ask these to determine Layer 3 team size and Layer 4 distribution:

```
TEAM STRUCTURE QUESTIONS:

Q12. How many lead developers will own the shared foundation (Layer 3)?
    A) 1 lead developer
    B) 2 lead developers
    C) 3+ lead developers
    D) Not yet determined

Q13. How many developers will work on parallel feature delivery (Layer 4)?
    A) 1-2 developers
    B) 3-5 developers
    C) 6-10 developers
    D) 10+ developers
    E) Not yet determined

Q14. What workstream types will you have? (select all that apply)
    A) Backend development
    B) Frontend development
    C) Testing / QA
    D) Data engineering
    E) DevOps / Infrastructure
    F) Other: [specify]

Q15. Does the team have domain expertise or will Subject Matter Experts (SMEs) 
     provide business knowledge?
    A) Team has strong domain expertise
    B) Team has some domain knowledge â€” SMEs will supplement
    C) Team has no domain knowledge â€” fully dependent on SMEs
    D) Mixed â€” some team members are domain experts

Q16. What is the team's familiarity with the target tech stack?
    A) Very familiar â€” team has used it extensively
    B) Somewhat familiar â€” some team members know it
    C) New to the team â€” learning curve expected
    D) Mixed across team members

Q17. Are there external vendors, offshore teams, or contractors involved?
    A) No â€” fully internal team
    B) Yes â€” offshore/nearshore development team
    C) Yes â€” external vendor for specific components
    D) Yes â€” mixed model
```

---

## Section C â€” Constraints & Environment

Ask these to understand hard boundaries:

```
CONSTRAINTS & ENVIRONMENT QUESTIONS:

Q18. What is the timeline constraint?
    A) Aggressive â€” less than 3 months to production
    B) Standard â€” 3-6 months
    C) Comfortable â€” 6-12 months
    D) Long-term â€” 12+ months
    E) No hard deadline

Q19. What is the deployment target?
    A) AWS (specify services if known)
    B) Azure (specify services if known)
    C) GCP (specify services if known)
    D) On-premises / private cloud
    E) Hybrid (cloud + on-prem)
    F) Not yet determined

Q20. Are there mandated technologies or frameworks?
    [Answer]: (list any required languages, frameworks, databases, etc.)

Q21. Which compliance or regulatory frameworks apply?
    A) SOX (financial controls)
    B) HIPAA (healthcare data)
    C) GDPR (EU data protection)
    D) PCI-DSS (payment card data)
    E) FedRAMP (US government)
    F) Industry-specific: [specify]
    G) Internal corporate standards only
    H) None / not yet determined

Q22. Is there an existing CI/CD pipeline or platform the project must use?
    A) Yes â€” [specify platform]
    B) No â€” will be set up as part of this project
    C) Partially â€” some pipeline exists, needs extension

Q23. Are there budget constraints that affect technology choices?
    A) Yes â€” significant constraints (specify)
    B) Some constraints â€” prefer cost-effective options
    C) No significant budget constraints
    D) Not yet determined
```

---

## Section D â€” Domain Context (High-Level)

Ask these to understand the business landscape (detailed domain questions come later in the Application Design Questionnaire):

```
DOMAIN CONTEXT QUESTIONS:

Q24. Which business functions does this project touch? (select all that apply)
    A) Human Resources / Talent
    B) Finance / Accounting
    C) Procurement / Supply Chain
    D) Customer Service / Support
    E) Sales / Marketing
    F) Operations / Manufacturing
    G) IT / Internal Services
    H) Legal / Compliance
    I) Other: [specify]

Q25. Are there existing systems this project must integrate with?
    [Answer]: (list known integrations â€” APIs, databases, SaaS platforms, etc.)

Q26. Is there existing documentation (process maps, business rules, API specs) 
     available?
    A) Yes â€” comprehensive documentation exists
    B) Partial â€” some docs exist but incomplete
    C) Minimal â€” mostly tribal knowledge
    D) None â€” discovery needed

Q27. Who are the key stakeholders and how accessible are they?
    [Answer]: (list roles and availability)
```

---

## Section E â€” Domain Knowledge Collateral (Layer 2)

**Purpose**: Collect any existing documentation or collateral that should inform the Domain Knowledge extension (`domain-knowledge-baseline.md`). This is Layer 2 of the four-layer model â€” the AI uses these materials to understand your domain when generating code.

Ask:

```
DOMAIN KNOWLEDGE COLLATERAL:

Q28. Do you have existing collateral (documents, specs, diagrams) that capture 
     your domain knowledge? These will be used to auto-generate the 
     domain-knowledge-baseline.md extension for this project.

     Accepted formats:
     â€¢ PDF (.pdf) â€” process maps, business rules, SOPs
     â€¢ Word (.docx) â€” requirements, design docs, domain models
     â€¢ Markdown (.md) â€” technical specs, API docs, architecture decisions
     â€¢ YAML (.yaml) â€” OpenAPI/Swagger specs, config schemas
     â€¢ JSON (.json) â€” API contracts, schema definitions
     â€¢ Excel (.xlsx) â€” data dictionaries, entity catalogs
     â€¢ CSV (.csv) â€” glossaries, lookup tables, entity lists
     â€¢ Text (.txt) â€” business rules, meeting notes
     â€¢ PNG (.png) â€” architecture diagrams, process flows
     â€¢ JPEG (.jpg) â€” diagrams, whiteboard captures

     No other file formats are accepted.

     How to make collateral visible to your IDE:

     FOR KIRO:
       Place files in: .tfo-aidlc/domain-collateral/
       The AI reads these files during inception and uses them to populate
       the domain-knowledge-baseline.md extension automatically.

     FOR GITHUB COPILOT:
       Place files in: .tfo-aidlc/domain-collateral/
       Reference them in copilot-instructions.md or use @-imports in
       instruction files to bring them into context.

     SHARED (both IDEs):
       Place files in: .tfo-aidlc/domain-collateral/ (workspace root)
       Both IDEs can access this location.

    Select what you have:
    A) Yes â€” I have documents ready to provide (will place in .tfo-aidlc/domain-collateral/)
    B) Yes â€” documents exist but need to be gathered (I'll add them later)
    C) Partial â€” some docs exist, will supplement with Q&A during requirements
    D) No â€” all domain knowledge is tribal/verbal (discovery during requirements)

Q29. [IF Q28 = A or B] What types of collateral will you provide? (select all)
    A) Business rules / SOPs / process documentation
    B) Data model / entity relationship diagrams
    C) API specifications (OpenAPI, GraphQL, WSDL)
    D) Integration documentation (external systems)
    E) Glossary / domain terminology reference
    F) Architecture decision records (ADRs)
    G) User journey maps / workflow diagrams
    H) Compliance / regulatory requirements docs
    I) Other: [specify]

Q30. [IF Q28 = A] Would you like the AI to auto-generate the domain-knowledge 
     extension from your collateral?
    A) Yes â€” generate domain-knowledge-baseline.md from provided collateral
    B) Yes â€” generate a draft for me to review and refine
    C) No â€” I will write domain-knowledge-baseline.md manually
```

**IDE Behavior After Q28**:
- If Q28 = A and Q30 = A or B: The AI will read all files from `.tfo-aidlc/domain-collateral/` (or IDE-specific path) during Requirements Analysis and produce a populated `domain-knowledge-baseline.md`.
- If Q28 = B: A reminder is logged. When the user later adds files to `.tfo-aidlc/domain-collateral/`, the AI re-reads and regenerates.
- If Q28 = C or D: Domain knowledge is gathered via Q&A during Requirements Analysis (Mode A full discovery).

---

## Collateral Directory Structure

All collateral files go directly into `.tfo-aidlc/domain-collateral/` with no subfolders:

```
.tfo-aidlc/domain-collateral/
â”œâ”€â”€ README.md                 â† Instructions (do not remove)
â”œâ”€â”€ business-rules.pdf
â”œâ”€â”€ data-model.xlsx
â”œâ”€â”€ api-contract.yaml
â”œâ”€â”€ glossary.csv
â”œâ”€â”€ architecture.png
â””â”€â”€ ...                       â† All files flat, no nesting
```

> **No subdirectories.** Place all files directly in `.tfo-aidlc/domain-collateral/`.

**IDE-specific aliases** (symlinks or copies for IDE discovery):
- `.kiro/.tfo-aidlc/domain-collateral/` â†’ workspace `.tfo-aidlc/domain-collateral/`
- `.github/.tfo-aidlc/domain-collateral/` â†’ workspace `.tfo-aidlc/domain-collateral/`

---

After all sections are answered, produce `project-context.md` with this structure:

```markdown
# Project Context â€” [Project Name]

**Generated**: [ISO timestamp]
**Project Type**: [Greenfield / Brownfield]
**End-State Target**: [POC / MVP / Production / Enterprise]

## Business Goal
[From Q2]

## Target Users
[From Q3]

## Team Structure
- Lead developers (Layer 3): [From Q12]
- Parallel developers (Layer 4): [From Q13]
- Workstream types: [From Q14]
- Domain expertise: [From Q15]
- Tech stack familiarity: [From Q16]
- External resources: [From Q17]

## Constraints
- Timeline: [From Q18]
- Deployment target: [From Q19]
- Mandated technologies: [From Q20]
- Compliance frameworks: [From Q21]
- CI/CD: [From Q22]
- Budget: [From Q23]

## Domain Context
- Business functions: [From Q24]
- Integrations: [From Q25]
- Documentation availability: [From Q26]
- Key stakeholders: [From Q27]

## Prototype Context (if applicable)
- Prototype type: [From Q7]
- Coverage: [From Q8]
- Fidelity: [From Q9]
- Sanctioned status: [From Q10]
- HTML reuse intent: [From Q11]
- Prototype location: [prototypes/ folder or specify]

## Brownfield Context (if applicable)
- Repository URL: [From Q5]
- Migration goal: [From Q6]

## Assumptions
[List anything marked TBD or inferred from answers]

## Domain Knowledge Collateral (Layer 2)
- Collateral status: [From Q28]
- Collateral types: [From Q29]
- Auto-generate preference: [From Q30]
- Collateral location: .tfo-aidlc/domain-collateral/ (or IDE-specific path)
- Domain Knowledge Extension: [Will be auto-generated / Manual / Pending collateral]

## Implications for Four-Layer Design
- Layer 1 (Standards): [Initial assessment based on Q19, Q21, Q22]
- Layer 2 (Domain): [Initial assessment based on Q24, Q25, Q26]
- Layer 3 (Core): [Initial assessment based on Q12, Q16, Q20]
- Layer 4 (Delivery): [Initial assessment based on Q13, Q14]
- Prototypes (if exist): [Impact on frontend Layer 3 design system + Layer 4 UI scope]
```

---

## Completion Message

After storing the project context, present:

```
## Phase 0 â€” Project Questionnaire Complete

**Project**: [name]
**Type**: [Greenfield/Brownfield]
**Team**: [X lead devs] building foundation + [Y devs] for parallel delivery
**Workstreams**: [Backend, Frontend, Testing, etc.]

### Key Decisions Captured
- [Summarize 3-5 most impactful answers]

### Next Step
[If greenfield, no prototypes]: Proceeding to Workspace Detection â†’ Requirements Analysis.
[If greenfield, with prototypes]: Proceeding to Workspace Detection â†’ Prototype Analysis.
[If brownfield]: Proceeding to Workspace Detection â†’ Brownfield Repo Analysis.

**Ready to proceed, or would you like to adjust any answers?**
```

---

## Gate Rule

**DO NOT proceed to Workspace Detection until:**
1. All critical questions (Q1-Q4, Q7, Q12-Q14, Q18-Q19, Q24, Q28) have answers
2. If Q7 â‰  D, then Q8-Q10 must also be answered
3. If Q28 = A, then Q29 and Q30 must also be answered
4. The `project-context.md` file has been generated
5. If Q28 = A and collateral provided, create `.tfo-aidlc/domain-collateral/` directory structure
6. The user has confirmed readiness to proceed

