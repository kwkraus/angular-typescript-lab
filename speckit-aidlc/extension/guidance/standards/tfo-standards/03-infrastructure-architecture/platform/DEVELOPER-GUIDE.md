# Platform Developer Guide

## What Is This?

This platform supports multiple application topologies — from AI-powered agentic products to standard web applications. When you create a new project using Kiro's spec workflow, the platform asks you a series of questions to determine your topology, then generates infrastructure (Dockerfile, K8s manifests, CI/CD pipeline) and enforces architectural constraints throughout development.

You don't need to manually configure infrastructure. Answer the questions, build your feature, and the platform handles the rest.

All examples in this guide use **language-agnostic pseudocode**. Actual implementations may use any approved tech stack as defined in `tfo-standards/02-technical-architecture/stack/approved-tech-stack.md`.

---

## Supported Topologies

### Topology A: AI/Agentic Product (3 Containers)

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   ┌─────────────┐      ┌─────────────┐      ┌──────────────┐  │
│   │     UI      │ ───▶ │    Agent    │ ───▶ │  MCP + Tools │  │
│   │  (SPA)      │      │ (Backend)   │      │ (Tool Layer) │  │
│   │  port 80     │      │  port 8000  │      │  port 3000   │  │
│   └─────────────┘      └─────────────┘      └──────────────┘  │
│                                                                 │
│   User sees this        Brains of the        Does the actual   │
│   in browser            operation             work (files, git, │
│                                               shell, data)     │
└─────────────────────────────────────────────────────────────────┘
```

| Container | What it does | You'd work on this if... |
|-----------|-------------|--------------------------|
| **UI** | SPA web app (React/Angular). Shows the interface to users. Calls agent API. | You're building pages, dashboards, forms, or chat UIs |
| **Agent** | Backend orchestration. Coordinates LLM calls, plans tasks, uses tools. | You're building agent logic, prompts, task planning, or LLM integrations |
| **MCP + Tools** | Tool server. Provides tools (file ops, git, shell, data access). | You're building new tools, data operations, or external integrations |

### Topology B: Standard Web Application (2 Containers)

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   ┌─────────────┐      ┌──────────────────┐                    │
│   │     UI      │ ───▶ │   Backend API    │ ───▶ Database     │
│   │  (SPA)      │      │  (API Service)   │                    │
│   │  port 80    │      │   port 8080      │                    │
│   └─────────────┘      └──────────────────┘                    │
│                                                                 │
│   User sees this        Business logic,                         │
│   in browser            data access, API                        │
└─────────────────────────────────────────────────────────────────┘
```

| Container | What it does | You'd work on this if... |
|-----------|-------------|--------------------------|
| **UI** | SPA web app (React/Angular). Shows the interface to users. Calls backend API. | You're building pages, forms, dashboards |
| **Backend API** | Business logic, CRUD, data access, authentication. | You're building API endpoints, services, or data access logic |

### Topology C: Backend Service Only (1 Container)

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   ┌──────────────────┐                                          │
│   │   Backend API    │ ───▶ Database                            │
│   │  (API Service)   │ ───▶ External APIs                       │
│   │   port 8080      │                                          │
│   └──────────────────┘                                          │
│                                                                 │
│   Exposed via API Gateway                                       │
│   or Ingress. Consumed by                                       │
│   other services or external clients.                           │
└─────────────────────────────────────────────────────────────────┘
```

| Container | What it does | You'd work on this if... |
|-----------|-------------|--------------------------|
| **Backend API** | Business logic, CRUD, data access, API endpoints. No UI. Consumed by other services, mobile apps, or third-party integrations. | You're building a microservice, internal API, or headless backend |

**Communication Pattern:**
```
External Clients / Other Services
      │
      ▼ (via API Gateway or Ingress)
┌─────────────────────┐
│ backend-api-service │  ← Exposed via Ingress or API Gateway
│ (port 8080)         │
└────────┬────────────┘
         │
         ▼
   Database (managed DBaaS)
   Cache (Redis/Memcached)
   External APIs (via adapter layer)
