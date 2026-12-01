---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "postgresql-application-development-standards", "opt_in": "tfo-standards/02-technical-architecture/database/postgresql-application-development-standards.opt-in.md", "phases": ["inception", "plan"], "triggers": ["application development against PostgreSQL"]}}
---
# PostgreSQL Database Standards

## Overview
These PostgreSQL standards are MANDATORY cross-cutting constraints that apply across all AI-DLC phases when enabled. They govern data model design (Conceptual, Logical, Physical), DDL script generation, and application query patterns. They are not optional guidance — they are hard constraints that stages MUST enforce when producing data model artifacts, generating database schemas, and generating application code that interacts with the database.

**Enforcement**: At each applicable stage, the model MUST verify compliance with these rules before presenting the stage completion message to the user.

### Blocking Database Finding Behavior
A **blocking database finding** means:
1. The finding MUST be listed in the stage completion message under a "Database Standards Findings" section with the PGSQL rule ID and description
2. The stage MUST NOT present the "Continue to Next Stage" option until all blocking findings are resolved
3. The model MUST present only the "Request Changes" option with a clear explanation of what needs to change
4. The finding MUST be logged in `aidlc-docs/audit.md` with the PGSQL rule ID, description, and stage context

If a PGSQL rule is not applicable to the current stage or project context, mark it as **N/A** in the compliance summary — this is not a blocking finding.

### Default Enforcement
All rules in this document are **blocking** by default. If any rule's verification criteria are not met, it is a blocking database finding — follow the blocking finding behavior defined above.

### Data Model Levels
This extension enforces standards across three data model levels:
- **Conceptual**: Business entities and relationships — English names in Title Case
- **Logical**: Normalized tables, keys, data types (database-agnostic) — English names in Title Case
- **Physical**: PostgreSQL-specific DDL with exact types, indexes, constraints — actual names in lowercase

### Cross-Extension References
The following concerns are handled by dedicated extensions and are NOT duplicated here:
- **Parameterized queries & SQL injection prevention**: See AUTH-17.1 (SQL Ingestion Pattern Governance) in the Security Auth extension
- **Secrets management & no hardcoded credentials**: See CONFIG-02 (No Hardcoded Secrets) and ENCRYPT-02 (Secrets Storage in Managed Vault)
- **SSL/TLS encryption & data protection**: See ENCRYPT-05 (Encryption Standards for Data at Rest and in Transit)
- **Database access control & least privilege**: See AUTH-04 (Managed Identity for Cloud Services) and AUTH-09 (Least Privilege Data Access)
- **Sensitive data classification & PII protection**: See ENCRYPT-06 (Data Classification and Sensitivity Labeling)
- **Multi-tenant data isolation**: See MT-01 (Data Isolation) and MT-04 (Cross-Tenant Leakage Prevention) in the Multi-Tenancy Isolation extension

---

## Rule PGSQL-00: PostgreSQL as Standard Database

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

## Rule PGSQL-01: Object Naming Convention

**Rule**: All database object names (tables, views, sequences, functions) MUST follow these conventions:

- Names MUST be **singular nouns**, not plural (e.g., `sessiondetail` not `sessiondetails`, `usermaster` not `usermasters`)
- Master/reference tables MUST use the suffix `master` (e.g., `clientmaster`, `rolemaster`, `agentskillmaster`)
- Mapping/junction tables MUST use the suffix `mapping` (e.g., `userrolemapping`, `rolefeaturemapping`)
- **Conceptual and Logical models**: English name in Title Case (e.g., `Session Detail`, `User Role Mapping`, `Client Master`)
- **Physical model**: Actual name in lowercase, no separators (e.g., `sessiondetail`, `userrolemapping`, `clientmaster`)
- No special characters, spaces, or reserved words as object names
- Sequences follow the pattern: `<tablename>_<columnname>_seq` (e.g., `clientmaster_clientid_seq`)

**Verification**:
- All table names are singular nouns
- Master tables end with `master` suffix
- Mapping tables end with `mapping` suffix
- Conceptual/Logical diagrams use Title Case English names
- Physical DDL uses lowercase names with no separators
- No plural table names exist in any model level
- No reserved PostgreSQL keywords used as unquoted identifiers

---

## Rule PGSQL-02: Column Naming Convention

**Rule**: All column names MUST follow these conventions:

- Names MUST be **singular nouns**, not plural
- **Primary key columns MUST be named as `<tablename>id`** — never as a generic `id`. The PK name MUST include the table name as a prefix to clearly identify the entity it belongs to.
  - ✅ Correct: `employeeid` (employee table), `brandid` (brand table), `clientid` (clientmaster table), `sessionid` (sessiondetail table)
  - ❌ Wrong: `id`, `Id`, `ID`, `pk_id`
- **Conceptual and Logical models**: English name in Title Case (e.g., `Session Id`, `Created By`, `Product Description`)
- **Physical model**: Actual name in lowercase, no separators (e.g., `sessionid`, `createdby`, `productdesc`)
- Column names MUST use type-based suffixes to indicate their content:

| Content Type | Suffix | Physical Example | Logical Example |
|---|---|---|---|
| Code / enumeration | `cd` | `statuscd`, `categorycd` | `Status Cd`, `Category Cd` |
| Description / text | `desc` | `productdesc`, `errordesc` | `Product Desc`, `Error Desc` |
| Identifier / key | `id` | `productid`, `clientid` | `Product Id`, `Client Id` |
| Flag / boolean | `fl` | `isactivefl`, `isdeletefl` | `Is Active Fl`, `Is Delete Fl` |
| Amount / currency | `amt` | `saleamt`, `discountamt` | `Sale Amt`, `Discount Amt` |
| Date-Time | `dttm` | `createdttm`, `updatedttm` | `Created Dttm`, `Updated Dttm` |
| Date only | `dt` | `purchasedt`, `expiredt` | `Purchase Dt`, `Expire Dt` |

- Columns with the `cd` suffix MUST use `CHAR(n)` where n = 1, 2, or 3 — these represent fixed-length short codes (e.g., `'A'` for Active, `'US'` for country, `'USD'` for currency). Using `VARCHAR` for `cd` columns is prohibited because it adds a 1-byte length header per value and defeats fixed-width storage and comparison optimizations
- No special characters or spaces in physical column names
- Foreign key columns MUST match the referenced primary key column name

**Verification**:
- All columns use singular nouns
- Primary key columns are named as `<tablename>id` — no generic `id` column names exist
- Type-based suffixes are consistently applied based on column content
- Conceptual/Logical models use Title Case
- Physical columns are lowercase with no separators
- FK columns match the PK column name they reference
- No ambiguous column names exist without the appropriate suffix

---

## Rule PGSQL-03: Mandatory Audit Columns

**Rule**: Every table MUST include the following four audit columns with defaults:

| Column | Type | Default | Description |
|---|---|---|---|
| `createdttm` | `TIMESTAMPTZ` | `NOW()` | Timestamp of row creation (UTC) |
| `createdby` | `VARCHAR(100)` | — | User/system that created the row |
| `updatedttm` | `TIMESTAMPTZ` | `NOW()` | Timestamp of last update (UTC) |
| `updatedby` | `VARCHAR(100)` | — | User/system that last updated the row |

