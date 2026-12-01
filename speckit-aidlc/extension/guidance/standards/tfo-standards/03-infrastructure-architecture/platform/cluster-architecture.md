---
{"aidlc_policy": {"activation": "mandatory", "dependencies": [], "id": "platform-cluster", "opt_in": "tfo-standards/03-infrastructure-architecture/platform/platform-cluster.opt-in.md", "phases": ["inception", "plan"], "triggers": ["workspace-or-policy-mandatory"]}}
---
# Platform Cluster Architecture Rules

## Overview

These rules define the shared Kubernetes cluster contract that ALL containers (development teams) must follow. They ensure consistent container isolation, cross-container communication, and endpoint configuration across the platform.

**Enforcement**: MANDATORY — these rules are always enforced. The opt-in file (`platform-cluster.opt-in.md`) determines the topology, enforcement level, and container selection.

**Code Structure**: See `MANDATORY-CODE-STRUCTURE.md` — forces the correct container layout based on the selected topology during code generation.

**Scope**: Applies to all containers deploying to the shared Kubernetes cluster, regardless of topology.

**Approved Tech Stack**: See `tfo-standards/02-technical-architecture/stack/approved-tech-stack.md` for the list of accepted technologies per container role.

---

## Supported Topologies

| Topology | Containers | Description |
|----------|-----------|-------------|
| **A: AI/Agentic** | Agent + MCP + Tools + UI | AI-powered products with LLM orchestration |
| **B: Standard Web App** | Backend API + UI | Traditional web applications with CRUD operations |
| **C: Backend Service Only** | Backend API | Headless APIs, microservices, internal services |

The topology is selected during Requirements Analysis (see `platform-cluster.opt-in.md`, Question 0).

---

## Architecture Diagrams

### Topology A: AI/Agentic (3 Containers)

```
┌──────────────────────────────────────────────────────────────────────┐
│                         KUBERNETES CLUSTER                            │
│                                                                      │
│  ┌───────────────────┐  ┌───────────────────┐  ┌─────────────────┐  │
│  │ Agent Container   │  │ MCP + Tools       │  │ UI Container    │  │
│  │                   │  │ Container         │  │                 │  │
│  │ • Orchestration   │  │ • All MCP servers │  │ • Static SPA    │  │
│  │ • LLM calls       │  │ • Tool integs     │  │ • Web server    │  │
│  │ • Spec-driven     │  │ • File ops, git,  │  │ • Calls agent   │  │
│  │   dev loop        │  │   build tools     │  │   API           │  │
│  │                   │  │                   │  │                 │  │
│  │ Port: 8000        │  │ Port: 3000        │  │ Port: 80        │  │
│  └───────────────────┘  └───────────────────┘  └─────────────────┘  │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

### Topology B: Standard Web App (2 Containers)

```
┌──────────────────────────────────────────────────────────────────────┐
│                         KUBERNETES CLUSTER                            │
│                                                                      │
│  ┌───────────────────────────┐  ┌─────────────────────────────────┐  │
│  │ Backend API Container     │  │ UI Container                    │  │
│  │                           │  │                                 │  │
│  │ • Business logic          │  │ • Static SPA                    │  │
│  │ • Data access (DB)        │  │ • Web server                    │  │
│  │ • External integrations   │  │ • Calls backend API             │  │
│  │ • Authentication/authz    │  │                                 │  │
│  │                           │  │                                 │  │
│  │ Port: 8080                │  │ Port: 80                        │  │
│  └───────────────────────────┘  └─────────────────────────────────┘  │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

### Topology C: Backend Service Only (1 Container)

```
┌──────────────────────────────────────────────────────────────────────┐
│                         KUBERNETES CLUSTER                            │
│                                                                      │
│  ┌───────────────────────────┐                                       │
│  │ Backend API Container     │                                       │
│  │                           │                                       │
│  │ • Business logic          │  ──▶ Database (managed DBaaS)         │
│  │ • Data access (DB)        │  ──▶ External APIs (via adapters)     │
│  │ • External integrations   │                                       │
│  │ • Authentication/authz    │                                       │
│  │                           │                                       │
│  │ Port: 8080                │                                       │
│  └───────────────────────────┘                                       │
│         ▲                                                            │
│         │ Ingress / API Gateway                                      │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Communication Flows

### Topology A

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

### Topology B

```
User (browser)
      │
      ▼
