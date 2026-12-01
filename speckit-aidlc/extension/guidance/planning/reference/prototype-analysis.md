# Prototype Analysis

## Purpose

Analyze pre-existing prototypes (Figma designs, HTML prototypes, or both) that were built before the project started — typically for budget approval, stakeholder demos, or concept validation. Extract requirements, components, user flows, and design decisions from these prototypes to accelerate the AIDLC workflow.

## When to Execute

- **After** Workspace Detection
- **Before** Requirements Analysis
- **Only when** `project-context.md` has prototype type ≠ "None" (Phase 0 Q7 = A, B, or C)

## Prerequisites

1. `aidlc-docs/inception/project-context.md` exists with Prototype Context section populated
2. Prototype assets are available:
   - Figma exports: in `prototypes/figma-exports/` or `design-assets/`
   - HTML prototype: in `prototypes/html/` or provided as a URL/repo
3. Prototype coverage (Q8), fidelity (Q9), and sanctioned status (Q10) are known

## Execution Rules

1. Analyze prototypes non-destructively — never modify prototype source files
2. Extract structured information that feeds downstream stages
3. Respect the sanctioned status (Q10) — if "approved", the prototype IS the design authority
4. For HTML prototypes with reuse intent "Adopt" or "Hybrid" (Q11), assess code quality for migration
5. Store all outputs in `aidlc-docs/inception/prototype-assessment.md`

---

## Step 1 — Prototype Inventory

Scan the prototype locations and produce an inventory:

```markdown
## Prototype Inventory

**Source**: [prototypes/ folder, URL, or attached files]
**Type**: [Figma / HTML / Both]
**Coverage**: [Full app / Partial / Key journeys / Wireframes only]
**Fidelity**: [Wireframe / Low-fi / High-fi / Production-ready]
**Sanctioned Status**: [Approved / Directional / Exploratory / Mixed]

### Assets Found

| # | Asset | Type | Location | Covers |
|---|-------|------|----------|--------|
| 1 | [screen/page name] | [Figma screen / HTML page] | [path] | [feature/flow] |
| 2 | ... | ... | ... | ... |

### Coverage Map

| Feature/Flow | In Prototype? | Fidelity Level | Notes |
|-------------|---------------|----------------|-------|
| [feature] | Yes/Partial/No | [level] | [notes] |
```

---

## Step 2 — Screen & Flow Extraction (Figma Prototypes)

For Figma-based prototypes, extract:

### 2.1 — Screens/Pages Identified

```markdown
### Screens Catalog

| # | Screen Name | Purpose | User Role | Key Actions | Data Displayed |
|---|-------------|---------|-----------|-------------|----------------|
| 1 | [name] | [what user does here] | [role] | [buttons, forms, navigation] | [data fields shown] |
```

### 2.2 — User Flows Identified

```markdown
### User Flows

| # | Flow Name | Starting Screen | Steps | Ending Screen | Happy Path? |
|---|-----------|----------------|-------|---------------|-------------|
| 1 | [flow name] | [screen] | [screen → screen → screen] | [screen] | [Yes/No — also error path?] |
```

### 2.3 — Component Patterns Identified

```markdown
### Component Patterns (feeds Layer 3 design system)

| # | Component Pattern | Used In Screens | Instances | Notes |
|---|------------------|-----------------|-----------|-------|
| 1 | [e.g., Data Table with pagination] | [screens] | [count] | [consistent? variations?] |
| 2 | [e.g., Form with validation] | [screens] | [count] | [notes] |
| 3 | [e.g., Navigation sidebar] | [screens] | [count] | [notes] |

### Design Tokens Identified (if high-fidelity)
- Colors: [primary, secondary, accent, etc.]
- Typography: [font family, sizes, weights]
- Spacing: [system if apparent]
- Icons: [icon set used]
```

### 2.4 — Interaction Patterns

```markdown
### Interaction Patterns

| # | Pattern | Description | Screens Using It |
|---|---------|-------------|-----------------|
| 1 | [e.g., Inline editing] | [how it works] | [which screens] |
| 2 | [e.g., Modal confirmation] | [how it works] | [which screens] |
| 3 | [e.g., Drag-and-drop reorder] | [how it works] | [which screens] |
```

---

## Step 3 — Code Analysis (HTML Prototypes)

For HTML-based prototypes, additionally analyze:

### 3.1 — Technology Assessment

```markdown
### HTML Prototype Technology

| Aspect | Value | Production-Ready? | Notes |
|--------|-------|-------------------|-------|
| Framework | [React/Angular/Vue/Vanilla/etc.] | [Yes/No] | [version, compatibility] |
| Styling | [CSS/SCSS/Tailwind/etc.] | [Yes/No] | [approach quality] |
| State Management | [Redux/Context/None/etc.] | [Yes/No] | [pattern quality] |
| Routing | [React Router/etc.] | [Yes/No] | [structure quality] |
| API Calls | [Real/Mocked/None] | [N/A] | [mock approach] |
| Build Tool | [Vite/Webpack/None/etc.] | [Yes/No] | [configuration quality] |
| TypeScript | [Yes/No] | — | [coverage if partial] |
| Testing | [Yes/No] | — | [framework if present] |
```

