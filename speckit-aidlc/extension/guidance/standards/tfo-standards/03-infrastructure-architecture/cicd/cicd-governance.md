---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "cicd-governance", "opt_in": "tfo-standards/03-infrastructure-architecture/cicd/cicd-governance.opt-in.md", "phases": ["inception", "plan"], "triggers": ["source control, build, deployment, or CI/CD governance"]}}
---
# CI/CD Governance Rules

## Overview

These CI/CD governance rules are MANDATORY cross-cutting constraints that apply across all AI-DLC phases. They enforce source control, code review, quality gates, test reporting, environment access control, and deployment auditability standards derived from the enterprise DevOps CI/CD standard. They are not optional guidance — they are hard constraints that stages MUST enforce when producing design artifacts, generating code, and presenting completion messages.

**Enforcement**: At each applicable stage, the model MUST verify compliance with these rules before presenting the stage completion message to the user.

### Blocking CI/CD Finding Behavior

A **blocking CI/CD finding** means:
1. The finding MUST be listed in the stage completion message under a "CI/CD Governance Findings" section with the CICD rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the CICD rule ID, description, and stage context

If a CICD rule is not applicable to the current project or stage (e.g., CICD-03 when no CI pipeline exists yet), mark it as **N/A** in the compliance summary — this is not a blocking finding.

### Default Enforcement

All rules in this document are **blocking** by default. If any rule's verification criteria are not met, it is a blocking CI/CD finding — follow the blocking finding behavior defined above.

### Verification Criteria Format

Verification items in this document are plain bullet points describing compliance checks. Each item should be evaluated as compliant or non-compliant during review.

---

## Rule CICD-01: Branching Strategy and Main Branch Protection

**Rule**: All projects MUST follow a defined branching strategy with main/master branch protection. Direct commits to the main branch are prohibited.

Requirements:
- **Defined strategy**: The project MUST document its branching strategy (trunk-based, GitFlow, GitHub Flow, or equivalent) in the repository's contributing guide or `CONTRIBUTING.md`
- **Main branch protection**: The main/master branch MUST be protected with the following enforced rules:
  - Direct push to main is prohibited — all changes via pull requests only
  - Force push to main is prohibited
  - Branch deletion of main is prohibited
  - Linear history is recommended (squash merge or rebase merge)
- **Feature branches**: All development work MUST occur on feature/topic branches created from the main branch
- **Branch naming convention**: Feature branches MUST follow a consistent naming pattern: `{type}/{ticket-id}-{short-description}` (e.g., `feature/JIRA-123-add-user-auth`, `fix/BUG-456-null-pointer`, `chore/INFRA-789-update-deps`)
- **Branch lifecycle**: Feature branches MUST be deleted after merge — no stale branches accumulating in the repository
- **Short-lived branches**: Feature branches SHOULD be merged within 5 working days — long-lived branches increase merge conflict risk and are flagged for review

Branch type prefixes:
| Prefix | Purpose | Example |
|---|---|---|
| `feature/` | New functionality | `feature/JIRA-123-leave-balance-api` |
| `fix/` | Bug fixes | `fix/BUG-456-null-tenant-id` |
| `hotfix/` | Critical production fixes | `hotfix/PROD-789-auth-bypass` |
| `chore/` | Maintenance, refactoring, dependencies | `chore/INFRA-101-update-node-20` |
| `release/` | Release preparation (if using GitFlow) | `release/v2.1.0` |

**Verification**:
- Branching strategy is documented in the repository (CONTRIBUTING.md or equivalent)
- Main branch protection rules are configured in the repository settings
- No direct commits to main exist in recent history (all changes via PRs)
- Feature branches follow the defined naming convention
- No stale branches older than 30 days exist without documented justification
- Force push to main is blocked at the repository level

---

## Rule CICD-02: Pull Request Workflow and Peer Review

**Rule**: All code changes MUST go through pull requests with mandatory peer review. No code reaches the main branch without human review and approval.

