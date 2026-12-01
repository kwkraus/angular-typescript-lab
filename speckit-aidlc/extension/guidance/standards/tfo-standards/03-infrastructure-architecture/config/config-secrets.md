---
{"aidlc_policy": {"activation": "mandatory", "dependencies": [], "id": "config-secrets", "opt_in": "tfo-standards/03-infrastructure-architecture/config/config-secrets.opt-in.md", "phases": ["inception", "plan"], "triggers": ["workspace-or-policy-mandatory"]}}
---
# Configuration & Secrets Extension

## Overview

Rules for how configuration and secrets flow across all 3 containers. Ensures no hardcoded secrets, consistent env var naming, and proper secrets management.

**Enforcement**: Applied to all containers.

---

## Rule CONFIG-01: Environment Variable Naming

**Rule**: All env vars MUST follow consistent naming:

```
# Pattern: {SCOPE}_{PURPOSE}
MCP_ENDPOINT=http://mcp-service:3000        # Service endpoint
AGENT_API_URL=http://agent-service:8000      # Service endpoint
LLM_API_KEY=sk-...                           # Secret (from K8s Secret)
LLM_MODEL=gpt-4o                             # Configuration
LLM_TEMPERATURE=0.7                          # Configuration
LOG_LEVEL=info                               # Configuration
LOG_FORMAT=json                              # Configuration
DATA_DIR=/app/data                           # Path configuration
```

**Verification**:
- All env vars are UPPER_SNAKE_CASE
- Service endpoints end with `_ENDPOINT` or `_URL`
- Secrets end with `_KEY`, `_SECRET`, or `_TOKEN`
- No env vars contain sensitive values in K8s ConfigMaps (secrets use Secrets)

---

## Rule CONFIG-02: No Hardcoded Secrets

**Rule**: Secrets MUST NEVER appear in:
- Source code
- Dockerfile
- K8s ConfigMaps
- CI/CD pipeline definitions
- Environment variable files committed to git

Secrets MUST be injected from:
- K8s Secrets (runtime)
- External Secrets Operator → AWS SM / GCP SM / Azure KV
- AWS Secrets Manager (runtime, via IAM Roles for Service Accounts / Workload Identity)
- GCP Secret Manager (runtime, via Workload Identity Federation)
- Azure Key Vault (runtime, via Managed Identity / Workload Identity)
- CI/CD environment secrets (build time)

```yaml
# GOOD — secret from K8s Secret
env:
  - name: LLM_API_KEY
    valueFrom:
      secretKeyRef:
        name: agent-secrets
        key: llm-api-key

# BAD — secret in ConfigMap
env:
  - name: LLM_API_KEY
    value: "sk-abc123..."   # ❌ NEVER
```

**Verification**:
- No secret values in any YAML, .env, or source file
- `grep -r "sk-\|api_key.*=.*['\"]" src/` returns no matches
- K8s Secrets used for all sensitive values
- `.gitignore` includes `.env`, `*.key`, `secrets/`

---

## Rule CONFIG-03: Config Validation and Type Safety at Startup

**Rule**: Every container MUST validate required config at startup for both presence AND correctness (type, format, and allowed values).

**Recommended approach**: Use a typed settings model to enforce schema validation declaratively. Manual validation is acceptable when the typed model approach is impractical (e.g., minimal scripts, no framework support), provided ALL verification criteria below are still satisfied.

```python
# src/agents/config.py
from pydantic import AnyHttpUrl, Field, field_validator
from pydantic_settings import BaseSettings
from enum import Enum


class LogLevel(str, Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class Settings(BaseSettings):
    """Application configuration with type-safe validation."""

    # Required — app will not start without these
    MCP_ENDPOINT: AnyHttpUrl = Field(description="URL to MCP service")
    LLM_API_KEY: str = Field(min_length=1, description="LLM provider API key")

    # Optional with validated defaults
    LLM_MODEL: str = Field(default="gpt-4o", description="LLM model name")
    LLM_TEMPERATURE: float = Field(
        default=0.7, ge=0.0, le=2.0, description="LLM temperature"
    )
    LOG_LEVEL: LogLevel = Field(default=LogLevel.INFO, description="Logging level")
    LOG_FORMAT: str = Field(default="json", pattern=r"^(json|text)$", description="Log output format")
    DATA_DIR: str = Field(default="/app/data", description="Path configuration")

    @field_validator("MCP_ENDPOINT")
    @classmethod
    def endpoint_must_have_scheme(cls, v):
        if not str(v).startswith(("http://", "https://")):
            raise ValueError("MCP_ENDPOINT must start with http:// or https://")
        return v

    class Config:
        env_file = None  # Never load from .env in production


def load_config() -> Settings:
    """Load and validate all configuration. Fails fast with actionable errors."""
    try:
        return Settings()
    except Exception as e:
        import sys
        print(f"FATAL: Configuration validation failed:\n{e}")
        sys.exit(1)
```

**Verification**:
- Container fails fast with clear, actionable error if required config is missing
- Optional config has documented defaults
- No silent fallback to empty strings for required values
- URL values validated as valid URLs with expected scheme (http/https)
- Numeric values validated for type and range (e.g., temperature 0.0–2.0)
- Enum values validated against an allowed set (e.g., log level in `debug|info|warning|error`)
- A typed settings model (Pydantic `BaseSettings`, or equivalent) is used where practical — manual validation is acceptable if all other criteria are met
- Validation errors produce actionable messages identifying which value failed and why

---

## Rule CONFIG-04: Per-Environment Override

**Rule**: Config MUST support per-environment values without code changes:

```yaml
# k8s/overlays/dev/configmap-patch.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: agent-config
data:
  MCP_ENDPOINT: "http://mcp-service:3000"
  LLM_MODEL: "gpt-4o-mini"       # Cheaper model for dev
  LOG_LEVEL: "debug"

# k8s/overlays/prod/configmap-patch.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: agent-config
data:
  MCP_ENDPOINT: "http://mcp-service:3000"
  LLM_MODEL: "gpt-4o"            # Full model for prod
  LOG_LEVEL: "info"
```

**Verification**:
- No if/else for environment detection in application code
- Same code runs in all environments (only config differs)
- Kustomize overlays manage per-environment patches