- `createdttm` MUST default to `NOW()` and MUST NOT be updated after initial insert
- `updatedttm` MUST default to `NOW()` and MUST be updated on every row modification (via trigger or application logic)
- All date-time values MUST be stored in UTC — never server-local time
- The `TIMESTAMPTZ` type MUST be used for all timestamp columns (not `TIMESTAMP` without timezone)
- The **PostgreSQL server timezone MUST be set to UTC** (`SET timezone = 'UTC'`) — this ensures `NOW()` returns UTC and avoids implicit timezone conversion ambiguity. Configure at the database level (`ALTER DATABASE ... SET timezone = 'UTC'`) or connection pool level.
- Application connections MUST set `timezone = 'UTC'` at session or connection-pool level to guarantee all `NOW()` calls and timestamp literals are interpreted as UTC
- Do NOT use `CURRENT_TIMESTAMP` or `LOCALTIMESTAMP` interchangeably — use `NOW()` consistently as the default, which respects the session timezone (which MUST be UTC per above)

**Verification**:
- Every table in the physical DDL includes all four audit columns
- `createdttm` and `updatedttm` use `TIMESTAMPTZ` type with `DEFAULT NOW()`
- No `TIMESTAMP` (without timezone) is used anywhere — always `TIMESTAMPTZ`
- Application code or triggers ensure `updatedttm` is refreshed on every update
- No server-local time is stored — all timestamps are UTC
- PostgreSQL server/database timezone is configured as UTC
- Application connection pool sets `timezone = 'UTC'` at session level

---

## Rule PGSQL-04: Data Type Standards

**Rule**: PostgreSQL-specific data types MUST follow these standards:

| Use Case | Required Type | Avoid |
|---|---|---|
| Timestamps | `TIMESTAMPTZ` | `TIMESTAMP`, `DATE` for datetime |
| Date only | `DATE` | `VARCHAR` for dates |
| Boolean flags | `BOOLEAN` | `INTEGER` (0/1), `CHAR(1)` (Y/N) |
| Monetary values | `NUMERIC(precision, scale)` | `FLOAT`, `REAL`, `DOUBLE PRECISION` |
| Short codes / enums (fixed-length) | `CHAR(n)` with CHECK constraint (where n = 1, 2, or 3) | `VARCHAR` for fixed-length codes |
| Short codes / enums (variable-length) | `VARCHAR(n)` with CHECK constraint | `TEXT` without bounds, `ENUM` type |
| Free text (bounded) | `VARCHAR(n)` | `TEXT` without justification |
| Free text (unbounded) | `TEXT` (with documented justification) | — |
| JSON / structured config | `JSONB` | `JSON`, `TEXT` storing JSON |
| Vector embeddings | `vector(n)` with explicit dimension (pgvector) | `TEXT`, `JSONB`, or `REAL[]` for embeddings |
| Primary keys (auto-increment, small/lookup tables) | `SMALLSERIAL` (`INT2`) or `SMALLINT GENERATED ALWAYS AS IDENTITY` — for tables with <30K rows (master/reference tables) | Using `INTEGER`/`SERIAL` for tiny lookup tables |
| Primary keys (auto-increment, standard) | `SERIAL` (`INT4`, 4 bytes) — default for most tables | `UUID` without justification |
| Primary keys (auto-increment, high-volume) | `BIGSERIAL` (`INT8`, 8 bytes) — for tables projected to exceed 100M rows | Using `BIGSERIAL` without volume justification |
| Primary keys (natural) | Appropriate type with UNIQUE constraint | — |
| Primary keys (distributed/external) | `UUID` (only with documented justification) | `UUID` as default PK strategy |

- Every `VARCHAR` MUST specify an explicit length — no unbounded `VARCHAR`
- `TEXT` is permitted only with documented justification (e.g., user-generated content with no predictable max length)
- `JSONB` MUST be used instead of `JSON` for all structured/semi-structured data
- `NUMERIC` MUST be used for financial/monetary values — never floating point types
- `vector(n)` MUST declare an explicit dimension pinned to the embedding model in use — embedding model changes require re-indexing (see TECH-PY-06, ENCRYPT-11)
- **`BIGSERIAL` / `BIGINT` MUST NOT be used by default for all primary keys.** Use `SERIAL` (`INT4`, max ~2.1 billion) for most tables. Reserve `BIGSERIAL` (`INT8`) only for tables projected to exceed 100 million rows. FK columns MUST match the referenced PK type (i.e., `INTEGER` for `SERIAL` PKs, `BIGINT` for `BIGSERIAL` PKs).
- **`UUID` MUST NOT be used as a primary key type by default.** UUID PKs are permitted ONLY when there is a documented justification such as:
  - Distributed system requiring globally unique IDs without coordination
  - External-facing identifiers where sequential IDs would expose business data
  - Cross-service/cross-database references where auto-increment is impractical
  - If none of these conditions apply, use `SERIAL` or `BIGSERIAL` (per volume assessment) instead

**Verification**:
- No `TIMESTAMP` without timezone exists — all use `TIMESTAMPTZ`
- No `FLOAT`/`REAL`/`DOUBLE PRECISION` used for monetary values
- No `VARCHAR` without explicit length
- No `JSON` type used — all use `JSONB`
- No embeddings stored in `TEXT`, `JSONB`, or `REAL[]` — all use `vector(n)` with an explicit dimension
- No `UUID` used without documented justification — `SERIAL` (INT4) for most tables, `BIGSERIAL` (INT8) only for high-volume tables
- `UUID` PKs include a comment or design note explaining why UUID is necessary
- No `BIGSERIAL`/`BIGINT` used without volume justification (>100M rows projected)
- `TEXT` usage is documented with justification in comments

---

## Rule PGSQL-05: Indexing and Constraints

**Rule**: All tables MUST follow these indexing and constraint standards:

- Every table MUST have a primary key
- Every foreign key column MUST have a corresponding index
- Columns used in `WHERE` clauses frequently MUST have indexes (identified during design)
- Unique business keys MUST have `UNIQUE` constraints (not just application-level enforcement)
- `NOT NULL` MUST be applied to every column that should never be empty — nullable columns are the exception, not the default
- `CHECK` constraints MUST be used for columns with bounded value domains (status codes, enums)
- Foreign key constraints MUST specify `ON DELETE` behavior explicitly (RESTRICT, CASCADE, or SET NULL — never leave to implicit default without justification)
- Index naming convention: `idx_<tablename>_<columnname>` (e.g., `idx_sessiondetail_clientid`)
- Constraint naming convention: `chk_<tablename>_<columnname>` for CHECK, `fk_<tablename>_<reftable>` for foreign keys, `uq_<tablename>_<columnname>` for UNIQUE
- Do NOT manually create indexes on primary key or unique constraint columns — PostgreSQL automatically creates a unique index for these; a manual one just duplicates it
- Consider **expression indexes** for computed lookups (e.g., `CREATE INDEX idx_user_email_lower ON usermaster (LOWER(email))`)
- Consider **partial indexes** for frequently filtered subsets (e.g., `CREATE INDEX idx_session_active ON usersession (clientid) WHERE sessionstatuscd = 'A'`)

### Index Method Selection Guide

| Index Method | Best For |
|---|---|
| B-Tree (default) | Most datatypes — equality and range queries (`=`, `<`, `>`, `BETWEEN`, `ORDER BY`) |
| GIN | `JSONB` fields, arrays, `hstore`, full-text search (`tsvector`) |
| GiST | Full-text search, geospatial/geometric types, range types |
| SP-GiST | Large datasets with natural but uneven clustering (e.g., phone numbers, IP addresses) |
| BRIN | Very large, physically sequential/append-only datasets (e.g., time-series by `createdttm`) |
| Hash | Equality-only operations where B-Tree overhead is unnecessary (rare — B-Tree is usually better) |
| HNSW (pgvector) | `vector` similarity search — higher recall and faster queries, slower build, more memory. Default choice for embeddings. |
| IVFFlat (pgvector) | `vector` similarity search — faster build and lower memory, but requires training on representative data and a tuned `lists` parameter. |