Requirements:
- **Mandatory pull requests**: Every change to the main branch MUST be submitted via a pull request — no exceptions for "small changes" or "config updates"
- **Minimum reviewers**: Pull requests MUST require a minimum of **2 approving reviewers** before merge is permitted
- **Review scope**: Reviewers MUST evaluate: functional correctness, security implications, test coverage, coding standards compliance, and architectural alignment
- **Stale review dismissal**: Approvals MUST be dismissed when new commits are pushed to the PR branch — reviewers must re-approve after changes
- **Author cannot approve**: The PR author MUST NOT be counted as one of the required approvers
- **Review response time**: PRs SHOULD receive initial review within 1 business day — define escalation for blocked PRs
- **PR template**: Repositories MUST include a PR template that prompts for: description of changes, testing performed, related tickets, breaking changes, and deployment considerations
- **Draft PRs**: Work-in-progress code SHOULD use draft PRs to signal "not ready for review"
- **Merge requirements**: Before merge, the PR MUST have: required approvals, all CI checks passing, no unresolved review comments marked as blocking, and no merge conflicts

**Verification**:
- Repository settings enforce minimum 2 approvers for PR merge
- No code has been merged to main without a pull request in recent history
- Stale review dismissal is enabled (approvals invalidated on new pushes)
- PR template exists in the repository (`.github/PULL_REQUEST_TEMPLATE.md` or equivalent)
- Author self-approval is not counted toward the approval requirement
- CI checks are required to pass before merge is allowed
- No PRs merged with unresolved blocking comments

---

## Rule CICD-03: Code Quality Gates

**Rule**: CI pipelines MUST include automated code quality analysis. Builds MUST be blocked on quality gate failures to prevent degradation of code quality over time.

Requirements:
- **Quality analysis tool**: A code quality analysis tool (SonarQube, SonarCloud, CodeClimate, or equivalent enterprise-approved tool) MUST be integrated into the CI pipeline
- **Pipeline integration**: Quality analysis MUST run on every pull request and every commit to main — not as an optional or manual step
- **Quality gate definition**: A quality gate MUST be defined with minimum thresholds for:
  - **Code coverage**: Minimum threshold for new code (recommend ≥80% line coverage on new code)
  - **Duplication**: Maximum allowed duplication percentage (recommend ≤3% on new code)
  - **Code smells**: No new critical or blocker code smells introduced
  - **Bugs**: No new bugs with severity ≥ Major introduced
  - **Security hotspots**: All security hotspots reviewed and resolved or accepted
  - **Maintainability rating**: Minimum A rating on new code
- **Blocking on failure**: If the quality gate fails, the CI pipeline MUST fail — the PR cannot be merged, and the build is marked as failed
- **Baseline vs new code**: Quality gates MUST focus on new/changed code (not the entire codebase for legacy projects) to allow incremental improvement without blocking all work
- **Technical debt tracking**: The quality tool MUST track technical debt and report trends — increasing technical debt over time is flagged in reports
- **Custom rules**: Project-specific quality rules MAY be added on top of the default profile (e.g., domain-specific naming conventions, prohibited patterns)

**Verification**:
- A code quality tool is integrated into the CI pipeline
- Quality analysis runs on every PR and every commit to main (not optional)
- Quality gate thresholds are defined and documented
- CI pipeline fails (build blocked) when quality gate fails
- Quality gate evaluates new/changed code — not requiring perfection on untouched legacy code
- No PR has been merged with a failing quality gate without documented exception
- Quality trend reports are available and show the project's trajectory

---

## Rule CICD-04: Test Results and Coverage Publishing

**Rule**: CI pipelines MUST publish test results and code coverage reports. Minimum coverage thresholds MUST be enforced to prevent untested code from reaching production.

