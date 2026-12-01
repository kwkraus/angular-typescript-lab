# How Platform Extension Works — Walkthrough with Example

## Overview

This document explains how the 3-layer architecture rules integrate into the AI-DLC workflow with a concrete example, based on the three-container platform architecture.

The examples in this document use **language-agnostic pseudocode** to illustrate patterns. Actual implementations may use any approved tech stack as defined in `tfo-standards/02-technical-architecture/stack/approved-tech-stack.md`.

---

## The Three Layers

```
┌─────────────────────────────────────────────────────────────┐
│ Layer 1: Architectural Best Practices (ARCH-01 to ARCH-16)  │
│ resilience, observability, testing, auth abstraction, SOLID,    │
│ loose coupling, high cohesion, defense in depth                 │
│ Location: extensions/architecture/best-practices/               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ Layer 2: Platform Cluster Architecture (PLATFORM-01 to PLATFORM-11) │
│ Shared contract — container isolation, configurable             │
│ endpoints, NetworkPolicies, service contracts, observability    │
│ Location: extensions/platform/cluster-architecture.md           │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ Layer 3: Container-Specific Config (one per container)          │
│ What THIS container exposes, depends on, and is constrained     │
│ by within the cluster                                           │
│ Location: extensions/platform/pod-configs/pod-{name}.md         │
└─────────────────────────────────────────────────────────────────┘
```


## Three-Container Architecture

| Container | Service Name | Port | Responsibility |
|-----------|-------------|------|---------------|
| Agent | `agent-service` | 8000 | Orchestration logic, LLM calls, spec-driven dev loop |
| MCP + Tools | `mcp-service` | 3000 | All MCP servers + tool integrations (file ops, git, build tools) |
| UI | `ui-service` | 80 | Static frontend (SPA), calls agent API as backend |

### Communication Flow
```
User (browser)
      │
      ▼
┌─────────────────┐
│  ui-service     │  ← LoadBalancer / Ingress (external access)
│  (port 80)      │
└────────┬────────┘
         │ http://agent-service:8000
         ▼
┌─────────────────┐
│  agent-service  │  ← ClusterIP (internal only)
│  (port 8000)    │
└────────┬────────┘
         │ http://mcp-service:3000
         ▼
┌─────────────────┐
│  mcp-service    │  ← ClusterIP (internal only)
│  (port 3000)    │
└─────────────────┘
         │
         ▼
   Secret Manager / External APIs
```

---

## Example: Agent Container — Building a New Spec Execution Feature

### Scenario
The Agent team wants to build a new "spec-driven code generation" feature where the agent reads a spec, breaks it into tasks, calls MCP tools to execute file operations, and returns results to the UI.

---

### Step 1: Workspace Detection

The team starts the AI-DLC workflow in their `agent/` workspace.

**Auto-detection**: The AI finds a container definition (Dockerfile) and environment variables referencing `MCP_ENDPOINT`.

**Output in aidlc-state.md**:
```markdown
## Container Context
**Target Container**: agent
**Service Name**: agent-service
**Pod Config**: extensions/platform/pod-configs/pod-agent.md
**Dependencies**: mcp-service
**Exposed Endpoints**: POST /api/v1/execute, GET /api/v1/status/{taskId}, POST /api/v1/specs/run
**Port**: 8000
```

---

### Step 2: Requirements Analysis

The AI asks the standard requirements questions PLUS the container confirmation:

```markdown
## Question: Target Container
I detected this workspace targets the **agent** container. Is that correct?

A) Yes — this is the Agent container
B) No — this targets a different container (please specify)

[Answer]: A
```

The AI then loads `pod-configs/pod-agent.md` and uses it as context.

---

### Step 3: Application Design

The AI designs the spec execution feature. At stage completion, it verifies:

**Layer 1 (Architecture) Compliance**:
| Rule | Status | Notes |
|------|--------|-------|
| ARCH-01 | ✓ Compliant | Spec parser, task dispatcher, and LLM caller are separate modules |
| ARCH-02 | ✓ Compliant | MCP client injected via DI, no circular deps |
| ARCH-05 | ✓ Compliant | Circuit breaker + timeout on MCP calls |
| ARCH-06 | ✓ Compliant | Structured logging, correlation ID propagated |
| ARCH-12 | ✓ Compliant | Components interact through abstractions, not direct implementations |
| ARCH-14 | ✓ Compliant | SOLID principles followed — single responsibility per module |

