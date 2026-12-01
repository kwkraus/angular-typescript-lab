# Pod Config: UI Container

## Identity

| Field | Value |
|-------|-------|
| **Port** | `8080` (container) → `80` (service) |
| **Dockerfile** | `Dockerfile` |
| **Base Image** | `node:<latest-lts>-slim` (build) → `nginx:<latest-stable>-alpine` (serve) — per `approved-tech-stack.md` Version Policy |
| **Team Responsibility** | Static frontend served via nginx, calls backend via API Gateway or Ingress |
| **Workload Type** | Stateless static file serving |
| **Primary Language** | TypeScript/JavaScript (React/Angular) |
| **Approved Hosting** | Managed Kubernetes only (AKS, GKE) |
| **Applicable Topologies** | Topology A (AI/Agentic), Topology B (Standard Web App) |

---

## What This Container Does

- Serves the static frontend SPA (Single Page Application)
- Built with Node.js, served via nginx in production
- Browser-side JavaScript calls backend APIs through the API Gateway or Ingress endpoint
- No server-side logic in production (just nginx serving static files)
- External access via LoadBalancer or Ingress
- nginx runs as non-root user (UID 1001) on port 8080

---

## Topology Context

This pod config applies to **both** supported topologies that include a UI:

| Topology | Backend Target | Communication Pattern |
|----------|---------------|----------------------|
| **A: AI/Agentic** | `agent-service:8000` | UI → API Gateway/Ingress → agent-service → mcp-service |
| **B: Standard Web App** | `backend-api-service:8080` | UI → API Gateway/Ingress → backend-api-service → Database |

**Key principle**: The UI container is identical regardless of topology. The only difference is the backend API endpoint URL configured at build time.

---

## Exposed Endpoints

| Method | Path | Purpose | Consumers |
|--------|------|---------|-----------|
| GET | `/*` | Serve static SPA assets | External users (browser) |
| GET | `/health` | Liveness/readiness probe (nginx) | Kubernetes |

**Note**: The UI container only serves static files. All API calls from the browser go to the API Gateway or Ingress endpoint 
---

## Dependencies (Outbound Calls — from browser, not container)

| Target | Endpoint | Purpose | Protocol |
|--------|----------|---------|----------|
| API Gateway or Ingress | `https://<api-endpoint>/api/` | All backend API calls from browser | HTTPS |

**Important**: API calls from the browser may route through the API Gateway or Ingress endpoint. The UI container (nginx) may proxy API calls to the agent, OR the browser may call the agent directly through an Ingress rule.

---

## Allowed Callers (Inbound)

| Source | Purpose |
|--------|---------|
| External users (browser) | Via LoadBalancer or Ingress |

---

## Constraints

- **NO direct backend calls**: UI browser MUST NOT call backend services directly — all API traffic goes through the API Gateway or Ingress
- **NO backend logic in production**: nginx only serves static files
- **NO direct MCP calls (Topology A)**: UI MUST NOT call `mcp-service` — must go through `agent-service`
- **NO direct database calls (Topology B)**: UI MUST NOT access the database — must go through `backend-api-service`
- **NO secrets in frontend**: API keys, tokens MUST NOT be embedded in client-side code
- **NON-ROOT EXECUTION**: nginx MUST run as non-root user (UID ≥ 1000) — see Dockerfile section
- **CSP headers**: Content Security Policy MUST be configured in nginx
- **LATEST LTS IMAGES**: Base images MUST use the latest LTS/stable version pinned to the major version (e.g., `node:24-slim`, `nginx:1.27-alpine`). Do NOT use the literal `:latest` tag — it's not reproducible. Always pin to a specific LTS major version per `approved-tech-stack.md` Version Policy.
- **MANAGED K8s ONLY**: Containers MUST be deployed to an approved managed Kubernetes service (AKS or GKE). Self-hosted Kubernetes is NOT supported.
- **API_GATEWAY_URL**: The API endpoint is configured as a build-time environment variable injected into the frontend bundle

---

## nginx Configuration (Example)

```nginx
worker_processes auto;
pid /tmp/nginx.pid;

events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    # Temp paths for non-root operation
    client_body_temp_path /tmp/client_temp;
    proxy_temp_path /tmp/proxy_temp;
    fastcgi_temp_path /tmp/fastcgi_temp;
    uwsgi_temp_path /tmp/uwsgi_temp;
    scgi_temp_path /tmp/scgi_temp;

    sendfile on;
    keepalive_timeout 65;

    # Enable gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml text/javascript image/svg+xml;
    gzip_min_length 1000;

    server {
        listen 8080;
        root /usr/share/nginx/html;
        index index.html;

        # Health check
        location /health {
            return 200 'ok';
            add_header Content-Type text/plain;
        }

        # SPA fallback — serve index.html for all routes
        location / {
            try_files $uri $uri/ /index.html;
        }

        # Cache static assets aggressively (hashed filenames)
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }

        # Security headers
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header Referrer-Policy "strict-origin-when-cross-origin" always;
        add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;
        add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self' https://<api-endpoint>" always;
    }
}
```
---