```

---

## How It Works: Step by Step

### 1. You Start a New Spec

Open Kiro, create a new spec for your feature. The AI-DLC workflow begins.

### 2. Platform Asks You Questions

During Requirements Analysis, you'll see these questions:

```
Q0: Application topology?                 → AI/Agentic / Standard Web App / Backend Only
Q1: Which container are you building?     → (Options based on topology)
Q2: Does this need a data layer?          → DB / Abstraction / Models / No
Q3: Platform enforcement level?           → Full / Partial
Q5: UI framework? (if UI)                 → React (Vite) / Angular
Q6: CI/CD pipeline?                       → Azure DevOps or GitHub Actions (+ ACR / + Google Artifact Registry)
```

You answer with letter choices (A, B, C, etc.) in the `[Answer]:` tags.

### 3. Platform Generates Your Project Scaffold

Based on your answers, the AI generates Dockerfiles, K8s manifests, CI/CD pipeline, and the directory structure matching your topology and container selection.

### 4. You Build Your Feature

Write your code. The AI enforces rules at every stage:

- **Won't let you** hardcode service URLs (must use env vars)
- **Won't let you** violate container boundaries
- **Won't let you** skip health checks or structured logging
- **Will catch** boundary violations before they reach production

### 5. Code Gets Built and Deployed

Push to main → Azure DevOps pipeline runs → Docker image built → pushed to ACR/Artifact Registry → deployed to K8s cluster.

---

## Communication Rules (What Can Call What)

### Topology A (AI/Agentic)
```
ALLOWED:
  UI  → Agent     (UI calls agent API for all backend operations)
  Agent → MCP     (Agent invokes tools via MCP for all file/git/data work)

BLOCKED:
  UI  → MCP      ✗  (Must go through agent)
  MCP → Agent    ✗  (MCP is passive — only responds to requests)
  External → Agent ✗  (Only UI is exposed externally)
  External → MCP   ✗  (Internal only)
```

### Topology B (Standard Web App)
```
ALLOWED:
  UI  → Backend API    (UI calls backend for all data operations)
  Backend API → DB     (Backend accesses database)
  Backend API → External APIs  (Backend calls third-party services via adapter layer)

BLOCKED:
  UI  → Database       ✗  (Must go through backend API)
  External → Backend   ✗  (Only UI/Ingress is exposed externally, unless API Gateway fronts backend)
```

### Topology C (Backend Service Only)
```
ALLOWED:
  External clients → Backend API  (via API Gateway or Ingress with auth)
  Other internal services → Backend API  (via ClusterIP within the cluster)
  Backend API → DB     (Backend accesses database)
  Backend API → External APIs  (Backend calls third-party services via adapter layer)

BLOCKED:
  Direct DB access from consumers  ✗  (All data access goes through the API)
  Unauthenticated access           ✗  (All endpoints require auth unless explicitly public)
```

---

## Which Container Do I Pick?

### AI/Agentic Topology

| I want to... | Pick |
|---|---|
| Build a new page/dashboard/chat UI | **UI** |
| Change how tasks are planned | **Agent** |
| Add a new LLM provider | **Agent** |
| Change the orchestration loop | **Agent** |
| Add a new file/git/shell operation | **MCP + Tools** |
| Add an external API integration | **MCP + Tools** |
| Add database access as a tool | **MCP + Tools** |

### Standard Web App Topology

| I want to... | Pick |
|---|---|
| Build a new page/form/dashboard | **UI** |
| Add a new API endpoint | **Backend API** |
| Add business logic or validation | **Backend API** |
| Add database queries/models | **Backend API** |
| Call an external API | **Backend API** (via adapter layer) |

---

## Layer Extensions (What Rules Apply)

### Always Enforced (all topologies)
- **ARCH rules** — architectural best practices (separation of concerns, DI, resilience, SOLID, etc.)
- **PLATFORM-01 to PLATFORM-05** — cluster rules (isolation, configurable endpoints, network policies, health, observability)

### AI/Agentic Extensions (loaded when Topology A)
| Container | Extension Loaded | Description |
|-----------|-----------------|-------|
| UI | UI extension | Structure, API client, config, no business logic |
| Agent | Agentic layer extension | Structure, LLM abstraction, MCP client, orchestration loop |
| MCP + Tools | MCP layer + Tools layer extension | Structure, tool registry, endpoints, passive model |

### Standard Web App Extensions (loaded when Topology B)
| Container | Extension Loaded | Description |
|-----------|-----------------|-------|
| UI | UI extension | Structure, API client, config, no business logic |
| Backend API | Backend API pod config | Structure, data access layer, service layer, controller layer |

---

## Example: AI/Agentic — Building a New Agent Feature

You want to add "spec-driven code generation" to the agent.

**Step 1**: Create spec in Kiro. Answer questions:
```
Q0: A (AI/Agentic Product)
Q1A: A (Agent)
Q2: A (Data layer — read spec files, write results)
Q3: A (Full enforcement)
Q6: A (Azure DevOps + ACR)
```

**Step 2**: Platform generates:
- Dockerfile (builds from agent source directory)
- K8s manifests (port 8000, MCP_ENDPOINT env var, health probes)
- Azure DevOps pipeline (lint → test → scan → build → push → deploy)
- Agent directory structure (api/, orchestrator/, llm/, mcp_client/)

**Step 3**: You write your feature code. The AI:
- ✓ Lets you make LLM calls (that's the agent's job)
- ✗ Blocks you from writing files directly (must use MCP tool)
- ✗ Blocks you from hardcoding `http://mcp-service:3000` (must use `read_env_var("MCP_ENDPOINT")`)
- ✓ Validates your MCP client has timeouts and circuit breakers

