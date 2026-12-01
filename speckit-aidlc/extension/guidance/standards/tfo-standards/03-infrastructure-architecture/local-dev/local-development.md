---
{"aidlc_policy": {"activation": "mandatory", "dependencies": [], "id": "local-development", "opt_in": "tfo-standards/03-infrastructure-architecture/local-dev/local-development.opt-in.md", "phases": ["inception", "plan"], "triggers": ["workspace-or-policy-mandatory"]}}
---
# Local Development Extension

## Overview

Rules for running topology-defined containers locally using Docker Compose, with hot-reload and mock data.

**Enforcement**: Applied to all projects. The local environment mirrors the active topology (A, B, or C) defined in `cluster-architecture.md`.

---

## Rule LOCALDEV-01: Docker Compose

**Rule**: Project MUST include a `docker-compose.yml` at the project root that defines all containers for the active topology.

**Requirements**:
- All application containers from the active topology MUST be defined as services
- Infrastructure services (database, cache, message broker) MUST be included when the application depends on them
- `depends_on` with `condition: service_healthy` MUST enforce startup ordering
- Every application service MUST have a health check defined
- No hardcoded secrets — use `${VAR}` syntax loading from `.env`

**Verification**:
- `docker-compose.yml` exists at project root
- All topology-defined services are present with correct ports and env vars
- Health checks configured for dependency ordering
- `docker compose up` brings the full stack to a healthy state

---

## Rule LOCALDEV-02: Hot Reload

**Rule**: All application containers MUST support code changes without rebuilding.

**Implementation**: Mount source directories as volumes and use a reload-capable entrypoint command appropriate to the runtime (e.g., `uvicorn --reload`, `nodemon`, `dotnet watch`, framework dev server with HMR).

**Verification**:
- Source code changes reflect without `docker compose down/up`
- Development Dockerfiles or compose overrides use reload-capable commands
- Volume mounts map source directories correctly

---

## Rule LOCALDEV-03: Environment Configuration

**Rule**: A `.env.example` MUST exist documenting all required environment variables with placeholder values. Real secrets MUST never be committed.

**Requirements**:
- `.env.example` lists all variables needed to run the stack locally
- `.env` and credential files are in `.gitignore`
- Inter-service endpoint URLs use Docker Compose service DNS (e.g., `http://<service-name>:<port>`)

**`.gitignore` entries**:
```gitignore
.env
.env.local
.env.*.local
*.key
*.pem
```

**Verification**:
- `.env.example` exists with placeholder values for all required variables
- `.env` is gitignored
- `docker-compose.yml` references `${VAR}` syntax

---

## Rule LOCALDEV-04: Seed Data

**Rule**: Local development MUST include sample data sufficient to exercise the primary application flows without external dependencies.

**Requirements**:
- Sample data or database seed scripts exist in the repository
- First run of `docker compose up` bootstraps data automatically (via init scripts, migrations, or entrypoint hooks)
- No production data or real PII committed

**Verification**:
- Sample data exists and is committed
- A fresh `docker compose up` results in a usable application without manual data setup
- No production data in the repository

---

## Rule LOCALDEV-05: Dev/Prod Dockerfile Parity

**Rule**: Application containers MUST use multi-stage Dockerfiles. The `dev` and `production` stages MUST share the same base image and dependency installation. The only acceptable differences between stages are:

- Runtime command (reload server vs. production server)
- Additional dev tools (debuggers, profilers)
- Volume mounts overriding COPY'd source

**Example — .NET Backend API**:

```dockerfile
# Dockerfile.backend
# ──────────────────────────────────────────────
# Stage: base
# Shared by dev and production — same SDK, same restore.
# ──────────────────────────────────────────────
FROM mcr.microsoft.com/dotnet/sdk:8.0 AS base

WORKDIR /app

COPY *.csproj .
RUN dotnet restore

# ──────────────────────────────────────────────
# Stage: production
# Publishes a trimmed AOT-ready binary, runs on the slim runtime image.
# ──────────────────────────────────────────────
FROM base AS build
COPY . .
RUN dotnet publish -c Release -o /out

FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS production
WORKDIR /app
COPY --from=build /out .

RUN useradd -r appuser && chown -R appuser /app
USER appuser

HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD curl -f http://localhost:8080/health || exit 1

ENTRYPOINT ["dotnet", "MyApi.dll"]

# ──────────────────────────────────────────────
# Stage: dev
# Same SDK + restored deps, uses dotnet watch for hot-reload.
# Source is volume-mounted at runtime.
# ──────────────────────────────────────────────
FROM base AS dev

HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD curl -f http://localhost:8080/health || exit 1

ENTRYPOINT ["dotnet", "watch", "run", "--urls", "http://0.0.0.0:8080"]
```

**Example — React Frontend (Vite)**:

```dockerfile
# Dockerfile.ui
# ──────────────────────────────────────────────
# Stage: base
# Shared by dev and production — same Node, same deps.
# ──────────────────────────────────────────────
FROM node:20-alpine AS base

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

# ──────────────────────────────────────────────
# Stage: production
# Builds the static bundle, serves via nginx.
# ──────────────────────────────────────────────
FROM base AS build
COPY . .
RUN npm run build

FROM nginx:alpine AS production
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD wget -qO- http://localhost:80/health || exit 1

EXPOSE 80

# ──────────────────────────────────────────────
# Stage: dev
# Same Node + deps, uses Vite dev server with HMR.
# Source is volume-mounted at runtime.
# ──────────────────────────────────────────────
FROM base AS dev

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
```

**Example — docker-compose.yml usage**:

```yaml
services:
  backend:
    build:
      context: ./src/backend
      dockerfile: Dockerfile.backend
      target: dev
    ports:
      - "8080:8080"
    volumes:
      - ./src/backend:/app         # Hot-reload via dotnet watch
    environment:
      - ASPNETCORE_ENVIRONMENT=Development
      - ConnectionStrings__Default=${DATABASE_URL}
    depends_on:
      db:
        condition: service_healthy

  ui:
    build:
      context: ./src/ui
      dockerfile: Dockerfile.ui
      target: dev
    ports:
      - "5173:5173"
    volumes:
      - ./src/ui:/app              # HMR via Vite dev server
      - /app/node_modules          # Preserve container's node_modules
    environment:
      - VITE_API_URL=http://backend:8080
    depends_on:
      - backend

  db:
    image: postgres:16-alpine
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: app_local
      POSTGRES_USER: dev_user
      POSTGRES_PASSWORD: dev_password
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U dev_user"]
      interval: 5s
      timeout: 3s
      retries: 5
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

**Why this matters**: When dev and production share the same base + dependency layer, "works on my machine" bugs caused by OS-level differences, missing system libraries, or dependency version drift are eliminated. The only variable is the runtime command.

**Verification**:
- Dockerfile has at least two stages (`base` → `production`, `base` → `dev`)
- Both `dev` and `production` stages inherit from the same `base` stage
- `docker-compose.yml` explicitly sets `target: dev`
- Source changes use hot-reload (volume mount); dependency changes require rebuild (acceptable)
- Production image does NOT contain dev tools (debugpy, nodemon, etc.)

---

## Quick Start Template

```bash
# First time
cp .env.example .env       # Fill in your values
docker compose build

# Daily use
docker compose up           # Start all services
docker compose logs -f      # Tail logs
docker compose down         # Stop all services
```
