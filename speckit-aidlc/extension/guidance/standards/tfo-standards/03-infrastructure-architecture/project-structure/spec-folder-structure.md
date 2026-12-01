---
{"aidlc_policy": {"activation": "mandatory", "dependencies": [], "id": "spec-folder-structure", "opt_in": "tfo-standards/03-infrastructure-architecture/project-structure/spec-folder-structure.opt-in.md", "phases": ["inception", "plan"], "triggers": ["workspace-or-policy-mandatory"]}}
---
# Spec-Based Folder Structure Extension

## Overview

Rules for organizing multi-spec projects where each spec gets its own isolated documentation and feature code, while shared reusable functionality lives in a `core/` folder.

The project structure adapts to the **active topology** (defined in `cluster-architecture.md`) while remaining technology-agnostic. Container names, runtimes, and ports are determined by the topology — the folder structure standard defines the *organizational pattern*, not the technology choices.

**Enforcement**: MANDATORY for all projects using the platform architecture.

---

## Supported Topologies (Project Structure Implications)

| Topology | Containers | Project Folders per Spec |
|----------|-----------|--------------------------|
| **A: AI/Agentic** | Agent + MCP + Tools + UI | `src/agent/`, `src/mcp/`, `src/ui/` |
| **B: Standard Web App** | Backend API + UI | `src/backend/`, `src/ui/` |
| **C: Backend Service Only** | Backend API | `src/backend/` |

The topology determines which `src/` subfolders exist. No additional container folders are created beyond what the topology requires.

---

## Rule SPECFOLDER-01: Project Root Layout

**Rule**: The project MUST follow this top-level structure, adapting the `src/` subfolders to the active topology:

### Universal Root (all topologies)

```
project-root/
├── core/                           ← Shared reusable functionality
│   └── {container}/                ← One per container in the topology
│
├── specs/                          ← Each spec in its own folder
│   └── {spec-name}/
│       ├── spec.md                 ← Native feature specification
│       ├── src/                    ← This spec's implementation
│       │   └── {container}/        ← One per container in the topology
│       ├── k8s/                    ← Kubernetes manifests for this spec
│       ├── cicd/                   ← CI/CD pipelines for this spec
│       │   ├── build/
│       │   └── deploy/
│       └── docker-compose.yml      ← Local dev for this spec
│
├── data/                           ← Shared data files (if applicable)
└── docker-compose.yml              ← Root compose — references spec compose files
```

### Topology A: AI/Agentic

```
project-root/
├── core/
│   ├── agent/                      ← Shared agent utilities (LLM client, middleware)
│   ├── mcp/                        ← Shared MCP utilities (protocol, shared tools)
│   └── ui/                         ← Shared UI components
│
├── specs/
│   └── {spec-name}/
│       ├── spec.md
│       ├── src/
│       │   ├── agent/              ← Orchestration, LLM, routing logic
│       │   │   └── Dockerfile
│       │   ├── mcp/                ← Deterministic tools, integrations
│       │   │   └── Dockerfile
│       │   └── ui/                 ← User-facing frontend
│       │       └── Dockerfile
│       ├── k8s/
│       ├── cicd/
│       └── docker-compose.yml
│
├── data/
└── docker-compose.yml
```

### Topology B: Standard Web App

```
project-root/
├── core/
│   ├── backend/                    ← Shared backend utilities (middleware, adapters)
│   └── ui/                         ← Shared UI components
│
├── specs/
│   └── {spec-name}/
│       ├── spec.md
│       ├── src/
│       │   ├── backend/            ← Business logic, data access, API endpoints
│       │   │   └── Dockerfile
│       │   └── ui/                 ← User-facing frontend
│       │       └── Dockerfile
│       ├── k8s/
│       ├── cicd/
│       └── docker-compose.yml
│
├── data/
└── docker-compose.yml
```

### Topology C: Backend Service Only

```
project-root/
├── core/
│   └── backend/                    ← Shared backend utilities (middleware, adapters)
│
├── specs/
│   └── {spec-name}/
│       ├── spec.md
│       ├── src/
│       │   └── backend/            ← Business logic, data access, API endpoints
│       │       └── Dockerfile
│       ├── k8s/
│       ├── cicd/
│       └── docker-compose.yml
│
├── data/
└── docker-compose.yml
```

