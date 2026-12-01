# Deployment & CI/CD Guide

## Overview

This document describes the Docker, Kubernetes, and CI/CD standards for all supported platform topologies. It covers container image standards, deployment manifests, pipeline configuration, and operational procedures.

For approved technology choices, see `tfo-standards/02-technical-architecture/stack/approved-tech-stack.md`.

---

## Supported Topologies

| Topology | Containers | Example |
|----------|-----------|---------|
| **A: AI/Agentic** | Agent + MCP + Tools + UI | AI copilot with LLM orchestration |
| **B: Standard Web App** | Backend API + UI | Traditional CRUD web application |
| **C: Backend Service Only** | Backend API | Headless API / microservice |

---

## Part 1: Docker Standards

### Universal Dockerfile Rules (All Topologies)

| Rule | Requirement |
|------|-------------|
| Multi-stage build | MANDATORY for UI; recommended for all backend containers |
| Pinned base image | MUST use exact version tag (e.g., `dotnet/aspnet:{latest-lts}`, never `:latest`) |
| Non-root user | MUST create and switch to a non-root user; ports above 1024 |
| HEALTHCHECK | MUST include Docker HEALTHCHECK instruction |
| No dev deps | Production image MUST NOT contain test frameworks or dev tools |
| .dockerignore | MUST exclude: `tests/`, `.env`, `.git/`, `node_modules/`, `bin/`, `obj/`, `__pycache__/`, `aidlc-docs/` |
| Layer caching | Copy dependency manifests FIRST, install, THEN copy source |
| Minimal base | Use `slim`, `alpine`, or distroless variants |
| No direct DockerHub | OSS/third-party images MUST be mirrored to approved registry (ACR/Artifact Registry), not pulled directly from DockerHub in production |
| 30-day rebuild cadence | Images MUST be rebuilt at least every 30 days and on every major change; OS packages MUST be patched after each FROM |
| Approved registry only | Images MUST be stored in ACR or Google Artifact Registry; deprecated GCR MUST be migrated off |

### Topology A: Per-Container Dockerfiles (AI/Agentic)

#### Agent (Python)

```dockerfile
FROM python:3.12-slim
WORKDIR /app

# Layer caching: deps first
COPY src/agents/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application code
COPY src/agents/ .

# Non-root user
RUN useradd -r -s /bin/false appuser
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["python", "agent_server.py"]
```

#### MCP + Tools (Node.js)

```dockerfile
FROM node:20-slim
WORKDIR /app

# Layer caching: deps first
COPY src/mcp/package.json src/mcp/package-lock.json ./
RUN npm ci --omit=dev

# Application code
COPY src/mcp/ .

# Non-root user
RUN groupadd -r appgroup && useradd -r -g appgroup appuser
USER appuser

EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
  CMD node -e "require('http').get('http://localhost:3000/health', (r) => process.exit(r.statusCode === 200 ? 0 : 1))"

CMD ["node", "mcp_server.js"]
```

#### UI (React/Angular — multi-stage)

```dockerfile
# Build stage
FROM node:20-slim AS build
WORKDIR /app
COPY src/ui/package.json src/ui/package-lock.json ./
RUN npm ci
COPY src/ui/ .
RUN npm run build

# Production stage
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY src/ui/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

HEALTHCHECK --interval=20s --timeout=5s \
  CMD wget -q --spider http://localhost:80/health || exit 1
```

### Topology B & C: Per-Container Dockerfiles (Standard Web App / Backend Only)

#### Backend API (.NET — recommended TfO stack)

```dockerfile
# Build stage — use the latest .NET LTS SDK
FROM mcr.microsoft.com/dotnet/sdk:{latest-lts} AS build
WORKDIR /src

# Layer caching: restore first
COPY src/backend/*.csproj .
RUN dotnet restore

# Build and publish
COPY src/backend/ .
RUN dotnet publish -c Release -o /app/publish --no-restore

# Production stage — use the latest .NET LTS runtime
FROM mcr.microsoft.com/dotnet/aspnet:{latest-lts} AS runtime
WORKDIR /app

# Non-root user
RUN adduser --disabled-password --gecos "" appuser
USER appuser

COPY --from=build /app/publish .

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
  CMD curl -f http://localhost:8080/health || exit 1

ENTRYPOINT ["dotnet", "BackendApi.dll"]
```