Requirements:
- **Test execution in CI**: All automated tests (unit, integration, contract) MUST run in the CI pipeline on every PR and every commit to main
- **Test result publishing**: Test results MUST be published in a format visible within the CI/CD platform (JUnit XML, TAP, or equivalent) — not buried in raw console logs
- **Coverage reporting**: Code coverage MUST be measured and reported on every CI run — coverage reports MUST be visible on the PR (as a comment, status check, or linked artifact)
- **Coverage thresholds**: Minimum coverage thresholds MUST be enforced:
  - **Overall project**: Minimum 70% line coverage (configurable per project based on maturity)
  - **New/changed code**: Minimum 80% line coverage on new/changed lines in the PR
  - **Critical paths**: Business-critical modules identified in design MUST have ≥90% coverage
- **Threshold enforcement**: If coverage drops below the defined threshold, the CI pipeline MUST fail — preventing merge of untested code
- **Coverage trend**: Coverage MUST not decrease — the CI pipeline SHOULD fail or warn if overall coverage drops compared to the main branch baseline
- **Test types**: Coverage reporting MUST distinguish between:
  - Unit test coverage (mandatory)
  - Integration test coverage (reported separately where applicable)
  - Contract test coverage (reported separately for API boundaries)
- **Flaky test management**: Tests that fail intermittently (flaky tests) MUST be tracked and fixed — not suppressed with retries. A maximum retry count of 1 is acceptable for known infrastructure flakiness, but persistent flakiness MUST be investigated

**Verification**:
- CI pipeline runs all automated tests on every PR/commit
- Test results are published in a structured format (not just console output)
- Coverage reports are generated and visible on PRs
- Coverage thresholds are defined and enforced (pipeline fails on breach)
- Coverage does not decrease compared to main branch baseline
- No untested critical paths exist (≥90% coverage on business-critical modules)
- Flaky tests are tracked and resolved, not permanently retried or skipped

---

## Rule CICD-05: Environment Access Control

**Rule**: Access to deployment environments (dev, staging, production) MUST be role-based, separated by environment tier, and auditable.

Requirements:
- **Role-based access**: Access to each environment MUST be governed by defined roles:
  - **Developer**: Full access to dev environment; read access to staging; no direct access to production
  - **QA/Tester**: Read access to dev and staging; no direct access to production
  - **DevOps/Platform**: Deployment access to all environments via pipelines; direct access for break-glass scenarios only
  - **Approver**: Approval authority for production deployments; no direct deployment capability
- **Separation of duties**: The person who writes the code MUST NOT be the same person who approves its production deployment — enforce separation between developer and deployment approver roles
- **Production access restriction**: Direct access to production infrastructure (kubectl, SSH, database console) MUST be restricted to break-glass scenarios with:
  - Justification required (ticket or incident reference)
  - Time-limited access (auto-expiring credentials, maximum 4 hours)
  - Full audit logging of all actions performed during access
- **Service account governance**: CI/CD service accounts MUST have environment-scoped permissions — the dev pipeline service account MUST NOT have credentials for production
- **Access reviews**: Environment access MUST be reviewed quarterly — stale access (users who no longer need it) MUST be revoked
- **Principle of least privilege**: Every identity (human or service) MUST have the minimum permissions required for their role in that specific environment

**Verification**:
- Role definitions exist for each environment tier (dev, staging, prod)
- Separation of duties is enforced between code authors and production deployment approvers
- Production direct access is restricted to break-glass with justification, time limits, and audit
- CI/CD service accounts are scoped per environment (dev SA cannot access prod)
- No developer has standing direct access to production infrastructure
- Access review schedule is defined (at least quarterly)
- Break-glass access events are logged and reviewed

---

## Rule CICD-06: Deployment Audit Trail

**Rule**: All deployments MUST produce an auditable record capturing who deployed what, when, where, and the outcome. Deployment without an audit trail is prohibited.

Requirements:
- **Mandatory audit fields**: Every deployment record MUST capture:
  - **Who**: Identity of the person or automation that triggered the deployment
  - **What**: Exact artifacts deployed (image tags, commit SHAs, version numbers)
  - **When**: Timestamp of deployment start and completion (UTC)
  - **Where**: Target environment (dev, staging, production) and target cluster/namespace
  - **How**: Pipeline run ID and link to the full pipeline execution log
  - **Why**: Reference to the change request, ticket, or PR that triggered the deployment
  - **Outcome**: Success, failure, or rollback — with error details on failure
  - **Approver**: For production deployments, the identity of the person who approved
