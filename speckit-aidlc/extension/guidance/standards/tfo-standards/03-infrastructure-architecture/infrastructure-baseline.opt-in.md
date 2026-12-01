# Infrastructure Baseline — Opt-In

**Extension**: Infrastructure Baseline (Infrastructure & Deployment)

**Enforcement**: Part 1 (Container Architecture) and Part 2 (Dockerfile Standards) are ALWAYS mandatory. Parts 3–5 (Build, Deploy, K8s) are configured by the questions below.

---

## What Is Always Enforced (No Opt-In Needed)

These rules from `infrastructure-baseline.md` apply to EVERY project regardless of answers:

| Part | What | Why |
|------|------|-----|
| Part 1 — Container Architecture | 3-container model, directory layout, mapping rules | Core structural decision — can't skip |
| Part 2 — Dockerfile Standards | Pinned images, HEALTHCHECK, no secrets | Basic hygiene — always required |
| Part 5 — SOP Inference | Verb → container mapping table | Needed for correct decomposition |
| Part 7 — Violation Detection | Blocking checks | Safety net — always active |

---

## Opt-In Questions (configure Parts 3, 4, and K8s depth)

### Question INF-01: Cloud Provider & Registry (MANDATORY)

```markdown
## Question: Cloud Provider & Container Registry
Where will your container images be stored and deployed?

A) Azure — ACR (Azure Container Registry) + AKS (Azure Kubernetes Service)
B) AWS — ECR (Elastic Container Registry) + EKS (Elastic Kubernetes Service)
C) GCP — Artifact Registry + GKE (Google Kubernetes Engine)
D) Local only — no cloud registry, docker-compose for local dev (prototype/MVP)
E) Self-hosted — private registry + bare-metal or on-prem K8s

[Answer]:
```

**Impact**:
- A → Generates ACR login, AKS kubectl config, Azure service connections
- B → Generates ECR login, EKS kubeconfig, AWS IAM roles
- C → Generates Artifact Registry auth, GKE gcloud config
- D → Skips Parts 3 & 4 entirely; only docker-compose generated
- E → Generic registry config, user provides details

---

### Question INF-02: CI/CD Platform (MANDATORY unless D above)

```markdown
## Question: CI/CD Platform
Azure DevOps Pipelines and GitHub Actions are the organization's two approved CI/CD platforms (see CICD-08 and `02-technical-architecture/stack/approved-tech-stack.md`). The organization currently standardizes on Azure DevOps; GitHub Actions is approved as an emerging alternative. Which will this project use?

A) Azure DevOps Pipelines (current organization standard)
B) GitHub Actions
C) None yet — generate both Azure DevOps and GitHub Actions templates, I'll decide later

[Answer]:
```

**Impact**:
- A → `azure-devops/build-push-pipeline.yml` + `azure-pipelines.yml`
- B → `.github/workflows/build-push.yml` + `deploy.yml` (also copied to repo root `.github/workflows/`)
- C → Both Azure DevOps and GitHub Actions files generated as templates

---

### Question INF-03: Deployment Environments (MANDATORY unless INF-01 = D)

```markdown
## Question: Deployment Environments
How many environments do you deploy to?

A) Single environment (just production — simple setup)
B) Two environments (dev + prod — standard)
C) Three environments (dev + staging + prod — enterprise)
D) Four+ environments (dev + staging + UAT + prod — regulated)

[Answer]:
```

**Impact**:
- Determines number of Kustomize overlays / environment-specific configs
- Determines manual approval gates in pipeline
- A → No gates, direct deploy
- B → Auto-deploy to dev, manual gate for prod
- C → Auto dev, auto staging, manual prod
- D → Auto dev, manual staging, manual UAT, manual prod

---

### Question INF-04: Kubernetes Hardening Level (MANDATORY unless INF-01 = D)

```markdown
## Question: Kubernetes Security & Hardening
What level of K8s security do you need?

A) Basic — resource limits + health probes + namespace isolation (good for dev/staging)
B) Standard — Basic + NetworkPolicies + PodSecurityStandards + RBAC (production-ready)
C) Hardened — Standard + PodDisruptionBudgets + SecurityContext (runAsNonRoot, readOnlyRootFilesystem, no privileged) + image pull policies (production, compliance)

[Answer]:
```

**Impact on generated K8s manifests**:

| Feature | Basic | Standard | Hardened |
|---------|:-----:|:--------:|:--------:|
| `resources.requests` + `resources.limits` | ✓ | ✓ | ✓ |
| `livenessProbe` + `readinessProbe` | ✓ | ✓ | ✓ |
| `namespace.yaml` | ✓ | ✓ | ✓ |
| `NetworkPolicy` (deny-all + explicit allow) | | ✓ | ✓ |
| `PodSecurityStandard` labels (restricted) | | ✓ | ✓ |
| ServiceAccount with minimal RBAC | | ✓ | ✓ |
| `securityContext.runAsNonRoot: true` | | | ✓ |
| `securityContext.readOnlyRootFilesystem: true` | | | ✓ |
| `securityContext.allowPrivilegeEscalation: false` | | | ✓ |
| `PodDisruptionBudget` (minAvailable: 1) | | | ✓ |
| `imagePullPolicy: Always` | | | ✓ |
| `automountServiceAccountToken: false` | | | ✓ |

---

### Question INF-05: Build Pipeline Hardening (MANDATORY unless INF-01 = D)

```markdown
## Question: Build Pipeline Security Checks
What security checks should the build pipeline include?

A) Basic — Dockerfile lint (Hadolint) + syntax check only
B) Standard — Basic + container image vulnerability scan (Trivy) + base image pinning check
C) Full — Standard + secret scanning (TruffleHog) + SBOM generation + license compliance check

[Answer]:
```

**Impact on generated pipeline**:

| Check | Basic | Standard | Full |
|-------|:-----:|:--------:|:----:|
| Hadolint Dockerfile lint | ✓ | ✓ | ✓ |
| `docker build --check` syntax | ✓ | ✓ | ✓ |
| `:latest` base image rejection | ✓ | ✓ | ✓ |
| Trivy container scan (HIGH/CRITICAL fail) | | ✓ | ✓ |
| HEALTHCHECK presence check | | ✓ | ✓ |
| TruffleHog secret detection | | | ✓ |
| SBOM generation (Syft/Trivy) | | | ✓ |
| License compliance (deny GPL in prod) | | | ✓ |

---

### Question INF-06: Scaling & Availability (OPTIONAL)

```markdown
## Question: Scaling Requirements
What scaling and availability does this spec need?

A) Single replica — no scaling (dev/prototype)
B) HPA (Horizontal Pod Autoscaler) — scale on CPU/memory (standard production)
C) KEDA — event-driven scaling on custom metrics (queue depth, request count)
D) Fixed replicas — manually set replica count, no autoscaler

If B or C, provide minimum and maximum replicas per container:
  Agent: min=__, max=__
  MCP:   min=__, max=__
  UI:    min=__, max=__

[Answer]:
```

**Impact**:
- A → `replicas: 1` in manifests, no HPA
- B → HPA manifest generated with CPU/memory targets
- C → KEDA ScaledObject generated with custom triggers
- D → Fixed replicas in manifest, no autoscaler

---

## Summary: What Gets Generated Based on Answers

| Answer Combination | Generated Artifacts |
|---|---|
| INF-01=D (local only) | docker-compose.yml only, no k8s, no pipelines |
| INF-01=A, INF-02=A | Azure ACR + AKS via Azure DevOps pipelines |
| INF-01=B, INF-02=B | AWS ECR + EKS via Azure DevOps pipelines |
| INF-04=C (hardened) | Full security context, PDB, network policies |
| INF-05=C (full) | All security scans + SBOM + license check |

---

## How This Connects to Other Extensions

```
core-workflow.md (entry point)
    │
    ├── ALWAYS loads: infrastructure-baseline.md (Parts 1, 2, 5, 7)
    │
    └── Opt-in configures:
        ├── Part 3 (Build Pipeline) ← INF-02, INF-05
        ├── Part 4 (Deploy Pipeline) ← INF-01, INF-03
        └── K8s manifests depth ← INF-04, INF-06
```

Layer extensions (`agent/`, `mcp-tools/`, `ui/`) handle WHAT goes in each container.
The infrastructure baseline handles HOW those containers are built, secured, and deployed.

---

## Validation at Infrastructure Design Stage

When the AI generates K8s manifests and pipelines, validate against answers:

- If INF-04 = C → every pod MUST have full securityContext (blocking if missing)
- If INF-05 = C → pipeline MUST include TruffleHog + SBOM (blocking if missing)
- If INF-03 = C → three Kustomize overlays MUST exist (blocking if missing)
- If INF-01 = A → ACR-specific secrets MUST be documented (blocking if missing)
- Deploy order MUST be MCP → Agent → UI regardless of answers (always blocking)