┌─────────────────┐
│  ui-service     │  ← LoadBalancer / Ingress (external access)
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
   Database (managed DBaaS)
   External APIs (via adapter layer)
```

### Topology C

```
External Clients / Other Internal Services
      │
      ▼ (via Ingress / API Gateway)
┌─────────────────────┐
│ backend-api-service │  ← Ingress or ClusterIP
│ (port 8080)         │
└────────┬────────────┘
         │
         ▼
   Database (managed DBaaS)
   External APIs (via adapter layer)
```

---

## Rule PLATFORM-01: Container Isolation

**Rule**: Each container MUST be responsible for its designated domain only. The specific responsibilities depend on the active topology:

### Topology A (AI/Agentic)
- **Agent container**: Orchestration logic, LLM calls, spec-driven development loop ONLY
- **MCP + Tools container**: All MCP servers and tool integrations ONLY
- **UI container**: Static frontend serving ONLY
- Agent MUST NOT directly access external APIs — go through MCP
- UI MUST NOT call MCP directly — go through Agent
- No container deploys resources that belong to another container's domain

### Topology B (Standard Web App)
- **Backend API container**: Business logic, data access, API endpoints, external integrations ONLY
- **UI container**: Static frontend serving ONLY
- UI MUST NOT access the database directly — go through Backend API
- Backend API MUST NOT serve static frontend assets — that belongs to the UI container
- No container deploys resources that belong to another container's domain

### Topology C (Backend Service Only)
- **Backend API container**: Business logic, data access, API endpoints, external integrations
- No frontend serving — this is a headless API
- External consumers access the API via Ingress or API Gateway

**Verification (all topologies)**:
- Each container stays within its designated responsibility
- No cross-boundary violations exist (e.g., UI calling DB directly, backend serving static files)
- Each Deployment targets only its own labels

---

## Rule PLATFORM-02: Cross-Container Communication via Configurable Endpoints

**Rule**: When a container needs to call another container's API, the endpoint MUST be configurable:
- **No hardcoded URLs**: Service URLs MUST NOT be hardcoded in source code
- **Service DNS discovery**: All inter-container calls use Kubernetes service DNS (e.g., `http://backend-api-service:8080`)
- **Configuration injection**: Endpoint URLs MUST be injected via environment variables in deployment manifests
- **Environment override**: Endpoint configuration MUST support per-environment overrides (dev, staging, production) without code changes

**Configuration Pattern (Topology A)**:
```yaml
# Agent container
env:
  - name: MCP_ENDPOINT
    value: "http://mcp-service:3000"
# UI container
env:
  - name: AGENT_API_URL
    value: "http://agent-service:8000"
```

**Configuration Pattern (Topology B)**:
```yaml
# UI container
env:
  - name: BACKEND_API_URL
    value: "http://backend-api-service:8080"
# Backend API container
env:
  - name: DATABASE_URL
    valueFrom:
      secretKeyRef:
        name: backend-secrets
        key: database-url
```

**Verification**:
- No hardcoded service URLs in application source code
- All inter-container endpoints are injected via environment variables
- Application code reads endpoint URLs from env vars at runtime
- Configuration supports override per environment without code changes

---

## Rule PLATFORM-03: NetworkPolicy Enforcement

**Rule**: Traffic between containers MUST follow the approved communication paths for the active topology:

### Topology A
| From → To | Allowed? | Port |
|-----------|:---:|------|
| External → UI | ✓ | 80 |
| UI → Agent | ✓ | 8000 |
| Agent → MCP | ✓ | 3000 |
| UI → MCP | ✗ | — |
| MCP → Agent | ✗ | — |
| External → Agent/MCP | ✗ | — |

### Topology B
| From → To | Allowed? | Port |
|-----------|:---:|------|
| External → UI | ✓ | 80 |
| UI → Backend API | ✓ | 8080 |
| External → Backend API | ✗ | — |
| UI → Database | ✗ | — |

### Topology C
| From → To | Allowed? | Port |
|-----------|:---:|------|
| External → Backend API (via Ingress/Gateway) | ✓ | 8080 |
| Internal services → Backend API | ✓ | 8080 |
| External → Database | ✗ | — |

**Verification**:
- NetworkPolicies enforce allowed paths for the active topology
- Only externally-facing containers have LoadBalancer/Ingress access
- Internal-only containers use ClusterIP services
- Default-deny ingress policy is in place

---

## Rule PLATFORM-04: Service Contract and Health

