---
{"aidlc_policy": {"activation": "source", "dependencies": ["security-baseline"], "id": "security-encryption", "opt_in": "tfo-standards/06-security-architecture/encryption/security-encryption.opt-in.md", "phases": ["inception", "plan"], "triggers": ["encryption, data protection, or sensitive information"]}}
---
# Encryption & Data Protection Security Rules

## Overview

These encryption and data protection rules are MANDATORY cross-cutting constraints that apply across all AI-DLC phases. They codify the enterprise standards for data encryption, secrets management, and PII protection — particularly in systems that interact with Large Language Models (LLMs) or AI services. They are not optional guidance — they are hard constraints that stages MUST enforce when generating questions, producing design artifacts, generating code, and presenting completion messages.

**Enforcement**: At each applicable stage, the model MUST verify compliance with these rules before presenting the stage completion message to the user.

### Blocking Security Finding Behavior

A **blocking security finding** means:
1. The finding MUST be listed in the stage completion message under a "Security Findings" section with the ENCRYPT rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the ENCRYPT rule ID, description, and stage context

If an ENCRYPT rule is not applicable to the current project (e.g., ENCRYPT-01 when no LLM integration exists), mark it as **N/A** in the compliance summary — this is not a blocking finding.

### Default Enforcement

All rules in this document are **blocking** by default. If any rule's verification criteria are not met, it is a blocking security finding — follow the blocking finding behavior defined above.

### Verification Criteria Format

Verification items in this document are plain bullet points describing compliance checks. They are distinct from the `- [ ]` / `- [x]` progress-tracking checkboxes used in stage plan files. Each item should be evaluated as compliant or non-compliant during review.

---

## Rule ENCRYPT-01: PII Anonymization Before LLM Transmission

**Rule**: Any PII data — including text and images — MUST be anonymized or masked before being sent to any Large Language Model (LLM) or external AI service. No identifiable personal information may leave the application boundary in prompts, context windows, or training data.

Requirements:
- **Text PII detection**: All text payloads sent to LLMs MUST pass through a PII detection and anonymization pipeline that identifies and masks/replaces: names, email addresses, phone numbers, national IDs, financial account numbers, addresses, dates of birth, and other jurisdiction-specific PII categories
- **Image PII detection**: Images sent to multi-modal LLMs MUST be processed to detect and redact visible PII (faces, ID documents, handwritten personal data, license plates, screen captures containing PII)
- **Reversible tokenization**: Where the application needs to reconstruct original data from LLM responses, use reversible tokenization (replace PII with consistent tokens that can be mapped back internally) rather than irreversible masking
- **Audit trail**: Every anonymization operation MUST be logged with: timestamp, data category detected, anonymization method applied, and destination service
- **No raw PII in prompts**: System prompts, user prompts, and few-shot examples MUST NOT contain real PII — use synthetic data for examples

**Verification**:
- A PII detection/anonymization pipeline exists in the data flow before LLM API calls
- Text payloads are scanned for all applicable PII categories before transmission
- Images are processed for PII redaction before transmission to multi-modal models
- No real PII appears in system prompts, few-shot examples, or static prompt templates
- Anonymization operations are logged with category, method, and timestamp
- Unit/integration tests verify PII is not present in outbound LLM requests

---

## Rule ENCRYPT-02: Secrets Storage in Managed Vault Services

**Rule**: All secrets, passwords, API keys, certificates, and sensitive configuration values MUST be stored in a managed secrets vault service. No secrets may exist in source code, environment variable files committed to version control, or plaintext configuration.

Approved vault services:
- **Azure**: Azure Key Vault
- **AWS**: AWS Secrets Manager (or AWS Systems Manager Parameter Store SecureString)
- **GCP**: Google Cloud Secret Manager
- **Kubernetes**: Kubernetes Secrets (must be combined with encryption at rest for etcd and restricted via RBAC)