**Layer 2 (Platform) Compliance**:
| Rule | Status | Notes |
|------|--------|-------|
| PLATFORM-01 | ✓ | Agent only does orchestration + LLM — no direct external API calls |
| PLATFORM-02 | ✓ | MCP endpoint read from `MCP_ENDPOINT` env var |
| PLATFORM-04 | ✓ | New endpoint `POST /api/v1/specs/run` documented |

**Layer 3 (Container) Compliance**:
| Check | Status | Notes |
|-------|--------|-------|
| No direct file ops | ✓ | All file operations go through MCP |
| No direct git ops | ✓ | Git operations go through MCP tools |
| Calls MCP only | ✓ | Uses `MCP_ENDPOINT` env var |

---

### Step 4: Code Generation

The AI generates code. During review, it catches:

**❌ BLOCKING FINDING — Direct file system access violates PLATFORM-01**:
```
// PSEUDOCODE — BAD: agent directly writing files
file = open("/workspace/output.py", write_mode)
file.write(generated_code)
file.close()
```

**✓ CORRECTED — Delegate file operations to MCP**:
```
// PSEUDOCODE — GOOD: agent calls MCP tool for file operations
mcp_endpoint = read_env_var("MCP_ENDPOINT")
response = http_post(
    url: "{mcp_endpoint}/api/v1/tools/invoke",
    body: { tool: "write_file", params: { path: "/workspace/output.py", content: generated_code } }
)
```

Also catches:

**❌ BLOCKING FINDING — Hardcoded URL violates PLATFORM-02**:
```
// PSEUDOCODE — BAD: hardcoded service URL
response = http_post("http://mcp-service:3000/api/v1/tools/invoke", ...)
```

**✓ CORRECTED — Configurable endpoint from environment variable**:
```
// PSEUDOCODE — GOOD: endpoint from env var
mcp_endpoint = read_env_var("MCP_ENDPOINT")
response = http_post("{mcp_endpoint}/api/v1/tools/invoke", ...)
```

---

### Step 5: Infrastructure Design

The AI generates Kubernetes manifests matching the three-container architecture:

```yaml
# agent-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: agent
spec:
  replicas: 2
  selector:
    matchLabels: {app: agent}
  template:
    metadata:
      labels: {app: agent}
    spec:
      containers:
      - name: agent
        image: <registry>/agent:latest
        ports: [{containerPort: 8000}]
        env:
        - name: MCP_ENDPOINT
          value: "http://mcp-service:3000"
        resources:
          requests: {cpu: 500m, memory: 1Gi}
          limits: {cpu: 2000m, memory: 2Gi}
        livenessProbe:
          httpGet: {path: /health, port: 8000}
          periodSeconds: 30
        readinessProbe:
          httpGet: {path: /health/ready, port: 8000}
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata: {name: agent-service}
spec:
  selector: {app: agent}
  ports: [{port: 8000, targetPort: 8000}]
```

---

## How Container Selection Flows Through the Workflow

```
┌────────────────────────┐
│ Workspace Detection    │
│ - Auto-detect container│
│   OR ask during Req    │◄─── Checks Dockerfile, env vars
└────────────┬───────────┘
             │
             ▼
┌────────────────────────┐
│ Requirements Analysis  │
│ - Confirm container    │
│ - Load pod config      │◄─── Loads pod-configs/pod-{name}.md
│ - Standard questions   │
└────────────┬───────────┘
             │
             ▼
┌────────────────────────┐
│ Application Design     │
│ - Design within        │
│   container boundaries │◄─── Pod config: what can I call? what do I expose?
│ - Verify compliance    │
└────────────┬───────────┘
             │
             ▼
┌────────────────────────┐
│ Code Generation        │
│ - Generate code        │
│ - Validate:            │
│   • No hardcoded URLs  │◄─── PLATFORM-02
│   • Container boundary │◄─── PLATFORM-01
│   • Env var injection  │◄─── Pod config constraints
└────────────┬───────────┘
             │
             ▼
┌────────────────────────┐
│ Infrastructure Design  │
│ - Generate k8s manifest│
│ - Validate:            │
│   • NetworkPolicies    │◄─── PLATFORM-03
│   • Env vars correct   │◄─── PLATFORM-02
│   • Health probes      │◄─── PLATFORM-04
│   • Resource sizing    │◄─── Pod config
└────────────────────────┘
```

