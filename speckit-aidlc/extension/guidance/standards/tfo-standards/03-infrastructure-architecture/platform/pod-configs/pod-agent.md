# Pod Config: Agent Container

## Identity

| Field | Value |
|-------|-------|
| **Service Name** | `agent-service` |
| **Port** | `8000` |
| **Dockerfile** | `Dockerfile` |
| **Base Image** | `python:<latest-lts>-slim` (use the latest Python LTS per `approved-tech-stack.md` Version Policy) |
| **Team Responsibility** | Agent orchestration logic, LLM calls, spec-driven dev loop |
| **Workload Type** | Stateless compute (CPU/memory heavy) |
| **Primary Language** | Python |

---

## What This Container Does

- Hosts the agent orchestration logic
- Makes LLM calls (OpenAI, Anthropic, etc.) for code generation and reasoning
- Runs the spec-driven development loop (read spec → plan → execute via MCP tools → validate)
- Coordinates tool invocations through the MCP container
- Contains local Python tools (`src/agents/tools/`) for lightweight in-process utilities
- Reads API keys from Secret Manager at runtime

---

## Exposed Endpoints

| Method | Path | Purpose | Consumers |
|--------|------|---------|-----------|
| POST | `/api/v1/execute` | Execute an agent task | UI |
| POST | `/api/v1/execute/stream` | Execute with SSE streaming | UI |
| GET | `/api/v1/status/{taskId}` | Get task execution status | UI |
| POST | `/api/v1/cancel/{taskId}` | Cancel a running task | UI |
| POST | `/api/v1/specs/run` | Run a spec-driven workflow | UI |
| GET | `/api/v1/tools/list` | List available tools (proxied from MCP) | UI |
| GET | `/health` | Liveness probe | Kubernetes |
| GET | `/health/ready` | Readiness probe | Kubernetes |
| GET | `/metrics` | Prometheus metrics | Monitoring |

---

## Dependencies (Outbound Calls)

| Target | Endpoint | Purpose | Protocol |
|--------|----------|---------|----------|
| MCP + Tools container | `http://mcp-service:3000` | Tool invocations (file ops, git, build, search) | HTTP |
| Secret Manager | AWS SM / Azure KV / K8s Secrets | LLM API keys, credentials | Native SDK |
| LLM Provider | `https://api.openai.com` (or equivalent) | LLM inference calls | HTTPS (egress) |

---

## Allowed Callers (Inbound)

| Source | Purpose |
|--------|---------|
| UI container (`ui-service`) | Frontend calls agent API |

---

## Constraints

- **NO direct file system operations**: All file read/write MUST go through MCP tools
- **NO direct git operations**: All git commands MUST go through MCP tools
- **NO direct database access**: If needed, go through MCP tools
- **LLM calls ARE allowed**: This is the agent's core job
- **Local Python tools ARE allowed**: `src/agents/tools/` for in-process utilities (text parsing, validation, formatting) — no I/O, no side effects
- **Secret Manager access IS allowed**: Agent reads its own API keys
- MCP endpoint MUST be read from `MCP_ENDPOINT` env var (never hardcoded)
- Circuit breaker + timeout MUST be configured for MCP calls
- Correlation ID MUST be propagated to MCP on every call

---

## Configuration

```yaml
# Deployment env vars
env:
  - name: MCP_ENDPOINT
    value: "http://mcp-service:3000"
  - name: LLM_API_KEY
    valueFrom:
      secretKeyRef:
        name: agent-secrets
        key: llm-api-key
  - name: LOG_LEVEL
    value: "info"
  - name: LOG_FORMAT
    value: "json"
```

---

## Resource Sizing

| Resource | Request | Limit | Notes |
|----------|---------|-------|-------|
| CPU | 500m | 2000m | Heavy: LLM call orchestration, response parsing |
| Memory | 1Gi | 2Gi | Holds conversation context, spec state in memory |

---

## Scaling

| Metric | Min | Max | Trigger |
|--------|:---:|:---:|---------|
| Replicas | 2 | 8 | CPU > 70% OR custom metric (active_tasks > 5/pod) |

---

## Dockerfile

```dockerfile
FROM python:<latest-lts>-slim
WORKDIR /app

COPY src/agents/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/agents/ .

RUN useradd -r -s /bin/false appuser
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["python", "agent_server.py"]
```

---

## K8s Manifest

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

## Design Notes

- Agent is the heaviest container (LLM calls, context management)
- If you need multiple agent types later, split into `agent-code-service`, `agent-review-service`, etc.
- Consider startup probes with longer delays if the agent loads large models or warms caches
- The agent is stateless — task state can be stored externally if needed (via MCP → database tool)