- **Immutable records**: Deployment audit records MUST be stored in an append-only or tamper-evident system — deployment logs MUST NOT be deletable by the deploying team
- **Retention**: Deployment audit records MUST be retained for a minimum of 1 year (or as defined by compliance requirements)
- **Queryable**: Audit records MUST be searchable — support queries like "what was deployed to production in the last 7 days?" or "who deployed service X?"
- **Rollback tracking**: Rollback operations MUST generate their own audit records — a rollback is itself a deployment event
- **Failed deployment records**: Failed deployments MUST also be recorded — not only successes. Include the failure reason and any automatic recovery actions taken
- **Traceability to code**: Every deployment record MUST link back to the specific commit(s) or PR(s) included in the deployment — enabling full code-to-production traceability

**Verification**:
- Every deployment (dev, staging, prod) generates an audit record with all mandatory fields
- Audit records are stored in an immutable/append-only store
- Deployment records are retained for at least 1 year
- Rollback operations generate their own audit records
- Failed deployments are recorded with failure reasons
- Audit records are queryable (by time, environment, service, deployer)
- Each audit record links to the source commit/PR and pipeline run
- No deployment exists in the environment without a corresponding audit record

---

## Rule CICD-07: Build Once, Promote Immutable Artifacts

**Rule**: The CI pipeline MUST produce a single immutable artifact (container image or build output) that is promoted through all environments unchanged. No per-environment rebuilds are permitted.

Requirements:
- **Single build**: Each commit produces exactly one artifact (tagged with git SHA or semver) — the same binary/image moves dev → staging → prod
- **No per-environment rebuilds**: The artifact built in CI MUST NOT be rebuilt for staging or production — the same image hash is deployed everywhere
- **Environment differences via config only**: All environment-specific behavior MUST come from externalized runtime configuration (env vars, ConfigMaps, secrets) — never from build-time flags, conditional compilation, or environment-specific Dockerfiles
- **Artifact immutability**: Once an artifact is published to the registry, it MUST NOT be overwritten or re-tagged — each version is append-only
- **Traceability**: Every deployed artifact MUST be traceable back to a specific commit SHA and pipeline run
- **No `:latest` in production**: Production deployments MUST reference a specific, immutable tag (git SHA or semver) — never a mutable tag like `:latest`

**Verification**:
- The same image digest is deployed across all environments (verified via registry inspection)
- No separate build step exists per environment in the pipeline
- Environment differences are driven by externalized config (env vars, ConfigMaps, secrets)
- No environment-specific Dockerfiles or build arguments produce different images per env
- Production deployments reference a specific immutable tag, never `:latest`
- Artifact tags in the registry are append-only (no overwrites)

---

## Rule CICD-08: Marketplace Extension & Plugin Governance

**Rule**: Only approved CI/CD platform extensions, plugins, and marketplace actions may be installed or used in pipelines. Unapproved extensions introduce supply-chain risk and must be governed.