## Configuration

```yaml
# Build-time env vars (injected into frontend bundle during build)
env:
  - name: API_GATEWAY_URL
    value: "https://<api-endpoint>"
```

---

## Resource Sizing

| Resource | Request | Limit | Notes |
|----------|---------|-------|-------|
| CPU | 100m | 500m | Minimal — nginx serves static files |
| Memory | 128Mi | 256Mi | Minimal — no server-side processing |

---

## Scaling

| Metric | Min | Max | Trigger |
|--------|:---:|:---:|---------|
| Replicas | 2 | 4 | CPU > 70% OR RPS > 200/pod |

---

## Dockerfile

```dockerfile
# Build stage
FROM node:<latest-lts>-slim AS build
WORKDIR /app
COPY src/ui/package.json src/ui/package-lock.json ./
RUN npm ci
COPY src/ui/ .
RUN npm run build

# Production stage
FROM nginx:<latest-stable>-alpine

# Remove default nginx config
RUN rm -f /etc/nginx/conf.d/default.conf

# Create non-root user and set permissions
RUN addgroup -g 1001 appgroup && \
    adduser -u 1001 -G appgroup -D appuser && \
    mkdir -p /tmp/client_temp /tmp/proxy_temp /tmp/fastcgi_temp /tmp/uwsgi_temp /tmp/scgi_temp && \
    chown -R appuser:appgroup /usr/share/nginx/html && \
    chown -R appuser:appgroup /var/cache/nginx && \
    chown -R appuser:appgroup /var/log/nginx && \
    chown -R appuser:appgroup /tmp && \
    touch /tmp/nginx.pid && \
    chown appuser:appgroup /tmp/nginx.pid

# Copy built assets and nginx config
COPY --from=build /app/dist /usr/share/nginx/html
COPY src/ui/nginx.conf /etc/nginx/nginx.conf

# Switch to non-root user (UID ≥ 1000)
USER 1001

EXPOSE 8080

HEALTHCHECK --interval=20s --timeout=5s \
  CMD wget -q --spider http://localhost:8080/health || exit 1
```

**MANDATORY**:
- Base images MUST use the latest LTS/stable version pinned to the major version (e.g., `node:24-slim`, `nginx:1.27-alpine`) per `approved-tech-stack.md` Version Policy. Do NOT use the literal `:latest` tag.
- nginx MUST run as non-root user (UID ≥ 1000). The container listens on port 8080 since non-root users cannot bind to privileged ports (< 1024).

---

## K8s Manifest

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
      securityContext:
        runAsNonRoot: true
        runAsUser: 1001
        runAsGroup: 1001
        fsGroup: 1001
      containers:
      - name: ui
        image: <registry>/ui:latest
        ports: [{containerPort: 8080}]
        env:
        # Topology A: use AGENT_API_URL; Topology B: use BACKEND_API_URL
        - name: AGENT_API_URL          # or BACKEND_API_URL for Topology B
          value: "https://<tfo-apigw-host>/<app-path>"
        resources:
          requests: {cpu: 100m, memory: 128Mi}
          limits: {cpu: 200m, memory: 192Mi}
        securityContext:
          allowPrivilegeEscalation: false
          readOnlyRootFilesystem: false
          capabilities:
            drop: [ALL]
        resources:
          requests: {cpu: 100m, memory: 128Mi}
          limits: {cpu: 500m, memory: 256Mi}
        livenessProbe:
          httpGet: {path: /health, port: 8080}
          periodSeconds: 20
        readinessProbe:
          httpGet: {path: /health, port: 8080}
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata: {name: ui-service}
spec:
  selector: {app: ui}
  ports: [{port: 80, targetPort: 8080}]
  type: LoadBalancer   # or use Ingress
```

---

## Ingress (Alternative to LoadBalancer)

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ui-ingress
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  rules:
  - host: app.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: ui-service
            port:
              number: 80
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: agent-service
            port:
              number: 8000
```

---

## Design Notes

- Keep the UI container as lightweight as possible — it's just nginx + static files
- nginx runs as non-root (UID 1001) on port 8080 — the Service maps external port 80 to container port 8080
- Base images MUST use the latest LTS/stable version pinned to the major version per `approved-tech-stack.md` Version Policy — never use the literal `:latest` tag
- **Hosting**: MUST use managed Kubernetes (AKS or GKE). Self-hosted K8s on VMs (cloud or on-prem) is NOT supported. Contact Enterprise Architecture for exceptions.
- No secrets should ever be in the frontend bundle — all auth flows go through the API Gateway
- Consider a CDN in front of static assets in production to reduce pod load
- If using SSR (Next.js), the container would be heavier — adjust base image and resources accordingly, but the non-root and latest-image rules still apply
- No secrets should ever be in the frontend bundle