> **Note**: Replace `{latest-lts}` with the current .NET LTS version at the time of project setup. Always target the latest .NET LTS — never a non-LTS or EOL version. For technologies without an LTS track, use the latest stable version.

#### Backend API (Java Spring Boot — alternative)

```dockerfile
# Build stage
FROM eclipse-temurin:21-jdk AS build
WORKDIR /app
COPY src/backend/pom.xml .
RUN mvn dependency:go-offline
COPY src/backend/src ./src
RUN mvn package -DskipTests -o

# Production stage
FROM eclipse-temurin:21-jre AS runtime
WORKDIR /app

# Non-root user
RUN adduser --system --group appuser
USER appuser

COPY --from=build /app/target/*.jar app.jar

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
  CMD curl -f http://localhost:8080/actuator/health || exit 1

ENTRYPOINT ["java", "-jar", "app.jar"]
```

#### UI (React/Angular — same as Topology A)

Same Dockerfile as Topology A UI (multi-stage Node build → nginx serve).

### Image Tagging Strategy

```
{registry}/{project}/{container-name}:{tag}

Registry: ACR or Google Artifact Registry (per tfo-standards/02-technical-architecture/stack/approved-tech-stack.md)

Tag formats:
  - Feature branch:   {container}:pr-{pr-number}
  - Main branch:      {container}:{git-sha-short}    (e.g., backend-api:a1b2c3d)
  - Release:          {container}:v{major.minor.patch} (e.g., backend-api:v1.2.3)
  - Never:            {container}:latest              ← FORBIDDEN in production
```

---

## Part 2: Kubernetes Deployment Standards

### Topology A: AI/Agentic (3 Deployments + 3 Services)

*(Existing manifests — Agent, MCP, UI — unchanged from previous version)*

#### Agent Deployment

```yaml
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
        image: <registry>/agent:<tag>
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

#### MCP + Tools Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mcp
spec:
  replicas: 2
  selector:
    matchLabels: {app: mcp}
  template:
    metadata:
      labels: {app: mcp}
    spec:
      containers:
      - name: mcp
        image: <registry>/mcp:<tag>
        ports: [{containerPort: 3000}]
        resources:
          requests: {cpu: 250m, memory: 512Mi}
          limits: {cpu: 1000m, memory: 1Gi}
        livenessProbe:
          httpGet: {path: /health, port: 3000}
          periodSeconds: 30
        readinessProbe:
          httpGet: {path: /health/ready, port: 3000}
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata: {name: mcp-service}
spec:
  selector: {app: mcp}
  ports: [{port: 3000, targetPort: 3000}]
```

#### UI Deployment (Topology A)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ui
spec:
  replicas: 2
  selector:
    matchLabels: {app: ui}
  template:
    metadata:
      labels: {app: ui}
    spec:
      containers:
      - name: ui
        image: <registry>/ui:<tag>
        ports: [{containerPort: 80}]
        env:
        - name: AGENT_API_URL
          value: "http://agent-service:8000"
        resources:
          requests: {cpu: 100m, memory: 128Mi}
          limits: {cpu: 500m, memory: 256Mi}
        livenessProbe:
          httpGet: {path: /health, port: 80}
          periodSeconds: 20
        readinessProbe:
          httpGet: {path: /health, port: 80}
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata: {name: ui-service}
spec:
  selector: {app: ui}
  ports: [{port: 80, targetPort: 80}]
  type: LoadBalancer
```

### Topology B: Standard Web App (2 Deployments + 2 Services)

#### Backend API Deployment

```yaml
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
        image: <registry>/backend-api:<tag>
        ports: [{containerPort: 8080}]
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: backend-secrets
              key: database-url
        - name: ASPNETCORE_ENVIRONMENT
          value: "Production"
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

