---
{"aidlc_policy": {"activation": "mandatory", "dependencies": [], "id": "infrastructure-baseline", "opt_in": "tfo-standards/03-infrastructure-architecture/infrastructure-baseline.opt-in.md", "phases": ["inception", "plan"], "triggers": ["workspace-or-policy-mandatory"]}}
---
# Project Architecture & CI/CD — Infrastructure Baseline

> Apply substantive infrastructure constraints in the later Plan and
> implementation phases. Inception uses native Spec Kit artifacts and does not
> create this implementation layout.

---

# PART 1 — CONTAINER ARCHITECTURE

## Container Model (Topology-Dependent)

Every feature in every spec maps to exactly one container. No exceptions. The containers available depend on the active topology (see `cluster-architecture.md`):

### Topology A: AI/Agentic (3 Containers)

| Container | Runtime | Port | What belongs here |
|-----------|---------|------|-------------------|
| `agent`   | Python  | 8000 | LLM calls, orchestration, multi-step reasoning, retry logic, routing decisions |
| `mcp`     | Node.js | 3000 | Discrete tools — deterministic actions with defined inputs/outputs |
| `ui`      | React / Angular | 80 | Anything a human sees, interacts with, approves, or triggers |

### Topology B: Standard Web App (2 Containers)

| Container | Runtime | Port | What belongs here |
|-----------|---------|------|-------------------|
| `backend` | .NET / Java / Python / Node.js | 8080 | Business logic, data access, API endpoints, external integrations |
| `ui`      | React / Angular | 80 | Anything a human sees, interacts with, approves, or triggers |

### Topology C: Backend Service Only (1 Container)

| Container | Runtime | Port | What belongs here |
|-----------|---------|------|-------------------|
| `backend` | .NET / Java / Python / Node.js | 8080 | Business logic, data access, API endpoints, external integrations |

## Mandatory Directory Layout

The layout adapts to the active topology. Container folder names use **canonical names** (`agent`, `mcp`, `ui`, `backend`).

### Topology A: AI/Agentic

```
<workspace-root>/
├── core/
│   ├── agent/           # shared LLM client, middleware, base agent class
│   ├── mcp/             # shared MCP protocol, shared tools (file_ops, shell, data, git)
│   └── ui/              # shared UI components
│
├── specs/
│   └── {spec-name}/
│       ├── src/                    # ← THE ONLY src/ — all implementation lives here
│       │   ├── agent/              # Orchestration — Dockerfile here
│       │   ├── mcp/               # Deterministic tools — Dockerfile here
│       │   └── ui/                # User-facing frontend — Dockerfile here
│       ├── k8s/                    # Kubernetes manifests
│       ├── cicd/
│       │   ├── build/              # sanity + build + push pipeline
│       │   └── deploy/             # AKS rollout pipeline
│       ├── docker-compose.yml      # local dev only
│       └── spec.md
│
├── data/
└── docker-compose.yml              # root compose — references spec compose files
```

### Topology B: Standard Web App

```
<workspace-root>/
├── core/
│   ├── backend/         # shared middleware, adapters, config
│   └── ui/              # shared UI components
│
├── specs/
│   └── {spec-name}/
│       ├── src/
│       │   ├── backend/            # Business logic, API — Dockerfile here
│       │   └── ui/                 # User-facing frontend — Dockerfile here
│       ├── k8s/
│       ├── cicd/
│       │   ├── build/
│       │   └── deploy/
│       ├── docker-compose.yml
│       └── spec.md
│
├── data/
└── docker-compose.yml
```

### Topology C: Backend Service Only

```
<workspace-root>/
├── core/
│   └── backend/         # shared middleware, adapters, config
│
├── specs/
│   └── {spec-name}/
│       ├── src/
│       │   └── backend/            # Business logic, API — Dockerfile here
│       ├── k8s/
│       ├── cicd/
│       │   ├── build/
│       │   └── deploy/
│       ├── docker-compose.yml
│       └── spec.md
│
├── data/
└── docker-compose.yml
```

