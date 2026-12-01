# MANDATORY: Code Structure Enforcement by Topology

## Priority: OVERRIDES all other code generation patterns

**This file is loaded AUTOMATICALLY when the platform extension is active. It forces the correct container layout based on the selected application topology, regardless of what the spec describes.**

All examples use **language-agnostic conventions**. Actual implementations may use any approved tech stack as defined in `tfo-standards/02-technical-architecture/stack/approved-tech-stack.md`.

---

## The Problem This Solves

A spec might describe a single feature ("build a leave balance service") — which sounds like one module. But in this platform, EVERY spec MUST produce code matching the selected topology's container layout. The AI MUST decompose functionality into the correct layers and enforce container boundaries.

---

## Topology Selection

The topology is determined during Requirements Analysis (Question 0 in the platform opt-in):

| Topology | Containers | When to use |
|----------|-----------|-------------|
| **A: AI/Agentic** | Agent + MCP + Tools + UI | AI-powered products with LLM orchestration |
| **B: Standard Web App** | Frontend UI + Backend API | Traditional web applications with CRUD operations |
| **C: Backend Service Only** | Backend API | Headless APIs, microservices, internal services |

---

## Topology A: AI/Agentic Product (3 Containers)

### Layer Decomposition

For ANY spec in this topology, the AI MUST decompose into:

1. **Agent layer** (`agent/`) — orchestration + LLM:
   - API entry point (HTTP server exposing agent endpoints)
   - Agent orchestration logic (task loop, planning, execution coordination)
   - LLM client calls (prompt templates, LLM provider abstraction)
   - Local tools (validators, formatters, parsers — pure functions, no I/O)
   - MCP client (calls to mcp-service for external operations)

2. **MCP + Tools layer** (`mcp/`) — external operations:
   - Any REST API integration (e.g., HCM API, ServiceNow API)
   - Any database/data access
   - Any file system operations
   - Any shell/command execution
   - Any external service calls
   - Each becomes a registered tool with name + input schema

3. **UI layer** (`ui/`) — user interface:
   - SPA pages for this feature (React or Angular)
   - Chat interface (if conversational agent)
   - Dashboard/status views
   - Form inputs for triggering the agent

### Mandatory UI Question (Topology A)

If the spec does NOT explicitly include a UI layer, the AI MUST ask:

```markdown
## Question: UI Layer for This Spec
This spec describes backend functionality. Every feature needs a user interface.
What UI should be generated for this spec?

A) Chat interface — conversational UI where user talks to the agent
B) Dashboard — status/results view showing agent output
C) Form + Results — user fills a form, agent processes, shows results
D) All of the above (chat + dashboard + form)
E) Other (describe the UI you need)

[Answer]:
```

### Folder Structure (Topology A)

```
src/
├── agent/                          ← Agent container
│   ├── entrypoint                  ← HTTP server (API routes)
│   ├── orchestrator/               ← Agent logic (planning, task loop)
│   ├── llm/                        ← LLM client, prompt templates
│   ├── tools/                      ← Local tools (pure functions, no I/O)
│   ├── mcp_client/                 ← HTTP client to mcp-service
│   ├── models/                     ← Data models / schemas
│   ├── config                      ← Environment config loader
│   ├── tests/                      ← Unit tests for agent logic
│   └── Dockerfile                  ← Agent container image
│
├── mcp/                            ← MCP + Tools container
│   ├── entrypoint                  ← MCP server entry point
│   ├── tools/                      ← Tool implementations
│   │   ├── registry                ← Tool registration (name + schema)
│   │   ├── {api_name}_tool         ← External API integration tool
│   │   ├── data_tool               ← Database/data access tool
│   │   └── file_tool               ← File operations tool
│   ├── config                      ← Environment config loader
│   ├── tests/                      ← Unit tests for tools
│   └── Dockerfile                  ← MCP container image
│
└── ui/                             ← UI container
    ├── src/                        ← SPA source (React or Angular)
    │   ├── pages/                  ← Routed views / pages
    │   ├── components/             ← Reusable UI components
    │   ├── services/               ← HTTP client to agent-service
    │   └── config                  ← Runtime config (API URL)
    ├── tests/                      ← UI unit/integration tests
    └── Dockerfile                  ← UI container image (multi-stage: build → serve)
```

