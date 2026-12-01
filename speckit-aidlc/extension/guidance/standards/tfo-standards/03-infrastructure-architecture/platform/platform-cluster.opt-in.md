# Platform Cluster Architecture — Opt-In

**Extension**: Platform Cluster Architecture

**Enforcement**: MANDATORY — This extension cannot be skipped. The opt-in questions below determine which application topology is used, which container constraints are loaded, and how strictly platform rules are enforced.

---

## Opt-In Flow

When a developer starts a new project (spec) in Kiro and the platform extension is loaded, the following questions are automatically included in the Requirements Analysis clarifying questions — **in this exact order**:

---

### Question 0: Application Topology (MANDATORY)

```markdown
## Question: Application Topology
What type of application are you building?

A) AI/Agentic Product — Agent orchestration + MCP tools + UI (3-container model: Agent, MCP, UI)
B) Standard Web Application — UI + Backend API (2-container model: Frontend SPA + Backend API service)
C) Backend Service Only — API/microservice with no UI (1-container model: Backend API only)

[Answer]:
```

**After Selection**:
- **A (AI/Agentic)**: Load the 3-container topology (Agent + MCP + UI). Proceed to Question 1A below.
- **B (Standard Web App)**: Load the 2-container topology (UI + Backend API). Proceed to Question 1B below.
- **C (Backend Only)**: Load the 1-container topology (Backend API). Proceed to Question 1C below.

Record in `aidlc-docs/aidlc-state.md`:
```markdown
## Application Topology
**Type**: AI/Agentic Product | Standard Web Application | Backend Service Only
**Container Count**: 3 | 2 | 1
```

---

### Question 1A: Target Container — AI/Agentic (only if Answer 0 = A)

```markdown
## Question: Target Container
Which container are you building for in this session?

A) Agent — orchestration logic, LLM calls, spec-driven dev loop (port 8000)
B) MCP + Tools — MCP servers, tool integrations: file ops, git, build tools (port 3000)
C) UI — static frontend, developer interface (port 80)

[Answer]:
```

**After Selection (1A)**:
1. Record the selection in `aidlc-docs/aidlc-state.md` under `## Container Context`
2. Load the corresponding pod config from `extensions/tfo-standards/03-infrastructure-architecture/platform/pod-configs/pod-{name}.md`
3. Load the corresponding layer extension:
   - **A (Agent)** → Load `extensions/tfo-standards/01-application-architecture/agentic/enterprise-agentic-framework.md` + its opt-in
   - **B (MCP + Tools)** → Load `extensions/tfo-standards/01-application-architecture/mcp-tools/mcp-tools.md` + its opt-in
   - **C (UI)** → Load the frontend tech-stack extension matching the project's framework choice:
     - If React: `extensions/tfo-standards/02-technical-architecture/react-frontend/react-frontend-stack.md` + its opt-in
     - If Angular: `extensions/tfo-standards/02-technical-architecture/angular-frontend/angular-frontend-stack.md` + its opt-in