---

## Cross-Container Communication Example

**Agent** needs to invoke a tool via **MCP**.

### What the Agent writes in code (language-agnostic pattern):

```
// MCP Client — any language implementing this pattern

class MCPClient:
    constructor():
        // PLATFORM-02: endpoint from env var, not hardcoded
        this.base_url = read_env_var("MCP_ENDPOINT")

    async function invoke_tool(tool_name: string, params: object) -> object:
        // ARCH-05: explicit timeout configured
        response = await http_post(
            url: "{this.base_url}/api/v1/tools/invoke",
            body: { tool: tool_name, params: params },
            headers: { "X-Correlation-ID": get_correlation_id() },
            timeout: 60_seconds
        )
        return response.body

    async function list_tools() -> list:
        response = await http_get(
            url: "{this.base_url}/api/v1/tools/list",
            timeout: 10_seconds
        )
        return response.body
```

### What gets deployed:

```yaml
# Agent deployment — env var injection
env:
  - name: MCP_ENDPOINT
    value: "http://mcp-service:3000"

# Dev environment (same cluster)
# MCP_ENDPOINT: "http://mcp-service:3000"

# Staging (different endpoint)
# MCP_ENDPOINT: "https://mcp.staging.internal.company.com"

# Production
# MCP_ENDPOINT: "https://mcp.prod.internal.company.com"
```

---

## Splitting MCP Later

Start consolidated (all MCP servers in one container). Split when:
- One tool's dependencies conflict with another's
- One tool needs dramatically different scaling
- Container image becomes too large

When splitting, each MCP server becomes its own Deployment + Service:
```
mcp-service:3000       → mcp-tools-service:3000 (file ops, git)
                       → mcp-docs-service:8003 (documentation)
                       → mcp-sql-service:8004 (database)
```

The agent would then have multiple env vars instead of one:
```yaml
env:
  - name: MCP_TOOLS_ENDPOINT
    value: "http://mcp-tools-service:3000"
  - name: MCP_DOCS_ENDPOINT
    value: "http://mcp-docs-service:8003"
```

---

## Example B: Standard Web Application — Building a CRUD Feature

This section demonstrates how the same PLATFORM rules apply when building a standard web application (UI + Backend API) without AI/agentic components.

### Scenario
A team is building an employee directory feature: a React (Vite) frontend that calls a Backend API to list, search, create, and update employee records stored in PostgreSQL.

---

### Step 1: Topology Selection

The team answers the opt-in questions:
- **Application Topology**: B (Standard Web Application)
- **Target Container**: B (Backend API)

**Output in aidlc-state.md**:
```markdown
## Application Topology
**Type**: Standard Web Application
**Container Count**: 2

## Container Context
**Target Container**: backend-api
**Service Name**: backend-api-service
**Pod Config**: extensions/platform/pod-configs/pod-backend-api.md
**Dependencies**: PostgreSQL (managed DBaaS)
**Exposed Endpoints**: GET /api/v1/employees, POST /api/v1/employees, PUT /api/v1/employees/{id}
**Port**: 8080
```

---

### Step 2: Application Design

The AI designs the employee directory API. At stage completion, it verifies:

**Layer 1 (Architecture) Compliance**:
| Rule | Status | Notes |
|------|--------|-------|
| ARCH-01 | ✓ Compliant | Controller, service, and repository layers are separated |
| ARCH-02 | ✓ Compliant | Repository injected into service via DI — no circular deps |
| ARCH-05 | ✓ Compliant | Timeout on database calls; circuit breaker on external HR system |
| ARCH-12 | ✓ Compliant | Service layer depends on repository interface, not implementation |
| ARCH-14 | ✓ Compliant | Single responsibility per class; interface segregation followed |

**Layer 2 (Platform) Compliance**:
| Rule | Status | Notes |
|------|--------|-------|
| PLATFORM-01 | ✓ | Backend API handles business logic + data access only — no frontend serving |
| PLATFORM-02 | ✓ | Database URL from env var `DATABASE_URL`; no hardcoded connection strings |
| PLATFORM-04 | ✓ | Endpoints documented via OpenAPI v3; health checks defined |