#### UI Deployment (Topology B)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ui
spec:
  replicas: 2
  selector:
    matchLabels: {app: ui}
  template:
    metadata:
      labels: {app: ui}
    spec:
      containers:
      - name: ui
        image: <registry>/ui:<tag>
        ports: [{containerPort: 80}]
        env:
        - name: BACKEND_API_URL
          value: "http://backend-api-service:8080"
        resources:
          requests: {cpu: 100m, memory: 128Mi}
          limits: {cpu: 500m, memory: 256Mi}
        livenessProbe:
          httpGet: {path: /health, port: 80}
          periodSeconds: 20
---
apiVersion: v1
kind: Service
metadata: {name: ui-service}
spec:
  selector: {app: ui}
  ports: [{port: 80, targetPort: 80}]
  type: LoadBalancer
```

### Topology C: Backend Service Only (1 Deployment + 1 Service)

Uses the same Backend API Deployment as Topology B, but with Ingress or API Gateway exposure instead of a UI LoadBalancer:

```yaml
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
        image: <registry>/backend-api:<tag>
        ports: [{containerPort: 8080}]
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: backend-secrets
              key: database-url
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
---
# Exposed via Ingress (not LoadBalancer — API Gateway fronts this)
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: backend-api-ingress
spec:
  rules:
  - host: api.example.com
    http:
      paths:
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: backend-api-service
            port: {number: 8080}
```

### Resource Sizing (All Topologies)

| Container | CPU Request | CPU Limit | Memory Request | Memory Limit | Notes |
|-----------|-------------|-----------|----------------|--------------|-------|
| Agent | 500m | 2000m | 1Gi | 2Gi | CPU/memory heavy (LLM orchestration) |
| MCP + Tools | 250m | 1000m | 512Mi | 1Gi | Mostly I/O-bound |
| Backend API | 250m | 1000m | 512Mi | 1Gi | Business logic + DB queries |
| UI | 100m | 500m | 128Mi | 256Mi | Minimal, static serving |

### NetworkPolicy (Topology A)

```yaml
# Default deny all ingress
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
spec:
  podSelector: {}
  policyTypes: [Ingress]
---
# Allow external → UI
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-external-to-ui
spec:
  podSelector:
    matchLabels: {app: ui}
  ingress:
    - {}
  policyTypes: [Ingress]
---
# Allow UI → Agent
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-ui-to-agent
spec:
  podSelector:
    matchLabels: {app: agent}
  ingress:
    - from:
      - podSelector: {matchLabels: {app: ui}}
      ports: [{port: 8000}]
  policyTypes: [Ingress]
---
# Allow Agent → MCP
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-agent-to-mcp
spec:
  podSelector:
    matchLabels: {app: mcp}
  ingress:
    - from:
      - podSelector: {matchLabels: {app: agent}}
      ports: [{port: 3000}]
  policyTypes: [Ingress]
```

### NetworkPolicy (Topology B)

```yaml
# Default deny all ingress
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
spec:
  podSelector: {}
  policyTypes: [Ingress]
---
# Allow external → UI
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-external-to-ui
spec:
  podSelector:
    matchLabels: {app: ui}
  ingress:
    - {}
  policyTypes: [Ingress]
---
# Allow UI → Backend API
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-ui-to-backend
spec:
  podSelector:
    matchLabels: {app: backend-api}
  ingress:
    - from:
      - podSelector: {matchLabels: {app: ui}}
      ports: [{port: 8080}]
  policyTypes: [Ingress]
