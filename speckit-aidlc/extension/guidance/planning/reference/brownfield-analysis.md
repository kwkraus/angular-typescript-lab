# Brownfield Repo Analysis & Migration Planning

## Purpose

When a project is identified as brownfield (Phase 0, Q1=B), this stage loads the existing repository, analyzes its architecture and patterns, assesses gaps against current standards, and produces a migration plan that integrates into the four-layer design and sprint planning stages.

## When to Execute

- **After** Phase 0 Project Questionnaire (where brownfield is confirmed and repo URL is provided)
- **Before** Requirements Analysis
- Only executes when `project-context.md` has `Project Type: Brownfield` and a valid repo URL

## Prerequisites

1. `aidlc-docs/inception/project-context.md` exists with:
   - Project Type = Brownfield
   - Repository URL (from Q5)
   - Migration goal (from Q6): Full rewrite / Incremental / Extension / Modernization
2. User has confirmed they want to proceed with repo analysis

---

## Step 1 — Repository Loading

### Process

1. Clone or load the external repository temporarily for analysis
2. Do NOT modify the external repo — read-only analysis
3. Focus analysis on:
   - Source code structure and organization
   - Technology stack (languages, frameworks, libraries, versions)
   - Architecture patterns in use
   - Database schema and data model
   - API surface (endpoints, contracts, protocols)
   - Integration points (external services, queues, events)
   - Configuration and deployment setup
   - Test coverage and testing patterns
   - Security patterns (auth, encryption, access control)
   - Observability setup (logging, monitoring, tracing)

### Key Files to Examine

Prioritize analysis of:
- Project configuration files (package.json, pyproject.toml, pom.xml, etc.)
- Entry points (main.py, app.ts, index.js, etc.)
- Route/controller definitions
- Database models/migrations
- Service layer / business logic
- Configuration files (.env.example, config/, settings/)
- CI/CD pipeline definitions
- Dockerfile / docker-compose
- Test directories and test configuration
- README and documentation

---

## Step 2 — Architecture Assessment

Produce a structured assessment of the existing application:

### Output Format

```markdown
# Existing Architecture Assessment — [Project Name]

**Generated**: [ISO timestamp]
**Repository**: [URL]
**Commit analyzed**: [SHA]
**Migration Goal**: [from project-context.md Q6]

## Technology Stack

| Layer | Technology | Version | Status |
|-------|-----------|---------|--------|
| Language | [e.g., Python] | [e.g., 3.9] | [Current/Outdated/EOL] |
| Framework | [e.g., Flask] | [e.g., 2.1] | [Current/Outdated/EOL] |
| Database | [e.g., PostgreSQL] | [e.g., 13] | [Current/Outdated/EOL] |
| Frontend | [e.g., React] | [e.g., 17] | [Current/Outdated/EOL] |
| Testing | [e.g., pytest] | [e.g., 7.x] | [Current/Outdated/EOL] |
| Deployment | [e.g., Docker + K8s] | — | [describe] |

## Application Structure

[ASCII diagram showing the folder structure and major components]

## Architecture Patterns Identified

| Pattern | Where Used | Quality | Notes |
|---------|-----------|---------|-------|
| [e.g., MVC] | [controllers/, models/] | [Good/Fair/Poor] | [notes] |
| [e.g., Repository Pattern] | [repositories/] | [Good/Fair/Poor] | [notes] |
| [e.g., Event-driven] | [events/] | [Good/Fair/Poor] | [notes] |

## Data Model

### Entities Identified
| Entity | Table/Collection | Relationships | Complexity |
|--------|-----------------|---------------|-----------|
| [entity] | [table] | [FK/refs] | [Simple/Medium/Complex] |

### Data Layer Patterns
- ORM/ODM: [what's used]
- Migration approach: [how schema changes are managed]
- Multi-tenancy: [how tenant isolation works, if applicable]

## API Surface

| API Group | Endpoints | Protocol | Auth | Documentation |
|-----------|-----------|----------|------|---------------|
| [group] | [count] | [REST/GraphQL/gRPC] | [type] | [Yes/No/Partial] |

## Integration Points

| External Service | Protocol | Purpose | Coupling Level |
|-----------------|----------|---------|---------------|
| [service] | [REST/Queue/etc.] | [what it does] | [Tight/Loose] |

## Security Patterns

| Aspect | Current Implementation | Assessment |
|--------|----------------------|-----------|
| Authentication | [describe] | [Adequate/Needs Update/Missing] |
| Authorization | [describe] | [Adequate/Needs Update/Missing] |
| Input Validation | [describe] | [Adequate/Needs Update/Missing] |
| Secrets Management | [describe] | [Adequate/Needs Update/Missing] |
| Encryption | [describe] | [Adequate/Needs Update/Missing] |

## Observability

| Aspect | Current Implementation | Assessment |
|--------|----------------------|-----------|
| Logging | [describe] | [Structured/Unstructured/Missing] |
| Monitoring | [describe] | [describe] |
| Tracing | [describe] | [describe] |
| Alerting | [describe] | [describe] |

## Test Coverage

| Test Type | Present? | Coverage Estimate | Framework |
|-----------|----------|-------------------|-----------|
| Unit Tests | [Yes/No] | [%/Unknown] | [framework] |
| Integration Tests | [Yes/No] | [%/Unknown] | [framework] |
| E2E Tests | [Yes/No] | [%/Unknown] | [framework] |
| Contract Tests | [Yes/No] | [%/Unknown] | [framework] |

## Code Quality Observations

- **Patterns to preserve**: [list good patterns worth keeping]
- **Technical debt**: [list major debt areas]
- **Anti-patterns**: [list problematic patterns]
- **Missing concerns**: [list things that should exist but don't]
```