- Choose the index method that matches the query pattern — do not default to B-Tree for all cases
- GIN indexes are REQUIRED for any `JSONB` column that is filtered with `@>`, `?`, or `?|` operators (see PGSQL-12)
- An HNSW or IVFFlat index is REQUIRED for any `vector` column used in similarity search — sequential scan over embeddings is not acceptable in production (see TECH-PY-06)

**Verification**:
- Every table has a defined primary key
- Every FK column has an index
- `NOT NULL` is the default stance — nullable columns are explicitly justified
- UNIQUE constraints exist for all business keys
- CHECK constraints exist for bounded-value columns
- FK constraints specify ON DELETE behavior explicitly
- Index and constraint names follow the naming conventions

---

## Rule PGSQL-06: Query Standards

**Rule**: All application-level database queries MUST follow these PostgreSQL-specific standards:

- **No `SELECT *`** — always specify explicit column names
- **Pagination required** — all list/search queries MUST implement pagination (LIMIT/OFFSET or cursor-based) — never return unbounded result sets
- **Explicit transaction boundaries** — multi-statement operations MUST use explicit transactions with proper commit/rollback
- **Connection pooling** — application MUST use connection pooling (e.g., PgBouncer, built-in pool) — never open/close connections per query
- **Avoid N+1 queries** — use JOINs or batch fetches instead of looping queries
- **Explain plans** — complex queries (3+ JOINs or subqueries) MUST be validated with EXPLAIN ANALYZE during development
- **Restrict data exposure** — prefer exposing a `VIEW` with limited columns/permissions rather than granting direct base-table access where appropriate (see PGSQL-16)

**Note**: Parameterized queries and SQL injection prevention are enforced by AUTH-17.1 (SQL Ingestion Pattern Governance). This rule focuses on PostgreSQL-specific query patterns and performance concerns.

**Verification**:
- No `SELECT *` exists in application code or repository layers
- List/search endpoints implement pagination
- Multi-statement operations use explicit transactions
- Connection pooling is configured in the application
- No N+1 query patterns exist in ORM usage
- Complex queries have documented explain plan analysis

---

## Rule PGSQL-07: Data Model Artifact Requirements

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
- Mermaid ER diagram using Crow's Foot notation with PostgreSQL-specific types (TIMESTAMPTZ, JSONB, BIGSERIAL, etc.)
- All names in lowercase physical format (e.g., `sessiondetail`, `clientid`)
- Indexes, constraints, and partitioning strategy annotated
- Relationships expressed using Crow's Foot notation
- Accompanied by DDL `.sql` scripts (CREATE TABLE, CREATE INDEX, constraints)
- Stored in: `aidlc-docs/construction/{unit-name}/code/data-model-physical.md` (diagram + documentation)
- SQL scripts stored in application code directory per project structure

**Verification**:
- Conceptual model exists with Title Case entity names and relationship cardinality
- Logical model exists with Title Case names, all keys, data types, and constraints
- Physical model exists with lowercase names, PG-specific types, indexes, and constraints
- DDL scripts exist and match the physical model diagram exactly
- Migration scripts exist in the project's migration tool format
- All three levels are consistent — no entity in physical that doesn't trace back to conceptual
- Data-modeling scorecard review is documented (see below)

### Data-Modeling Scorecard Review
- All three model levels (Conceptual, Logical, Physical) MUST be evaluated against a data-modeling scorecard before the physical model is finalized
- The scorecard MUST at minimum assess:
  - Naming-convention adherence (PGSQL-01/PGSQL-02)
  - Normalization level (3NF baseline, denormalization justified per PGSQL-13)
  - Presence of keys and constraints (PGSQL-05/PGSQL-11)
  - Audit-column completeness (PGSQL-03)
  - Traceability across the three levels (conceptual → logical → physical)
- The scorecard review outcome MUST be recorded (pass/fail per criterion with notes) alongside the data-model artifacts
- Scorecard thresholds MAY be defined per project, but the review itself is mandatory

---

## Rule PGSQL-08: Schema Migration & Version Control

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

## Rule PGSQL-09: Soft Deletes & Data Retention

**Rule**: Tables holding business-critical or auditable data MUST implement soft deletes and define data retention policies:

- Business-critical and auditable tables MUST implement soft deletes using a `isdeletefl BOOLEAN DEFAULT FALSE` column (consistent with PGSQL-02 flag suffix convention)
- Hard deletes (physical row removal) are permitted ONLY for transient/temporary data (e.g., session tokens, cache entries, temporary processing queues) with documented justification
- All queries against soft-delete-enabled tables MUST include `WHERE isdeletefl = FALSE` unless explicitly querying archived/deleted records
- Each table MUST have a documented data retention policy specifying:
  - How long active data is retained before archival
  - How long soft-deleted data is retained before permanent removal (if applicable)
  - Archival strategy (move to archive table, export to cold storage, etc.)
- Soft-deleted records MUST retain all audit columns (`createdttm`, `updatedttm`, etc.) for traceability
- A `deletedttm TIMESTAMPTZ` and `deletedby VARCHAR(100)` column pair SHOULD be included on soft-delete tables to record when and who performed the deletion

**Verification**:
- Business-critical tables have `isdeletefl` column with `DEFAULT FALSE`
- Transient tables using hard deletes have documented justification
- Application queries include soft-delete filter unless explicitly querying deleted records
- Data retention policy is documented per table or per domain area
- Soft-delete tables include `deletedttm` and `deletedby` columns where applicable
- No business-critical data is permanently removed without archival

---

## Rule PGSQL-10: Performance & Query Optimization

**Rule**: Database schema design and query patterns MUST follow performance optimization standards to prevent degradation at scale:

- Queries MUST NOT rely on implicit type casting in `WHERE` clauses (e.g., comparing `VARCHAR` column to an `INTEGER` literal) — explicit `CAST` or matching types MUST be used to ensure index utilization
- Large batch operations (>1000 rows) MUST use bulk `INSERT`, `COPY`, or batch processing instead of row-by-row inserts in a loop
- Long-running queries SHOULD have `statement_timeout` configured at the connection or role level to prevent runaway queries from consuming resources
- Tables expected to grow beyond 10 million rows MUST have a documented partitioning strategy (range, hash, or list) defined during design
- `VACUUM` and `ANALYZE` behavior MUST be considered — autovacuum settings should be tuned for high-write tables, or manual maintenance schedules documented
- Indexes MUST NOT be over-provisioned — unused indexes consume storage and slow writes. Index usage SHOULD be reviewed periodically
- Composite indexes MUST follow column selectivity order (most selective column first)
- Queries returning large result sets MUST use streaming/cursors rather than loading all rows into memory
- **Enable `pg_stat_statements`** extension to identify the most frequent and expensive queries — review periodically
- **Monitor post-deployment** using `pg_stat_user_indexes` (index hit rate vs unused indexes) and `pg_stat_user_tables` (sequential scans vs index scans) to validate index effectiveness
- **Slow-query logging** SHOULD be enabled (`log_min_duration_statement`) to surface queries exceeding an acceptable threshold