### Hard rules
- There is ONE `src/` per spec, located at `specs/{spec-name}/src/`. No root-level `src/`.
- There are NO root-level Dockerfiles. Each spec owns its Dockerfiles inside `specs/{spec-name}/src/{container}/Dockerfile`.
- Each spec's containers are fully self-contained — they do not share a runtime with other specs.
- `core/` NEVER imports from `specs/`. Import direction: `specs/` → `core/` only.
- Each feature has its own native specification and applicable checklists.
- Before writing anything in `specs/{name}/src/`, check `core/` first.
- No phantom containers — only create container folders for containers in the active topology.

### When root src/ and root Dockerfiles ARE valid (advanced only)
Only introduce root `src/` and root Dockerfiles if you are building a **multi-spec shared runtime** — one container that dynamically loads logic from multiple specs at startup. This is NOT the default. Do not create them unless explicitly requested.

## Mapping Rule — Assign Any Feature to a Container

### Topology A (AI/Agentic) — 3-way split

When a SOP does not specify agent/mcp/ui, apply this sequence. Stop at first match.

**Step 1 — UI test**
Does a human directly interact via screen, form, chat, or approval? → `ui`

**Step 2 — Agent test**
Does it require LLM judgment, planning, multi-step orchestration, or conditional branching on meaning/context? → `agent`

**Step 3 — MCP test**
Is it a deterministic callable action — a pure function or system call with clear inputs/outputs? → `mcp`

**Step 4 — Tiebreaker signals**

| Verb or phrase in requirement | Assign to |
|-------------------------------|-----------|
| validate, check, fetch, write, parse, transform, convert, store, retrieve | `mcp` tool |
| decide, evaluate, summarise, route, classify, plan, orchestrate, retry | `agent` |
| show, display, render, approve, input, notify user, dashboard | `ui` |
| "the system should process…" | MCP fetches/stores, Agent decides what to do |
| "generate a report" | Agent generates, MCP writes file, UI displays |
| "notify when…" | MCP sends notification, UI displays it |

### Topology B (Standard Web App) — 2-way split

**Step 1 — UI test**
Does a human directly interact via screen, form, chat, or approval? → `ui`

**Step 2 — Backend test**
Everything else (business logic, data access, integrations, API endpoints) → `backend`

### Topology C (Backend Service Only) — no split needed

All code goes into `backend`. There is no UI container.

## Core vs Spec — Reuse Decision

Before writing any new file in `specs/{name}/src/`, ask: will any other spec ever need this?

- YES or MAYBE → put in `core/`
- NO → put in `specs/{name}/src/`

Always in `core/`: HTTP/retry middleware, shared auth/correlation middleware, config loaders, shared UI layout/auth components. For Topology A additionally: LLM client wrapper, MCP client, file tools, shell tool, data parsers.

## Code Generation Checklist (containers)

Every code generation plan must include:
- [ ] Container assigned for every new file (topology-appropriate: agent/mcp/ui or backend/ui or backend)
- [ ] Core reuse check completed — no duplication of existing `core/` code
- [ ] File paths follow mandatory layout exactly
- [ ] New routes/tools/handlers registered in the container's entrypoint
- [ ] No business logic in `src/` wiring layer
- [ ] `core/` has zero imports from `specs/`
- [ ] No phantom container folders (only folders matching active topology)
- [ ] Agent logic NOT placed inside MCP tools (Topology A only — MCP tools must be deterministic, no LLM calls)

---

# PART 2 — DOCKERFILE LOCATIONS & STANDARDS

> **Cross-reference**: The pinned base image and no-`:latest` requirements in this section align with SECURITY-10 (Software Supply Chain Security) in `06-security-architecture/baseline/security-baseline.md` (canonical owner for supply chain policy). Both rules are independently enforced to ensure coverage regardless of extension opt-in combination.

## Dockerfile Paths (per spec)

Each container has a single `Dockerfile` (no suffix) inside its folder:

### Topology A
```
specs/{spec-name}/src/agent/Dockerfile   → image: {spec-name}-agent
specs/{spec-name}/src/mcp/Dockerfile     → image: {spec-name}-mcp
specs/{spec-name}/src/ui/Dockerfile      → image: {spec-name}-ui
```

### Topology B
```
specs/{spec-name}/src/backend/Dockerfile → image: {spec-name}-backend
specs/{spec-name}/src/ui/Dockerfile      → image: {spec-name}-ui
```

### Topology C
```
specs/{spec-name}/src/backend/Dockerfile → image: {spec-name}-backend
```

## Dockerfile Requirements

Every Dockerfile MUST:
- Pin base image to a specific version tag — `python:3.11-slim` not `python:latest`
- Include a `HEALTHCHECK` directive
- Not hardcode secrets or API keys
- Use `--no-install-recommends` on apt installs

---

# PART 3 — BUILD PIPELINE (Sanity Check + Build + Push)

## Purpose
Sanity check Dockerfiles, build images, push to ACR.
This pipeline does NOT deploy to AKS — that is the deploy pipeline (Part 4).

## Output Files

```
specs/{spec-name}/cicd/build/
├── azure-devops/build-push-pipeline.yml      # Azure DevOps
├── .github/workflows/build-push.yml          # GitHub Actions
└── SETUP.md
```

Generate the pipeline for the CI/CD platform selected in INF-02 (Azure DevOps or GitHub Actions). If "None yet" was selected, generate both as templates. When GitHub Actions is used, the workflow file MUST ALSO be copied to the repo root `.github/workflows/` folder (GitHub only reads workflows from the repo root).

## Trigger Rules

Use the trigger syntax for the CI/CD platform selected in INF-02.

```yaml
# Azure DevOps (azure-pipelines.yml)
trigger:
  branches:
    include: [main]
  paths:
    include: [specs/{spec-name}/src/**]

pr:
  branches:
    include: [main]
  paths:
    include: [specs/{spec-name}/src/**]
```

```yaml
# GitHub Actions (.github/workflows/build-push.yml)
on:
  push:
    branches: [main]
    paths: [specs/{spec-name}/src/**]
  pull_request:
    branches: [main]
    paths: [specs/{spec-name}/src/**]
```

PRs: run sanity + build, do NOT push.
Main: run sanity + build + push.

## Stage 1 — Sanity Checks (run first, block build if any fail)

Run all checks in parallel per Dockerfile:

| Check | Tool | Blocking? |
|-------|------|-----------|
| Dockerfile lint | Hadolint — fail on ERROR level | YES |
| Syntax check | `docker build --check` | YES |
| Unpinned `:latest` base image | grep `^FROM.*:latest` | YES |
| Hardcoded secrets | TruffleHog `--only-verified` | YES |
| Missing HEALTHCHECK | grep `HEALTHCHECK` | WARN only |

## Stage 2 — Build

- All 3 images build in PARALLEL
- Build context = folder containing the Dockerfile
- Use ACR layer cache (`type=registry`)
- Tag with: `{ACR_LOGIN_SERVER}/{spec-name}-{service}:{git-sha}` AND `latest`
- Never use `latest` as the only tag — git SHA is mandatory

## Stage 3 — Push

- Push only on `main` branch
- After push, log the full image URI with SHA tag

## Required Secrets / Variables

### Azure DevOps
| Name | Type |
|------|------|
| `ACR_NAME` | Pipeline variable |
| `ACR_LOGIN_SERVER` | Pipeline variable |
| `AZURE_SERVICE_CONNECTION` | Service connection — Azure Resource Manager |
| `ACR_SERVICE_CONNECTION` | Service connection — Docker Registry → ACR |

### GitHub Actions secrets
| Secret | Description |
|--------|-------------|
| `AZURE_CREDENTIALS` | Service principal JSON from `az ad sp create-for-rbac` |
| `ACR_NAME` | Registry name e.g. `acrleavebalance` |
| `ACR_LOGIN_SERVER` | Full server e.g. `acrleavebalance.azurecr.io` |
| `ACR_USERNAME` | From `az acr credential show` |
| `ACR_PASSWORD` | From `az acr credential show` |

