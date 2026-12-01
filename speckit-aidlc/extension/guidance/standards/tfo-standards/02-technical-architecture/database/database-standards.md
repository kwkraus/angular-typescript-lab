---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "database-standards", "opt_in": "tfo-standards/02-technical-architecture/database/database-standards.opt-in.md", "phases": ["inception", "plan"], "triggers": ["persistent application data or database design"]}}
---
# Database Standards (General)

## Overview
These Database Standards are **technology-neutral** coding and data-governance guidelines that apply to any relational database used in the project. They define the general principles — naming, auditability, keys, query hygiene, data-model artifacts, migrations, retention, and security posture — that hold regardless of the specific RDBMS engine.

They are the **companion** to any engine-specific standard. Where a rule here states a principle (e.g., "every table must have a primary key"), the concrete implementation (exact types, functions, index methods, engine tooling) is defined by the engine-specific standard — for PostgreSQL, **PostgreSQL Application Development Standards** (`PGSQL-00`..`PGSQL-24`). Do not double-count a single control as two findings.

### Engine-Specific Precedence

The **physical conventions** in these rules — DB-01 (object naming), DB-02 (column naming), DB-03 (audit columns), and DB-04 (key/index naming and types) — apply **only when no engine-specific standard is loaded**.

| Database Engine (per opt-in) | Authoritative for physical conventions |
|---|---|
| PostgreSQL | **PGSQL-01..PGSQL-05** — DB-01..DB-04 physical conventions are N/A |
| Other database | **DB-01..DB-04** |

Where an engine-specific standard and these rules disagree on a physical convention — casing, identifier form, suffixes, audit-column names or count, key type, index naming — **the engine-specific standard prevails**. These rules state the principle; the engine standard states the authoritative form.

The engine-neutral rules — DB-05 (query hygiene), DB-06 (model artifacts), DB-07 (migrations), DB-08 (retention), and DB-09 through DB-14 — apply in all cases regardless of engine.

**Compliance evaluation**: When an engine-specific standard is loaded, DB-01..DB-04 physical conventions MUST be marked **N/A** in the compliance summary with the engine noted as the rationale. Raising them as findings is a false positive, since both rule sets are blocking by default and cannot be satisfied simultaneously.

**Enforcement**: At each applicable stage, the model MUST verify compliance with these rules before presenting the stage completion message to the user.

### Blocking Database Finding Behavior
A **blocking database finding** means:
1. The finding MUST be listed in the stage completion message under a "Database Standards Findings" section with the DB rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the DB rule ID, description, and stage context

If a DB rule is not applicable to the current stage or project context, mark it as **N/A** in the compliance summary — this is not a blocking finding.

### Default Enforcement
All rules in this document are **blocking** by default. If any rule's verification criteria are not met, it is a blocking database finding — follow the blocking finding behavior defined above.

### Data Model Levels
This extension enforces standards across three data model levels:
- **Conceptual**: Business entities and relationships — English names in Title Case
- **Logical**: Normalized tables, keys, data types (database-agnostic) — English names in Title Case
- **Physical**: Engine-specific DDL with exact types, indexes, constraints — see PostgreSQL Application Development Standards for the PostgreSQL physical conventions

### Cross-Extension References
The following concerns are handled by dedicated extensions and are NOT duplicated here:
- **PostgreSQL-specific implementation (types, indexing methods, JSONB, partitioning, HA, backup, tuning)**: See PostgreSQL Application Development Standards (`PGSQL-00`..`PGSQL-24`)
- **Parameterized queries & SQL injection prevention**: See AUTH-17.1 (SQL Ingestion Pattern Governance) in the Security Auth extension
- **Secrets management & no hardcoded credentials**: See CONFIG-02 (No Hardcoded Secrets) and ENCRYPT-02 (Secrets Storage in Managed Vault)
- **SSL/TLS encryption & data protection**: See ENCRYPT-05 (Encryption Standards for Data at Rest and in Transit)
- **Database access control & least privilege**: See AUTH-04 (Managed Identity for Cloud Services) and AUTH-09 (Least Privilege Data Access)
- **Sensitive data classification & PII protection**: See ENCRYPT-06 (Data Classification and Sensitivity Labeling)
- **Multi-tenant data isolation**: See MT-01 (Data Isolation) and MT-04 (Cross-Tenant Leakage Prevention) in the Multi-Tenancy Isolation extension