### 3.2 — Component Structure

```markdown
### Prototype Component Structure

| Component | Path | Reusable? | Quality | Migration Notes |
|-----------|------|-----------|---------|-----------------|
| [component] | [file path] | [Yes/No] | [Good/Fair/Poor] | [what needs changing] |
```

### 3.3 — Reuse Assessment (based on Q11 answer)

```markdown
### Reuse Assessment

**Reuse Intent**: [Adopt / Reference / Hybrid / Discard]

#### If Adopt:
| Component/Module | Adoptable As-Is? | Changes Needed | Effort |
|-----------------|-------------------|---------------|--------|
| [component] | [Yes/No] | [list changes] | [S/M/L] |

#### If Hybrid:
| Component/Module | Decision | Rationale |
|-----------------|----------|-----------|
| [component] | [Adopt/Rebuild] | [why] |

#### Migration Risks
- [Risk 1]: [description] — [mitigation]
- [Risk 2]: [description] — [mitigation]

#### Incompatibilities with Layer 3 Patterns
- [Pattern X in prototype conflicts with Layer 3 approach Y]: [resolution]
```

---

## Step 4 — Requirements Extraction

Extract functional requirements implied by the prototype:

```markdown
### Requirements Extracted from Prototype

#### Functional Requirements (from screens and flows)

| # | Requirement (inferred) | Source Screen/Flow | Confidence | Notes |
|---|----------------------|-------------------|-----------|-------|
| 1 | [e.g., User can search employees by name or ID] | [Search screen] | [High/Med/Low] | [visible in prototype] |
| 2 | [e.g., Admin can approve/reject leave requests] | [Approval flow] | [High/Med/Low] | [interaction shown] |

#### Data Requirements (from fields shown on screens)

| Entity | Fields Visible | Source Screen | Relationships Implied |
|--------|---------------|---------------|----------------------|
| [e.g., Employee] | [name, ID, dept, email, photo] | [Profile screen] | [belongs to Department] |
| [e.g., Leave Request] | [type, dates, status, approver] | [Leave form] | [belongs to Employee] |

#### Non-Functional Requirements (inferred)

| # | NFR Type | Inferred From | Requirement |
|---|---------|---------------|-------------|
| 1 | [Performance] | [Data table with 1000+ rows shown] | [Pagination/virtual scroll needed] |
| 2 | [Accessibility] | [Color contrast in design] | [WCAG compliance level implied] |
| 3 | [Responsiveness] | [Mobile screens in prototype] | [Mobile-responsive design required] |

#### Gaps — NOT in Prototype

| # | Gap Area | Why It's Missing | Impact |
|---|---------|-----------------|--------|
| 1 | [Error states] | [Prototype shows happy paths only] | [Need error handling requirements] |
| 2 | [Empty states] | [Not prototyped] | [Need empty state designs] |
| 3 | [Loading states] | [Not prototyped] | [Need loading UX decisions] |
| 4 | [Backend logic] | [UI only — no business rules shown] | [Need business rule requirements] |
| 5 | [Permissions/roles] | [Single user view prototyped] | [Need RBAC requirements] |
```

---

## Step 5 — Four-Layer Design Implications

Map prototype findings to the four-layer model:

```markdown
### Implications for Four-Layer Design

#### Layer 3 — Frontend Design System (from prototype patterns)

The following shared components should be built in Layer 3 based on prototype analysis:

| Component | Instances in Prototype | Pattern Description | Priority |
|-----------|----------------------|---------------------|----------|
| [e.g., DataTable] | [12 screens] | [Sortable, paginated, filterable] | High |
| [e.g., FormLayout] | [8 screens] | [Validation, multi-step, save/cancel] | High |
| [e.g., NavigationShell] | [All screens] | [Sidebar + header + breadcrumb] | High |

**Design Tokens** (if extractable from high-fi prototype):
- Colors, typography, spacing → feed into Layer 3 design system

#### Layer 4 — Feature Scope (from prototype screens/flows)

| Feature | Prototype Screens | Backend Needs (inferred) | Frontend Scope |
|---------|------------------|-------------------------|----------------|
| [feature] | [screen list] | [API endpoints needed] | [Implement these screens] |

#### Layer 2 — Domain Knowledge (from prototype data)

Data entities and terminology visible in prototype:
- [Entity]: [fields shown] → needs business rule definition
- [Terminology]: [term used in UI] → needs formal definition

#### Sprint Planning Impact

- Frontend workstream packages can reference specific prototype screens
- Design system (Layer 3) scope is informed by component analysis
- If HTML prototype adopted: migration tasks added to Sprint 0
```

