---
{"aidlc_policy": {"activation": "mandatory", "dependencies": [], "id": "approved-tech-stack", "opt_in": null, "phases": ["inception", "plan"], "triggers": ["workspace-or-policy-mandatory"]}}
---
# TfO Approved Technology Stack

## Overview

This document defines the approved technology choices for TfO solutions. All projects MUST select from these approved options unless a divergence is documented with justification and routed to the Architecture Review Board (ARB).

This is the **single source of truth** for technology selection. Other rule files reference this document rather than embedding tech choices inline.

### Classification

| Status | Meaning |
|---|---|
| **Recommended** | The default choice for new projects. Use this unless you have a specific reason not to. |
| **Accepted** | An approved alternative. No justification needed, but recommended options are preferred. |
| **Exception** | Requires documented approval from EA/ARB before use. |
| **Banned** | MUST NOT be used. Violation is a blocking finding. |

---

## Frontend

| Technology | Status | Notes |
|---|---|---|
| React (Vite) + Redux | **Recommended** | Standard TfO frontend. Use Groove 2.0 (tfo-groove) component library where available. |
| Angular | **Accepted** | Optional alternative if team has existing Angular expertise. |
| MSAL / OAuth2 Auth Code Flow + PKCE | **Required** | Mandatory for SPA authentication regardless of framework. |

---

## Backend

| Technology | Status | Notes |
|---|---|---|
| .NET (latest LTS) Web API | **Recommended** | Standard TfO backend for CRUD/enterprise applications. Always target the latest .NET LTS version. |
| Java (latest LTS, Eclipse Temurin OpenJDK) + Spring Boot | **Recommended** | Standard TfO backend for Java teams. |
| Python / FastAPI | **Accepted** | Preferred for AI/agentic workloads, data pipelines, and ML services. |
| Node.js / Express | **Accepted** | Suitable for lightweight APIs, BFF (Backend-for-Frontend), or tool services. |

---

## Database

| Technology | Status | Notes |
|---|---|---|
| PostgreSQL (managed DBaaS, latest in-life major version) | **Recommended** | Standard RDBMS for all new projects. Use Azure Database for PostgreSQL, Amazon RDS, or Google Cloud SQL. |
| Dapper (.NET micro-ORM) | **Recommended** | Standard data access for .NET projects. Parameterized SQL, not stored procedures (unless performance requires). |
| SQLKata (query builder on Dapper) | **Recommended** | For complex/portable queries in .NET projects. |
| TFO KB As A Service | **Recommended** | Managed vector store and knowledge base for semantic memory (T4) — default choice for embedding storage, similarity search, and RAG retrieval in Topology A. Provides platform-managed chunking, indexing, and tenant isolation. See TECH-PY-06. |
| EntityFramework (.NET) | **Accepted** | For bulk operations or when Dapper is insufficient. |
| MySQL (managed DBaaS) | **Accepted** | Alternative RDBMS where PostgreSQL is not feasible. |
| Azure Cosmos DB (MongoDB API) | **Accepted** | Approved NoSQL DBaaS option. Request via BPS Portal. |
| MongoDB Atlas on Azure | **Accepted** | Approved NoSQL DBaaS option. Request via BPS Portal. |
| Redis (managed — Azure Cache for Redis, AWS ElastiCache, Google Memorystore) | **Accepted** | In-memory cache and session store for agent memory (T2) and context enrichment caching. Use managed cloud-hosted instances only (no self-managed). |
| pgvector (extension on managed PostgreSQL) | **Accepted** | Alternative vector backend for semantic memory (T4) where TFO KB As A Service is not a fit — small embedding corpus, single-tenant scope, or to avoid a second managed store. The project assumes responsibility for chunking strategy, index tuning (HNSW/IVFFlat), tenant discriminator filtering, and RLS. **Note for app teams**: selecting pgvector over TFO KB As A Service should be raised with the Agentic AI ARB for review. See TECH-PY-06, PGSQL-04, PGSQL-05. |
| Azure Managed SQL Server | **Exception** | Only for PowerApps integration or specific legacy requirements. |
| DapperPlus | **Exception** | Requires EA exception for bulk update scenarios. Use EntityFramework or custom SQL instead. |
| MongoDB community / SSPL | **Banned** | License change (MIT → SSPL) prohibits use. Auto-flagged and uninstalled if found on servers. |
| Third-party vector databases (Pinecone, Weaviate, Milvus, ChromaDB, Qdrant) | **Banned** | Use TFO KB As A Service or pgvector instead. Direct use is a blocking finding under TECH-PY-06. |