---

## Step 3 — Gap Analysis Against Current Standards

Compare the existing application against the AIDLC extension standards that would apply to a new build.

### Process

1. Load the Layer 1 standards that were identified in Phase 0 (from project-context.md compliance answers)
2. For each standard, assess the current codebase
3. Classify gaps as: Compliant, Partially Compliant, Non-Compliant, Not Applicable

### Output Format

```markdown
## Gap Analysis — Current vs Target Standards

### Standards Compliance Matrix

| Standard | Current State | Target State | Gap Severity | Migration Effort |
|----------|--------------|-------------|-------------|-----------------|
| Security Auth | [describe current] | [AIDLC standard] | [None/Low/Medium/High/Critical] | [S/M/L/XL] |
| Security Baseline | [describe current] | [AIDLC standard] | [severity] | [effort] |
| Observability | [describe current] | [AIDLC standard] | [severity] | [effort] |
| Error Handling | [describe current] | [AIDLC standard] | [severity] | [effort] |
| Multi-Tenancy | [describe current] | [AIDLC standard] | [severity] | [effort] |
| API Design | [describe current] | [AIDLC standard] | [severity] | [effort] |
| Testing | [describe current] | [AIDLC standard] | [severity] | [effort] |
| CI/CD | [describe current] | [AIDLC standard] | [severity] | [effort] |
| Database | [describe current] | [AIDLC standard] | [severity] | [effort] |

### Critical Gaps (Must Address)
- [Gap 1]: [why it's critical] → [what must change]
- [Gap 2]: [why it's critical] → [what must change]

### Significant Gaps (Should Address)
- [Gap]: [impact if not addressed] → [recommended approach]

### Acceptable Gaps (Can Defer)
- [Gap]: [why it's acceptable to defer] → [when to revisit]
```

---

## Step 4 — Migration Complexity Assessment

Evaluate the overall migration complexity to inform sprint planning.

### Output Format