---

## Rule DB-00: Standard Database Selection

**Rule**: PostgreSQL is the recommended relational database for all new custom projects unless specific requirements prevent its use:

- All new custom projects SHOULD use PostgreSQL as their relational database
- If a project cannot use PostgreSQL, the team MUST document the specific requirements that prevent adoption and select an alternative database with justification
- Teams SHOULD use cloud-based Database-as-a-Service (DBaaS) offerings for PostgreSQL from approved cloud providers (e.g., Azure Database for PostgreSQL, Amazon RDS for PostgreSQL, Google Cloud SQL for PostgreSQL)
- Teams MUST target the latest LTS (Long-Term Support) version of PostgreSQL available from their cloud provider — do not use versions that are approaching or have passed end-of-life
- When provisioning a new PostgreSQL instance, always select the latest stable LTS version supported by the chosen DBaaS platform

**Verification**:
- Project uses PostgreSQL as the relational database, or has documented justification for an alternative
- PostgreSQL instance uses the latest available LTS version from the cloud provider
- Database is provisioned via a cloud-based DBaaS offering (not self-managed on bare infrastructure without justification)
- No end-of-life or soon-to-expire PostgreSQL versions are used for new deployments

---

## Rule DB-01: Object Naming Convention

**Rule**: All database object names (tables, views, sequences, functions) MUST follow these conventions:

- Names MUST be **singular nouns**, not plural (e.g., `SessionDetail` not `SessionDetails`, `UserMaster` not `UserMasters`)
- Master/reference tables MUST use the suffix `Master` (e.g., `ClientMaster`, `RoleMaster`, `AgentSkillMaster`)
- Mapping/junction tables MUST use the suffix `Mapping` (e.g., `UserRoleMapping`, `RoleFeatureMapping`)
- Data-warehouse tables MUST be prefixed `Dim` (dimension) or `Fact` (fact) and remain singular (e.g., `DimClient`, `FactOrder`)
- **Conceptual and Logical models**: English name in Title Case (e.g., `Session Detail`, `User Role Mapping`, `Client Master`)
- **Physical model**: PascalCase — see PGSQL-01 for the PostgreSQL casing/quoting convention and identifier-length limit
- No special characters, spaces, numbers, or reserved words as object names
- All objects MUST be created in a **named schema** (not a default/public schema) — group related entities under a meaningful namespace schema

**Verification**:
- All table names are singular nouns in PascalCase in physical DDL
- Master tables end with `Master` suffix; mapping tables end with `Mapping` suffix
- Data-warehouse tables carry the `Dim`/`Fact` prefix and remain singular
- Conceptual/Logical diagrams use Title Case English names
- No objects exist in the default/public schema
- No object names contain spaces, special characters, numbers, or reserved keywords
- No plural table names exist in any model level

---

## Rule DB-02: Column Naming Convention

**Rule**: All column names MUST follow these conventions:

- Names MUST be **singular nouns**, not plural
- **Conceptual and Logical models**: English name in Title Case (e.g., `Session Id`, `Created By`, `Product Description`)
- **Physical model**: PascalCase (e.g., `SessionUId`, `CreatedBy`, `ProductDesc`) — see PGSQL-02 for PostgreSQL column casing/quoting
- Column names MUST use type-based suffixes to indicate their content:

| Content Type | Suffix | Physical Example | Logical Example |
|---|---|---|---|
| UUID identifier (PK/FK) | `UId` | `ClientUId`, `SessionUId` | `Client UId`, `Session UId` |
| Integer identifier | `Id` | `SequenceId`, `LegacyId` | `Sequence Id`, `Legacy Id` |
| Code / enumeration | `Cd` | `StatusCd`, `CategoryCd` | `Status Cd`, `Category Cd` |
| Description / text | `Desc` | `ProductDesc`, `ErrorDesc` | `Product Desc`, `Error Desc` |
| Flag / boolean | `Fl` | `IsActiveFl`, `IsDeleteFl` | `Is Active Fl`, `Is Delete Fl` |
| Amount / currency | `Amt` | `SaleAmt`, `DiscountAmt` | `Sale Amt`, `Discount Amt` |
| Date-Time | `Dttm` | `CreatedDttm`, `UpdatedDttm` | `Created Dttm`, `Updated Dttm` |
| Date only | `Dt` | `PurchaseDt`, `ExpireDt` | `Purchase Dt`, `Expire Dt` |

> **Exception**: The mandatory audit columns defined in DB-03 (`CreatedOn`, `ModifiedOn`) use fixed names that do NOT follow the `Dttm` suffix — they are a standardized set with cross-system recognizability. The `Dttm` suffix applies to all other user-defined date-time columns.

- UUID-type primary key columns MUST use the `UId` suffix (e.g., `ClientUId`, `OrderUId`)
- Integer-type surrogate keys (where used) use the `Id` suffix
- Foreign key columns MUST match the referenced primary key column name exactly
- No special characters or spaces in physical column names

**Verification**:
- All columns use singular nouns
- Type-based suffixes are consistently applied based on column content
- UUID PK/FK columns use the `UId` suffix
- Conceptual/Logical models use Title Case
- FK columns match the PK column name they reference
- No ambiguous column names exist without the appropriate suffix

---

## Rule DB-03: Mandatory Audit Columns

**Rule**: Every table MUST include the following seven audit columns:

| Column | Purpose |
|---|---|
| `RowStatusUId` | Row lifecycle status (active, archived, deleted) — references a status lookup |
| `CreatedByUser` | User identity that created the row |
| `CreatedByApp` | Application/service that created the row |
| `CreatedOn` | Timestamp of row creation (UTC) |
| `ModifiedByUser` | User identity that last modified the row |
| `ModifiedByApp` | Application/service that last modified the row |
| `ModifiedOn` | Timestamp of last modification (UTC) |

- `CreatedOn` MUST be set on insert and MUST NOT be updated after initial insert
- `ModifiedOn` MUST be updated on every row modification (via trigger or application logic)
- All date-time values MUST be stored in UTC — never server-local time
- For the concrete PostgreSQL audit-column definitions and defaults see PGSQL-03; for the underlying column types (`UUID`, `TIMESTAMPTZ`/`TIMESTAMP WITH TIME ZONE`, `VARCHAR` lengths) see PGSQL-04

**Verification**:
- Every table in the physical DDL includes all seven audit columns
- Timestamp columns are timezone-aware and stored in UTC
- Application code or triggers ensure `ModifiedOn` is refreshed on every update
- No server-local time is stored — all timestamps are UTC

---

## Rule DB-04: Primary Keys, Indexing & Constraints

**Rule**: All tables MUST follow these key, indexing, and constraint principles:

- Every table MUST have a **primary key** and a unique business/natural key (enforced with a `UNIQUE` constraint, not just application logic)
- Prefer a stable, immutable surrogate primary key (see PGSQL-04 for the PostgreSQL key type selection and PGSQL-11 for detailed key design). Natural keys change over time and make FK relationships brittle
- Every **foreign key column** MUST have a corresponding index
- Columns frequently used in `WHERE` clauses MUST have indexes (identified during design)
- `NOT NULL` MUST be applied to every column that should never be empty — nullable columns are the exception, not the default
- `CHECK` constraints MUST be used for columns with bounded value domains (status codes, enums)
- Foreign key constraints MUST specify `ON DELETE` behavior explicitly (RESTRICT, CASCADE, or SET NULL — never leave to implicit default without justification)
- Naming conventions:
  - Index: `IX_<TableName>_<ColumnName>` (e.g., `IX_SessionDetail_ClientUId`)
  - CHECK constraint: `CHK_<TableName>_<ColumnName>`
  - Foreign key: `FK_<TableName>_<RefTable>`
  - Unique: `UQ_<TableName>_<ColumnName>`