**Verification**:
- `core/` exists at project root with subfolders matching the active topology's containers
- `specs/` exists at project root
- Each spec has its own folder under `specs/`
- Container subfolders match exactly what the topology requires — no more, no less
- There is NO root-level `src/` — each spec owns its own `src/`
- Each spec owns its own Dockerfiles (one per container, inside `src/{container}/`)

---

## Rule SPECFOLDER-02: Isolated Native Feature Artifacts

Each feature keeps its specification and applicable checklists in its own
native `specs/{feature}/` directory. Later planning and implementation artifacts
use Spec Kit's native feature locations. Workflow progress and approvals remain
in native run records; do not create a separate AIDLC state or audit tree.
Inception does not create implementation folders or technical plans.

### Internal Container Structure (technology-agnostic pattern)

Each `src/{container}/` folder organizes code by **architectural concern**, not by technology:

```
src/{container}/
├── Dockerfile                      ← Container build definition
├── entrypoint/                     ← Application bootstrap and wiring
├── domain/                         ← Business logic, entities, rules
├── routes/                         ← API endpoint definitions (if applicable)
├── services/                       ← Application services, use cases
├── adapters/                       ← External integrations (DB, APIs, queues)
├── middleware/                     ← Cross-cutting concerns (auth, logging, correlation)
├── config/                         ← Configuration loading
└── tests/                          ← Tests for this container
```

> **Note**: Not all subfolders are required for every container. Use only what applies.
> For example, a UI container may have `pages/`, `components/`, `services/` instead of `domain/`, `routes/`.
> The key principle is: **organize by concern, not by file type**.

**Verification**:
- Each feature has its own native `spec.md` and applicable checklists
- The native active feature and run records identify the work being reviewed
- Requirements and user scenarios live in that feature's specification
- Container folders under `src/` match the active topology

---

## Rule SPECFOLDER-03: Core Folder for Shared Functionality

**Rule**: Reusable functionality that spans multiple specs MUST live in `core/`. The `core/` folder mirrors the topology's container structure:

### Core Structure (topology-adaptive)

```
core/
└── {container}/                    ← One per container in the topology
    ├── middleware/                  ← Shared cross-cutting (correlation, logging, auth)
    ├── clients/                    ← Shared clients (HTTP, messaging, external APIs)
    ├── config/                     ← Shared config loaders, environment handling
    ├── utils/                      ← Shared utilities (formatters, validators, parsers)
    └── [domain-specific shared]    ← Shared domain utilities per container role
```

### Topology A Examples

```
core/
├── agent/
│   ├── clients/                    ← LLM client, MCP HTTP client
│   ├── middleware/                 ← Correlation ID, auth, retry
│   ├── config/                     ← Config loader
│   └── utils/                      ← Prompt templates, token counters
├── mcp/
│   ├── protocol/                   ← MCP protocol handling
│   ├── middleware/                 ← Logging, validation
│   └── tools/                      ← Shared deterministic tools (file ops, git, shell)
└── ui/
    ├── components/                 ← Reusable UI components
    ├── services/                   ← Shared API client
    └── config/                     ← Theme, layout, auth wrappers
```

### Topology B Examples

```
core/
├── backend/
│   ├── middleware/                 ← Auth, correlation, error handling
│   ├── clients/                   ← HTTP client, message bus client
│   ├── adapters/                  ← Shared DB adapter patterns, repository base classes
│   ├── config/                    ← Config loader, secrets management
│   └── utils/                     ← Validators, formatters, pagination helpers
└── ui/
    ├── components/                ← Reusable UI components
    ├── services/                  ← Shared API client
    └── config/                    ← Theme, layout, auth wrappers
```

### Topology C Examples

```
core/
└── backend/
    ├── middleware/                 ← Auth, correlation, error handling
    ├── clients/                   ← HTTP client, message bus client
    ├── adapters/                  ← Shared DB adapter patterns, repository base classes
    ├── config/                    ← Config loader, secrets management
    └── utils/                     ← Validators, formatters, pagination helpers
```

**Verification**:
- Core contains ONLY functionality used by 2+ specs
- Core modules have no spec-specific business logic
- Core is independently testable
- Core folder structure mirrors the topology's container roles
- Specs import from core (core NEVER imports from specs)

---

## Rule SPECFOLDER-04: Core-First Check Before Implementation

