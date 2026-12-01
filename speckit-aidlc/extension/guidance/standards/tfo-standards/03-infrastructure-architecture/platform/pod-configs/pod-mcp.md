# Pod Config: MCP + Tools Container

## Identity

| Field | Value |
|-------|-------|
| **Service Name** | `mcp-service` |
| **Port** | `3000` |
| **Dockerfile** | `Dockerfile` |
| **Base Image** | `node:<latest-lts>-slim` (use the latest Node.js LTS per `approved-tech-stack.md` Version Policy) |
| **Team Responsibility** | All MCP servers + tool integrations (file ops, git, build tools, etc.) |
| **Workload Type** | Stateless I/O-bound service |
| **Primary Language** | Node.js |

---

## What This Container Does

- Hosts ALL MCP servers consolidated in one container
- Provides tool integrations: file operations, git, build tools, code search, etc.
- Acts as the tool access layer — the agent calls this for all tool operations
- Communicates with external systems (APIs, databases) as needed by tools
- Start consolidated; split into multiple containers later only if deps conflict or scaling needs diverge

---

## Exposed Endpoints

| Method | Path | Purpose | Consumers |
|--------|------|---------|-----------|
| POST | `/api/v1/tools/invoke` | Invoke a tool by name | Agent |
| GET | `/api/v1/tools/list` | List all available tools | Agent |
| GET | `/api/v1/tools/{name}/schema` | Get tool input schema | Agent |
| GET | `/sse` | SSE connection for streaming tool output | Agent |
| GET | `/health` | Liveness probe | Kubernetes |
| GET | `/health/ready` | Readiness probe | Kubernetes |
| GET | `/metrics` | Prometheus metrics | Monitoring |

---

## Dependencies (Outbound Calls)

| Target | Purpose | Protocol |
|--------|---------|----------|
| File system (workspace volume) | Read/write project files | Local FS |
| Git (workspace) | Git operations (status, commit, diff, etc.) | Local CLI |
| External APIs | Third-party integrations per tool | HTTPS (egress) |
| Database (if tool requires) | SQL queries via DB tool | PostgreSQL/Redis |

---

## Allowed Callers (Inbound)

| Source | Purpose |
|--------|---------|
| Agent container (`agent-service`) | Tool invocations |

**ONLY the agent may call MCP. UI MUST NOT call MCP directly.**

---

## Constraints

- **Passive tool layer**: MCP does NOT call back to the agent — it only responds to requests
- **No LLM calls**: MCP does not make LLM inference calls (that's the agent's job)
- **No UI interaction**: MCP never communicates with the UI container
- **Stateless**: MCP doesn't hold state between requests (stateless tool execution)
- **All tool operations go through defined endpoints**: No backdoor access
- Tool schemas MUST be versioned and documented
- All tool invocations MUST be logged with correlation ID

---

## Available Tools (Example)

| Tool Name | Category | Description |
|-----------|----------|-------------|
| `read_file` | File Ops | Read file contents |
| `write_file` | File Ops | Write/create file |
| `list_directory` | File Ops | List directory contents |
| `search_files` | File Ops | Search for files by pattern |
| `grep_search` | File Ops | Search text within files |
| `git_status` | Git | Get git status |
| `git_diff` | Git | Get git diff |
| `git_commit` | Git | Create a commit |
| `run_command` | Shell | Execute shell command |
| `run_build` | Build | Run project build |
| `run_tests` | Build | Run project tests |

---

## Configuration

```yaml
# Deployment env vars
env:
  - name: WORKSPACE_PATH
    value: "/workspace"
  - name: LOG_LEVEL
    value: "info"
  - name: LOG_FORMAT
    value: "json"
  - name: MAX_TOOL_TIMEOUT
    value: "120000"   # 120 seconds max per tool invocation
```

---

## Resource Sizing

| Resource | Request | Limit | Notes |
|----------|---------|-------|-------|
| CPU | 250m | 1000m | Lighter, mostly I/O-bound (file ops, git, HTTP calls) |
| Memory | 512Mi | 1Gi | May need more if tools load large files |

---

## Scaling

| Metric | Min | Max | Trigger |
|--------|:---:|:---:|---------|
| Replicas | 2 | 6 | CPU > 70% |

---

## Dockerfile

```dockerfile
FROM node:<latest-lts>-slim
WORKDIR /app

COPY src/mcp/package.json src/mcp/package-lock.json ./
RUN npm ci --omit=dev

COPY src/mcp/ .

RUN groupadd -r appgroup && useradd -r -g appgroup appuser
USER appuser

EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
  CMD node -e "require('http').get('http://localhost:3000/health', (r) => process.exit(r.statusCode === 200 ? 0 : 1))"

CMD ["node", "mcp_server.js"]
```

---

## K8s Manifest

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
        image: <registry>/mcp:latest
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

---

## When to Split This Container

Start with all MCP servers consolidated. Split into separate containers when:

1. **Dependency conflicts**: One tool needs Python, another needs Node — can't share a container
2. **Scaling divergence**: One tool is called 100x more than others and needs its own HPA
3. **Image size**: Container image becomes too large with all tool dependencies
4. **Failure isolation**: One tool's crash shouldn't take down all other tools

When splitting:
```
mcp-service:3000  →  mcp-tools-service:3000 (file ops, git)
                  →  mcp-docs-service:8003 (documentation)
                  →  mcp-sql-service:8004 (database)
```

Update agent's env vars from single `MCP_ENDPOINT` to multiple per-tool endpoints.

---

## Design Notes

- MCP is the thinnest container conceptually — it just wraps tool access behind an HTTP API
- Keep it stateless: each tool invocation is independent
- If a tool needs workspace state (e.g., git), mount a shared volume or pass workspace context per request
- Tools should have individual timeouts — don't let a slow build command block other tool calls