---

## Step 6 — Prototype Decision Summary

Produce final recommendations:

```markdown
### Decision Summary

#### Sanctioned Design Authority

Based on Q10 answer ([Approved/Directional/Exploratory]):

| Aspect | Decision | Implication |
|--------|----------|-------------|
| Visual design | [Follow exactly / Use as guide / Open to change] | [impact on Layer 3] |
| User flows | [Follow exactly / Use as guide / Open to change] | [impact on requirements] |
| Screen structure | [Follow exactly / Use as guide / Open to change] | [impact on Layer 4] |
| Component choices | [Follow exactly / Use as guide / Open to change] | [impact on tech decisions] |

#### HTML Prototype Disposition (if applicable)

| Decision | What Happens | Sprint |
|----------|-------------|--------|
| [Adopt component X] | Migrate into Layer 4 feature folder | Sprint 1 |
| [Rebuild component Y] | Reference visual, rebuild with Layer 3 patterns | Sprint 1 |
| [Discard component Z] | Not used, redesigned | Sprint 1 |

#### Confidence in Extracted Requirements

| Confidence Level | Count | Action |
|-----------------|-------|--------|
| High (clearly shown) | [X] | Convert directly to requirements |
| Medium (implied) | [Y] | Confirm with user during requirements |
| Low (assumed) | [Z] | Ask during requirements discovery |

#### Remaining Gaps for Requirements Phase

These areas are NOT covered by the prototype and MUST be addressed during Requirements Analysis:
1. [Gap 1 — e.g., business rules behind the UI]
2. [Gap 2 — e.g., error/edge case handling]
3. [Gap 3 — e.g., backend integration details]
4. [Gap 4 — e.g., multi-role access control]
5. [Gap 5 — e.g., non-functional requirements]
```

---

## Output Files

The Prototype Analysis stage produces:

```
aidlc-docs/inception/
├── prototype-assessment.md          ← Main output (Steps 1-6 combined)
└── project-context.md               ← Updated with prototype analysis findings
```

Additionally, processed design assets are placed in:

```
design-assets/                       ← Processed from prototype
├── wireframes/                      ← Screen exports (if from Figma)
├── component-specs/                 ← Component pattern documentation
├── interaction-flows/               ← Flow diagrams
└── design-tokens/                   ← Colors, typography, spacing (if high-fi)
```

---

## Completion Message

```
## Prototype Analysis Complete

### Prototype Summary
- **Type**: [Figma / HTML / Both]
- **Coverage**: [Full / Partial — X of Y features covered]
- **Fidelity**: [Wireframe / Low-fi / High-fi / Production-ready]
- **Sanctioned**: [Approved / Directional / Exploratory]

### Extracted from Prototype
- **Screens**: [X] screens across [Y] features
- **User flows**: [Z] complete flows identified
- **Components**: [W] shared UI patterns → Layer 3 design system candidates
- **Data entities**: [N] entities with [M] fields identified
- **Requirements**: [P] high-confidence, [Q] medium-confidence extracted

### Gaps Identified (to address in Requirements Analysis)
- [List top 3-5 gaps]

### HTML Prototype Decision (if applicable)
- **Reuse**: [Adopt X components / Reference Y / Discard Z]
- **Migration effort**: [S/M/L/XL]

### Impact on Requirements Phase
The prototype [covers most / covers some / provides limited] requirement information.
Requirements Analysis will use **[Mode B / Mode C / Mode A]** behavior:
- [Mode B if prototype is comprehensive + formal requirements exist]
- [Mode C if prototype provides substantial info in non-standard form]
- [Mode A if prototype is partial/wireframe and more discovery needed]

### Next Step
Proceeding to **Requirements Analysis** with prototype context loaded.
Extracted requirements will be pre-populated; only gaps will be questioned.

**Ready to proceed, or would you like to adjust the prototype assessment?**
```

---

## Gate Rule

**DO NOT proceed to Requirements Analysis until:**
1. Prototype inventory is complete (Step 1)
2. Screen/flow extraction is done for Figma prototypes (Step 2)
3. Code analysis is done for HTML prototypes (Step 3)
4. Requirements extraction is complete with gap identification (Step 4)
5. Four-layer implications are documented (Step 5)
6. Decision summary is produced and user has confirmed (Step 6)
7. `prototype-assessment.md` is generated
8. User has confirmed readiness to proceed

**For Requirements Analysis, pass forward:**
- Extracted requirements (high + medium confidence) → pre-populate requirements.md
- Identified gaps → focus questions ONLY on these areas
- Prototype intake mode recommendation → influences Mode A/B/C detection