**Step 4**: Push. Azure DevOps builds, scans, deploys.

---

## Example: Standard Web App — Building a CRUD Feature

You want to build an employee management feature: list, create, update employees.

**Step 1**: Create spec. Answer:
```
Q0: B (Standard Web Application)
Q1B: B (Backend API)
Q2: B (Database — PostgreSQL)
Q3: A (Full enforcement)
Q6: B (Azure DevOps + Google Artifact Registry)
```

**Step 2**: Platform generates:
- Dockerfile (multi-stage build, non-root, health check)
- K8s manifests (port 8080, DATABASE_URL from K8s Secret, health probes)
- Azure DevOps pipeline (lint → test → scan → build → push → deploy)
- Backend API directory structure (controllers/, services/, repositories/, models/)

**Step 3**: You write your feature code. The AI:
- ✓ Lets you access PostgreSQL via the data access layer
- ✗ Blocks you from hardcoding the DB connection string (must use `read_env_var("DATABASE_URL")`)
- ✗ Blocks you from serving static HTML (that belongs to the UI container)
- ✓ Validates your endpoints have proper pagination, error handling, and auth

**Step 4**: Push. Azure DevOps builds, scans, deploys.

---

## Example: Backend Service Only — Building an Internal API

You want to build a notification service that other internal services call to send emails/SMS.

**Step 1**: Create spec. Answer:
```
Q0: C (Backend Service Only)
Q2: B (Database — PostgreSQL for notification history)
Q3: A (Full enforcement)
Q6: A (Azure DevOps + ACR)
```

**Step 2**: Platform generates:
- Dockerfile (multi-stage build, non-root, health check)
- K8s manifests (port 8080, DATABASE_URL from K8s Secret, Ingress or API Gateway config)
- Azure DevOps pipeline (lint → test → scan → build → push → deploy)
- Backend API directory structure (controllers/, services/, repositories/, models/)

**Step 3**: You write your notification service. The AI:
- ✓ Lets you access PostgreSQL for notification history
- ✓ Lets you call external email/SMS providers (via adapter layer)
- ✗ Blocks you from hardcoding DB connection or external API URLs (must use env vars)
- ✗ Blocks you from serving any frontend content (this is a headless API)
- ✓ Validates endpoints have proper auth, error handling, and OpenAPI documentation

**Step 4**: Push. Azure DevOps builds, scans, deploys. Other services call your API via the configured endpoint.

---

## Example: Adding a New MCP Tool (AI/Agentic Only)

You want to add a `run_tests` tool to the MCP container.

**Step 1**: Create spec. Answer:
```
Q0: A (AI/Agentic Product)
Q1A: B (MCP + Tools)
Q3: A (Full)
Q6: A (Azure DevOps + ACR)
```

**Step 2**: Platform generates MCP scaffold. You add a new tool implementation:

```
// PSEUDOCODE — new tool implementation
function run_tests(command = "test", timeout = 60_seconds) -> result:
    output = execute_shell(command, timeout: timeout)
    return { stdout: output.stdout, stderr: output.stderr, exit_code: output.code }
```

**Step 3**: Register in the tool registry:
```
// PSEUDOCODE — tool registration
register_tool(
    name: "run_tests",
    description: "Run project test suite",
    input_schema: {
        command: { type: "string", default: "test" },
        timeout: { type: "number", default: 60000 }
    },
    handler: run_tests
)
```

**Step 4**: The agent can now call it:
```
// PSEUDOCODE — agent calling the new tool
result = await mcp_client.invoke_tool("run_tests", { command: "pytest" })
```

No changes needed to agent code beyond calling the new tool name.

---

## Local Tools vs MCP Tools (AI/Agentic Only)