**Rule**: Every container MUST:
- **Expose health endpoint**: `/health` for liveness and `/health/ready` for readiness probes
- **Document API surface**: List endpoints that other containers or external consumers call
- **Version APIs**: Use versioned paths (e.g., `/api/v1/...`) for cross-container and external APIs
- **Contract stability**: Changes to inter-container APIs MUST maintain backward compatibility

**Verification**:
- Health check endpoints exist and are configured in Deployment probes
- API contracts between containers are documented (OpenAPI v3 recommended)
- Breaking changes are coordinated across containers
- Versioned API paths are used consistently

---

## Rule PLATFORM-05: Observability Standards

**Rule**: All containers MUST emit telemetry:
- **Structured logging**: JSON format with timestamp, service name, correlation ID, level, message
- **Metrics**: Prometheus-compatible metrics on a standard port (`:9090/metrics`)
- **Trace propagation**: Correlation IDs MUST propagate across the communication chain (UI → Backend/Agent → downstream services)
- **No secrets in logs**: API keys, tokens, and credentials MUST NOT appear in log output

**Verification**:
- Logs are structured JSON with consistent fields
- Correlation ID is generated at the entry point and forwarded through the chain
- Metrics endpoint is exposed
- No sensitive data in logs

---

## Container Selection During Workflow

### Topology Selection (Requirements Analysis)

The topology is selected via `platform-cluster.opt-in.md` (Question 0: Application Topology). Based on the selection:

- **Topology A** → Ask which container (Agent / MCP / UI) per Question 1A
- **Topology B** → Ask which container (Frontend UI / Backend API) per Question 1B
- **Topology C** → Auto-select Backend API (single container)

### After Selection

Once the user answers:
1. Record the selection in `aidlc-docs/aidlc-state.md` under `## Container Context`
2. Load the corresponding pod config from `extensions/platform/pod-configs/pod-{name}.md`
3. Use the pod config as constraints for all subsequent stages
4. Validate that generated code/manifests comply with the container's boundaries

---

## Container Context in aidlc-state.md

```markdown
## Application Topology
**Type**: AI/Agentic Product | Standard Web Application | Backend Service Only
**Container Count**: 3 | 2 | 1

## Container Context
**Target Container**: agent | mcp | ui | backend-api
**Service Name**: agent-service | mcp-service | ui-service | backend-api-service
**Pod Config**: extensions/platform/pod-configs/pod-{name}.md
**Dependencies**: [list of services this container calls]
**Exposed Endpoints**: [list of API endpoints]
**Port**: 8000 | 3000 | 80 | 8080
```

---

## Rule PLATFORM-06: Resource Requests & Limits

**Rule**: Every container MUST define CPU and memory requests AND limits in its Deployment manifest:
- **Requests** define the guaranteed minimum resources the scheduler reserves for the pod
- **Limits** define the maximum resources the container may consume before throttling (CPU) or OOM-kill (memory)
- Pods without requests can starve co-located workloads; pods without limits can consume unbounded node resources
- Requests SHOULD be set based on observed steady-state usage; limits SHOULD account for peak bursts
- The ratio between request and limit SHOULD NOT exceed 2x for CPU or 1.5x for memory (to avoid over-commitment)

**Verification**:
- Every container in every Deployment specifies both `resources.requests` and `resources.limits` for CPU and memory
- No pod is deployed without resource definitions
- Request-to-limit ratios are within acceptable bounds (CPU ≤2x, memory ≤1.5x)
- Resource values are reviewed and tuned based on observed usage (not just defaults)

---

## Rule PLATFORM-07: Pod Disruption Budget (PDB)

**Rule**: Services with ≥2 replicas MUST define a PodDisruptionBudget to ensure availability during voluntary disruptions (node drain, cluster upgrades, autoscaler scale-down):
- PDB MUST specify either `minAvailable` or `maxUnavailable` — ensuring at least one instance is always running during disruptions
- For critical services: `minAvailable` SHOULD be set to at least N-1 (where N = current replica count)
- PDB applies to voluntary disruptions only — it does not protect against node crashes or pod OOM-kills

**Verification**:
- Every production Deployment with ≥2 replicas has an associated PodDisruptionBudget
- PDB specifies `minAvailable` or `maxUnavailable` appropriate to the service's availability requirements
- Cluster upgrades and node drains respect PDB before proceeding

---

## Rule PLATFORM-08: Namespace Isolation