**Layer 3 (Container) Compliance**:
| Check | Status | Notes |
|-------|--------|-------|
| No frontend assets served | ✓ | Static files are in the UI container |
| Database access via env var | ✓ | `DATABASE_URL` injected at runtime |
| No LLM/agent logic | ✓ | Not an AI product — pure CRUD |

---

### Step 3: Code Generation

The AI generates code. During review, it catches:

**❌ BLOCKING FINDING — Hardcoded database connection string violates PLATFORM-02**:
```
// PSEUDOCODE — BAD: hardcoded DB connection
db_connection = connect("postgresql://user:pass@db-host:5432/employees")
```

**✓ CORRECTED — Database URL from environment variable**:
```
// PSEUDOCODE — GOOD: connection string from env var
db_url = read_env_var("DATABASE_URL")
db_connection = connect(db_url)
```

**❌ BLOCKING FINDING — Backend serving static HTML violates PLATFORM-01**:
```
// PSEUDOCODE — BAD: backend serving frontend assets
router.get("/", serve_static_file("index.html"))
```

**✓ CORRECTED — Frontend is a separate container**:
```
// PSEUDOCODE — GOOD: backend only exposes API endpoints
router.get("/api/v1/employees", handler: list_employees)
router.post("/api/v1/employees", handler: create_employee)
```

---

### Step 4: Infrastructure Design

The AI generates Kubernetes manifests for the 2-container topology:

```yaml
# backend-api-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend-api
spec:
  replicas: 2
  selector:
    matchLabels: {app: backend-api}
  template:
    metadata:
      labels: {app: backend-api}
    spec:
      containers:
      - name: backend-api
        image: <registry>/backend-api:latest
        ports: [{containerPort: 8080}]
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: backend-secrets
              key: database-url
        - name: LOG_LEVEL
          value: "info"
        resources:
          requests: {cpu: 250m, memory: 512Mi}
          limits: {cpu: 1000m, memory: 1Gi}
        livenessProbe:
          httpGet: {path: /health, port: 8080}
          periodSeconds: 30
        readinessProbe:
          httpGet: {path: /health/ready, port: 8080}
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata: {name: backend-api-service}
spec:
  selector: {app: backend-api}
  ports: [{port: 8080, targetPort: 8080}]
```

### Communication Pattern (Standard Web App):
```
User (browser)
      │
      ▼
┌─────────────────┐
│  ui-service     │  ← Ingress (external, serves React SPA)
│  (port 80)      │
└────────┬────────┘
         │ http://backend-api-service:8080
         ▼
┌─────────────────────┐
│ backend-api-service │  ← ClusterIP (internal only)
│ (port 8080)         │
└────────┬────────────┘
         │
         ▼
   PostgreSQL (managed DBaaS)
```

---

## Cross-Container Communication Example (Standard Web App)

**Frontend UI** needs to call the **Backend API** to fetch employees.

### What the Backend API exposes:

```
// Backend API — any language implementing this pattern

class EmployeeController:
    constructor(employee_service):
        this.service = employee_service  // ARCH-02: dependency injection

    function list_employees(request) -> response:
        // PLATFORM-05: propagate correlation ID
        correlation_id = request.headers["X-Correlation-ID"]
        log.info("Listing employees", correlation_id: correlation_id)

        // Business logic via service layer (ARCH-01: separation of concerns)
        employees = this.service.get_all(
            page: request.query.page,
            size: request.query.size
        )

        return response(status: 200, body: employees)
```

### What the UI calls:

```
// Frontend — any framework (React/Angular)

async function fetchEmployees(page, size):
    api_url = read_config("BACKEND_API_URL")  // PLATFORM-02: from runtime config
    response = await http_get(
        url: "{api_url}/api/v1/employees?page={page}&size={size}",
        headers: {
            "Authorization": "Bearer {access_token}",
            "X-Correlation-ID": generate_correlation_id()
        }
    )
    return response.body
```

### What gets deployed:

```yaml
# UI container — env var for backend API
env:
  - name: BACKEND_API_URL
    value: "http://backend-api-service:8080"

# Backend API container — env var for database
env:
  - name: DATABASE_URL
    valueFrom:
      secretKeyRef:
        name: backend-secrets
        key: database-url
```

---

## Example C: Backend Service Only — Building an Internal Notification API

This section demonstrates how the PLATFORM rules apply when building a headless backend service with no UI — consumed by other internal services or external clients via an API Gateway.

