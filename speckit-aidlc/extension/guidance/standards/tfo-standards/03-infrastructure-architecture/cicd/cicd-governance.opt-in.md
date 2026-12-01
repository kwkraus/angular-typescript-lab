# CI/CD Governance Extension — Opt-In Questions

## Purpose

These questions determine whether the CI/CD Governance extension should be activated for the current project. Ask during Requirements Analysis stage.

---

## Opt-In Questions

### CICD-OPT-01: Source Control and Collaboration

**Question**: "Will this project use a shared source control repository with multiple contributors (developers, reviewers, DevOps)?"

- **Yes** → Enable CICD-01 (Branching Strategy) and CICD-02 (Pull Request Workflow)
- **No (solo developer, prototype)** → Mark CICD-01 and CICD-02 as N/A

---

### CICD-OPT-02: Continuous Integration

**Question**: "Will this project have automated CI pipelines that build, test, and validate code on every change?"

- **Yes** → Enable CICD-03 (Code Quality Gates) and CICD-04 (Test Results and Coverage)
- **No (manual builds only)** → Mark CICD-03 and CICD-04 as N/A but flag as a risk — recommend CI adoption

---

### CICD-OPT-03: Multi-Environment Deployment

**Question**: "Will this project deploy to multiple environments (dev, staging, production) with different access requirements?"

- **Yes** → Enable CICD-05 (Environment Access Control)
- **No (single environment)** → Mark CICD-05 as N/A

---

### CICD-OPT-04: Production Deployment

**Question**: "Will this project deploy to a production environment serving real users or processing real data?"

- **Yes** → Enable CICD-06 (Deployment Audit Trail) — this is mandatory for any production system
- **No (development/prototype only)** → Mark CICD-06 as advisory (non-blocking)

---

### CICD-OPT-05: Quality Tool Selection

**Question**: "Which code quality analysis tool will be used for this project?"

Options:
- **SonarQube / SonarCloud** (recommended for enterprise)
- **CodeClimate**
- **Codacy**
- **Other** (specify — must meet CICD-03 requirements)
- **None selected yet** → Record as pending decision; must be resolved before Infrastructure Design stage

Record the selection in `aidlc-docs/aidlc-state.md` under `## Extension Configuration`.

---

### CICD-OPT-06: Coverage Thresholds

**Question**: "What minimum code coverage thresholds should be enforced for this project?"

Default recommendations:
- New/changed code: 80% line coverage
- Overall project: 70% line coverage
- Critical paths: 90% line coverage

Accept defaults or specify project-specific thresholds. Record in `aidlc-docs/aidlc-state.md`.

---

## Activation Summary

| Condition | Rules Activated |
|---|---|
| Multi-contributor project | CICD-01, CICD-02 |
| CI pipelines present | CICD-03, CICD-04, CICD-07, CICD-08, CICD-10 |
| Multi-environment deployment | CICD-05 |
| Production deployment | CICD-06, CICD-09 |
| All conditions met | Full extension (CICD-01 through CICD-10) |

Record activation decisions in `aidlc-docs/aidlc-state.md` under `## Extension Configuration → CI/CD Governance`.