Requirements:
- **Mandatory vault storage**: All secrets (database passwords, API keys, encryption keys, service account credentials, certificates, connection strings with credentials) MUST be stored in the platform's managed vault service
- **No plaintext secrets**: Secrets MUST NOT appear in source code, committed `.env` files, CI/CD pipeline definitions, Docker images, or infrastructure-as-code templates as plaintext values
- **Access policies**: Vault access MUST be restricted via IAM policies following least privilege — only the specific service/identity that needs a secret should be able to read it
- **Rotation**: Secrets MUST support automated rotation where the vault service provides it — define rotation schedules appropriate to the secret type
- **Versioning**: Vault configurations MUST enable versioning so that secret rollback is possible without data loss
- **Audit logging**: All secret access (read, write, rotate, delete) MUST be logged via the vault's native audit logging

**Verification**:
- All secrets are stored in Azure Key Vault, AWS Secrets Manager, or GCP Secret Manager (as applicable to the deployment platform)
- No secrets appear in source code, committed configuration files, or container images
- Vault access policies follow least privilege — scoped to specific identities and specific secrets
- Secret rotation is configured where supported by the vault service
- Vault audit logging is enabled
- CI/CD pipelines retrieve secrets from the vault at runtime — not baked into build artifacts

---

## Rule ENCRYPT-03: Generic Secrets Vault Connector Abstraction

**Rule**: The application MUST implement a generic connector abstraction layer for secrets vault access, enabling portability across cloud providers (Azure Key Vault, AWS Secrets Manager, GCP Secret Manager) without code changes to consuming services.

Requirements:
- **Provider-agnostic interface**: A unified secrets client interface MUST be defined that abstracts vault operations (get secret, set secret, rotate secret, list secrets) independent of the underlying provider
- **Pluggable implementations**: Concrete implementations MUST exist for each target vault service (Azure Key Vault, AWS Secrets Manager, GCP Secret Manager) behind the common interface
- **Configuration-driven selection**: The active vault provider MUST be selectable via configuration (environment variable or configuration file) — not hardcoded in application logic
- **Caching with TTL**: Retrieved secrets SHOULD be cached in-memory with a configurable TTL to reduce vault API calls, with cache invalidation on rotation events
- **Error handling**: Vault connector MUST handle transient failures (network timeouts, throttling) with retry logic and circuit breaker patterns
- **No provider leakage**: No vault-provider-specific types, exceptions, or SDKs should be exposed outside the connector module — consuming code interacts only with the generic interface

**Verification**:
- A generic secrets client interface exists (e.g., `ISecretsProvider`, `SecretsClient` abstract class)
- Implementations exist for Azure Key Vault, AWS Secrets Manager, and GCP Secret Manager
- Vault provider selection is configuration-driven — changing providers requires no code changes in business logic
- Provider-specific SDKs are isolated within their respective connector implementations
- Error handling includes retry logic for transient failures
- Consuming services import only the generic interface, never provider-specific types

---

## Rule ENCRYPT-04: PII/Sensitive Data Filtering Before Context Injection

**Rule**: All data injected into AI/LLM context (RAG retrieval results, database query results, document chunks, user history, memory recall) MUST pass through a sensitive data filtering pipeline before injection into the prompt context window.

Requirements:
- **Pre-injection filtering**: Every data retrieval path that feeds into an LLM context window MUST include a filtering step that detects and removes/masks PII and sensitive data
- **Scope of filtering**: Filtering MUST cover:
  - RAG (Retrieval-Augmented Generation) document chunks
  - Database query results used as context
  - User conversation history injected as context
  - Agent memory/state retrieved for context
  - External API responses incorporated into prompts
- **Configurable sensitivity levels**: The filtering pipeline MUST support configurable sensitivity levels (e.g., strict — remove all PII; moderate — mask but retain structure; permissive — flag but allow) selectable per use case
- **Allowlisting**: Specific data fields explicitly approved for context injection (e.g., non-sensitive metadata) MAY bypass filtering, but MUST be documented in a maintained allowlist
- **Performance**: Filtering MUST not introduce unacceptable latency — implement efficient scanning (compiled regex, trie-based matching, or ML-based NER as appropriate to accuracy requirements)
- **Metrics**: Track and report: number of items filtered, categories detected, false positive rate (via periodic sampling)

