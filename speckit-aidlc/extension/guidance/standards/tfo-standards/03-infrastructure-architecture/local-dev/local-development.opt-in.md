# Local Development — Opt-In

**Extension**: Local Development

**Enforcement**: MANDATORY. Always generates local dev environment tailored to the active topology.

## Opt-In Prompt

```markdown
## Question: Local Development Setup
How will developers run the project locally?

A) Docker Compose — all topology-defined containers with hot-reload (recommended)
B) Docker Compose + service mocks — mock external dependencies for offline dev
C) Native (no Docker) — run each service directly on the host machine

[Answer]:
```

## After Selection

All options generate:
- `.env.example` with placeholder values
- Sample data or seed scripts for local testing
- Multi-stage Dockerfiles with `dev` and `production` targets (per LOCALDEV-05)

If **A**: `docker-compose.yml` with volume mounts, health checks, and `target: dev` for all services
If **B**: Adds mock service containers (e.g., mock LLM, mock external APIs) returning canned responses
If **C**: Generates task runner (Makefile or shell scripts) to start each service natively with reload

## Rules Enforced

| Rule | What it checks |
|------|---------------|
| LOCALDEV-01 | docker-compose.yml with all topology-defined services, health checks, depends_on ordering |
| LOCALDEV-02 | Hot-reload enabled (volume mounts + reload-capable entrypoints) |
| LOCALDEV-03 | .env.example exists, .env in .gitignore, inter-service URLs via compose DNS |
| LOCALDEV-04 | Seed data or fixtures present, auto-bootstrapped on first run |
| LOCALDEV-05 | Multi-stage Dockerfiles sharing base between dev and production stages |