**Rule**: Each application or environment MUST have its own Kubernetes namespace. Workloads from different teams or applications MUST NOT share a namespace:
- Namespace naming convention: `{app-name}-{environment}` (e.g., `employee-portal-dev`, `notification-service-prod`)
- Resource quotas SHOULD be set per namespace to prevent noisy-neighbor resource consumption
- Limit ranges SHOULD be set per namespace to enforce minimum/maximum container resource boundaries
- RBAC policies MUST be scoped per namespace — teams should only have access to their own namespaces

**Verification**:
- Each application/environment runs in its own namespace
- No two unrelated applications share a namespace
- Resource quotas are configured per namespace
- RBAC restricts access to the team's own namespace(s)

---

## Rule PLATFORM-09: Pod Anti-Affinity for High Availability

**Rule**: Production deployments with ≥2 replicas MUST use pod anti-affinity rules to distribute pods across different failure domains:
- **Required** anti-affinity: Pods of the same Deployment MUST be scheduled on different nodes
- **Preferred** anti-affinity: Pods SHOULD be spread across different availability zones where the cluster spans multiple zones
- No two replicas of the same service should run on the same node in production — a single node failure MUST NOT take down all replicas

**Verification**:
- Production Deployments include `podAntiAffinity` rules in the pod spec
- Pods are distributed across nodes (verified via `kubectl get pods -o wide`)
- Multi-zone clusters spread replicas across availability zones
- A single node failure does not result in total service unavailability

---

## Rule PLATFORM-10: Horizontal Pod Autoscaler (HPA) Configuration

**Rule**: Every production Deployment MUST have a Horizontal Pod Autoscaler configured:
- **Minimum replicas**: Production MUST have `minReplicas` ≥ 2 (never scale to 1 in production)
- **Scale triggers**: HPA MUST be configured with appropriate metrics (CPU utilization, memory, or custom metrics like request count)
- **Scale-down stabilization**: `scaleDown.stabilizationWindowSeconds` SHOULD be configured (recommend 300s) to prevent flapping during traffic spikes
- **Scale-up responsiveness**: `scaleUp` policies SHOULD allow rapid scaling to handle sudden load increases

**Verification**:
- Every production Deployment has an HPA resource defined
- `minReplicas` is ≥ 2 for production environments
- Scale triggers are appropriate for the workload (CPU for compute-bound, custom metrics for queue-based)
- Scale-down stabilization is configured to prevent rapid thrashing

---

## Rule PLATFORM-11: Secrets Encryption at Rest in etcd

**Rule**: Kubernetes Secrets MUST be encrypted at rest in etcd — the cluster's backing store:
- Default base64 encoding of Secrets is NOT encryption — it is trivially decodable
- The managed Kubernetes provider's encryption-at-rest feature MUST be enabled (AKS: etcd encryption, GKE: Application-layer secrets encryption)
- For highly sensitive workloads, customer-managed encryption keys (CMEK) SHOULD be used for etcd encryption
- Secrets MUST NOT be exposed via cluster backup procedures without encryption

**Verification**:
- Managed K8s provider's etcd encryption-at-rest is enabled (verify via provider console or CLI)
- Secrets are not accessible in plaintext from etcd backups
- CMEK is configured for clusters hosting Restricted/Highly Confidential data
- No Secret values are logged or exposed in cluster events

---

## Stage Applicability Matrix

| PLATFORM Rule | Requirements | App Design | Functional Design | NFR Design | Infra Design | Code Gen |
|---------------|:---:|:---:|:---:|:---:|:---:|:---:|
| PLATFORM-01 | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| PLATFORM-02 | N/A | ✓ | N/A | ✓ | ✓ | ✓ |
| PLATFORM-03 | N/A | N/A | N/A | N/A | ✓ | ✓ |
| PLATFORM-04 | ✓ | ✓ | ✓ | N/A | N/A | ✓ |
| PLATFORM-05 | N/A | N/A | N/A | ✓ | ✓ | ✓ |
| PLATFORM-06 | N/A | N/A | N/A | ✓ | ✓ | ✓ |
| PLATFORM-07 | N/A | N/A | N/A | ✓ | ✓ | N/A |
| PLATFORM-08 | N/A | N/A | N/A | N/A | ✓ | ✓ |
| PLATFORM-09 | N/A | N/A | N/A | ✓ | ✓ | N/A |
| PLATFORM-10 | N/A | N/A | N/A | ✓ | ✓ | N/A |
| PLATFORM-11 | N/A | N/A | N/A | ✓ | ✓ | N/A |