```markdown
## Migration Complexity Assessment

### Overall Complexity: [Low / Medium / High / Very High]

### Complexity Factors

| Factor | Assessment | Impact on Timeline |
|--------|-----------|-------------------|
| Codebase size | [LOC / file count] | [impact] |
| Number of integrations | [count] | [impact] |
| Data migration needs | [None/Schema only/Data transform/Full migration] | [impact] |
| Architecture distance | [How different is current from target] | [impact] |
| Test coverage | [Can we validate parity?] | [impact] |
| Team familiarity with old code | [High/Medium/Low] | [impact] |
| Downtime tolerance | [Zero/Scheduled/Flexible] | [impact] |
| Parallel run required | [Yes/No] | [impact] |

### Estimated Migration Effort

| Component | Effort (sprints) | Confidence | Notes |
|-----------|-----------------|-----------|-------|
| Core patterns (Layer 3) | [X] sprints | [High/Medium/Low] | [notes] |
| Per-feature migration (Layer 4) | [Y] sprints per feature avg | [confidence] | [notes] |
| Data migration | [Z] sprints | [confidence] | [notes] |
| Integration rewiring | [W] sprints | [confidence] | [notes] |
| Total additional effort vs greenfield | [N] sprints | [confidence] | [notes] |
```

---

## Step 5 — Migration Plan

Produce the migration plan that feeds into the four-layer design and sprint planning.

### Rules for Migration Plan Production

1. Align migration approach with the migration goal from Q6:
   - **Full rewrite**: New architecture, migrate data, deprecate old
   - **Incremental**: Strangler fig pattern, feature-by-feature
   - **Extension**: Keep existing, add new features using new standards
   - **Modernization**: Same logic, new patterns/stack
2. Define coexistence strategy (how old and new run together during migration)
3. Define data migration approach
4. Map migration tasks to the four-layer model:
   - Layer 3 migration (Sprint 0): Core pattern replacements
   - Layer 4 migration (Sprint 1+): Per-feature migration in workstream packages
5. Include rollback strategy for each phase

### Output Format

```markdown
## Migration Plan

### Migration Strategy: [Full Rewrite / Incremental / Extension / Modernization]

### Migration Principles
1. [Principle — e.g., "No big bang cutover; feature-by-feature migration"]
2. [Principle — e.g., "Feature parity validated before old code removed"]
3. [Principle — e.g., "Shared database during transition, no dual-write"]

### Phase 1 — Foundation Migration (maps to Layer 3, Sprint 0)

Lead developers replace core patterns:

| What Migrates | From (Old) | To (New, Layer 3) | Approach | Risk |
|--------------|-----------|-------------------|---------|------|
| Auth/authz | [old pattern] | [new pattern] | [approach] | [H/M/L] |
| Database layer | [old pattern] | [new pattern] | [approach] | [H/M/L] |
| API framework | [old pattern] | [new pattern] | [approach] | [H/M/L] |
| Error handling | [old pattern] | [new pattern] | [approach] | [H/M/L] |
| Logging/observability | [old pattern] | [new pattern] | [approach] | [H/M/L] |

### Phase 2 — Feature Migration (maps to Layer 4, Sprint 1+)

Individual developers migrate one feature at a time:

| Feature | Old Location | New Location | Migration Steps | Parity Check |
|---------|-------------|-------------|----------------|-------------|
| [feature] | [old path] | [new path] | [high-level steps] | [how to validate] |

### Phase 3 — Decommission

| Action | When | Condition | Rollback Window |
|--------|------|-----------|-----------------|
| Redirect traffic to new | Sprint [N] | All features migrated + validated | [X] days |
| Remove old code | Sprint [N+1] | No rollbacks in [X] period | N/A |
| Archive old repo | Sprint [N+2] | Team confirmation | Can restore from archive |

### Coexistence Strategy

During migration, old and new will coexist:
- **Traffic routing**: [how requests are split — feature flag, URL path, header, DNS]
- **Data sharing**: [shared DB / dual-write / event sync / separate DBs]
- **Auth**: [unified or separate auth systems]
- **Duration**: [expected coexistence period]
- **Risk**: [what can go wrong during coexistence]

### Data Migration

| Data Set | Volume | Migration Approach | Downtime Required | Validation |
|---------|--------|-------------------|-------------------|-----------|
| [dataset] | [size] | [approach] | [duration/none] | [how to validate] |

### Rollback Strategy

| Phase | Rollback Trigger | Rollback Procedure | Time to Rollback |
|-------|-----------------|-------------------|-----------------|
| Phase 1 | [what triggers] | [how to rollback] | [duration] |
| Phase 2 (per feature) | [what triggers] | [how to rollback] | [duration] |
| Phase 3 | [what triggers] | [how to rollback] | [duration] |

### Feature Parity Checklist

| Feature | Exists in Old | In Migration Scope | Sprint | Parity Validated By |
|---------|--------------|-------------------|--------|-------------------|
| [feature] | Yes/No | Yes/No/Defer | [#] | [test type/criteria] |
```