**Verification**:
- No implicit type casting exists in WHERE clauses that could defeat index usage
- Bulk operations use batch INSERT/COPY for datasets >1000 rows
- `statement_timeout` is configured for application database connections
- Tables with >10M row projections have documented partitioning strategy
- Autovacuum is tuned or maintenance schedule is documented for high-write tables
- No redundant/unused indexes exist without justification
- Composite indexes follow selectivity ordering
- Large result set queries use pagination or cursor-based streaming

---

## Rule PGSQL-11: Key & Constraint Design

**Rule**: Primary keys, unique keys, and foreign keys MUST follow explicit design and enforcement standards. This rule extends PGSQL-05 (Indexing and Constraints) with detailed key design patterns — all fundamentals from PGSQL-05 (PK requirement, FK indexing, FK ON DELETE behavior, constraint naming conventions) remain in force and are not restated here.

### Primary Keys
- Prefer a **surrogate primary key** (`SERIAL`/`INT4` per PGSQL-04) as the stable, immutable row identifier. Natural keys change over time and make FK relationships brittle.

### Unique Keys
- Every **natural business key** MUST have a `UNIQUE` constraint even when a surrogate PK exists — this enforces business identity at the database level, not just in application logic.
- Use a **composite `UNIQUE` constraint** when uniqueness is defined by a combination of columns (e.g., `(clientid, productcd)` must be unique together).
- In a mapping/junction table, the pair of foreign keys MUST form a composite `UNIQUE` constraint (or the composite primary key) to prevent duplicate relationships.
- A unique key is REQUIRED whenever: a column/column-set identifies a row for upsert/merge logic, is referenced by a foreign key, or represents an externally meaningful identifier (email, code, SKU).
- Do NOT create a redundant `UNIQUE` constraint on the primary key column — the PK already enforces uniqueness (see PGSQL-04).
- Naming: `uq_<tablename>_<columnname>` (single) or `uq_<tablename>_<col1>_<col2>` (composite), per PGSQL-05.

### Foreign Keys
- Referential integrity MUST be enforced. Choose ONE enforcement tier and document it:
  - **Database-level FK constraints** (default and recommended) — guarantees integrity regardless of the writing path.
  - **Middle-tier / application-level enforcement** — permitted only when justified (e.g., cross-shard references, high-write partitioned tables where FK overhead is measured and unacceptable). The justification MUST be documented, and the application MUST enforce the relationship.
- `ON UPDATE` behavior SHOULD be `RESTRICT`/`NO ACTION` for surrogate keys (surrogate PKs do not change).

> **Note**: FK indexing, FK ON DELETE behavior, FK column naming matching, and constraint naming conventions are defined in PGSQL-05 and PGSQL-02 respectively.

**Verification**:
- Every table has a single surrogate PK unless a natural PK is explicitly justified.
- Natural business keys have `UNIQUE` constraints; composite uniqueness uses composite `UNIQUE` constraints.
- Mapping tables enforce uniqueness on the FK pair.
- No redundant `UNIQUE` constraint duplicates the PK.
- FK enforcement tier (DB vs. application) is documented; DB-level is used unless justified otherwise.
- Every FK has a supporting index, matching column name, and explicit `ON DELETE` behavior.
- Key/constraint names follow the PGSQL-05 naming conventions.

**Example**:
```sql
-- Parent (standard volume — uses SERIAL/INTEGER)
CREATE TABLE clientmaster (
    clientid    SERIAL       NOT NULL,
    clientcd    VARCHAR(20)  NOT NULL,
    clientname  VARCHAR(200) NOT NULL,
    createdttm  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    createdby   VARCHAR(100) NOT NULL,
    updatedttm  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updatedby   VARCHAR(100) NOT NULL,
    CONSTRAINT pk_clientmaster PRIMARY KEY (clientid),
    CONSTRAINT uq_clientmaster_clientcd UNIQUE (clientcd)   -- natural business key
);

-- Mapping table: unique on the FK pair (FK type matches PK type — INTEGER)
CREATE TABLE clientproductmapping (
    clientid    INTEGER      NOT NULL,
    productid   INTEGER      NOT NULL,
    createdttm  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    createdby   VARCHAR(100) NOT NULL,
    updatedttm  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updatedby   VARCHAR(100) NOT NULL,
    CONSTRAINT pk_clientproductmapping PRIMARY KEY (clientid, productid),
    CONSTRAINT fk_clientproductmapping_clientmaster
        FOREIGN KEY (clientid)  REFERENCES clientmaster (clientid)  ON DELETE CASCADE,
    CONSTRAINT fk_clientproductmapping_productmaster
        FOREIGN KEY (productid) REFERENCES productmaster (productid) ON DELETE RESTRICT
);
CREATE INDEX idx_clientproductmapping_productid ON clientproductmapping (productid);
```

---

## Rule PGSQL-12: JSONB vs. Relational Modeling

**Rule**: Structured data MUST be modeled as normalized columns/tables by default. `JSONB` is permitted only when specific criteria are met — it MUST NOT be used to avoid proper data modeling.

### Use normalized columns / child tables (DEFAULT) when:
- Attributes are known, stable, and shared across rows.
- Fields are queried, filtered, sorted, aggregated, or joined.
- Fields require constraints (`NOT NULL`, `CHECK`, `UNIQUE`, foreign keys).
- Referential integrity to other entities is needed.
- The data has a clear one-to-many or many-to-many relationship (model as a child/mapping table — see PGSQL-13).

### Use `JSONB` ONLY when at least one applies:
- The attribute set is genuinely dynamic, sparse, or schema-flexible (e.g., per-tenant custom fields, third-party API payloads, event metadata).
- The structure varies row-to-row and enumerating columns is impractical.
- The document is stored and retrieved as a whole and is rarely filtered on internal fields.
- It captures a raw/audit payload where the schema is external and may change.

### JSONB usage rules (when justified):
- MUST use `JSONB`, never `JSON` (see PGSQL-04).
- Fields inside `JSONB` that are frequently filtered MUST be supported by a GIN index (or an expression index on the extracted field).
- Do NOT store foreign key relationships inside `JSONB` — relationships MUST be modeled with real FK columns and constraints.
- Do NOT store monetary, date-critical, or constrained business values solely inside `JSONB` where a `CHECK`/type guarantee is required.
- The justification for each `JSONB` column MUST be documented in the data-model artifact and as a table/column comment.
- **Application code MUST validate JSONB structure before writing** — do not store arbitrary unvalidated JSON. Define and enforce a schema (e.g., via Pydantic model, JSON Schema, or application-layer validation).
- Every `JSONB` column MUST have a `COMMENT ON COLUMN` documenting the expected schema/shape and key names (see PGSQL-20).

**Verification**:
- Each `JSONB` column has documented justification meeting at least one criterion above.
- No `JSONB` column holds data that is frequently queried/constrained and should be relational.
- No foreign key relationships are embedded inside `JSONB`.
- Frequently filtered `JSONB` paths have GIN/expression indexes.
- No `JSON` (non-`JSONB`) columns exist.

**Example**:
```sql
-- Good: dynamic per-tenant custom attributes as JSONB, indexed for lookup
CREATE TABLE assetattribute (
    assetid        INTEGER      NOT NULL,
    customfield    JSONB        NOT NULL DEFAULT '{}'::jsonb,  -- schema-flexible per tenant
    createdttm     TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    createdby      VARCHAR(100) NOT NULL,
    updatedttm     TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updatedby      VARCHAR(100) NOT NULL,
    CONSTRAINT fk_assetattribute_asset FOREIGN KEY (assetid) REFERENCES asset (assetid)
);
CREATE INDEX idx_assetattribute_customfield ON assetattribute USING GIN (customfield);

-- Wrong: storing a queryable, constrained relationship inside JSONB
-- customfield -> {"clientId": 123, "statusCd": "A"}   -- model as columns + FK instead
```