**Rule**: Before implementing any functionality for a spec, the AI MUST:

1. **Check `core/{container}/`** — Does this functionality already exist in core for this container role?
2. **If YES** — Import and use it from core (do not re-implement)
3. **If NO, but it's reusable** — Implement in `core/{container}/` and import into the spec
4. **If NO, and it's spec-specific** — Implement in `specs/{name}/src/{container}/`

```
Decision tree:
┌─────────────────────────────────┐
│ Need to implement functionality │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│ Does it exist in core/?         │
├─── YES ─── Import from core    │
├─── NO ──┐                      │
└──────────┘                      │
           │                      │
           ▼                      │
┌─────────────────────────────────┐
│ Would another spec need this?   │
├─── YES ─── Add to core/        │
├─── NO ──── Add to specs/{name}/│
└─────────────────────────────────┘
```

**Examples (Topology A)**:

| Functionality | Where it goes | Why |
|---|---|---|
| LLM client wrapper | `core/agent/clients/` | Every spec's agent uses LLM |
| MCP HTTP client | `core/agent/clients/` | Every agent calls MCP |
| File ops tool | `core/mcp/tools/` | Every MCP spec needs file ops |
| Correlation ID middleware | `core/agent/middleware/` | Every request needs it |
| Leave balance calculator | `specs/hr-agent/src/agent/domain/` | Only HR spec needs it |
| Ticket-specific prompts | `specs/helpdesk/src/agent/domain/` | Only helpdesk spec |

**Examples (Topology B)**:

| Functionality | Where it goes | Why |
|---|---|---|
| JWT validation middleware | `core/backend/middleware/` | Every spec's backend validates tokens |
| Pagination helper | `core/backend/utils/` | All APIs paginate |
| DB connection pool | `core/backend/adapters/` | All specs access the DB |
| Leave balance rules | `specs/hr-portal/src/backend/domain/` | Only HR spec |
| Invoice PDF generator | `specs/billing/src/backend/services/` | Only billing spec |

**Examples (Topology C)**:

| Functionality | Where it goes | Why |
|---|---|---|
| Rate limiting middleware | `core/backend/middleware/` | All API specs need throttling |
| Health check handler | `core/backend/routes/` | Every backend exposes /health |
| Custom ETL pipeline | `specs/data-sync/src/backend/services/` | Only data-sync spec |

**Verification**:
- Before writing new code, AI searches `core/` for existing implementations
- Duplicate functionality across specs is flagged as a violation
- AI suggests promoting spec code to core when it detects reuse potential
- `core/` NEVER imports from `specs/`

---

## Rule SPECFOLDER-05: Spec Registration

**Rule**: Each spec MUST be registered so the application knows how to wire it. The registration pattern depends on the topology and technology, but the principle is universal:

### Registration Principle

Each spec exposes its **routes/handlers/tools/pages** as importable modules. A thin wiring layer (per topology) composes all specs together.

### Topology A Example (Python Agent + Node MCP + React/Angular UI)

```python
# Spec agent registration — specs/{name}/src/agent/routes.py
from fastapi import APIRouter
router = APIRouter()
# ... spec-specific agent endpoints
```

```javascript
// Spec MCP registration — specs/{name}/src/mcp/tools/index.js
module.exports = [/* spec-specific tool definitions */];
```

### Topology B Example (Python Backend + Angular UI)

```python
# Spec backend registration — specs/{name}/src/backend/routes.py
from fastapi import APIRouter
router = APIRouter()
# ... spec-specific API endpoints
```

### Topology C Example (.NET Backend)

```csharp
// Spec backend registration — specs/{name}/src/backend/Routes/SpecRoutes.cs
public static class SpecRoutes
{
    public static void MapRoutes(IEndpointRouteBuilder app)
    {
        // ... spec-specific API endpoints
    }
}
```

### Wiring Layer (per spec, inside each container's entrypoint)

The entrypoint of each container imports from `core/` and wires spec-specific modules:

```
specs/{spec-name}/src/{container}/entrypoint/
└── main.{ext}        ← Imports core + spec modules, starts the server
```

**Verification**:
- Each spec's containers are self-contained and independently deployable
- Specs register their routes/tools/pages via importable modules
- Adding a new spec does NOT require modifying other specs
- The wiring layer lives inside the spec's own entrypoint (not in a shared root `src/`)