## Build Pipeline Checklist

- [ ] Hadolint check added for each Dockerfile
- [ ] `docker build --check` syntax step added
- [ ] `:latest` base image grep added (blocking)
- [ ] TruffleHog secret scan added (blocking)
- [ ] HEALTHCHECK warn step added (non-blocking)
- [ ] All 3 builds run in parallel matrix
- [ ] Push gated to `main` branch only
- [ ] Image tagged with git SHA AND latest
- [ ] Pushed image URI logged to pipeline output

---

# PART 4 — DEPLOY PIPELINE (AKS Rollout)

## Purpose
Take images already pushed to ACR by the build pipeline and deploy them to AKS.
This pipeline does NOT build images.

## Output Files

```
specs/{spec-name}/cicd/deploy/
├── azure-devops/azure-pipelines.yml          # Azure DevOps
├── .github/workflows/deploy.yml              # GitHub Actions
└── SETUP.md
```

Generate the deploy pipeline for the CI/CD platform selected in INF-02. When GitHub Actions is used, the workflow file MUST ALSO be copied to the repo root `.github/workflows/` folder.

## Kubernetes Manifest Location

```
specs/{spec-name}/k8s/
├── namespace.yaml
├── configmap.yaml
├── secrets.yaml.template    # template only — never real values
├── agent.yaml               # Deployment + ClusterIP Service
├── mcp.yaml                 # Deployment + ClusterIP Service
└── ui.yaml                  # Deployment + ClusterIP Service + Ingress
```

## Image Placeholder Pattern

Use these exact strings in all k8s manifests — pipeline replaces them via `sed`:
```yaml
image: ACR_LOGIN_SERVER/{spec-name}-{service}:IMAGE_TAG
```

Pipeline replacement:
```bash
sed -i "s|IMAGE_TAG|${git_sha}|g"            k8s/*.yaml
sed -i "s|ACR_LOGIN_SERVER|${acr_server}|g"  k8s/*.yaml
```

## Deployment Order (always enforce this sequence)

```
MCP (no dependencies) → Agent (needs MCP healthy) → UI (needs Agent healthy)
```

Wait for each rollout before proceeding to the next:
```bash
kubectl rollout status deployment/{spec-name}-mcp   -n {spec-name} --timeout=120s
kubectl rollout status deployment/{spec-name}-agent -n {spec-name} --timeout=120s
kubectl rollout status deployment/{spec-name}-ui    -n {spec-name} --timeout=120s
```

## Kubernetes Manifest Requirements

Every Deployment manifest MUST include:
- `imagePullSecrets` → `acr-secret`
- `envFrom.configMapRef` → `{spec-name}-config`
- `envFrom.secretRef` → `{spec-name}-secrets`
- `resources.requests` AND `resources.limits`
- `livenessProbe` on `/health`
- `readinessProbe` on `/health`

Default resource allocations:
| Service | CPU req | CPU limit | Mem req | Mem limit |
|---------|---------|-----------|---------|-----------|
| agent   | 250m    | 1000m     | 512Mi   | 1Gi       |
| mcp     | 100m    | 500m      | 256Mi   | 512Mi     |
| ui      | 100m    | 500m      | 256Mi   | 512Mi     |

ConfigMap MUST wire internal service URLs:
```yaml
{SPEC}_MCP_URL:   "http://{spec-name}-mcp:3000"
{SPEC}_AGENT_URL: "http://{spec-name}-agent:8000"
APP_ENV: "production"
LOG_LEVEL: "info"
```

`secrets.yaml.template` rules:
- NEVER write real values — use `__PLACEHOLDER__` format
- Add comment: `# DO NOT COMMIT REAL VALUES — injected by pipeline`

## Additional Required Secrets for Deploy

| Secret | Description |
|--------|-------------|
| `AKS_CLUSTER_NAME` | AKS cluster name |
| `AKS_RESOURCE_GROUP` | Resource group containing AKS |

(Plus all secrets from the build pipeline above)