- For engine-specific index methods (B-Tree/GIN/GiST/SP-GiST/BRIN/Hash, plus HNSW and IVFFlat for vector columns) and index-selection guidance, see PGSQL-05

**Verification**:
- Every table has a defined primary key and a unique business key
- Every FK column has an index
- `NOT NULL` is the default stance — nullable columns are explicitly justified
- CHECK constraints exist for bounded-value columns
- FK constraints specify ON DELETE behavior explicitly
- Index and constraint names follow the naming conventions

---

## Rule DB-05: Query Hygiene Standards

**Rule**: All application-level database queries MUST follow these safe, performant patterns:

- **No `SELECT *`** — always specify explicit column names (reduces over-fetching and attack surface)
- **Pagination required** — all list/search queries MUST implement pagination (limit/offset or cursor-based) — never return unbounded result sets; stream large results with cursors *(pagination envelope standard: see APIDESIGN-06)*
- **Explicit transaction boundaries** — multi-statement operations MUST use explicit transactions with proper commit/rollback
- **Connection pooling** — application MUST use connection pooling — never open/close connections per query (see DB-13) *(implementation details: see PERF-06)*
- **Avoid N+1 queries** — use JOINs or batch fetches instead of looping queries *(detection and fix patterns: see PERF-14)*
- **Avoid unsafe dynamic SQL** — prefer parameterized statements; validate/sanitize inputs before they reach the database (SQL injection prevention is enforced by AUTH-17.1)
- **Validate complex queries** — queries with 3+ JOINs or subqueries MUST be validated with an execution-plan analysis during development (see PGSQL-06 for the PostgreSQL `EXPLAIN ANALYZE` requirement and PGSQL-10 for query optimization)
- **Restrict data exposure** — expose a `VIEW` with limited permissions rather than granting direct table access where appropriate (see DB-10)

**Verification**:
- No `SELECT *` exists in application code or repository layers
- List/search endpoints implement pagination
- Multi-statement operations use explicit transactions
- Connection pooling is configured in the application
- No N+1 query patterns exist in ORM usage
- No unsafe dynamic SQL; inputs validated
- Complex queries have documented execution-plan analysis

---

## Rule DB-06: Data Model Artifact Requirements

**Rule**: The AIDLC workflow MUST produce three levels of data model artifacts:

### Conceptual Data Model (produced during Functional Design)
- Mermaid ER diagram using Crow's Foot notation showing business entities and relationships
- Entity names in Title Case (e.g., `Client Master`, `Session Detail`)
- Cardinality expressed using Crow's Foot notation (one-to-many, many-to-many, one-to-one)
- No data types, no keys — business-level only
- Stored in: `aidlc-docs/construction/{unit-name}/functional-design/data-model-conceptual.md`