Requirements:
- **Approved platforms & extensions only**: The approved CI/CD platforms are **Azure DevOps Pipelines** (current organization standard) and **GitHub Actions** — no other platform (GitLab CI, Jenkins, etc.) may be used without a governance exception. CI/CD marketplace extensions/actions (Azure DevOps extensions or GitHub Actions marketplace actions) MUST be from an approved list maintained by the platform/DevOps team.
- **Governance review for new extensions**: Adding a new marketplace extension MUST require a governance review (security assessment of the extension's permissions, publisher reputation, and update cadence)
- **Pinned versions**: All extensions/actions used in pipelines MUST be pinned to exact versions (not `@latest` or `@main`) to prevent supply-chain attacks via compromised upstream
- **Periodic review**: The approved extension list MUST be reviewed at least annually — unused or unmaintained extensions MUST be removed
- **No custom scripts replacing governed tools**: Teams MUST NOT replace governed scanning/security tools with custom scripts that bypass established quality gates

**Verification**:
- All CI/CD extensions/plugins in use are on the approved list
- No unapproved marketplace extensions are installed
- Pipeline definitions pin extensions to exact versions (not floating tags)
- A governance review record exists for each approved extension
- No custom scripts bypass established security scanning or quality gate tools

---

## Rule CICD-09: Rollback Strategy & Runbook

**Rule**: Every production deployment MUST have a documented, tested rollback plan. Deploying to production without a pre-defined rollback path is prohibited.

Requirements:
- **Documented rollback procedure**: Every service deployed to production MUST have a rollback runbook specifying: rollback command/process, expected rollback duration, data migration rollback steps (if applicable), and verification steps after rollback
- **Automated rollback triggers**: Production deployments MUST define automated rollback conditions:
  - Readiness probe failures exceeding threshold (e.g., >2 minutes post-deploy)
  - Error rate exceeding baseline (e.g., >5% increase within 5 minutes of deploy)
  - Crash loop (>3 restarts within 5 minutes)
- **Rollback time SLA**: Rollback to the previous known-good version MUST be achievable within **5 minutes** for containerized deployments (kubectl rollout undo or equivalent)
- **Data migration rollback**: If the deployment includes database schema changes, the rollback plan MUST address how to revert schema changes without data loss — or document that rollback is forward-only (new migration to undo)
- **Tested rollback**: Rollback procedures MUST be tested at least once per quarter in a non-production environment — untested rollback plans are unreliable
- **No-rollback exceptions**: If a deployment is genuinely non-rollbackable (e.g., irreversible data migration), this MUST be explicitly documented with executive approval and a forward-fix plan

**Verification**:
- A rollback runbook exists for each production service
- Automated rollback triggers are configured (health checks, error rate thresholds)
- Rollback time is ≤5 minutes for standard container deployments
- Database migration rollback strategy is documented (revert migration or forward-fix)
- Rollback procedures have been tested within the last quarter
- Non-rollbackable deployments have documented justification and forward-fix plans

---

## Rule CICD-10: Pipeline Timeout & Resource Limits

**Rule**: All CI/CD pipeline jobs MUST have explicit timeout limits and resource constraints. Unbounded pipeline execution wastes resources and blocks other builds.

Requirements:
- **Job-level timeouts**: Every pipeline job/step MUST have an explicit timeout configured:
  - Build jobs: maximum 15 minutes
  - Test jobs: maximum 20 minutes (30 minutes for integration/E2E tests)
  - Deploy jobs: maximum 10 minutes
  - Full pipeline end-to-end: maximum 45 minutes
- **Investigation threshold**: Pipelines consistently exceeding 30 minutes total MUST be investigated for optimization opportunities (parallelization, caching, unnecessary steps)
- **Agent resource quotas**: Pipeline agents/runners MUST have defined CPU and memory limits — no unbounded resource consumption
- **Hung pipeline detection**: Pipelines that exceed their timeout MUST be automatically terminated (not left running indefinitely consuming agent capacity)
- **Caching**: Pipelines MUST use dependency caching (npm cache, pip cache, Maven/Gradle cache, Docker layer cache) to minimize redundant downloads and build time
- **Parallel execution**: Independent pipeline stages (lint, unit test, security scan) SHOULD run in parallel where the CI platform supports it

**Verification**:
- Every pipeline job has an explicit timeout configured
- No pipeline runs exceed 45 minutes without documented justification
- Pipeline agents have resource quotas defined
- Dependency caching is configured (verified by cache hit metrics)
- Independent stages run in parallel where supported
- Hung/stuck pipelines are auto-terminated at timeout

---

## Enforcement Integration

These rules are cross-cutting constraints that apply to the following AI-DLC stages:

| Stage | Applicable Rules | Enforcement Focus |
|---|---|---|
| Requirements Analysis | CICD-05 | Identify environment tiers and access roles required |
| NFR Design | CICD-01 through CICD-10 | All CI/CD governance rules must be addressed in NFR/infrastructure design |
| Infrastructure Design | CICD-01, CICD-02, CICD-05, CICD-06, CICD-07, CICD-08, CICD-09 | Repository configuration, branch protection, environment access, audit infrastructure, artifact promotion, extension governance, rollback strategy |
| Code Generation | CICD-01, CICD-02, CICD-03, CICD-04, CICD-07, CICD-08, CICD-10 | Pipeline definitions, quality tool integration, test publishing, coverage enforcement, build-once-promote, pinned extensions, timeouts |
| Build and Test | CICD-03, CICD-04, CICD-07, CICD-10 | Quality gate validation, test results publishing, coverage threshold enforcement, artifact immutability, pipeline performance |

At each applicable stage:
- Evaluate all CICD rule verification criteria against the artifacts produced
- Include a "CI/CD Governance Compliance" section in the stage completion summary listing each rule as compliant, non-compliant, or N/A
- If any rule is non-compliant, this is a blocking CI/CD finding — follow the blocking finding behavior defined in the Overview
- Include CI/CD governance references in design documentation, pipeline definitions, and deployment specifications

---

## Appendix: Quality Gate Default Profile

The following default quality gate profile is recommended. Projects MAY adjust thresholds with documented justification, but MUST NOT lower them below the minimum acceptable values.

| Metric | Recommended Threshold | Minimum Acceptable | Scope |
|---|---|---|---|
| Line coverage (new code) | ≥ 80% | ≥ 70% | New/changed lines in PR |
| Line coverage (overall) | ≥ 70% | ≥ 60% | Entire project |
| Critical path coverage | ≥ 90% | ≥ 85% | Business-critical modules |
| Code duplication (new code) | ≤ 3% | ≤ 5% | New/changed code |
| New bugs (Major+) | 0 | 0 | New code only |
| New code smells (Critical+) | 0 | 0 | New code only |
| Security hotspots reviewed | 100% | 100% | All new hotspots |
| Maintainability rating (new code) | A | B | New code only |

## Appendix: PR Template Reference

Repositories MUST include a PR template. Recommended structure:

```markdown
## Description
<!-- What does this PR do? Why is it needed? -->

## Related Tickets
<!-- Link to JIRA/Azure DevOps work items -->

## Changes Made
<!-- List the key changes -->

## Testing Performed
<!-- How was this tested? What test types cover it? -->

## Breaking Changes
<!-- Any breaking changes? Migration steps needed? -->

## Deployment Considerations
<!-- Environment variables, feature flags, migration scripts needed? -->

## Checklist
- [ ] Code follows project style guidelines
- [ ] Tests added/updated for changes
- [ ] Documentation updated if needed
- [ ] No secrets or PII in code
- [ ] Quality gate passing
```

## Appendix: Audit Record Schema

Deployment audit records MUST conform to this minimum schema:

```json
{
  "deployment_id": "uuid",
  "timestamp_start": "ISO-8601 UTC",
  "timestamp_end": "ISO-8601 UTC",
  "triggered_by": "user identity or automation identity",
  "approved_by": "approver identity (prod only)",
  "environment": "dev | staging | production",
  "cluster": "cluster identifier",
  "namespace": "kubernetes namespace",
  "artifacts": [
    {
      "service": "service name",
      "image": "full image URI with tag",
      "commit_sha": "git commit SHA",
      "pr_reference": "PR number or URL"
    }
  ],
  "pipeline_run_id": "pipeline execution ID",
  "pipeline_url": "link to full pipeline log",
  "change_reference": "ticket/CR number",
  "outcome": "success | failed | rolled_back",
  "failure_reason": "error details (if failed)",
  "rollback_of": "deployment_id (if this is a rollback)",
  "duration_seconds": 123
}
```