---

## Rule PGSQL-13: Entity Decomposition & Relationship Modeling

**Rule**: Entities MUST be decomposed into parent and child tables according to normalization and relationship cardinality. Denormalization is permitted only as a justified, documented exception.

### Normalization baseline
- **All schemas MUST be normalized to at minimum Third Normal Form (3NF).** This is a hard requirement, not a suggestion. Every table MUST satisfy:
  - **1NF**: No repeating groups, no multi-valued columns, every column holds atomic values
  - **2NF**: All non-key attributes depend on the entire primary key (no partial dependencies in composite-key tables)
  - **3NF**: No transitive dependencies — every non-key attribute depends directly on the primary key, not on another non-key attribute
- A repeating set of attributes (e.g., multiple addresses, multiple phone numbers) MUST become a **child table**, not numbered columns (`address1`, `address2`, ...) and not a delimited string.
- Storing derived/calculated values (e.g., `totalamt` = `qty * unitprice`) in the same table as the source values violates 3NF — compute at query time or use a materialized view with documented refresh strategy.

### One-to-many (parent → child)
- Model as two tables: the child table holds a foreign key to the parent's primary key.
- The "many" side is the child. Example: `clientmaster` (parent) → `clientcontact` (child, FK `clientid`).
- Cascade behavior MUST be explicit (`ON DELETE CASCADE` when children cannot exist without the parent; `RESTRICT` when deletion must be blocked).

### Many-to-many
- MUST be modeled with a **mapping/junction table** (suffix `mapping`, per PGSQL-01) holding foreign keys to both parents.
- The FK pair MUST be the composite PK or a composite `UNIQUE` constraint (see PGSQL-11).
- Relationship-specific attributes (e.g., `assignedon`, `rolecd`) belong on the mapping table.

### One-to-one
- Model as a separate table only when justified: optional/sparse attributes, distinct security/access boundary, or a large column set rarely read with the parent. Otherwise keep the columns on the parent table.

### Decomposition triggers — split into a child table when:
- An attribute group repeats (one-to-many).
- An attribute group is optional/sparse and would produce many NULLs on the parent.
- An attribute group has a different lifecycle, ownership, or access-control boundary than the parent.
- A many-to-many relationship exists (use a mapping table).

### Denormalization (exception — need basis ONLY)
- Denormalization is **NOT permitted by default**. It is allowed ONLY when ALL of the following conditions are met:
  1. A **measured performance problem** exists that cannot be solved by indexing, query optimization, caching, or materialized views
  2. The denormalization is **targeted** — applies to a specific table/column, not a broad design choice
  3. A **documented justification** exists that includes: the performance problem observed, the benchmark/measurement proving the need, and why normalization alternatives were insufficient
  4. A **data consistency strategy** is defined (trigger-based sync, application-level refresh, materialized view refresh schedule, etc.)
  5. The denormalization is **reviewed and approved** by the team/architect before implementation
- **Convenience is NOT a justification for denormalization.** "It makes the query simpler" or "avoids a JOIN" is not acceptable without measured proof that the JOIN causes unacceptable performance at the expected data volume.
- Common denormalization patterns that MUST still follow the above criteria:
  - Caching a parent column on a child table (e.g., storing `clientname` on `order` to avoid a JOIN)
  - Pre-computed aggregates (e.g., `totalordercount` on `clientmaster`)
  - Flattened reporting tables (acceptable only for read-only analytics schemas, not OLTP)

**Verification**:
- Schema is at minimum 3NF — verified against all three normal form criteria. Any deviation is a blocking finding.
- No repeating-group columns (`x1`, `x2`, ...) or delimited multi-value strings where a child table is appropriate.
- No transitive dependencies exist (non-key columns depend only on the PK, not on other non-key columns).
- No derived/calculated values are stored alongside their source values without a documented refresh strategy.
- One-to-many relationships use a child table with an FK to the parent and explicit cascade behavior.
- Many-to-many relationships use a `mapping` table with a composite unique/PK on the FK pair.
- One-to-one splits are justified; otherwise attributes stay on the parent.
- Any denormalization has: documented performance measurement proving the need, documented justification explaining why normalized alternatives are insufficient, a defined consistency/sync strategy, and team/architect approval.

**Example** (one-to-many + many-to-many):
```sql
-- One-to-many: a client has many contacts (standard volume — SERIAL/INTEGER)
CREATE TABLE clientcontact (
    contactid   SERIAL       NOT NULL,
    clientid    INTEGER      NOT NULL,
    contactnm   VARCHAR(200) NOT NULL,
    createdttm  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    createdby   VARCHAR(100) NOT NULL,
    updatedttm  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updatedby   VARCHAR(100) NOT NULL,
    CONSTRAINT pk_clientcontact PRIMARY KEY (contactid),
    CONSTRAINT fk_clientcontact_clientmaster
        FOREIGN KEY (clientid) REFERENCES clientmaster (clientid) ON DELETE CASCADE
);
CREATE INDEX idx_clientcontact_clientid ON clientcontact (clientid);

-- Many-to-many: users <-> roles, with a relationship attribute on the mapping table
CREATE TABLE userrolemapping (
    userid      INTEGER      NOT NULL,
    roleid      INTEGER      NOT NULL,
    assignedon  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    createdttm  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    createdby   VARCHAR(100) NOT NULL,
    updatedttm  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updatedby   VARCHAR(100) NOT NULL,
    CONSTRAINT pk_userrolemapping PRIMARY KEY (userid, roleid),
    CONSTRAINT fk_userrolemapping_usermaster
        FOREIGN KEY (userid) REFERENCES usermaster (userid) ON DELETE CASCADE,
    CONSTRAINT fk_userrolemapping_rolemaster
        FOREIGN KEY (roleid) REFERENCES rolemaster (roleid) ON DELETE CASCADE
);
CREATE INDEX idx_userrolemapping_roleid ON userrolemapping (roleid);
```

---

## Rule PGSQL-14: Data Type Right-Sizing

**Rule**: Every column MUST use the smallest data type that can safely accommodate the full range of expected values. Over-sizing data types wastes storage, reduces cache efficiency, increases index size, and degrades query performance at scale.

### Integer Type Right-Sizing Rationale

> **Note**: For integer PK type selection rules and thresholds (`SMALLSERIAL`/`SERIAL`/`BIGSERIAL`), see PGSQL-04 (Data Type Standards). This section provides additional right-sizing guidance for non-PK integer columns.

- Use `SMALLINT` (INT2, 2 bytes) for non-PK columns with inherently small domains (e.g., `priorityval`, `retrycountval`, `ratingval`, `sortorderval`, `maxretriesval`) — do NOT use `INTEGER` for values that will never exceed a few hundred or thousand
- When choosing integer width, consider: storage per row × expected row count × number of indexes referencing the column — oversizing by one tier can waste GBs at scale

### VARCHAR Length Selection Guide