### Scenario
A team is building a notification service: other internal services call it to send emails and SMS notifications. It stores notification history in PostgreSQL and calls external email/SMS provider APIs.

---

### Step 1: Topology Selection

The team answers the opt-in questions:
- **Application Topology**: C (Backend Service Only)
- No container selection needed — there's only one container.

**Output in aidlc-state.md**:
```markdown
## Application Topology
**Type**: Backend Service Only
**Container Count**: 1

## Container Context
**Target Container**: backend-api
**Service Name**: notification-service
**Pod Config**: extensions/platform/pod-configs/pod-backend-api.md
**Dependencies**: PostgreSQL (managed DBaaS), External Email API, External SMS API
**Exposed Endpoints**: POST /api/v1/notifications/send, GET /api/v1/notifications/{id}, GET /api/v1/notifications/history
**Port**: 8080
```

---

### Step 2: Application Design

The AI designs the notification service. At stage completion, it verifies:

**Layer 1 (Architecture) Compliance**:
| Rule | Status | Notes |
|------|--------|-------|
| ARCH-01 | ✓ Compliant | Controller, service, repository, and adapter layers separated |
| ARCH-02 | ✓ Compliant | Email/SMS adapters injected via DI — swappable without code changes |
| ARCH-05 | ✓ Compliant | Circuit breaker on external email/SMS API calls; retries with backoff |
| ARCH-12 | ✓ Compliant | External providers accessed via adapter interface, not directly |
| ARCH-15 | ✓ Compliant | Auth validated at API layer; network restricted via Ingress/API Gateway |

**Layer 2 (Platform) Compliance**:
| Rule | Status | Notes |
|------|--------|-------|
| PLATFORM-01 | ✓ | Backend handles notification logic only — no UI, no unrelated domains |
| PLATFORM-02 | ✓ | DATABASE_URL, EMAIL_API_ENDPOINT, SMS_API_ENDPOINT all from env vars |
| PLATFORM-04 | ✓ | Health checks defined; OpenAPI v3 contract published for consumers |
| PLATFORM-05 | ✓ | Structured JSON logs; correlation ID accepted from incoming requests |

**Layer 3 (Container) Compliance**:
| Check | Status | Notes |
|-------|--------|-------|
| No frontend assets | ✓ | Headless API only |
| All external URLs from env vars | ✓ | Email/SMS provider URLs configurable |
| Auth on all endpoints | ✓ | Service-to-service auth via client credentials |

---

### Step 3: Code Generation

The AI generates code. During review, it catches:

**❌ BLOCKING FINDING — Hardcoded external API URL violates PLATFORM-02**:
```
// PSEUDOCODE — BAD: hardcoded email provider URL
response = http_post("https://api.sendgrid.com/v3/mail/send", ...)
```

**✓ CORRECTED — External URL from environment variable**:
```
// PSEUDOCODE — GOOD: email provider URL from env var
email_endpoint = read_env_var("EMAIL_API_ENDPOINT")
response = http_post("{email_endpoint}/v3/mail/send", ...)
```

**❌ BLOCKING FINDING — No timeout on external call violates ARCH-05**:
```
// PSEUDOCODE — BAD: no timeout, no circuit breaker
response = http_post(email_endpoint, body: notification_payload)
```

**✓ CORRECTED — Timeout + circuit breaker configured**:
```
// PSEUDOCODE — GOOD: resilience patterns applied
response = circuit_breaker.execute(
    action: http_post(
        url: email_endpoint,
        body: notification_payload,
        timeout: 10_seconds
    ),
    fallback: queue_for_retry(notification_payload)
)
```

---

### Step 4: Infrastructure Design

The AI generates Kubernetes manifests for the single-container topology:

```yaml
# notification-service-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: notification-service
spec:
  replicas: 2
  selector:
    matchLabels: {app: notification-service}
  template:
    metadata:
      labels: {app: notification-service}
    spec:
      containers:
      - name: notification-service
        image: <registry>/notification-service:latest
        ports: [{containerPort: 8080}]
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: notification-secrets
              key: database-url
        - name: EMAIL_API_ENDPOINT
          value: "https://api.sendgrid.com"
        - name: SMS_API_ENDPOINT
          value: "https://api.twilio.com"
        - name: EMAIL_API_KEY
          valueFrom:
            secretKeyRef:
              name: notification-secrets
              key: email-api-key
        resources:
          requests: {cpu: 250m, memory: 512Mi}
          limits: {cpu: 1000m, memory: 1Gi}
        livenessProbe:
          httpGet: {path: /health, port: 8080}
          periodSeconds: 30
        readinessProbe:
          httpGet: {path: /health/ready, port: 8080}
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata: {name: notification-service}
spec:
  selector: {app: notification-service}
  ports: [{port: 8080, targetPort: 8080}]
```