### Mapping Rules (Topology A)

| If the spec has... | It goes in... | Why |
|---|---|---|
| Agent logic, task loop, planning | `agent/orchestrator/` | Orchestration belongs in agent |
| LLM calls, prompt templates | `agent/llm/` | LLM access is the agent's job |
| Data models / schemas | `agent/models/` | Shared data definitions |
| REST API calls to external systems | `mcp/tools/{api_name}_tool` | External I/O = MCP tool |
| Database queries | `mcp/tools/data_tool` | Database access = MCP tool |
| File operations | `mcp/tools/file_tool` | File I/O = MCP tool |
| User interface | `ui/src/pages/` | All UI in the UI container |
| API endpoints (for UI consumption) | `agent/entrypoint` | Agent exposes API for UI |

### Boundary Violations (BLOCKING — Topology A)

- ❌ Agent container calling external APIs directly (must go through MCP)
- ❌ Agent container writing files directly (must go through MCP)
- ❌ UI container calling MCP directly (must go through Agent)
- ❌ MCP container making LLM calls (LLM access is only in Agent)
- ❌ UI container containing business logic (only calls agent API)

---

## Topology B: Standard Web Application (2 Containers)

### Layer Decomposition

For ANY spec in this topology, the AI MUST decompose into:

1. **Backend API layer** (`backend/`) — business logic + data access:
   - API entry point (HTTP server exposing REST/GraphQL endpoints)
   - Controller/handler layer (request handling, validation, response formatting)
   - Service layer (business logic, orchestration, domain rules)
   - Repository/data access layer (database queries, ORM)
   - Integration/adapter layer (external API calls)
   - Models / entities / DTOs

2. **UI layer** (`ui/`) — user interface:
   - SPA pages (React or Angular)
   - Forms, dashboards, data tables
   - HTTP client to backend API

### Folder Structure (Topology B)

```
src/
├── backend/                        ← Backend API container
│   ├── entrypoint                  ← HTTP server (API routes)
│   ├── controllers/                ← Request handlers / route controllers
│   ├── services/                   ← Business logic / domain services
│   ├── repositories/               ← Data access layer (DB queries)
│   ├── integrations/               ← External API adapters
│   ├── models/                     ← Entities, DTOs, schemas
│   ├── middleware/                 ← Auth, logging, error handling middleware
│   ├── config                      ← Environment config loader
│   ├── migrations/                 ← Database migration scripts
│   ├── tests/                      ← Unit + integration tests
│   └── Dockerfile                  ← Backend container image
│
└── ui/                             ← UI container
    ├── src/                        ← SPA source (React or Angular)
    │   ├── pages/                  ← Routed views / pages
    │   ├── components/             ← Reusable UI components
    │   ├── services/               ← HTTP client to backend API
    │   └── config                  ← Runtime config (API URL)
    ├── tests/                      ← UI unit/integration tests
    └── Dockerfile                  ← UI container image (multi-stage: build → serve)
```

### Mapping Rules (Topology B)

| If the spec has... | It goes in... | Why |
|---|---|---|
| API endpoints | `backend/controllers/` | Request handling layer |
| Business rules, validation logic | `backend/services/` | Domain logic layer |
| Database queries, CRUD | `backend/repositories/` | Data access layer |
| External API calls | `backend/integrations/` | Adapter pattern for external deps |
| Data models, entities | `backend/models/` | Shared data definitions |
| Schema changes | `backend/migrations/` | Versioned migration scripts |
| User interface | `ui/src/pages/` | All UI in the UI container |

### Boundary Violations (BLOCKING — Topology B)

- ❌ Backend serving static frontend assets (UI container handles that)
- ❌ UI container querying the database directly (must go through backend API)
- ❌ UI container containing business logic (only calls backend API)
- ❌ Controller layer containing database queries (must go through service → repository)
- ❌ Hardcoded database connection strings (must use environment variables)

---

## Topology C: Backend Service Only (1 Container)

### Layer Decomposition

For ANY spec in this topology, the AI MUST decompose into a **single layered container**:

1. **Backend API** (`backend/`) — the entire service:
   - API entry point (HTTP server exposing REST/GraphQL endpoints)
   - Controller/handler layer
   - Service layer (business logic)
   - Repository/data access layer
   - Integration/adapter layer (external API calls)
   - Models / entities / DTOs