4. Ask the layer-specific opt-in questions (see each extension's `.opt-in.md`)
5. Use the pod config + layer rules as hard constraints for ALL subsequent stages
6. Generate the project's Dockerfile, K8s manifests, and CI/CD pipeline based on the pod config

---

### Question 1B: Target Container — Standard Web App (only if Answer 0 = B)

```markdown
## Question: Target Container
Which container are you building for in this session?

A) Frontend UI — static SPA served by a web server (port 80)
B) Backend API — business logic, data access, and API endpoints (port 8080)

[Answer]:
```

**After Selection (1B)**:
1. Record the selection in `aidlc-docs/aidlc-state.md` under `## Container Context`
2. Load the corresponding pod config:
   - **A (Frontend UI)** → Load `extensions/platform/pod-configs/pod-ui.md`
   - **B (Backend API)** → Load `extensions/platform/pod-configs/pod-backend-api.md`
3. Use the pod config as hard constraints for ALL subsequent stages
4. Generate the project's Dockerfile, K8s manifests, and CI/CD pipeline based on the pod config

---

### Question 1C: Backend Service Only (only if Answer 0 = C)

No container selection needed — there is only one container.

**After Selection (1C)**:
1. Record in `aidlc-docs/aidlc-state.md` under `## Container Context` with Target Container = backend-api
2. Load `extensions/platform/pod-configs/pod-backend-api.md`
3. Use the pod config as hard constraints for ALL subsequent stages
4. Generate the project's Dockerfile, K8s manifests, and CI/CD pipeline based on the pod config

---

### Question 2: Data Layer (MANDATORY)

```markdown
## Question: Data Layer
Does this project require a data/persistence layer?

A) Yes — CSV datastore (read input CSVs, write output CSVs via MCP data tools)
B) Yes — Database (PostgreSQL/DynamoDB/SQLite for structured persistence)
C) Yes — Data access abstraction (dedicated module abstracting external API calls behind a clean interface)
D) Yes — Data models only (Pydantic/schema definitions for structured data — no storage)
E) No data layer needed for this project

If A, B, C, or D — which data files or models does your project use?
  Input data (source): [Answer]:
  Output data (results): [Answer]:

[Answer]:
```

**After Selection**:
1. Load `extensions/tfo-standards/02-technical-architecture/database/database-standards.md` and `extensions/tfo-standards/02-technical-architecture/database/postgresql-application-development-standards.md` + their opt-ins
2. If A: Generate `data/input/`, `data/output/`, `data/schemas/`, MCP data tools
3. If B: Generate DB tools in MCP, connection config, migration templates
4. If C: Generate `agent/services/data_access.py` abstraction module
5. If D: Generate `agent/models/` with Pydantic model definitions
6. If E: Skip data layer entirely

---

### Question 3: Platform Rule Enforcement Level (MANDATORY)

```markdown
## Question: Platform Rule Enforcement Level
Platform cluster architecture rules WILL be enforced for this project. Select the enforcement level:

A) Full — enforce ALL PLATFORM rules (PLATFORM-01 through PLATFORM-11) as blocking constraints (recommended for production deployments)
B) Partial — enforce only container isolation (PLATFORM-01) and configurable endpoints (PLATFORM-02) — skip NetworkPolicy, service contracts, observability, resource limits, PDB, namespace isolation, anti-affinity, HPA, and secrets encryption rules (suitable for local development, prototypes, or early-stage MVPs)

NOTE: Skipping this extension is not permitted. All projects must comply with at minimum container isolation and configurable endpoints.

[Answer]:
```

---

### Question 4: MCP Tool Scope (CONDITIONAL — only if Answer 1 = B)

```markdown
## Question: MCP Tool Scope
You're building the MCP + Tools container. Which tools are you implementing?

A) Core tools — file operations (read, write, list, search) + shell execution
B) Core + Git — file ops + git operations (status, diff, commit, branch)
C) Core + Git + Build — file ops + git + build/test tooling
D) All tools consolidated — full tool suite (file, git, build, search, external APIs)
E) Single new tool (describe the tool and what external system it connects to)

[Answer]:
```

**After Selection**:
- Determines which dependencies to include in `package.json`
- Configures tool registry in `mcp_server.js`
- Sets appropriate resource limits (more tools = more memory)

---

### Question 5: UI Framework (CONDITIONAL — only if building a UI container)

```markdown
## Question: UI Framework
Which frontend framework are you using?

A) React (Vite) — SPA with client-side routing (recommended)
B) Angular — SPA with Angular Router (optional alternative to React)

[Answer]:
```

**After Selection**:
- Standard static web server serving (lightweight, multi-stage Docker build)
- Both options produce a static build output served via nginx or equivalent

---

### Question 6: CI/CD Pipeline (MANDATORY)

```markdown
## Question: CI/CD Pipeline
What CI/CD platform and container registry will this project use?

A) Azure DevOps Pipelines + Azure Container Registry (ACR) (recommended)
B) Azure DevOps Pipelines + Google Artifact Registry (recommended)
C) Other (describe your CI/CD platform and registry)

[Answer]:
```
F) Other (describe your CI/CD platform and registry)

[Answer]:
```

**After Selection**:
- Generate CI/CD pipeline template for the selected platform
- Configure image tagging strategy (git-sha for dev, semver for prod, never `:latest`)
- Generate environment-specific deployment configs (dev/staging/prod)

---

### Question 7: External Access (CONDITIONAL — only if Answer 1 = C)

```markdown
## Question: External Access Method
How should the UI be exposed externally?

A) LoadBalancer Service — direct external IP (simple, good for dev/staging)
B) Ingress (nginx-ingress) — path-based routing, shared IP, TLS termination
C) Ingress (Traefik) — alternative ingress controller
D) Cloud Load Balancer (ALB/Azure App Gateway) — managed by cloud provider