### Communication Pattern (Backend Service Only):
```
Other Internal Services / API Gateway
      │
      ▼ (authenticated, via ClusterIP or Ingress)
┌──────────────────────────┐
│  notification-service    │  ← ClusterIP (or Ingress if external consumers)
│  (port 8080)             │
└────────┬─────────────────┘
         │
         ├──▶ PostgreSQL (notification history)
         ├──▶ Email API (SendGrid/SES)
         └──▶ SMS API (Twilio/SNS)
```

---

## File Structure Summary

```
extensions/
├── architecture/
│   └── best-practices/
│       ├── architectural-best-practices.md         ← Layer 1 (All ARCH rules)
│       └── architectural-best-practices.opt-in.md  ← Enforcement level selection
│
└── platform/
    ├── cluster-architecture.md                     ← Layer 2 (PLATFORM-01 to PLATFORM-11)
    ├── HOW-IT-WORKS.md                             ← This file (examples)
    ├── DEPLOYMENT-AND-CICD-GUIDE.md                ← Docker, K8s, CI/CD standards
    ├── platform-cluster.opt-in.md                  ← Opt-in questions for project setup
    └── pod-configs/                                ← Layer 3 (one per container)
        ├── pod-agent.md                            ← Agent container config (AI/Agentic topology)
        ├── pod-mcp.md                              ← MCP + Tools container config (AI/Agentic topology)
        ├── pod-backend-api.md                      ← Backend API container config (Standard Web App topology)
        └── pod-ui.md                               ← UI container config (both topologies)
```

---

## FAQ

### Q: What if the agent needs a new tool?
Add it to the MCP container. The agent calls it through the same `MCP_ENDPOINT`. No changes to the agent's infrastructure.

### Q: What if MCP tools have conflicting dependencies?
Split the MCP container into multiple containers (one per MCP server). Update the agent's env vars to point to each service individually.

### Q: Can the UI call MCP directly?
No. UI → Agent → MCP. The agent is the orchestration layer that coordinates tool calls. The UI only talks to the agent's API.

### Q: Where do API keys live?
In a managed secrets vault (e.g., AWS Secrets Manager, Azure Key Vault, K8s Secrets via External Secrets Operator). The agent container reads them at runtime — never hardcoded, never in env vars in source control.

### Q: How does scaling work?
Each container scales independently:
- **Agent**: CPU/memory heavy (LLM calls) — HPA on CPU or custom metrics
- **MCP**: I/O bound — lighter scaling, mostly limited by external API rate limits
- **UI**: Minimal — web server serves static files, scales easily

### Q: Can I use a different tech stack for the Agent container?
Yes. The platform rules (PLATFORM-01 through PLATFORM-11) are language-agnostic. The agent can be implemented in Python, .NET, Java, Node.js, or any other approved stack — as long as it respects the container isolation boundaries, uses configurable endpoints via env vars, exposes health checks, and emits structured logs with correlation IDs.

### Q: My project is a standard web app (no AI). Do the same rules apply?
Yes. The PLATFORM rules are topology-agnostic — they enforce the same principles (container isolation, configurable endpoints, network policies, health checks, observability) regardless of whether you're building an AI product or a standard CRUD application. The difference is the container set: AI/Agentic uses Agent + MCP + UI; Standard Web App uses Backend API + UI.

### Q: Can the UI call the database directly?
No. UI → Backend API → Database. The backend API is the data access layer. The UI only talks to the backend API's endpoints. This ensures separation of concerns (ARCH-01) and network isolation (PLATFORM-03).

### Q: What if my backend needs to call another internal microservice?
Use the same PLATFORM-02 pattern: inject the other service's URL via an env var (e.g., `NOTIFICATION_SERVICE_ENDPOINT`). Apply ARCH-05 (circuit breaker + timeout) on all cross-service calls.