There is NO UI container. This service is consumed by other services or external clients via API Gateway/Ingress.

### Folder Structure (Topology C)

```
src/
└── backend/                        ← Single backend API container
    ├── entrypoint                  ← HTTP server (API routes)
    ├── controllers/                ← Request handlers / route controllers
    ├── services/                   ← Business logic / domain services
    ├── repositories/               ← Data access layer (DB queries)
    ├── integrations/               ← External API adapters
    ├── models/                     ← Entities, DTOs, schemas
    ├── middleware/                 ← Auth, logging, error handling middleware
    ├── config                      ← Environment config loader
    ├── migrations/                 ← Database migration scripts
    ├── tests/                      ← Unit + integration tests
    └── Dockerfile                  ← Backend container image
```

### Mapping Rules (Topology C)

Same as Topology B's backend layer — the difference is there's no UI container.

| If the spec has... | It goes in... | Why |
|---|---|---|
| API endpoints | `backend/controllers/` | Request handling layer |
| Business rules, validation logic | `backend/services/` | Domain logic layer |
| Database queries, CRUD | `backend/repositories/` | Data access layer |
| External API calls | `backend/integrations/` | Adapter pattern for external deps |
| Data models, entities | `backend/models/` | Shared data definitions |
| Schema changes | `backend/migrations/` | Versioned migration scripts |

### Boundary Violations (BLOCKING — Topology C)

- ❌ Serving static frontend assets (this is a headless API — no UI)
- ❌ Controller layer containing database queries (must go through service → repository)
- ❌ Hardcoded database connection strings or external API URLs (must use environment variables)
- ❌ Business logic in the controller layer (controllers only handle request/response — delegate to services)

---

## Enforcement at Code Gen Stage

### During Code Generation Part 1 (Planning), the AI MUST:

1. Identify the active topology from `aidlc-state.md`
2. Present the layer decomposition to the user (which code goes in which container/layer)
3. For Topology A: Ask the UI question if the spec doesn't specify UI
4. Get approval before generating

### During Code Generation Part 2 (Generation), the AI MUST:

1. Generate code following the topology's folder structure
2. Generate a Dockerfile per container
3. Generate docker-compose.yml for local development (if multi-container)
4. **Validate boundary rules** — any violation is a BLOCKING finding

### Docker Compose (Multi-Container Topologies)

For Topology A or B, generate a docker-compose.yml for local development:

```yaml
# docker-compose.yml (Topology B example)
version: "3.8"
services:
  backend:
    build:
      context: .
      dockerfile: src/backend/Dockerfile
    ports: ["8080:8080"]
    environment:
      DATABASE_URL: postgresql://user:pass@db:5432/appdb
      LOG_LEVEL: debug
    depends_on: [db]

  ui:
    build:
      context: .
      dockerfile: src/ui/Dockerfile
    ports: ["80:80"]
    environment:
      BACKEND_API_URL: http://backend:8080
    depends_on: [backend]

  db:
    image: postgres:latest
    ports: ["5432:5432"]
    environment:
      POSTGRES_DB: appdb
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

For Topology C, include only the backend + db services.

---

## Summary: Enforcement Rules

| Rule | Description | Applies to |
|---|---|---|
| **STRUCT-01** | Code MUST be decomposed into layers matching the selected topology | All topologies |
| **STRUCT-02** | Each container MUST have its own Dockerfile | All topologies |
| **STRUCT-03** | No boundary violations between containers/layers | All topologies |
| **STRUCT-04** | External I/O in AI/Agentic topology MUST go through MCP tools | Topology A only |
| **STRUCT-05** | UI MUST NOT contain business logic — only calls API | Topology A, B |
| **STRUCT-06** | Controllers MUST NOT contain database queries — delegate to service → repository | Topology B, C |
| **STRUCT-07** | All configuration (DB URLs, API endpoints) MUST come from environment variables | All topologies |
| **STRUCT-08** | Multi-container setups MUST include docker-compose.yml for local development | Topology A, B |
| **STRUCT-09** | Data access methods SHOULD be asynchronous; bulk writes SHOULD use explicit transactions | Topology B, C |
| **STRUCT-10** | Pipeline definition (e.g., `azure-pipelines.yml`) MUST be committed alongside application code in the repository | All topologies |
