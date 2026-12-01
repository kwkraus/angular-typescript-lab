# Pod Config: Backend API

## Container Identity

| Property | Value |
|----------|-------|
| **Service Name** | `backend-api-service` |
| **Port** | `8080` |
| **Dockerfile** | `Dockerfile` |
| **Type** | ClusterIP (internal) or LoadBalancer/Ingress (if no separate UI container) |
| **Responsibility** | Business logic, data access, REST/GraphQL API endpoints |
| **Tech Stack** | Any approved backend stack (.NET, Java/Spring Boot, Python/FastAPI, Node.js/Express) |
| **Approved Hosting** | Managed Kubernetes only (AKS or GKE) |

---

## Responsibility Boundaries

### What this container DOES:
- Exposes REST or GraphQL API endpoints for client consumption (UI or external consumers)
- Implements business logic and domain services
- Accesses databases (PostgreSQL or other approved data stores) via data access layer / ORM
- Authenticates and authorizes requests (validates JWT/OAuth tokens)
- Calls external third-party APIs when required (via a dedicated integration/adapter layer)
- Emits structured logs, metrics, and traces

### What this container DOES NOT:
- Serve static frontend assets (that belongs to the UI container)
- Run LLM/AI orchestration logic (that belongs to the Agent container in AI/Agentic topology)
- Host MCP tool servers (that belongs to the MCP container in AI/Agentic topology)
- Store state in-memory across requests (stateless — use external stores for sessions/cache)

---

## Dependencies

| Dependency | Env Var | Description |
|------------|---------|-------------|
| Database | `DATABASE_URL` or `DB_HOST` + `DB_PORT` + `DB_NAME` | Primary data store connection |
| Cache (optional) | `CACHE_ENDPOINT` | Redis/Memcached for caching |
| External APIs (optional) | `{SERVICE_NAME}_ENDPOINT` | Third-party API integrations |
| Secrets Vault | Per cloud provider config | Credentials retrieved at runtime |

---

## Exposed Endpoints (template — customize per project)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness probe |
| GET | `/health/ready` | Readiness probe (checks DB connectivity) |
| GET | `/api/v1/{resource}` | List/search resources (paginated) |
| GET | `/api/v1/{resource}/{id}` | Get single resource by ID |
| POST | `/api/v1/{resource}` | Create new resource |
| PUT | `/api/v1/{resource}/{id}` | Update resource |
| DELETE | `/api/v1/{resource}/{id}` | Delete/soft-delete resource |

---

## Resource Sizing

| Resource | Request | Limit |
|----------|---------|-------|
| CPU | 250m | 1000m |
| Memory | 512Mi | 1Gi |

Adjust based on actual workload characteristics (IO-bound vs. compute-bound).

---

## Scaling

| Trigger | Threshold | Min Replicas | Max Replicas |
|---------|-----------|:---:|:---:|
| CPU | 70% average | 2 | 10 |
| Memory | 80% average | 2 | 10 |
| Custom (request count) | Per project SLA | 2 | — |

---

## Health Checks

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8080
  initialDelaySeconds: 10
  periodSeconds: 30
  failureThreshold: 3

readinessProbe:
  httpGet:
    path: /health/ready
    port: 8080
  initialDelaySeconds: 5
  periodSeconds: 10
  failureThreshold: 3
```

---

## Environment Variables (standard set)

```yaml
env:
  # Database
  - name: DATABASE_URL
    valueFrom:
      secretKeyRef:
        name: backend-secrets
        key: database-url

  # Application config
  - name: APP_PORT
    value: "8080"
  - name: APP_ENV
    value: "production"  # Overridden per environment via Kustomize

  # Logging
  - name: LOG_LEVEL
    value: "info"
  - name: LOG_FORMAT
    value: "json"

  # External services (optional, per project)
  # - name: CACHE_ENDPOINT
  #   value: "redis://cache-service:6379"
  # - name: EXTERNAL_API_ENDPOINT
  #   value: "https://api.external-service.com"
