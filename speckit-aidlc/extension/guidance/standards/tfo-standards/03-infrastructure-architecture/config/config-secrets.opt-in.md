# Configuration & Secrets — Opt-In

**Extension**: Configuration & Secrets

**Enforcement**: MANDATORY. Cannot be skipped.

## Opt-In Prompt

```markdown
## Question: Secrets Provider
Where will secrets (API keys, tokens) be stored?

A) AWS Secrets Manager
B) Azure Key Vault
C) GCP Secret Manager
D) Kubernetes Secrets only (no external provider)

[Answer]:
```

## Follow-Up Prompt (If A, B, or C selected)

```markdown
## Question: Secret Delivery Mechanism
How should secrets be delivered to the application at runtime?

A) External Secrets Operator (ESO) — secrets synced from vault into K8s Secrets, app reads env vars or volume mounts
B) Direct SDK access — app fetches secrets from vault at runtime using workload identity

### Trade-offs:

| Concern | A) External Secrets Operator | B) Direct SDK Access |
|---------|------------------------------|----------------------|
| App complexity | Simple — app reads env vars, no vault SDK needed | Higher — app includes vault SDK, retry logic, error handling |
| Secret freshness | Depends on ESO refresh interval; env vars require pod restart (automated via Reloader) or volume mount re-read | Always fresh — fetched on demand or with short TTL cache |
| Rotation handling | ESO updates K8s Secret automatically; pod restart or file watch needed to pick up new values | Transparent — next fetch returns rotated value |
| Infrastructure dependency | Requires ESO controller + SecretStore CRD in cluster | Requires workload identity binding (IRSA / GKE WI / Azure WI) |
| Portability | App code is cloud-agnostic (reads env vars) | App code has vault SDK dependency (can abstract behind interface) |
| Failure mode | If ESO is down, existing secrets remain valid; new rotations delayed | If vault is unreachable, app must handle gracefully (cache or fail) |
| Testing | Easy to mock — just set env vars in test | Requires vault mock/stub or test doubles for SDK client |

[Answer]:
```

## After Selection

**If A, B, or C with ESO (Follow-Up A)** — Generates:
- Configuration module with startup validation (language/framework appropriate)
- ExternalSecret CRD manifest and SecretStore configuration for the chosen cloud provider
- K8s Secret target template (populated by ESO)
- `.gitignore` entries for secret files
- Documentation of all required environment variables per container

**If A, B, or C with Direct SDK (Follow-Up B)** — Generates:
- Configuration module with startup validation (language/framework appropriate)
- Vault client abstraction module with workload identity authentication setup
- `.gitignore` entries for secret files
- Documentation of all required environment variables per container

**If D (Kubernetes Secrets only)** — Generates:
- Configuration module with startup validation (language/framework appropriate)
- K8s Secret manifest template (manually managed)
- `.gitignore` entries for secret files
- Documentation of all required environment variables per container
- Note: secrets must be created/updated via `kubectl`, Helm, or a sealed-secrets workflow — no external vault sync

## Rules Enforced

| Rule | What it checks |
|------|---------------|
| CONFIG-01 | Consistent env var naming (UPPER_SNAKE_CASE, suffixes) |
| CONFIG-02 | No hardcoded secrets anywhere in code/manifests |
| CONFIG-03 | Startup validation — fail fast on missing required config |
| CONFIG-04 | Per-environment override via Kustomize (no code changes) |