---

## Platform & Infrastructure

| Technology | Status | Notes |
|---|---|---|
| Kubernetes (AKS / GKE / Alibaba ACK) | **Required** | Managed K8s only. Self-hosted K8s on VMs is unsupported. |
| Azure Container Registry (ACR) | **Recommended** | Approved container image registry. |
| Google Artifact Registry | **Recommended** | Approved container image registry. |
| Docker (multi-stage builds, non-root, Alpine/Distroless base) | **Required** | All containers must be stateless, immutable, non-root. |
| Azure DevOps Pipelines | **Recommended** | Current organization standard CI/CD platform. Pipelines defined as versioned `azure-pipelines.yml`. |
| GitHub Actions | **Accepted** | Approved CI/CD platform as the organization evaluates migration from Azure DevOps. Pipelines defined as versioned workflow YAML in `.github/workflows/`. |
| DockerHub (direct pull to production) | **Banned** | OSS/SaaS images must be mirrored to approved registry. |
| GitLab CI / Jenkins (as project CI/CD) | **Banned** | Not approved — use Azure DevOps Pipelines or GitHub Actions. |

---

## API Gateway

| Technology | Status | Notes |
|---|---|---|
| TfO-managed API Gateway | **Recommended** | Primary option. Onboard via TfO platform team. |
| Nginx API Gateway | **Accepted** | Alternative when TfO-managed gateway is not feasible (requires justification). |
| AWS API Gateway | **Accepted** | Alternative for AWS-hosted solutions (requires justification). |
| Azure API Management | **Accepted** | Alternative for Azure-hosted solutions (requires justification). |
| Kong Gateway | **Not Recommended** | Not approved for TfO solutions. |

---

## Messaging & Background Processing

| Technology | Status | Notes |
|---|---|---|
| Azure Service Bus (Queues and Topics) | **Recommended** | Point-to-point work distribution and fan-out pub/sub for Azure-hosted solutions. See INTEGRATION-01. |
| Azure Event Hubs | **Recommended** | Event streaming and high-throughput ingestion (>100 events/sec) on Azure. See INTEGRATION-04. |
| Azure Event Grid | **Accepted** | Eventing / pub/sub on Azure where Service Bus Topics are not a fit. See INTEGRATION-01. |
| AWS SQS / SNS | **Accepted** | Queue and pub/sub for AWS-hosted solutions. See INTEGRATION-01. |
| Apache Kafka (managed) | **Accepted** | Event streaming alternative to Event Hubs. Managed offerings only — no self-managed brokers. See INTEGRATION-04. |
| RabbitMQ (managed) | **Accepted** | Message queue alternative where a cloud-native broker is not available. See INTEGRATION-01. |
| Apache Airflow / Azure Data Factory | **Accepted** | Scheduled ETL and batch orchestration. See INTEGRATION-01. |
| .NET `IHostedService` / `BackgroundService` | **Recommended** | In-process background workers for .NET services. See TECH-NET-13, PERF-17. |

> **Integration pattern selection**: this table lists *approved* messaging technologies. Choosing *which* pattern (queue vs pub/sub vs streaming) is governed by the INTEGRATION-01 decision matrix.

---

## Secrets & Security

| Technology | Status | Notes |
|---|---|---|
| Azure Key Vault | **Recommended** | Primary secrets vault for Azure-hosted solutions. |
| AWS Secrets Manager | **Accepted** | For AWS-hosted solutions. |
| GCP Secret Manager | **Accepted** | For GCP-hosted solutions. |
| Kubernetes Secrets | **Accepted** | Approved vault for storing secrets at runtime within K8s clusters. Must be combined with encryption at rest (e.g., etcd encryption or Sealed Secrets). |
| Managed Identity / Workload Identity | **Required** | For vault and cloud service authentication. No static credentials. |
| TLS 1.2+ | **Required** | All transport encryption. TLS 1.0/1.1 and plaintext are banned. |
| AES-256 | **Required** | Minimum for data at rest encryption. |