| Expected Content | Recommended Length | Avoid |
|---|---|---|
| Fixed-length codes (status, category, type) — `cd` suffix columns | `CHAR(1)`, `CHAR(2)`, or `CHAR(3)` — faster index lookups, no length header overhead | `VARCHAR` for any `cd`-suffixed column |
| Country codes (ISO) | `CHAR(2)` (ISO 3166-1 alpha-2) or `CHAR(3)` (alpha-3) | `VARCHAR(50)`, `VARCHAR(255)` |
| Currency codes | `CHAR(3)` (ISO 4217) | `VARCHAR(10)` |
| Variable-length short descriptions | `VARCHAR(20)` to `VARCHAR(30)` | `VARCHAR(100)`, `VARCHAR(255)` |
| Email addresses | `VARCHAR(254)` (RFC 5321 max) | `VARCHAR(500)` |
| Person names | `VARCHAR(100)` to `VARCHAR(150)` | `VARCHAR(255)`, `VARCHAR(500)` |
| Short descriptions | `VARCHAR(200)` to `VARCHAR(500)` | `TEXT` without justification |
| URLs | `VARCHAR(2048)` | `TEXT` without justification |
| File paths | `VARCHAR(260)` (Windows MAX_PATH) or `VARCHAR(4096)` (Linux) | `TEXT` without justification |

- Size `VARCHAR(n)` to the **realistic maximum** for the business domain — not a lazy default like `VARCHAR(255)`
- When unsure, research the domain standard (e.g., RFC limits for email, ISO standards for codes) and add a small buffer (10-20%)
- Document the sizing rationale as a column comment when the choice is non-obvious

### NUMERIC Precision Selection

- Use the **minimum precision and scale** that covers the business requirement:
  - Currency amounts: `NUMERIC(12,2)` for values up to 9,999,999,999.99 — do NOT use `NUMERIC(38,2)` unless dealing with astronomical amounts
  - Percentages: `NUMERIC(5,2)` for 0.00 to 999.99 — do NOT use `NUMERIC(10,4)` unless sub-cent precision is needed
  - Rates/ratios: Size to the actual decimal places required by the business calculation

### Anti-Patterns

| Anti-Pattern | Problem | Correct Approach |
|---|---|---|
| `VARCHAR(255)` for everything | Wastes storage, hides intent | Size to realistic max per column |
| `BIGINT` for all PKs | 8 bytes per row + every FK + every index | `INTEGER` for most tables; `BIGINT` only for >100M rows |
| `INTEGER` for boolean-like values | 4 bytes for a 1-bit concept | `BOOLEAN` (1 byte) or `SMALLINT` for multi-state |
| `NUMERIC(38,10)` for currency | Excessive precision, slower arithmetic | `NUMERIC(12,2)` or size to actual business range |
| `TEXT` for bounded fields | No length enforcement, optimizer hints lost | `VARCHAR(n)` with explicit max |

**Verification**:
- No `INTEGER` is used where `SMALLINT` would suffice (columns with domain <32K values)
- No `VARCHAR(255)` or other "default" lengths are used without domain-based justification
- `VARCHAR` lengths are sized to the realistic business maximum, not arbitrary round numbers
- `NUMERIC` precision and scale match the actual business requirement
- Column comments document non-obvious sizing decisions

> **Note**: PK type selection (`BIGINT`/`BIGSERIAL` volume justification) and FK type matching are verified under PGSQL-04 (Data Type Standards). This rule focuses on non-PK column right-sizing.

---

## Rule PGSQL-15: Named Schema Requirement

**Rule**: All application database objects MUST be created in a **named schema** — never in the default `public` schema:

- Every project MUST define a dedicated application schema (e.g., `thr`, `appcore`, `hr`) for its tables, views, sequences, and functions
- The `public` schema MUST NOT contain application objects — it may only retain PostgreSQL system extensions (e.g., `uuid-ossp`, `pgcrypto`) if required
- Schema creation MUST be part of the migration pipeline (e.g., `CREATE SCHEMA IF NOT EXISTS <name>`)
- SQLAlchemy `MetaData` (or equivalent ORM configuration) MUST set `schema=<name>` so all generated DDL targets the correct schema
- Connection pool / session configuration MUST set `search_path` to the application schema to avoid accidental cross-schema queries
- In multi-application environments, each application SHOULD have its own schema to enable independent security grants and avoid naming collisions

**Verification**:
- No application tables exist in the `public` schema
- A `CREATE SCHEMA IF NOT EXISTS` statement exists in the initial migration
- ORM configuration explicitly sets the schema name
- Connection pool sets `search_path` to the application schema
- Schema name follows lowercase-no-separators convention (consistent with PGSQL-01)

---

## Rule PGSQL-16: View Usage Guidelines

**Rule**: Database views MUST be used for appropriate read patterns and MUST NOT be misused for write operations or to hide complexity that belongs in the application layer:

### Views are PERMITTED for:
- Exposing a restricted, permission-limited projection of a table to prevent unintended data exposure
- Encapsulating common read-only joins/aggregations used by reporting or read APIs
- Providing a stable read contract while the underlying tables evolve (schema evolution buffer)

### Views are DISCOURAGED for:
- Writable views that hide multi-table update logic — business logic belongs in application code
- Deeply nested views (a view selecting from a view selecting from a view) that make performance tuning and debugging difficult
- Views that duplicate simple queries already well-served by the ORM

### Rules:
- Each view MUST have a documented purpose (as a SQL comment or in the data-model artifact)
- Prefer exposing views (not base tables) where direct table access by external consumers is undesirable for security
- Complex aggregation/multi-table views that are read frequently SHOULD be evaluated for materialization (`CREATE MATERIALIZED VIEW`) with a documented refresh strategy
- Materialized views MUST have a defined refresh schedule or trigger, and stale-data tolerance MUST be documented
- View naming convention: `vw_<descriptivename>` (e.g., `vw_activesession`, `vw_escalationsummary`)

**Verification**:
- Views have a documented purpose
- No business write-logic is hidden inside writable views
- Restricted views are used where direct table exposure is undesirable
- No excessive view nesting (>2 levels) without documented justification
- Materialized views have a defined refresh strategy
- View names follow the `vw_` prefix convention

---

## Rule PGSQL-17: Trigger Discipline

**Rule**: Business logic MUST reside in application code, not in database triggers. Triggers MUST be used sparingly and only for narrowly-scoped, approved patterns:

### Triggers are PERMITTED for:
- Updating the `updatedttm` audit column automatically on row modification (the primary use case)
- Enforcing complex cross-table constraints not expressible via CHECK/FK (rare — requires documented justification)
- Maintaining denormalized counters or summary columns for performance-critical read paths (with documented justification)

### Triggers are PROHIBITED for:
- Business logic (validation rules, calculations, workflow transitions, state machines) — these belong in application code
- Sending notifications, calling external services, or performing HTTP requests
- Cascading data changes that should be explicit in application transactions
- Anything that makes debugging harder by hiding side effects from the application developer

### Rules:
- Every trigger MUST be documented with a comment explaining why it exists, what it does, and why the logic cannot be in the application
- Trigger logic MUST be idempotent (safe to re-fire)
- Keep triggers minimal — a small bounded number per table (recommended: ≤2 per table). If more are needed, consolidate or move logic to the application
- Trigger functions MUST include proper exception handling (BEGIN...EXCEPTION...END)
- Trigger naming convention: `trg_<tablename>_<purpose>` (e.g., `trg_usersession_updatedttm`)

**Verification**:
- No business logic exists in database triggers
- Triggers are limited to audit-column updates and documented narrow-scope constraint enforcement
- Every trigger has a documentation comment
- No trigger calls external services or sends notifications
- Trigger count per table is ≤2 (or justified if more)
- Trigger functions handle exceptions properly

---

## Rule PGSQL-18: Connection & Credential Management

**Rule**: Application database access MUST be configured securely and efficiently with tiered principals:

### Tiered Access Principals
- **Read-only principal** (e.g., `<db>_readonly`) — granted only SELECT privileges. Used by reporting queries, read-API paths, and health checks
- **Read-write principal** (e.g., `<db>_readwrite`) — granted SELECT, INSERT, UPDATE, DELETE. Used by the application's transactional CRUD paths
- **Admin/owner principal** — reserved for schema migrations, provisioning, and administrative tasks only. NEVER used for routine application runtime queries

### Rules:
- The application runtime MUST connect with the read-write principal (or read-only where applicable) — never with the admin/owner role
- Connection configuration MUST come from environment variables or a managed secrets store — never hardcoded in source (see CONFIG-02 / ENCRYPT-02)
- Database credentials MUST be rotated on a defined schedule (recommended: every 90 days or per organizational policy)
- User/role creation, grants, and de-provisioning MUST be captured as version-controlled scripts in the repository — never applied ad-hoc
- Connection pooling MUST be configured (see PGSQL-06) — never open/close a connection per query
- Database port MUST be isolated from general network traffic (firewall/security-group restricted)
- Application MUST NOT use a shared/ambient database account across multiple unrelated services

**Verification**:
- Distinct read-only and read-write principals exist with appropriate privilege separation
- Runtime connects with least-privilege principal, not admin/owner
- Connection config sourced from environment variables / secrets store, not source code
- User/role provisioning scripts are version-controlled
- Connection pooling is configured
- Credential rotation schedule is documented
- Database port is network-restricted

---

## Rule PGSQL-19: Maintainability & Operational Hygiene

**Rule**: Database-facing code and operational processes MUST be maintainable and observable:

### Code Maintainability:
- Stored functions/procedures MUST implement meaningful exception handling (BEGIN...EXCEPTION blocks) — never silently swallow errors
- Non-trivial database logic (complex queries, functions, triggers) MUST include meaningful SQL comments explaining the business intent
- Generated/dynamic SQL MUST be commented with the generating context to aid debugging

### Data Lifecycle:
- Data retention policies (defined per PGSQL-09) MUST be operationalized with scheduled archive/purge jobs:
  - Expected growth rate (rows/day or rows/month) MUST be documented to inform capacity planning
- Data archival and purging logic MUST be implemented (scheduled jobs or partition management) so tables do not grow unbounded
- Archive/purge jobs MUST be documented, scheduled, and monitored for execution success

### Operational Observability:
- Long-running queries SHOULD be detectable via `pg_stat_activity` monitoring or `statement_timeout` configuration (see PGSQL-10)
- Table bloat (dead tuples) SHOULD be monitored; autovacuum settings SHOULD be tuned for high-write tables (see PGSQL-10)
- Schema drift detection SHOULD be in place — compare live schema against expected migration state periodically

**Verification**:
- Functions/procedures handle and surface errors meaningfully (no silent exception swallowing)
- Non-trivial database logic has explanatory comments
- Data retention policy is documented per table or per domain area
- Archival/purge jobs exist, are scheduled, and have monitoring/alerting
- Operational monitoring covers long-running queries and table bloat

---

## Rule PGSQL-20: DDL Documentation via COMMENT ON

**Rule**: Every table and every non-obvious column MUST have a `COMMENT ON` statement in the DDL explaining its business purpose:

- Every `CREATE TABLE` MUST be accompanied by a `COMMENT ON TABLE` statement describing the table's business purpose and role in the domain
- Non-obvious columns MUST have `COMMENT ON COLUMN` explaining their meaning — not just restating the column name
- `JSONB` columns MUST have a comment documenting the expected content/schema shape and key names (see PGSQL-12)
- `TEXT` columns MUST have a comment explaining why an unbounded type is needed (aligns with PGSQL-04 TEXT justification)
- Comments MUST explain WHY (business context), not just WHAT (technical description)

**Examples**:
```sql
COMMENT ON TABLE thr.usersession IS 'Tracks individual user interaction sessions across all channels. One row per session. Parent of conversationmessage and workflowexecution.';

COMMENT ON COLUMN thr.usersession.gatheredinfo IS 'JSONB storing form data collected during the session. Expected keys vary by workflow — typically includes employee fields like name, email, department. Schema validated by application before write.';

-- ❌ Bad comment (just restates the name)
COMMENT ON COLUMN thr.usersession.createdttm IS 'Created date time';

-- ✅ Good comment (explains business context)
COMMENT ON COLUMN thr.usersession.expiresttm IS 'UTC timestamp after which the session is considered expired. Used by the session-cleanup job to identify and close stale sessions.';
```

**Verification**:
- Every table has a `COMMENT ON TABLE` statement
- JSONB columns have comments explaining expected schema/shape
- TEXT columns have comments justifying unbounded type
- Comments provide business context, not just technical restatements
- Non-obvious columns (anything whose purpose is not immediately clear from the name) have explanatory comments

---

## Rule PGSQL-21: Enum/Lookup Data Pattern

**Rule**: Value-constrained columns MUST use the appropriate pattern based on whether the set of values is fixed or dynamic. PostgreSQL `CREATE TYPE ... AS ENUM` MUST NOT be used.

### Small fixed sets (values never change without code deploy):
- Use `CHAR(n)` (where n = 1, 2, or 3) with a `CHECK` constraint for `cd`-suffixed columns — these are fixed-length codes and MUST NOT use `VARCHAR`
- Examples: status codes (`'A'` = Active, `'I'` = Inactive), priority (`'L'` = Low, `'M'` = Medium, `'H'` = High, `'C'` = Critical), role codes (`'AD'` = Admin, `'US'` = User)
- **NEVER use PostgreSQL `CREATE TYPE ... AS ENUM`** — values cannot be removed without recreating the type, and this complicates migrations significantly

```sql
-- ✅ CHAR(1) + CHECK for fixed sets (cd-suffixed columns)
sessionstatuscd CHAR(1) NOT NULL CHECK (sessionstatuscd IN ('A', 'P', 'C', 'X', 'E'))
-- A=Active, P=Paused, C=Completed, X=Expired, E=Escalated
```

### Growing/configurable sets (can change via admin UI without code deploy):
- Use a dedicated **lookup/master table** with a foreign key reference
- Examples: categories, departments, skill types, leave types — managed by administrators
- The lookup table MUST follow PGSQL-01 naming with `master` suffix (e.g., `categorymaster`, `leavetypemaster`)

```sql
-- ✅ Lookup table for dynamic sets
CREATE TABLE thr.leavetypemaster (
    leavetypemasterid  SMALLSERIAL  NOT NULL,
    leavetypename      VARCHAR(100) NOT NULL,
    isactivefl         BOOLEAN      NOT NULL DEFAULT TRUE,
    createdttm         TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    createdby          VARCHAR(100) NOT NULL,
    updatedttm         TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updatedby          VARCHAR(100) NOT NULL,
    CONSTRAINT pk_leavetypemaster PRIMARY KEY (leavetypemasterid),
    CONSTRAINT uq_leavetypemaster_name UNIQUE (leavetypename)
);

-- FK reference from transactional table
leavetypemasterid SMALLINT NOT NULL REFERENCES thr.leavetypemaster(leavetypemasterid)
```

**Verification**:
- No PostgreSQL ENUM types (`CREATE TYPE ... AS ENUM`) exist in the schema
- Fixed-value `cd`-suffixed columns use `CHAR(1)`, `CHAR(2)`, or `CHAR(3)` + `CHECK` constraint — never `VARCHAR`
- Dynamic/growing value sets use lookup/master tables with FK references
- The distinction (fixed vs. dynamic) is documented for each constrained column

---