**Verification**:
- A data filtering pipeline exists in the path between data retrieval and LLM context injection
- RAG retrieval results pass through the filter before prompt assembly
- Database query results used as context pass through the filter
- User history and agent memory pass through the filter before context injection
- Sensitivity levels are configurable per use case or endpoint
- An allowlist of approved non-sensitive fields is documented and maintained
- Filtering does not bypass any data source that feeds into LLM context

---

## Rule ENCRYPT-05: Encryption Standards for Data at Rest and in Transit

**Rule**: All data — both at rest and in transit — MUST be encrypted using approved cryptographic algorithms meeting minimum strength requirements.

### Encryption at Rest

- **Algorithm**: AES-256 (Advanced Encryption Standard with 256-bit key length) is the minimum acceptable symmetric encryption algorithm for data at rest
- **Key management**: Encryption keys MUST be managed through the platform's managed key service (Azure Key Vault, AWS KMS, GCP Cloud KMS) — no application-managed encryption keys stored alongside data
- **Scope**: All persistent data stores MUST have encryption at rest enabled:
  - Databases (relational and NoSQL)
  - Object/blob storage
  - File systems and disk volumes
  - Message queues and event streams (persistent messages)
  - Backup and archive storage
  - Cache stores with persistence enabled
- **Customer-managed keys (CMK)**: For sensitive workloads, customer-managed keys MUST be used instead of platform-managed keys where the threat model requires it

### Encryption in Transit

- **Protocol**: TLS 1.2 or greater MUST be enforced on all network communication — TLS 1.0 and 1.1 are prohibited
- **Cipher suites**: Only strong cipher suites MUST be permitted — no RC4, DES, 3DES, or NULL ciphers
- **Certificate validation**: TLS certificate validation MUST NOT be disabled in any environment (including development) — use properly issued certificates (internal CA for dev, public CA for production)
- **Internal traffic**: Service-to-service communication within the same network MUST also use TLS — "internal traffic is trusted" is not an acceptable justification for plaintext communication
- **HTTP Strict Transport Security**: All web endpoints MUST enforce HSTS with a minimum max-age of 31536000 seconds (1 year)

### Hashing

- **Algorithm**: SHA-2 family (SHA-256, SHA-384, SHA-512) MUST be used for all hashing operations — SHA-1 and MD5 are prohibited for security-sensitive use
- **Password hashing**: Passwords MUST use adaptive hashing algorithms (bcrypt, scrypt, Argon2) — SHA-2 alone is NOT acceptable for password storage (it is not adaptive)
- **Integrity verification**: File integrity, checksum validation, and HMAC operations MUST use SHA-256 or stronger

**Verification**:
- All data stores have encryption at rest enabled with AES-256 or equivalent
- Encryption keys are managed through a managed key service (not stored in application code or config)
- All network communication enforces TLS 1.2+ — no TLS 1.0/1.1 or plaintext HTTP in production
- TLS certificate validation is not disabled anywhere in the codebase
- Internal service-to-service communication uses TLS
- Hashing operations use SHA-256 or stronger — no SHA-1 or MD5 for security purposes
- Password storage uses adaptive algorithms (bcrypt, scrypt, Argon2) — not raw SHA-2
- HSTS headers are configured with max-age ≥ 31536000
- No weak cipher suites are permitted in TLS configuration

---

## Rule ENCRYPT-06: Data Classification and Sensitivity Labeling

**Rule**: All data processed by the application MUST be classified according to a defined sensitivity taxonomy. Data classification drives encryption key selection, access control, retention, and PII filtering behavior.

Requirements:
- **Classification taxonomy**: Define a data classification scheme with at minimum 4 levels:
  - **Public**: Non-sensitive, freely shareable (e.g., public job postings)
  - **Internal**: Not sensitive but not for external distribution (e.g., org charts, department names)
  - **Confidential**: Sensitive business data requiring access control (e.g., performance reviews, salary bands, interview feedback)
  - **Restricted**: Highly sensitive data requiring maximum protection (e.g., individual salary, SSN/tax ID, medical records, disciplinary actions, termination records)