```

---

## Part 3: CI/CD Pipeline Standards

### CI/CD Platform

**Azure DevOps Pipelines** (current organization standard) and **GitHub Actions** are the approved CI/CD platforms. Pipelines MUST be defined as versioned pipeline-as-code alongside application code — `azure-pipelines.yml` for Azure DevOps, or `.github/workflows/*.yml` for GitHub Actions.

### Universal CI/CD Rules

| Rule | Requirement |
|------|-------------|
| Pipeline as code | Pipeline MUST be versioned pipeline-as-code in the repo (`azure-pipelines.yml` or `.github/workflows/*.yml`) |
| Pin action/task versions | All pipeline tasks MUST use exact versions |
| Lint before build | Code linting MUST pass before building image |
| Test before build | Unit + integration tests MUST pass before building image |
| Image scan | MUST scan container image with **Prisma** — fail on HIGH/CRITICAL within SLA |
| Layered DevSecOps scans | Local SAST → ShiftLeft ASA on check-in → Black Duck OSS/SCA + DIYA per release → Internal ASA before prod |
| Build once, promote | Same artifact/image promoted dev → staging → prod (no per-environment rebuilds) |
| Environment promotion | dev → staging → prod (never skip) |
| Manual prod gate | Production deployment MUST require manual approval |
| Smoke test | MUST run health check after dev deployment |
| No secrets in logs | CI/CD logs MUST NOT expose secrets or tokens |
| PR review + branch policies | PRs MUST require reviewers, linked work item, and passing build validation before merge |
| Regression tests for rebuilds | Automated regression tests MUST run so monthly patch rebuilds don't require manual re-validation |

### Pipeline Flow (All Topologies)

```
┌─────────────────────────────────────────────────────────────────┐
│                        CI PIPELINE                               │
│                                                                 │
│  ┌──────┐   ┌──────┐   ┌──────────┐   ┌───────┐   ┌────────┐ │
│  │ Lint │──▶│ Test │──▶│ Sec Scan │──▶│ Build │──▶│Push ACR│ │
│  └──────┘   └──────┘   └──────────┘   └───────┘   └────────┘ │
│                              │              │                   │
│                         ShiftLeft ASA   Prisma Scan             │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                        CD PIPELINE                               │
│                                                                 │
│  ┌──────────┐   ┌───────────────┐   ┌──────────────────────┐  │
│  │Deploy Dev│──▶│Deploy Staging │──▶│ Deploy Prod           │  │
│  │+ Smoke   │   │+ Verify       │   │ (Manual Approve)      │  │
│  └──────────┘   └───────────────┘   │ + Black Duck/DIYA     │  │
│                                      │ + Internal ASA        │  │
│                                      └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Per-Container CI Specifics

> **Dockerfile naming note**: The build commands below use root-level suffixed Dockerfiles (`Dockerfile.agent`, `Dockerfile.mcp`, `Dockerfile.ui`) as a **CI shorthand**. In the production project structure, Dockerfiles live at `specs/{spec-name}/src/{container}/Dockerfile` per infrastructure-baseline PART 2 and STRUCT-02. Adjust the `-f` path to match your actual project layout.

#### Topology A (AI/Agentic)

| Container | Lint Tool | Test Framework | Build |
|-----------|-----------|---------------|-------|
| Agent | `ruff` / `flake8` | `pytest` | `docker build -f Dockerfile.agent` |
| MCP + Tools | `eslint` | `jest` / `vitest` | `docker build -f Dockerfile.mcp` |
| UI | `eslint` | `vitest` / `cypress` | `docker build -f Dockerfile.ui` |

#### Topology B & C (.NET recommended)

| Container | Lint Tool | Test Framework | Build |
|-----------|-----------|---------------|-------|
| Backend API (.NET) | `dotnet format` / Roslyn analyzers | `xUnit` | `docker build -f Dockerfile` |
| Backend API (Java) | Checkstyle / SpotBugs | `JUnit` | `docker build -f Dockerfile` |
| UI | `eslint` | `vitest` / `cypress` | `docker build -f Dockerfile.ui` |

### Environment Configuration

| Environment | Purpose | Image Tag | Replicas | Approval |
|-------------|---------|-----------|----------|----------|
| **dev** | Development/testing | `{git-sha}` | Minimum (1-2) | Auto on CI pass |
| **staging** | Pre-production | `{git-sha}` | Production-like | Auto after dev |
| **prod** | Live traffic | `v{semver}` | Full (per HPA) | Manual required |

### Secrets Management

```yaml
# Secrets are NEVER in source code or CI config
# Retrieved at runtime from:
#   - Kubernetes Secrets (managed by External Secrets Operator)
#   - Source: Azure Key Vault (recommended) / AWS Secrets Manager / GCP Secret Manager
#   - Auto-synced to K8s Secrets

# Example: Backend API secret injection
env:
  - name: DATABASE_URL
    valueFrom:
      secretKeyRef:
        name: backend-secrets
        key: database-url
  - name: LLM_API_KEY
    valueFrom:
      secretKeyRef:
        name: agent-secrets
        key: llm-api-key
```

---

## Part 4: Deployment Coordination

### Deployment Order (Initial Setup)

#### Topology A
```
1. MCP + Tools  ← tool layer must be ready before agent calls it
2. Agent        ← orchestration ready before UI routes to it
3. UI           ← expose to users last
```

#### Topology B
```
1. Backend API  ← backend must be ready before UI calls it
2. UI           ← expose to users last
```

#### Topology C
```
1. Backend API  ← single container, deploy directly
```

### Deployment Order (Ongoing Updates)

Each container deploys **independently**. However:

| If changing... | Also verify... |
|---------------|----------------|
| MCP tool interface | Agent still calls tools correctly (contract tests) |
| Agent API response format | UI still renders responses correctly |
| Backend API response format | UI still renders correctly (contract tests) |
| UI env vars | Backend service name/port hasn't changed |

### Contract Testing

```
# Backend API maintains contract for UI/consumer consumption:
src/backend/contracts/
  └── openapi.yaml

# Topology A: Agent has contract tests for MCP dependency
src/agents/tests/contract/
  └── test_mcp_contract

# UI has contract tests for backend/agent dependency
src/ui/tests/contract/
  └── test_api_contract
```

---

## Part 5: Rollback Strategy

```bash
# Rollback any container independently
kubectl rollout undo deployment/{container-name}

# Verify rollback
kubectl rollout status deployment/{container-name}
```

### Automated Rollback Triggers

> **Note**: Thresholds and actions below are illustrative project defaults. Teams MUST define project-appropriate rollback triggers per CICD-09 (Rollback Strategy & Runbook). The values in this table may be adjusted based on the service's error-rate baseline and criticality.

| Condition | Action |
|-----------|--------|
| Readiness probe fails > 2 min after deploy | Auto rollback |
| Error rate > 10% within 5 min of deploy | Alert + manual decision |
| Crashloop > 3 restarts | Alert + investigate |

---

## Part 6: Developer Quick Reference

### "I need to deploy my container" Checklist

```markdown
- [ ] Code passes lint and tests locally
- [ ] Dockerfile builds successfully
- [ ] Image runs locally (health check passes)
- [ ] K8s manifest is valid (`kubectl apply --dry-run=client`)
- [ ] Env vars have correct service endpoints
- [ ] No hardcoded URLs in application code
- [ ] Pipeline definition (`azure-pipelines.yml` or `.github/workflows/*.yml`) is committed alongside code
- [ ] Push to main → the selected CI/CD pipeline (Azure DevOps or GitHub Actions) handles the rest
```

### "I need to add a new API endpoint" Checklist

```markdown
- [ ] Add endpoint with versioned path (/api/v1/...)
- [ ] Document in OpenAPI contract (openapi.yaml)
- [ ] Add unit test
- [ ] Update contract tests if response schema changed
- [ ] Verify UI/consumers handle the new endpoint
```

### Traffic Flow Summary (All Topologies)

#### Topology A
| From → To | Allowed | Port |
|-----------|:---:|------|
| External → UI | ✓ | 80 |
| UI → Agent | ✓ | 8000 |
| Agent → MCP | ✓ | 3000 |
| UI → MCP | ✗ | — |
| External → Agent/MCP | ✗ | — |

#### Topology B
| From → To | Allowed | Port |
|-----------|:---:|------|
| External → UI | ✓ | 80 |
| UI → Backend API | ✓ | 8080 |
| External → Backend API | ✗ | — |
| UI → Database | ✗ | — |

#### Topology C
| From → To | Allowed | Port |
|-----------|:---:|------|
| External → Backend API (via Ingress/Gateway) | ✓ | 8080 |
| Internal services → Backend API | ✓ | 8080 |
| External → Database | ✗ | — |