## Rule PGSQL-22: High Availability & Failover

**Rule**: Projects with availability requirements MUST define a replication and failover strategy:

### Replication Mode:
- **Asynchronous** — primary commits without waiting for replicas; replicas may lag (acceptable for most read-replica use cases)
- **Synchronous** — primary commits only after at least one replica confirms write; provides zero-data-loss guarantee but adds write latency

### Replication Type:
- **Physical** (WAL-level) — byte-for-byte replica of the entire cluster; simplest for HA failover
- **Logical** (object-level) — selective replication of specific tables/databases; useful for cross-version upgrades or partial replication

### Requirements:
- For HA, provision at minimum a primary plus one standby (recommended: primary + 2 standbys in different availability zones)
- Automated heartbeat-driven failover MUST be configured (e.g., Patroni, pg_auto_failover, or cloud-managed HA like Azure HA or RDS Multi-AZ)
- Distinguish **Warm Standby** (not open for queries) from **Hot Standby** (serving read-only queries for load distribution)
- Replication connections MUST be SSL-secured
- `max_wal_senders` and `max_replication_slots` MUST be configured sufficiently

**Verification**:
- Replication mode (async/sync) and type (physical/logical) are documented and justified
- HA topology (primary + standbys, locations, automated failover tool) is defined
- Replication connections use SSL
- Streaming-replication settings are configured appropriately

---

## Rule PGSQL-23: Backup, Recovery & Archival Strategy

**Rule**: Every project MUST define a complete backup and recovery strategy aligned to RPO/RTO:

### Requirements:
- **RPO** (Recovery Point Objective) and **RTO** (Recovery Time Objective) MUST be documented
- **Backup method** MUST be defined:
  - **Logical** (`pg_dump` / `pg_dumpall`) — suitable for smaller databases or weekly full backups
  - **Physical base backup** (`pg_basebackup`) — for daily/incremental backups of production databases
- **WAL archiving** MUST be enabled for production databases to support Point-In-Time Recovery (PITR)
- **Backup frequency** MUST be defined (e.g., daily base backup + continuous WAL archiving)
- **Retention policy** MUST specify: recovery window (days/weeks), backup redundancy count, and when old backups are purged
- **Backup testing**: Restores MUST be tested periodically (at least quarterly) to validate backup integrity
- **Archives MUST be encrypted** at rest (aligns with ENCRYPT-05)

### Disaster Recovery:
- A DR runbook MUST exist for availability-sensitive projects, covering:
  - Steps to promote a standby to primary
  - DNS/load-balancer failover procedure
  - Post-failover validation checklist
  - Communication/escalation contacts

**Verification**:
- RPO/RTO are documented
- Backup method + frequency + WAL archiving are defined
- Retention policy is documented
- Backup restore testing is scheduled (at least quarterly)
- DR runbook exists for availability-sensitive projects
- Archives are encrypted at rest

---

## Rule PGSQL-24: Storage & Instance Configuration

**Rule**: PostgreSQL storage layout and instance-level settings MUST be configured for durability and performance — not left at defaults for production:

### Storage Layout:
- **Separate WAL from data**: place `pg_wal` on a separate volume/disk from the main data directory to avoid I/O contention and improve write throughput
- **Tablespaces**: use dedicated tablespaces to place large/high-I/O tables or indexes on appropriate storage tiers (SSD for hot data, HDD for archive) where the workload justifies it
- For managed DBaaS (Azure, AWS RDS, etc.): configure the equivalent storage tiers and IOPS provisioning

### Instance Configuration (MUST tune for production):
- **Memory**: `shared_buffers` (typically 25% of RAM), `work_mem` (per-sort/hash operation), `maintenance_work_mem` (for VACUUM/CREATE INDEX), `effective_cache_size` (OS cache hint for planner)
- **WAL/Checkpoint**: `max_wal_size`, `checkpoint_completion_target` — tune to smooth write spikes
- **Autovacuum**: MUST be enabled (never disabled globally). Scale factors and thresholds tuned for high-write tables so statistics stay current (see PGSQL-10)
- **Connections**: `max_connections` sized appropriately for the connection pool; prefer pooler-level limiting (PgBouncer) over high `max_connections`

### Growth Safeguards:
- Configure `temp_file_limit` to prevent a single query from filling disk with temporary spills
- Configure log rotation and retention so logs do not grow unbounded
- Monitor data directory and WAL volume growth; alert before reaching capacity thresholds

**Verification**:
- WAL is on a separate volume from data (or DBaaS equivalent configured)
- Key memory/checkpoint/WAL settings are tuned for the instance, not left at PostgreSQL defaults
- Autovacuum is enabled and tuned; no global disabling
- `temp_file_limit` and log rotation are configured
- Storage growth monitoring/alerting is in place
- Tablespace strategy is documented for large/high-I/O objects where applicable

---

## Enforcement Integration

These rules are cross-cutting constraints that apply to every AI-DLC stage when enabled. At each stage:
- Evaluate all PGSQL rule verification criteria against the artifacts produced
- Include a "Database Standards Compliance" section in the stage completion summary listing each rule as compliant, non-compliant, or N/A
- If any rule is non-compliant, this is a blocking database finding — follow the blocking finding behavior defined in the Overview
- Include database standard references in design documentation, code generation plans, and test instructions

### Stage Applicability Guide

| Rule | Requirements | Application Design | Functional Design | NFR Design | Infrastructure Design | Code Generation | Build & Test |
|------|---|---|---|---|---|---|---|
| PGSQL-00 | ✓ | — | — | — | ✓ | — | — |
| PGSQL-01 | — | ✓ | ✓ | — | — | ✓ | — |
| PGSQL-02 | — | ✓ | ✓ | — | — | ✓ | — |
| PGSQL-03 | — | — | ✓ | — | — | ✓ | — |
| PGSQL-04 | — | — | ✓ | — | — | ✓ | — |
| PGSQL-05 | — | — | ✓ | ✓ | — | ✓ | — |
| PGSQL-06 | — | — | — | — | — | ✓ | ✓ |
| PGSQL-07 | — | — | ✓ | — | — | ✓ | — |
| PGSQL-08 | — | — | — | — | ✓ | ✓ | ✓ |
| PGSQL-09 | — | ✓ | ✓ | — | — | ✓ | — |
| PGSQL-10 | — | — | ✓ | ✓ | — | ✓ | ✓ |
| PGSQL-11 | — | ✓ | ✓ | — | — | ✓ | — |
| PGSQL-12 | — | — | ✓ | — | — | ✓ | — |
| PGSQL-13 | — | ✓ | ✓ | — | — | ✓ | — |
| PGSQL-14 | — | — | ✓ | — | — | ✓ | — |
| PGSQL-15 | — | — | — | — | ✓ | ✓ | — |
| PGSQL-16 | — | — | ✓ | — | — | ✓ | — |
| PGSQL-17 | — | — | ✓ | — | — | ✓ | — |
| PGSQL-18 | — | — | — | — | ✓ | ✓ | — |
| PGSQL-19 | — | — | — | — | — | ✓ | ✓ |
| PGSQL-20 | — | — | ✓ | — | — | ✓ | — |
| PGSQL-21 | — | — | ✓ | — | — | ✓ | — |
| PGSQL-22 | ✓ | — | — | ✓ | ✓ | — | — |
| PGSQL-23 | ✓ | — | — | ✓ | ✓ | — | ✓ |
| PGSQL-24 | — | — | — | ✓ | ✓ | — | ✓ |

Legend: ✓ = Enforce at this stage | — = N/A for this stage