---

## Step 6 — Migration Impact on Four-Layer Design

Summarize how the brownfield context changes what the four-layer design must account for.

```markdown
## Impact on Four-Layer Design

### Layer 1 Impact
- Additional standards needed: [any migration-specific standards]
- Standards enforcement timing: [which standards can't be enforced until migration completes]

### Layer 2 Impact
- Existing business rules in old code that must be preserved: [list]
- Domain knowledge encoded in old code that must be extracted: [list]
- Undocumented behavior that needs SME validation: [list]

### Layer 3 Impact
- Layer 3 must additionally support: [coexistence concerns — e.g., routing to old system]
- Layer 3 patterns must be compatible with: [old patterns during transition]
- Additional Sprint 0 scope for migration: [estimate]

### Layer 4 Impact
- Each workstream package includes migration context for the feature it replaces
- Workstream packages must define feature parity validation criteria
- Some features may have migration-specific dependencies (data transformed from old format)

### Sprint Planning Impact
- Sprint 0 is [X]% larger due to migration foundation work
- Each Layer 4 sprint adds [Y]% overhead for migration tasks per feature
- Total project timeline increased by approximately [Z] sprints vs greenfield
```

---

## Completion Message

```
## Brownfield Repo Analysis Complete

### Repository Assessed
- **Repo**: [URL]
- **Commit**: [SHA]
- **Stack**: [primary technologies]
- **Size**: [approximate LOC / file count]

### Key Findings
- **Architecture**: [primary pattern] — [quality assessment]
- **Standards compliance**: [X] critical gaps, [Y] significant gaps
- **Migration complexity**: [Low/Medium/High/Very High]
- **Patterns to preserve**: [count] good patterns identified
- **Technical debt**: [count] areas of concern

### Migration Plan Summary
- **Strategy**: [Full Rewrite/Incremental/Extension/Modernization]
- **Phase 1 (Layer 3)**: [X] core patterns to migrate in Sprint 0
- **Phase 2 (Layer 4)**: [Y] features to migrate in Sprint 1+
- **Coexistence approach**: [brief description]
- **Estimated additional effort vs greenfield**: [Z] sprints

### Files Produced
1. `aidlc-docs/inception/existing-architecture-assessment.md`
2. `aidlc-docs/inception/migration-plan.md`

### Next Step
Proceeding to **Requirements Analysis** with:
- Existing architecture context loaded
- Migration constraints identified
- Feature parity requirements incorporated

**Ready to proceed to Requirements Analysis, or would you like to adjust the migration plan?**
```

---

## Gate Rule

**DO NOT proceed to Requirements Analysis until:**
1. Architecture assessment is complete
2. Gap analysis against standards is produced
3. Migration plan is approved by user (strategy, phasing, coexistence approach)
4. Migration complexity is acknowledged (user understands timeline impact)
5. Feature parity checklist is populated (at least major features listed)

**IMPORTANT**: The migration plan feeds directly into:
- Layer 3 design (additional scope for Sprint 0)
- Layer 4 workstream packages (migration context per feature)
- Sprint planning (migration tasks distributed across sprints)

If the migration plan changes later, those downstream artifacts must be updated.