## Deploy Pipeline Checklist

- [ ] `k8s/namespace.yaml` generated
- [ ] `k8s/configmap.yaml` with correct internal service URLs
- [ ] `k8s/secrets.yaml.template` with no real values
- [ ] `k8s/agent.yaml` — Deployment + ClusterIP Service
- [ ] `k8s/mcp.yaml` — Deployment + ClusterIP Service
- [ ] `k8s/ui.yaml` — Deployment + ClusterIP Service + Ingress
- [ ] Deployment order enforced: MCP → Agent → UI with rollout waits
- [ ] Image placeholders use `ACR_LOGIN_SERVER` and `IMAGE_TAG`
- [ ] `secrets.yaml.template` has no real values
- [ ] Existing deployment docs extended, not overwritten

---

# PART 5 — SOP INFERENCE EXAMPLES

When a SOP does not explicitly mention agent/mcp/ui, use these patterns to split correctly.

## "The system should process X"
- MCP tool — fetch from source (deterministic read)
- MCP tool — validate against schema (deterministic check)
- Agent — decide what to do with the result (judgment)
- MCP tool — write result back (deterministic write)
- UI — show status / allow override (human-facing)

## "Generate a report / summary"
- MCP tool — query raw data
- Agent — summarise and write narrative (LLM)
- MCP tool — write file to disk
- UI — display and download link

## "Validate and store"
- MCP tool — extract/parse input
- MCP tool — validate schema (rule-based)
- Agent — only if "is this complete enough?" needs judgment
- MCP tool — store result

## "Monitor and alert"
- MCP tool — poll external system
- Agent — evaluate whether status change is worth alerting
- MCP tool — send notification
- UI — alert history, acknowledge button

## "Automate a workflow"
- MCP tool — fetch data
- MCP tool — check rules/limits
- Agent — decide approve/reject/escalate
- MCP tool — write decision
- UI — queue for human override

## "Convert and store" (no agent needed)
- MCP tool — read input
- MCP tool — transform
- MCP tool — write output
- UI only if a human triggers the upload

## Quick verb reference

| Verb | Container |
|------|-----------|
| fetch, read, query, retrieve, write, store, save, send, parse, transform, validate (rule-based) | `mcp` tool |
| decide, evaluate, classify, summarise, generate, plan, orchestrate, retry | `agent` |
| show, render, display, input, upload, approve, configure | `ui` |

**The one rule to remember:**
MCP tools are FUNCTIONS — deterministic, one thing, no LLM.
Agents are REASONERS — they decide what to do and in what order.
UI is the SURFACE — the human's handle on the system.

---

---

# PART 6 — EXTENSIONS DIRECTORY MAP

## Extension Organization

Extensions are grouped by architecture domain (TOGAF-aligned, numbered for stable sort order):

### 01 — Application Architecture (`extensions/tfo-standards/01-application-architecture/`)

```
extensions/tfo-standards/01-application-architecture/
├── agentic/                        ← AGENTIC-FW-01 to AGENTIC-FW-14 (enterprise agentic framework)
├── context/                        ← Context Management
├── memory/                         ← Memory Management
├── integration/                    ← Integration Patterns
├── api/                            ← API-01 to API-15 (contracts + design standards)
├── governance/                     ← Responsible AI Governance
├── multi-tenancy/                  ← Multi-Tenancy Isolation
├── mcp-tools/                      ← MCP Tools
└── common-tools/                   ← NextGenDI Standards
```

### 02 — Technical Architecture (`extensions/tfo-standards/02-technical-architecture/`)

```
extensions/tfo-standards/02-technical-architecture/
├── stack/                          ← Approved Tech Stack
├── python-backend/                 ← Python Backend Stack
├── dotnet-backend/                 ← .NET Backend Stack
├── angular-frontend/               ← Angular Coding Standards + Frontend Stack
├── react-frontend/                 ← React Frontend Stack
└── database/                       ← Database Standards + PostgreSQL
```

### 03 — Infrastructure Architecture (`extensions/tfo-standards/03-infrastructure-architecture/`)

