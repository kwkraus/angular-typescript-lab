# PostgreSQL Application Development Standards — Opt-In

**Extension**: PostgreSQL Application Development Standards

## Opt-In Prompt

The following question is automatically included in the Requirements Analysis clarifying questions when this extension is loaded:

```markdown
## Question: PostgreSQL Application Development Standards Extension
Should PostgreSQL application development standards be enforced for this project?

A) Yes — enforce all PGSQL rules as blocking constraints (recommended for all projects that build application code against PostgreSQL)
B) No — skip all PGSQL rules (suitable for projects not using PostgreSQL, or where application-level database standards are managed externally)

[Answer]: 
```

## Clarificatory Questions

The following questions are presented to the user during Requirements Analysis when this extension is opted-in (Answer = A). They refine how specific rules are applied based on project context.

**Note**: The following concerns are handled by their dedicated extensions and do NOT require additional questions here:
- Parameterized queries & SQL injection prevention → Security Auth extension (AUTH-17.1)
- Secrets management & no hardcoded credentials → Config & Secrets (CONFIG-02), Encryption (ENCRYPT-02)
- SSL/TLS & data-at-rest/in-transit encryption → Encryption extension (ENCRYPT-05)
- Access control & least privilege → Security Auth extension (AUTH-04, AUTH-09)
- General database principles (naming, audit columns, keys, query hygiene, migrations, retention, connection mgmt, security) → Database Standards (DB-00..DB-14)

```markdown
## Question: Availability & Failover Requirements
Does this project have high-availability requirements that need replication and failover (PGSQL-22) and a formal backup/DR strategy (PGSQL-23)?

A) Yes — mission-critical/production workload; enforce HA/failover (PGSQL-22) and full backup/retention/DR (PGSQL-23)
B) Backup only — no HA/replication needed, but enforce backup, retention, and recovery (PGSQL-23); mark PGSQL-22 as N/A
C) No — non-critical/ephemeral workload; mark PGSQL-22 and PGSQL-23 as N/A (team documents minimal backup approach)

[Answer]: 
```

<!--
DISABLED — no rule mapping.

## Question: Graph Data Requirements
Does this project require graph data modeling on PostgreSQL (PGSQL-12, Apache AGE)?

A) Yes — graph workloads are in scope; enforce PGSQL-12 (use Apache AGE unless a standalone graph DB is justified)
B) No — no graph data requirements; mark PGSQL-12 as N/A

[Answer]: 
-->