- **Classification at source**: Data MUST be classified at the point of creation or ingestion — not retroactively
- **Label propagation**: Classification labels MUST propagate through data pipelines — if restricted data is included in a derived dataset, the derived dataset inherits the highest classification level
- **Classification-driven controls**: Encryption strength, access control granularity, retention periods, and PII filtering strictness MUST be tied to classification level
- **HR data categories**: The following employee data categories MUST be classified as Confidential or Restricted:
  - Compensation and benefits data (Restricted)
  - Performance evaluations and disciplinary records (Restricted)
  - Medical/health information (Restricted)
  - Personal identification numbers (SSN, tax ID, passport) (Restricted)
  - Contact information (Confidential)
  - Employment history and role data (Confidential)
  - Demographic data (Confidential)

**Verification**:
- A documented data classification taxonomy exists with at least 4 levels
- All data stores and data entities have assigned classification levels
- Classification labels are enforced in data pipelines (label propagation)
- Access controls, encryption, and retention vary by classification level
- HR/employee data categories are explicitly classified at Confidential or Restricted levels
- No Restricted data is processed without maximum protection controls applied

---

## Rule ENCRYPT-07: Data Residency and Sovereignty

**Rule**: Employee and HR data MUST comply with data residency requirements dictated by applicable jurisdictions. Data MUST NOT be stored or processed in regions that violate regulatory requirements.

Requirements:
- **Jurisdiction mapping**: Document which employee populations are subject to which data residency regulations (GDPR for EU employees, CCPA for California residents, PIPL for Chinese employees, etc.)
- **Storage region enforcement**: Data stores containing employee data MUST be provisioned in compliant regions — infrastructure-as-code MUST enforce region constraints
- **Processing region enforcement**: Data processing (including AI/LLM inference) MUST occur in compliant regions — no employee data may be sent to LLM endpoints hosted in non-compliant jurisdictions
- **Cross-border transfer controls**: If data must cross jurisdictional boundaries, appropriate legal mechanisms MUST be in place (Standard Contractual Clauses, adequacy decisions, binding corporate rules)
- **Region-aware routing**: Multi-tenant applications serving employees in different jurisdictions MUST route data to region-appropriate storage and processing infrastructure
- **LLM endpoint selection**: When sending data (even anonymized) to LLM services, the LLM endpoint region MUST comply with the data's residency requirements

**Verification**:
- Data residency requirements are documented per employee population/jurisdiction
- Infrastructure-as-code enforces storage region constraints for employee data
- No employee data is stored in or processed by services in non-compliant regions
- Cross-border data transfers have documented legal basis
- LLM service endpoints are provisioned in compliant regions
- Multi-tenant routing ensures jurisdictional compliance per tenant

---

## Rule ENCRYPT-08: Data Retention and Right to Erasure

**Rule**: Employee data MUST have defined retention periods and the system MUST support complete data erasure upon valid request (right to be forgotten/right to erasure under GDPR Article 17).

Requirements:
- **Retention schedules**: Every category of employee data MUST have a documented retention period based on legal requirements and business necessity
- **Automated expiration**: Data MUST be automatically marked for deletion or archived when the retention period expires — no indefinite storage without explicit legal basis
- **Complete erasure**: Upon a valid erasure request, the system MUST delete the employee's data from:
  - All primary data stores
  - Backup and archive systems (within defined backup rotation windows)
  - Search indices and caches
  - AI/LLM training data, fine-tuning datasets, and vector embeddings
  - Agent memory and conversation history
  - Audit logs (unless legally required to retain — in which case, pseudonymize)
- **Erasure verification**: The system MUST provide a verifiable confirmation that erasure is complete across all systems
- **Retention exceptions**: Document legal holds or regulatory requirements that override erasure requests — with justification and expiration
- **Embedding/vector deletion**: When employee data is deleted, any vector embeddings derived from that data in RAG systems MUST also be deleted or re-generated without the deleted data

