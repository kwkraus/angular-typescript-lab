# Database Standards — Opt-In

**Extension**: Database Standards (General)

## Opt-In Prompt

The following question is automatically included in the Requirements Analysis clarifying questions when this extension is loaded:

```markdown
## Question: Database Standards Extension
Should general database standards be enforced for this project?

A) Yes — enforce all DB rules as blocking constraints (recommended for all projects using a relational database)
B) No — skip all DB rules (suitable for projects with no relational database, or where database standards are managed externally)

[Answer]: 
```

## Clarificatory Questions

The following question is presented to the user during Requirements Analysis when this extension is opted-in (Answer = A). It refines how specific rules are applied based on the project context.

**Note**: The following concerns are handled by their dedicated extensions and do NOT require additional questions here:
- PostgreSQL-specific implementation (types, indexing methods, JSONB, partitioning, HA, backup, tuning) → PostgreSQL Application Development Standards (PGSQL-00..PGSQL-24)
- Multi-tenancy isolation → Multi-Tenancy Isolation extension (MT-01, MT-04)
- Sensitive data classification & PII → Encryption & Data Protection extension (ENCRYPT-06)
- Secrets management → Config & Secrets extension (CONFIG-02) and Encryption extension (ENCRYPT-02)
- Database access control & least privilege → Security Auth extension (AUTH-04, AUTH-09)

```markdown
## Question: Database Engine
Which relational database engine will this project use? This determines which physical naming, data type, key, and audit-column conventions apply.

A) PostgreSQL — the PostgreSQL Application Development Standards (PGSQL-00..PGSQL-24) govern all physical conventions (recommended per DB-00)
B) Other (please describe after [Answer]: tag below) — the general DB physical conventions (DB-01..DB-04) govern

[Answer]: 
```

**Impact**:
- A → PGSQL-01..PGSQL-05 are authoritative for physical conventions; DB-01..DB-04 physical conventions are marked **N/A** (see "Engine-Specific Precedence" in `database-standards.md`)
- B → DB-01..DB-04 govern directly; the PostgreSQL extension should be disabled

The selected engine MUST be recorded in `aidlc-docs/aidlc-state.md` under `## Extension Configuration` as:
`Database Engine: PostgreSQL` or `Database Engine: Other (<engine name>)`

---

```markdown
## Question: Soft Delete Strategy
Does this project handle business-critical or auditable data that requires soft deletes?

A) Yes — enforce soft deletes on all business-critical tables (DB-08 fully enforced)
B) Partial — some tables require soft deletes, others use hard deletes (team will document per-table decisions)
C) No — this project only handles transient/ephemeral data where hard deletes are acceptable (DB-08 marked N/A)

[Answer]: 
```