[Answer]:
```

**After Selection**:
- Generate appropriate Service type or Ingress manifest
- Configure nginx proxy rules for `/api/` → agent-service (if using Ingress path-based routing)
- Set up TLS/certificate configuration

---

## Outcome: What Gets Generated for the Project

After the developer answers all applicable questions, the following artifacts are produced and added to the project:

### 1. Container Context (in `aidlc-docs/aidlc-state.md`)

```markdown
## Container Context
**Target Container**: agent
**Service Name**: agent-service
**Port**: 8000
**Pod Config**: extensions/platform/pod-configs/pod-agent.md
**Dependencies**: mcp-service
**Exposed Endpoints**: POST /api/v1/execute, GET /api/v1/status/{taskId}
**Platform Enforcement Level**: Full | Partial
**CI/CD Platform**: GitHub Actions + ECR
```

### 2. Dockerfile (generated in project root)

Based on pod config selection:
- `Dockerfile.agent` — Python 3.12 slim, pip install, non-root, health check
- `Dockerfile.mcp` — Node 20 slim, npm ci, non-root, health check
- `Dockerfile.ui` — Node build stage → nginx alpine, multi-stage, health check

### 3. Kubernetes Manifests (generated in project)

```
k8s/
├── deployment.yaml         ← Deployment with correct image, ports, env vars, resources
├── service.yaml            ← ClusterIP (or LoadBalancer for UI)
├── network-policy.yaml     ← Allowed traffic paths
├── hpa.yaml                ← Scaling triggers from pod config
└── overlays/
    ├── dev/
    │   └── kustomization.yaml    ← Dev-specific patches
    ├── staging/
    │   └── kustomization.yaml
    └── prod/
        └── kustomization.yaml    ← Prod replicas, resource limits
```

### 4. CI/CD Pipeline (generated in project)

Based on CI/CD selection:
- Pipeline definition file (`.github/workflows/ci.yml`, `.gitlab-ci.yml`, etc.)
- Stages: Lint → Test → Sec Scan → Build → Push → Deploy
- Environment promotion: dev → staging → prod (manual gate for prod)
- Image scanning (Trivy) on every build
- Smoke test after dev deployment

### 5. Contract Tests (generated if applicable)

- **Agent** container: Contract test stubs for MCP dependency + OpenAPI spec for its own API
- **MCP** container: Tool schema documentation + health check
- **UI** container: Contract test stub for Agent API responses

---

## How This Integrates with Architecture Best Practices

The platform opt-in runs AFTER the architecture best practices opt-in. Together:

```
┌────────────────────────────────────────────────────────┐
│ Question Flow During Requirements Analysis             │
│                                                        │
│  1. Architecture Best Practices opt-in                 │
│     → Full (all ARCH rules) or Partial (core only)     │
│                                                        │
│  2. Platform: Which container? (Agent/MCP/UI)          │
│     → Loads pod config + constraints                   │
│                                                        │
│  3. Platform: Enforcement level (Full/Partial)         │
│     → Determines how strictly platform rules block     │
│                                                        │
│  4. Conditional: MCP scope / UI framework / CI/CD      │
│     → Configures project specifics                     │
│                                                        │
│  5. Standard requirements questions (feature-specific) │
│     → Normal AI-DLC flow continues                     │
└────────────────────────────────────────────────────────┘
```

After all opt-in questions:
- **ARCH rules** enforce code quality patterns (separation of concerns, DI, resilience, etc.)
- **PLATFORM rules** enforce infrastructure patterns (isolation, configurable endpoints, network policies)
- **Pod config** enforces container-specific boundaries (what you can call, what you expose)
- **Infrastructure artifacts** are generated matching the selected container

---

## Validation at Each Stage

### Application Design
- Container only calls its declared dependencies (agent → MCP, UI → agent)
- No boundary violations (UI calling MCP directly, agent doing file ops directly)
- API endpoints are documented and versioned

### Code Generation
- No hardcoded service URLs (PLATFORM-02) — use env vars
- Correct port numbers per container
- Circuit breakers on cross-container calls (ARCH-05)
- Correlation ID propagation (PLATFORM-05)
- Container stays within its responsibility (PLATFORM-01)

### Infrastructure Design
- Dockerfile matches pod config spec (base image, ports, health check)
- K8s manifest has correct resources, probes, env vars
- NetworkPolicy only allows declared traffic paths (PLATFORM-03)
- HPA scaling triggers match pod config
- Service type is correct (ClusterIP for agent/MCP, LoadBalancer/Ingress for UI)

### Build and Test
- Image builds successfully
- Health check passes
- Lint + test pass
- Image scan has no HIGH/CRITICAL vulns
- CI/CD pipeline follows environment promotion rules