```
extensions/tfo-standards/03-infrastructure-architecture/
├── infrastructure-baseline.md              ← ALWAYS LOADED (this file)
├── infrastructure-baseline.opt-in.md       ← Infra opt-in questions (INF-01 to INF-06)
├── platform/                       ← PLATFORM rules + MANDATORY-CODE-STRUCTURE + pod-configs/
├── cicd/                           ← CICD-01 to CICD-10 (branching, PR review, quality gates, coverage, env access, audit, artifact promotion, extension governance, rollback, timeouts)
├── config/                         ← CONFIG-01 to CONFIG-04
├── local-dev/                      ← LOCALDEV-01 to LOCALDEV-04
└── project-structure/              ← SPECFOLDER-01 to SPECFOLDER-05
```

### 04 — Development Architecture (`extensions/tfo-standards/04-development-architecture/`)

```
extensions/tfo-standards/04-development-architecture/
├── architecture/                   ← ARCH-01 to ARCH-16 (architectural best practices)
├── performance/                    ← API Performance Common + Python
├── resilience/                     ← RESILIENCE-01 to RESILIENCE-06
└── globalization/                  ← Globalization Standards
```

### 05 — Operations Architecture (`extensions/tfo-standards/05-operations-architecture/`)

```
extensions/tfo-standards/05-operations-architecture/
├── observability/                  ← Observability Baseline (OBS-01 to OBS-18+)
├── quality/                        ← Quality Assurance
└── test-harness/                   ← Test Harness (multi-module)
```

### 06 — Security Architecture (`extensions/tfo-standards/06-security-architecture/`)

```
extensions/tfo-standards/06-security-architecture/
├── baseline/                       ← SECURITY-01 to SECURITY-20 (security baseline + code scanning)
├── auth/                           ← AUTH-01 to AUTH-17 (authentication & authorization)
└── encryption/                     ← ENCRYPT-01 to ENCRYPT-11 (encryption & data protection)
```

> **Note**: Security rules are maintained in the dedicated `06-security-architecture/` domain.
> Other domains do NOT duplicate security rules — they defer to `06-security-architecture/`
> for all SECURITY, AUTH, and ENCRYPT rule enforcement.

### 07 — Reliability Architecture (`extensions/tfo-standards/07-reliability-architecture/`)

```
extensions/tfo-standards/07-reliability-architecture/
└── baseline/                       ← Resiliency Baseline (AWS Well-Architected Reliability Pillar)
```

### Non-TfO Extensions

```
extensions/
└── application-context/            ← Project-specific domain knowledge (varies per engagement)
    ├── domain-knowledge-baseline.md
    └── domain-knowledge-baseline.opt-in.md
```

### Loading Rules
- `03-infrastructure-architecture/infrastructure-baseline.md` + `03-infrastructure-architecture/platform/` = ALWAYS loaded (mandatory)
- `infrastructure-baseline.opt-in.md` questions asked during Requirements Analysis
- Layer extensions loaded based on container selection
- Cross-cutting extensions loaded via their own opt-in prompts

---

# PART 7 — VIOLATION DETECTION

If generated code or plans would violate any rule above, STOP, flag the violation, and fix before proceeding.

Common violations to catch:
- A root-level `src/` created — there is NO root src/; each spec has its own `specs/{name}/src/`
- Root-level Dockerfiles created — Dockerfiles belong inside `specs/{name}/src/{container}/Dockerfile`
- LLM call written in a spec without using `core/agent/clients/` (Topology A)
- Capability duplicated across two specs instead of moved to `core/`
- `core/` importing from `specs/`
- LLM call inside an MCP tool (MCP tools must be deterministic — no LLM calls, Topology A only)
- Dockerfile uses `:latest` base image tag
- Real secret values in `secrets.yaml.template`
- Build and deploy pipeline logic mixed in the same file
- K8s manifests without `resources.limits` or health probes
- Deploy pipeline not enforcing correct deployment order (Topology A: MCP → Agent → UI)