```

---

## PLATFORM Rule Application (Standard Web App Context)

| PLATFORM Rule | How it applies to Backend API |
|---|---|
| PLATFORM-01 (Container Isolation) | Backend API handles business logic + data access only. No frontend serving. No direct LLM calls (unless this IS an AI backend). |
| PLATFORM-02 (Configurable Endpoints) | Database URL, cache endpoint, and all external service URLs come from env vars — no hardcoded URLs. |
| PLATFORM-03 (NetworkPolicy) | Only UI container (or API Gateway) can reach backend-api-service. Database is reachable only from backend-api. No direct external access to backend-api without gateway/ingress. |
| PLATFORM-04 (Service Contract & Health) | Exposes `/health` and `/health/ready`. API surface is documented via OpenAPI v3. Versioned paths (`/api/v1/...`). |
| PLATFORM-05 (Observability) | Structured JSON logs. Correlation ID propagated from incoming requests. Metrics endpoint exposed. No secrets in logs. |

---

## Communication Pattern (2-Container Topology)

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
│  backend-api-service│  ← ClusterIP (internal only)
│  (port 8080)        │
└────────┬────────────┘
         │
         ▼
   Database (managed DBaaS)
   Cache (Redis/Memcached)
   External APIs (via adapter layer)
```

---

## Dockerfile Pattern (language-agnostic)

> **Base Image Rule**: Always use the latest LTS version of the approved runtime per `approved-tech-stack.md` Version Policy. Use `-slim` or distroless variants. Never use `:latest` tag — always pin to a specific LTS major version (e.g., `python:3.14-slim`, `node:24-slim`, `mcr.microsoft.com/dotnet/aspnet:9.0`).

```dockerfile
# Stage 1: Build
FROM <language-base-image>:<latest-lts> AS build
WORKDIR /app
COPY dependency-manifest .   # package.json / requirements.txt / pom.xml / *.csproj
RUN install-dependencies     # npm ci / pip install / mvn package / dotnet restore
COPY . .
RUN build-application        # npm run build / dotnet publish / mvn package

# Stage 2: Runtime
FROM <minimal-runtime-image>:<latest-lts> AS runtime
WORKDIR /app

# Non-root user (mandatory — containers must not run as root)
RUN create-non-root-user
USER app-user

COPY --from=build /app/dist .  # Copy built artifacts
EXPOSE 8080
HEALTHCHECK CMD curl -f http://localhost:8080/health || exit 1
ENTRYPOINT ["start-application"]
```

---

## K8s Manifest

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 2
  selector:
    matchLabels: {app: api}
  template:
    metadata:
      labels: {app: api}
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 1001
        runAsGroup: 1001
        fsGroup: 1001
      terminationGracePeriodSeconds: 30
      containers:
      - name: api
        image: <registry>/api:latest
        ports: [{containerPort: 8080}]
        securityContext:
          allowPrivilegeEscalation: false
          readOnlyRootFilesystem: false
          capabilities:
            drop: [ALL]
        env:
        - name: PORT
          value: "8080"
        - name: LOG_LEVEL
          value: "info"
        - name: LOG_FORMAT
          value: "json"
        - name: DB_CONNECTION_STRING
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: db-connection-string
        resources:
          requests: {cpu: 250m, memory: 512Mi}
          limits: {cpu: 1000m, memory: 1Gi}
        livenessProbe:
          httpGet: {path: /health, port: 8080}
          initialDelaySeconds: 10
          periodSeconds: 30
        readinessProbe:
          httpGet: {path: /health/ready, port: 8080}
          initialDelaySeconds: 5
          periodSeconds: 10
        lifecycle:
          preStop:
            exec:
              command: ["sh", "-c", "sleep 5"]
---
apiVersion: v1
kind: Service
metadata: {name: api-service}
spec:
  selector: {app: api}
  ports: [{port: 80, targetPort: 8080}]
  type: ClusterIP

```

---

## Differences from Agent Container

| Concern | Agent Container | Backend API Container |
|---------|----------------|----------------------|
| Primary responsibility | LLM orchestration, task planning | Business logic, CRUD, data access |
| External calls | Through MCP tools only | Direct (via adapter/integration layer) |
| Statelessness | Stateless (state in LangGraph checkpointer) | Stateless (state in database) |
| Authentication | May delegate to downstream | Validates tokens directly on every request |
| Typical dependencies | MCP service, LLM provider, vector store | Database, cache, external APIs |
| Port | 8000 | 8080 |


## Design Notes

- Keep API services focused on a single bounded context — avoid monolithic API containers.
- Application runs as non-root (UID 1001) on port 8080 — the Service maps port 80 to container port 8080
- Base images MUST always use the latest tag to ensure security patches are applied.
- Hosting: MUST use managed Kubernetes (AKS or GKE). Self-hosted K8s on VMs (cloud or on-prem) is NOT supported. Contact Enterprise Architecture for exceptions.