---

## Observability

| Technology | Status | Notes |
|---|---|---|
| Elastic Stack (Elasticsearch / Kibana / Logstash / Beats + Kafka) | **Recommended** | Centralized logging platform. |
| Serilog (.NET) | **Recommended** | Structured JSON logging for .NET services. |
| Log4j 2 (Java) | **Recommended** | Structured JSON logging for Java services. |
| structlog / python-json-logger (Python) | **Recommended** | Structured JSON logging for Python services. |
| OpenTelemetry | **Recommended** | Distributed tracing standard. |
| Prisma | **Required** | Container image scanning. Remediation SLAs: critical/important 7d, high <30d, low 90d. |

---

## Testing

| Technology | Status | Notes |
|---|---|---|
| Jest / Vitest | **Recommended** | Frontend unit testing (React). |
| xUnit / NUnit / MSTest | **Recommended** | .NET unit testing. |
| JUnit | **Recommended** | Java unit testing. |
| pytest | **Recommended** | Python unit testing. |
| Selenium | **Accepted** | Cross-browser and accessibility automation testing for SPA Applications (React, Angular)/legacy/non-SPA projects. |
| Playwright | **Accepted** | Alternative for E2E testing for SPA applications (React, Angular)/frontend testing. |
| Tosca | **Recommended** | Model-driven E2E testing (enterprise-wide). |

---

## AI / Agentic (when applicable)

| Technology | Status | Notes |
|---|---|---|
| LangGraph / LangChain (Python) | **Accepted** | Agent orchestration for AI/agentic workloads. |
| MCP (Model Context Protocol) | **Accepted** | Tool integration layer for AI/agentic architectures. |
| TFO LLM As A Service | **Required** | Mandatory wrapper for all LLM provider access (Topology A). All LLM interactions MUST route through this service — direct calls to underlying providers are prohibited. See TECH-PY-05. |
| Azure OpenAI Service | **Accepted** | LLM provider (region-compliant). MUST be accessed via TFO LLM As A Service wrapper (see TECH-PY-05); direct API calls prohibited. |
| AWS Bedrock | **Accepted** | LLM provider (region-compliant). MUST be accessed via TFO LLM As A Service wrapper (see TECH-PY-05); direct API calls prohibited. |

> **Vector storage and knowledge base**: TFO KB As A Service, pgvector, and the banned third-party vector databases are listed under **Database** above, alongside the other persistence technologies.

---

## Cloud Providers

| Provider | Status | Notes |
|---|---|---|
| Azure | **Recommended** | Primary cloud provider for TfO. |
| GCP | **Accepted** | Approved alternative. |
| AWS | **Accepted** | Approved alternative. |

---

## Version Policy

- All technologies MUST use the **latest LTS version** where an LTS track exists
- For technologies without an LTS track (e.g., PostgreSQL, Node.js odd-numbered releases), MUST use the **latest stable/in-life major version**
- EOL or older-than-N-1 versions are **Banned**
- Base images must be rebuilt at least every 30 days

---

## Internationalizagtion and Localization Policy i18n and l10n libraries

| Technology | Status | Notes |
|---|---|---|
| react-i18next | **Recommended** | i18n library for React. |
|  Microsoft's System Globalization Namespace & Resource Files | **Recommended** | i18n libraries for .NET |
| Java Locale class found in the java.util package | **Recommended** | i18n libraries for Java |
| @angular/localize | **Recommended** | Angular i18n library |


## How This Document Is Used

- During **Requirements Analysis**: The tech stack opt-in question validates the team's choices against this list
- During **Application Design**: Architecture decisions must align with approved stack
- During **Code Generation**: Generated code uses the approved frameworks and libraries
- During **Infrastructure Design**: Manifests reference approved registries, K8s providers, and vault services
- During **Build & Test**: Pipelines use approved CI/CD platforms and scanning tools

Any technology not listed here requires an ARB exception request before use.