**Verification**:
- Retention schedules are defined for all employee data categories
- Automated retention enforcement exists (expiration flags, scheduled cleanup jobs)
- Erasure workflow covers all data stores including backups, caches, indices, and AI systems
- Vector embeddings derived from deleted employee data are removed from RAG stores
- Agent memory referencing deleted employees is purged
- Erasure completion is verifiable and auditable
- Legal hold exceptions are documented with justification and expiration dates

---

## Rule ENCRYPT-09: Prompt Injection Prevention for Sensitive Data

**Rule**: Applications integrating LLMs with access to employee/HR data MUST implement prompt injection defenses to prevent unauthorized data exfiltration or manipulation through crafted inputs.

Requirements:
- **Input sanitization**: All user inputs that become part of LLM prompts MUST be sanitized to neutralize injection attempts (role overrides, delimiter injection, context manipulation)
- **Instruction-data separation**: System instructions MUST be clearly separated from user-supplied data — use structured prompt formats that distinguish instruction context from data context
- **Indirect injection protection**: Data retrieved from external sources (documents, databases, RAG results) and injected into prompts MUST be scanned for embedded injection attempts before inclusion
- **Canary/tripwire detection**: Include canary tokens in system prompts to detect when the LLM has been manipulated into revealing system instructions
- **Output guardrails**: LLM outputs MUST be validated before being returned to users — detect and block responses that contain system prompt leakage, data beyond the user's authorization scope, or content that violates data classification rules
- **Agent action validation**: When LLM/agent systems can trigger actions (database queries, API calls, tool invocations), the proposed action MUST be validated against the user's authorization scope before execution
- **Fail-closed on detection**: If a prompt injection attempt is detected, the system MUST reject the request and log the incident — not attempt to "work around" the injection

**Verification**:
- Input sanitization pipeline exists for user inputs before prompt assembly
- Prompt structure clearly separates system instructions from user-supplied data
- RAG-retrieved documents are scanned for embedded injection attempts
- Output validation prevents leakage of data beyond user's authorization scope
- Agent actions are validated against user permissions before execution
- Prompt injection attempts are logged as security incidents
- System fails closed on injection detection (request rejected, not partially processed)

---

## Rule ENCRYPT-10: LLM Output Validation and Data Leakage Prevention

**Rule**: All LLM-generated outputs MUST be validated before delivery to ensure no sensitive data leakage, no unauthorized data access, and no policy violations.

Requirements:
- **Output PII scanning**: LLM responses MUST be scanned for PII/sensitive data before returning to the user — even if input data was anonymized, the LLM may reconstruct or hallucinate PII
- **Authorization-scoped output**: LLM responses MUST NOT contain data that the requesting user is not authorized to access — if the LLM's context contains data from multiple authorization scopes, output filtering MUST enforce the requester's scope
- **Cross-tenant leakage prevention**: In multi-tenant deployments, LLM responses MUST be validated to ensure no data from Tenant A appears in responses to Tenant B
- **Sensitive data patterns**: Define and enforce output scanning for:
  - Employee identifiers (employee IDs, SSNs, tax IDs)
  - Compensation data (specific salary figures, bonus amounts)
  - Medical/health information
  - Authentication credentials or tokens
  - Internal system details (connection strings, internal URLs, infrastructure details)
- **Confidence scoring**: Where the LLM output confidence can be assessed, responses with low confidence about sensitive topics MUST include disclaimers or be withheld pending human review
- **Response logging**: All LLM responses containing flagged content MUST be logged for security review — with the flagged content redacted in logs