| | Local Tools (in-process) | MCP Tools (over HTTP) |
|---|---|---|
| **Runs in** | Agent container (in-process) | MCP container (over HTTP) |
| **Used for** | Text parsing, validation, formatting, data transformation | File I/O, git, shell, database, external APIs |
| **Side effects** | None — pure functions | Yes — reads/writes files, runs commands |
| **Called via** | Direct import in same codebase | HTTP to mcp-service via `MCP_ENDPOINT` |

**Rule of thumb**: If it touches the outside world (files, network, processes), it's an MCP tool. If it's just data manipulation in memory, it's a local tool.

```
// PSEUDOCODE — local tool (pure function, runs in agent)
function validate_spec_format(spec_content: string) -> validation_result:
    errors = []
    if not spec_content.starts_with("# "):
        errors.append("Spec must start with a heading")
    return { valid: errors.is_empty(), errors: errors }

// PSEUDOCODE — using both tool types
async function execute_task(task):
    // Read file via MCP (external I/O)
    result = await mcp_client.invoke_tool("read_file", { path: task.spec_path })

    // Validate locally (pure computation)
    validation = validate_spec_format(result.content)

    if not validation.valid:
        return { error: validation.errors }

    // Write result via MCP (external I/O)
    await mcp_client.invoke_tool("write_file", { path: "output.md", content: "..." })
```

---

## Environment Variables (Per Container)

### AI/Agentic Topology

| Container | Env Var | Value |
|-----------|---------|-------|
| Agent | `MCP_ENDPOINT` | `http://mcp-service:3000` |
| Agent | `LLM_API_KEY` | From K8s Secret (never hardcoded) |
| UI | `AGENT_API_URL` | `http://agent-service:8000` |
| MCP | `DATA_DIR` | `/app/data` (mounted volume) |

### Standard Web App Topology

| Container | Env Var | Value |
|-----------|---------|-------|
| Backend API | `DATABASE_URL` | From K8s Secret (never hardcoded) |
| Backend API | `CACHE_ENDPOINT` | `redis://cache-service:6379` (if applicable) |
| Backend API | `APP_PORT` | `8080` |
| UI | `BACKEND_API_URL` | `http://backend-api-service:8080` |

These are injected via K8s deployment manifests. You read them using your language's environment variable API.

---

## Resource Sizing

> **Note**: Resource values shown here are illustrative starting points for development. Production-canonical resource sizing (requests, limits) is defined in DEPLOYMENT-AND-CICD-GUIDE Part 2. Use those values for all production manifests.

### AI/Agentic Topology

| Container | CPU Request | Memory Request | Notes |
|-----------|-------------|----------------|-------|
| Agent | 500m | 1Gi | Heaviest — LLM calls, context mgmt |
| MCP + Tools | 250m | 512Mi | Medium — mostly I/O bound |
| UI | 200m | 256Mi | Lightest — static file serving |

### Standard Web App Topology

| Container | CPU Request | Memory Request | Notes |
|-----------|-------------|----------------|-------|
| Backend API | 250m | 512Mi | Business logic + DB queries |
| UI | 200m | 256Mi | Static file serving |

### Backend Service Only Topology

| Container | CPU Request | Memory Request | Notes |
|-----------|-------------|----------------|-------|
| Backend API | 250m | 512Mi | Business logic + DB queries. Scale via HPA. |

---

## Quick Reference

### "I need to deploy"
```
- [ ] Code passes lint + tests
- [ ] Dockerfile builds locally
- [ ] No hardcoded URLs (use env vars)
- [ ] Health check works (/health and /health/ready)
- [ ] Push to main → Azure DevOps pipeline does the rest
```

### "I need to call another container"
```
- [ ] Use env var for endpoint (MCP_ENDPOINT, AGENT_API_URL, BACKEND_API_URL)
- [ ] Add timeout to HTTP client
- [ ] Propagate correlation ID in headers (X-Correlation-ID)
- [ ] Only call in allowed direction (see Communication Rules above)
```

### "I need to add a new API endpoint" (Backend API / Agent)
```
- [ ] Add endpoint with versioned path (/api/v1/...)
- [ ] Validate inputs; return consistent error responses
- [ ] Add pagination for list endpoints
- [ ] Add OpenAPI documentation
- [ ] Add unit test
```

### "I need to add a new tool" (AI/Agentic only)
```
- [ ] Add implementation to MCP tools directory
- [ ] Register with name + schema in tool registry
- [ ] Agent calls it by name — no agent code changes needed
- [ ] Add unit test for the tool
```