### Logical Data Model (produced during Functional Design)
- Mermaid ER diagram using Crow's Foot notation with normalized tables, primary/foreign keys, cardinality, data types (database-agnostic)
- Entity and column names in Title Case (e.g., `Session Id`, `Created By`)
- All relationships (Crow's Foot notation), keys, and constraints defined
- Stored in: `aidlc-docs/construction/{unit-name}/functional-design/data-model-logical.md`

### Physical Data Model (produced during Code Generation)
- Mermaid ER diagram using Crow's Foot notation with engine-specific types (see PGSQL-04 for PostgreSQL types)
- All names in PascalCase physical format (e.g., `SessionDetail`, `ClientUId`)
- Indexes, constraints, and partitioning strategy annotated
- Accompanied by DDL `.sql` scripts (CREATE TABLE, CREATE INDEX, constraints)
- Stored in: `aidlc-docs/construction/{unit-name}/code/data-model-physical.md` (diagram + documentation)
- SQL scripts stored in application code directory per project structure

### Data-Modeling Scorecard Review
- All three model levels (Conceptual, Logical, Physical) MUST be evaluated against a **data-modeling scorecard** before the physical model is finalized.
- The scorecard thresholds MAY be defined per project, but the review MUST at minimum assess: naming-convention adherence (DB-01/DB-02), normalization/appropriate denormalization, presence of keys and constraints, audit-column completeness (DB-03), and traceability across the three levels.
- The scorecard review outcome MUST be recorded (pass/fail per criterion with notes) alongside the data-model artifacts.

**Verification**:
- Conceptual model exists with Title Case entity names and relationship cardinality
- Logical model exists with Title Case names, all keys, data types, and constraints
- Physical model exists with PascalCase names, engine-specific types, indexes, and constraints
- A documented data-modeling scorecard review exists (project-defined criteria) covering all three model levels
- DDL scripts exist and match the physical model diagram exactly
- Migration scripts exist in the project's migration tool format
- All three levels are consistent — no entity in physical that doesn't trace back to conceptual

---

## Rule DB-07: Schema Migration & Version Control

**Rule**: All database schema changes MUST be managed through versioned migration scripts — never applied via ad-hoc DDL in any shared or production environment:

- All DDL changes (CREATE, ALTER, DROP) MUST be captured in versioned migration scripts stored in version control alongside application code
- Migrations MUST be idempotent where possible, or include corresponding rollback/down scripts
- Migration naming convention MUST follow: `V{version}__{description}.sql` (e.g., `V001__create_sessiondetail_table.sql`) or the convention required by the chosen migration tool (Flyway, Liquibase, Alembic, etc.)
- No destructive migrations (`DROP TABLE`, `DROP COLUMN`, truncation of data) are permitted without explicit approval and a documented data backup/archival plan
- Migrations MUST be tested in a non-production environment before applying to production
- The migration tool MUST track applied migrations in a schema history table to prevent re-execution
- Schema changes MUST NOT be applied manually to production — all changes flow through the migration pipeline

**Note**: For DDL permission restrictions on application service accounts and schema-restricted ingestion governance, see AUTH-17.2 (Schema-Restricted Ingestion) in the Security Auth extension.

**Verification**:
- A migration tool is configured in the project (e.g., Flyway, Liquibase, Alembic, Django migrations, Knex, etc.)
- All DDL changes exist as versioned migration files in the repository
- No manual/ad-hoc DDL has been applied to shared environments outside the migration pipeline
- Destructive migrations have documented approval and backup strategy
- Migration rollback scripts exist for high-risk changes
- Schema history table is present and tracks all applied migrations

---

## Rule DB-08: Soft Deletes & Data Retention

**Rule**: Tables holding business-critical or auditable data MUST implement soft deletes and define data retention policies:

- Business-critical and auditable tables MUST implement soft deletes using an `IsDeleteFl` boolean column defaulting to false (consistent with DB-02 flag suffix convention)
- Hard deletes (physical row removal) are permitted ONLY for transient/temporary data (e.g., session tokens, cache entries, temporary processing queues) with documented justification
- All queries against soft-delete-enabled tables MUST filter `IsDeleteFl = FALSE` unless explicitly querying archived/deleted records
- Each table MUST have a documented data retention policy specifying:
  - How long active data is retained before archival
  - How long soft-deleted data is retained before permanent removal (if applicable)
  - Archival strategy (move to archive table, export to cold storage, etc.)
- Soft-deleted records MUST retain all audit columns (`CreatedOn`, `ModifiedOn`, etc.) for traceability
- A `DeletedOn` (timezone-aware timestamp) and `DeletedByUser` column pair SHOULD be included on soft-delete tables to record when and who performed the deletion

**Verification**:
- Business-critical tables have `IsDeleteFl` column defaulting to false
- Transient tables using hard deletes have documented justification
- Application queries include soft-delete filter unless explicitly querying deleted records
- Data retention policy is documented per table or per domain area
- Soft-delete tables include `DeletedOn` and `DeletedByUser` columns where applicable
- No business-critical data is permanently removed without archival

---

## Rule DB-09: TEXT vs. Bounded String Decision Criteria

**Rule**: An unbounded large-text type is permitted ONLY when the maximum length is genuinely unpredictable. A bounded string type (`VARCHAR(n)`) MUST be used for all fields with known business length constraints.

**Unbounded TEXT is permitted for**:
- User-generated content (comments, descriptions, long-form text)
- Document bodies, log messages, markdown content
- Large dynamic payloads with no predictable maximum

**Bounded VARCHAR(n) is REQUIRED for**:
- Names, titles (≤100-200 characters)
- Email addresses (≤255)
- Codes, identifiers, slugs (≤50)
- Phone numbers, postal codes (≤20)
- URLs (≤2048)
- Any field with a known business-logical maximum

**Rules**:
- Every unbounded TEXT column MUST have a documented justification (comment) explaining why a bounded type is insufficient
- Application code SHOULD still enforce maximum lengths even for TEXT columns (prevent abuse/DoS)
- TEXT columns SHOULD NOT be indexed directly (use full-text search indexes if needed)

**Verification**:
- No TEXT column lacks a justification comment
- All fields with known length constraints use bounded `VARCHAR(n)`
- Application validates maximum length even for TEXT columns

---

## Rule DB-10: View Usage Guidelines

**Rule**: Database views MUST be used for appropriate read patterns and MUST NOT be misused for write operations or to hide complexity that belongs in the application layer.

**Views are PERMITTED for**:
- Exposing a restricted, permission-limited projection of a table to prevent unintended data exposure (see DB-14)
- Encapsulating common read-only joins/aggregations used by reporting or read APIs
- Providing a stable read contract while the underlying tables evolve

**Views are DISCOURAGED for**:
- Writable views that hide multi-table update logic (business logic belongs in application code)
- Deeply nested views (a view selecting from a view selecting from a view) that make performance and debugging difficult

**Rules**:
- Each view MUST have a documented purpose
- Prefer exposing views (not base tables) where direct table access is undesirable for security
- Complex aggregation/multi-table views that are read frequently SHOULD be evaluated for materialization (see PGSQL-16)

**Verification**:
- Views have a documented purpose
- No business write-logic is hidden inside writable views
- Restricted views are used where direct table exposure is undesirable
- No excessive view nesting without justification

---

## Rule DB-11: Trigger Discipline (Principle)

**Rule**: Business logic MUST reside in application code, not in database triggers. Triggers MUST be used sparingly and only for narrowly-scoped, approved patterns.

**Triggers are PERMITTED for**:
- Updating the `ModifiedOn` audit column automatically on row modification
- Enforcing complex cross-table constraints not expressible via CHECK/FK (rare)
- Maintaining denormalized counters or summary tables for performance-critical reads

**Triggers are PROHIBITED for**:
- Business logic (validation, calculations, workflow transitions) — belongs in application code
- Sending notifications or calling external services
- Cascading data changes that should be explicit in application transactions
- Anything that makes debugging harder by hiding side effects

**Rules**:
- Every trigger MUST be documented explaining why it exists and what it does
- Trigger logic MUST be idempotent (safe to re-run)
- Keep triggers minimal (a small bounded number per table); consolidate if more are needed
- For the PostgreSQL trigger implementation details, see PGSQL-17

**Verification**:
- No business logic exists in database triggers
- Triggers are limited to audit updates and documented constraint enforcement
- Every trigger is documented
- No trigger calls external services or sends notifications

---

## Rule DB-12: Maintainability

**Rule**: Database-facing code MUST be maintainable and observable:

- Stored functions/procedures MUST implement meaningful exception handling
- Non-trivial database logic MUST include meaningful comments
- Data archival and purging logic MUST be in place (scheduled jobs) so tables do not grow unbounded (aligns with the retention policy in DB-08)

**Verification**:
- Functions/procedures handle and surface errors meaningfully
- Non-trivial database logic is commented
- Archival/purge jobs exist and are scheduled

---

## Rule DB-13: Connection & Credential Management

**Rule**: Application database access MUST be configured securely and efficiently:

- Use connection strings and environment variables / managed configuration for all connection settings — never hardcode host/credentials in source (see CONFIG-02 / ENCRYPT-02 for secrets storage)
- Rotate database credentials regularly
- Create a dedicated application database user with **limited** privileges — do not connect as a superuser/admin. Reserve elevated roles for administrative tasks that absolutely require them
- Use role-based access for authentication/authorization
- **Provision distinct principals per access level** — do not reuse one account across access levels:
  - A **read-only** principal granted only read privileges (e.g., `<db>_R`), used by reporting/read paths
  - A **read-write** principal granted read + write privileges (e.g., `<db>_RW`), used by the application's transactional paths
  - A **full/admin** principal (owner-equivalent) reserved for provisioning and administrative tasks only — never used for routine CRUD
- **Provisioning MUST be script-driven and version-controlled** — user/role creation, grants, default-schema assignment, and de-provisioning (drop with active-session termination) are captured as repeatable scripts in the repository, never applied ad-hoc
- No shared/ambient accounts; the application runtime MUST NOT connect as a superuser/owner for routine read or read-write work
- Use connection pooling; do not open/close a connection per query
- Isolate the database port from general network traffic; restrict host-system login by privileged roles

**Verification**:
- Connection config comes from environment variables / managed configuration, not source
- Distinct read-only and read-write principals exist and carry only their intended privileges
- The runtime connects with a least-privilege application role, not a superuser/admin/owner
- User/role create and drop scripts are version-controlled
- Connection pooling is configured
- Credential rotation is documented

---

## Rule DB-14: General Security Considerations

**Rule**: The database instance and application access MUST follow security baseline practices:

- Secure physical/host access to the database server; apply security patches/updates promptly
- Isolate the database port from other network traffic
- Use role-based authentication/authorization with least-privilege application accounts (see DB-13)
- Use restricted `VIEW`s with limited permissions to prevent unintended data exposure (see DB-10)
- Enable encryption for data at rest and in transit as required, including client/server and replica communication (encryption details owned by ENCRYPT-05)
- Reduce SQL-injection surface: avoid `SELECT *`, avoid dynamic SQL, validate inputs, and enable proactive monitoring and DB auditing (injection prevention owned by AUTH-17.1)

**Verification**:
- Least-privilege roles in use; elevated roles reserved for admin tasks
- Encryption enabled for client, server, and replica connections
- Restricted `VIEW`s used where direct table exposure is undesirable
- Input validation and DB auditing/monitoring are in place

---

## Enforcement Integration

These rules are cross-cutting constraints applied at every AI-DLC stage when enabled. At each stage:
- Evaluate the applicable rule verification criteria against produced artifacts.
- Include a "Database Standards Compliance" section in the stage completion summary marking each rule compliant / non-compliant / N/A (with rationale for N/A).
- Any non-compliant applicable rule is a blocking finding — follow the blocking behavior in the Overview.

### Stage Applicability Guide

| Rule | Requirements | Application Design | Functional Design | NFR Design | Infrastructure Design | Code Generation | Build & Test |
|------|---|---|---|---|---|---|---|
| DB-00 | ✓ | — | — | — | ✓ | — | — |
| DB-01 | — | ✓ | ✓ | — | — | ✓ | — |
| DB-02 | — | ✓ | ✓ | — | — | ✓ | — |
| DB-03 | — | — | ✓ | — | — | ✓ | — |
| DB-04 | — | — | ✓ | ✓ | — | ✓ | — |
| DB-05 | — | — | — | — | — | ✓ | ✓ |
| DB-06 | — | — | ✓ | — | — | ✓ | — |
| DB-07 | — | — | — | — | — | ✓ | ✓ |
| DB-08 | ✓ | — | ✓ | — | — | ✓ | — |
| DB-09 | — | — | ✓ | — | — | ✓ | — |
| DB-10 | — | — | ✓ | — | — | ✓ | — |
| DB-11 | — | — | ✓ | — | — | ✓ | — |
| DB-12 | — | — | — | — | — | ✓ | ✓ |
| DB-13 | — | — | — | — | ✓ | ✓ | — |
| DB-14 | ✓ | — | — | ✓ | ✓ | ✓ | ✓ |

Legend: ✓ = Enforce at this stage | — = N/A for this stage