**Verification**:
- Output scanning pipeline exists between LLM response generation and delivery to user
- PII patterns are scanned in LLM outputs regardless of input anonymization
- Authorization scope is enforced on output content (user can't receive data above their access level)
- Multi-tenant output isolation is validated (no cross-tenant data in responses)
- Sensitive data patterns (SSN, salary, medical) are detected and blocked/redacted in outputs
- Flagged outputs are logged with appropriate redaction for security review

---

## Rule ENCRYPT-11: Vector Store and Embedding Security

**Rule**: Vector databases and embedding stores used in RAG (Retrieval-Augmented Generation) systems containing employee data MUST implement access control, integrity protection, and poisoning prevention.

Requirements:
- **Access control on vector stores**: Vector database queries MUST be filtered by the requesting user's authorization scope — implement metadata-based filtering (tenant ID, classification level, data owner) on vector search results
- **Embedding integrity**: Stored embeddings MUST have integrity verification (checksums or signatures) to detect tampering
- **Poisoning prevention (write path)**: All data written to vector stores MUST be validated for:
  - Injection patterns (instructions embedded in document content)
  - Content integrity (source document hash verification)
  - Authorization (only authorized services can write to the store)
- **Poisoning detection (read path)**: Retrieved embeddings SHOULD be assessed for anomalous similarity patterns that may indicate poisoning (e.g., documents with unusually high relevance scores across diverse queries)
- **Tenant isolation in embeddings**: Multi-tenant RAG systems MUST ensure complete isolation of tenant data in vector stores — use separate collections/namespaces per tenant, or enforce strict metadata filtering that cannot be bypassed
- **Embedding model provenance**: Document the embedding model used and its version — embedding model changes require re-indexing and security review

**Verification**:
- Vector store queries are filtered by user/tenant authorization metadata
- Write access to vector stores is restricted to authorized services
- Content written to vector stores is validated (injection scanning, integrity checks)
- Tenant data is isolated in vector stores (separate collections or mandatory metadata filtering)
- Embedding integrity verification mechanism exists
- Embedding model and version are documented

---

## Enforcement Integration

These rules are cross-cutting constraints that apply to every AI-DLC stage. At each stage:
- Evaluate all ENCRYPT rule verification criteria against the artifacts produced
- Include a "Security Compliance — Encryption & Data Protection" section in the stage completion summary listing each rule as compliant, non-compliant, or N/A
- If any rule is non-compliant, this is a blocking security finding — follow the blocking finding behavior defined in the Overview
- Include security rule references in design documentation and test instructions

### Stage Applicability

| Stage | Applicable Rules | Enforcement Focus |
|---|---|---|
| Requirements Analysis | ENCRYPT-01, ENCRYPT-04, ENCRYPT-06, ENCRYPT-07, ENCRYPT-08 | Identify PII categories, classification scheme, residency requirements, retention periods |
| Application Design | ENCRYPT-01 through ENCRYPT-11 | Architecture must address all encryption, data protection, and AI security patterns |
| Functional Design | ENCRYPT-01, ENCRYPT-03, ENCRYPT-04, ENCRYPT-06, ENCRYPT-09, ENCRYPT-10, ENCRYPT-11 | Module-level design for PII filtering, classification, prompt security, output validation, vector stores |
| Infrastructure Design | ENCRYPT-02, ENCRYPT-03, ENCRYPT-05, ENCRYPT-07, ENCRYPT-11 | Vault configuration, encryption, data residency, vector store infrastructure |
| NFR Design | ENCRYPT-04, ENCRYPT-05, ENCRYPT-07, ENCRYPT-08 | Performance impact of filtering, encryption overhead, residency constraints, retention automation |
| Code Generation | ENCRYPT-01 through ENCRYPT-11 | Implementation must comply with all applicable rules |
| Build and Test | ENCRYPT-01, ENCRYPT-02, ENCRYPT-04, ENCRYPT-05, ENCRYPT-09, ENCRYPT-10, ENCRYPT-11 | Test coverage for PII filtering, vault integration, encryption, prompt security, output validation |

---

## Appendix: Approved Cryptographic Algorithms

| Use Case | Approved Algorithms | Prohibited |
|---|---|---|
| Symmetric encryption (data at rest) | AES-256, AES-128 (non-sensitive only) | DES, 3DES, RC4, Blowfish |
| Transport encryption | TLS 1.2, TLS 1.3 | TLS 1.0, TLS 1.1, SSL 2.0/3.0 |
| Hashing (integrity) | SHA-256, SHA-384, SHA-512 | MD5, SHA-1 |
| Password hashing | bcrypt, scrypt, Argon2id | SHA-2 (not adaptive), MD5, plaintext |
| Key exchange | ECDHE, DHE (≥2048-bit) | RSA key exchange (static), DH <2048-bit |
| Digital signatures | RSA-2048+, ECDSA P-256+ | RSA-1024, DSA |
| HMAC | HMAC-SHA256, HMAC-SHA512 | HMAC-MD5, HMAC-SHA1 |

## Appendix: Secrets Vault Service Reference

| Cloud Provider | Secrets Service | Key Management Service | Use Case |
|---|---|---|---|
| Azure | Azure Key Vault (Secrets) | Azure Key Vault (Keys) | Application secrets, encryption keys |
| AWS | AWS Secrets Manager | AWS KMS | Application secrets, encryption keys |
| AWS | SSM Parameter Store (SecureString) | AWS KMS | Configuration parameters with encryption |
| GCP | Google Cloud Secret Manager | Google Cloud KMS | Application secrets, encryption keys |
| Kubernetes | Kubernetes Secrets | etcd encryption / Sealed Secrets | Runtime secrets within K8s clusters (must enable encryption at rest and restrict via RBAC) |

## Appendix: PII Categories for Detection

The following categories MUST be covered by PII detection pipelines (ENCRYPT-01, ENCRYPT-04):

| Category | Examples | Detection Method | HR Sensitivity |
|---|---|---|---|
| Personal names | First name, last name, full name | NER, pattern matching | Confidential |
| Email addresses | user@domain.com | Regex | Confidential |
| Phone numbers | +1-555-0123, (555) 012-3456 | Regex with locale awareness | Confidential |
| National IDs | SSN, passport numbers, driver's license | Regex with format validation | Restricted |
| Financial data | Credit card numbers, bank accounts, IBAN | Luhn validation, regex | Restricted |
| Compensation data | Salary, bonus, equity grants, benefits | Contextual + NER | Restricted |
| Addresses | Street address, postal code | NER, structured format matching | Confidential |
| Dates of birth | Full DOB, age in context | Date pattern + contextual analysis | Confidential |
| Health information | Medical record numbers, diagnosis, disability | Domain-specific NER | Restricted |
| Biometric data | Facial images, fingerprint references | Image classification, metadata scan | Restricted |
| Authentication data | Passwords, tokens, API keys | Entropy analysis, pattern matching | Restricted |
| Performance data | Review scores, disciplinary actions, PIPs | Contextual NER | Restricted |
| Demographic data | Race, ethnicity, gender, religion, sexual orientation | Contextual NER | Restricted |
| Employment identifiers | Employee ID, badge number, internal username | Pattern matching | Confidential |

## Appendix: OWASP LLM Top 10 (2025) Mapping

| ENCRYPT Rule | OWASP LLM Risk | Coverage |
|---|---|---|
| ENCRYPT-01, ENCRYPT-04 | LLM02: Sensitive Information Disclosure | PII anonymization and filtering before LLM processing |
| ENCRYPT-09 | LLM01: Prompt Injection | Input sanitization, instruction-data separation, indirect injection protection |
| ENCRYPT-10 | LLM02: Sensitive Information Disclosure | Output validation and data leakage prevention |
| ENCRYPT-11 | LLM08: Vector and Embedding Weaknesses | Vector store access control, poisoning prevention, integrity verification |
| ENCRYPT-06 | LLM02: Sensitive Information Disclosure | Data classification drives what can be exposed |
| ENCRYPT-04 | LLM03: Training Data Poisoning (runtime variant) | Context injection filtering prevents poisoned context |

## Appendix: Data Residency Quick Reference

| Regulation | Jurisdiction | Key Requirement | Applicable Employee Population |
|---|---|---|---|
| GDPR | EU/EEA | Data must be processed in EU/EEA or adequate country; SCCs required otherwise | EU-based employees |
| UK GDPR | United Kingdom | Similar to GDPR; UK adequacy determinations apply | UK-based employees |
| CCPA/CPRA | California, US | Employee data privacy rights; limited residency requirements | California-based employees |
| PIPL | China | Data localization mandatory for data exceeding thresholds | China-based employees |
| LGPD | Brazil | Data protection with cross-border transfer restrictions | Brazil-based employees |
| POPIA | South Africa | Cross-border transfer requires adequate protection | South Africa-based employees |
