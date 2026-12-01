# .NET Backend Tech Stack — Opt-In

**Extension**: .NET Backend Tech Stack

## Opt-In Prompt

The following question is presented during the **Application Design stage** (NOT during Requirements Analysis). This extension is triggered ONLY when .NET / C# has been identified as the backend language.

### Trigger Condition

This opt-in question SHALL be presented when:
- The project has been confirmed to use **.NET / C#** as the backend language
- The current stage is **Application Design** (first design stage)

### Technology Choice Question

```markdown
## Question: .NET Backend Technology Choices

.NET has been identified as the backend language. The following technologies are enforced for TfO .NET backends. Please confirm the data-access and testing choices for your project:

### Mandatory (enforced automatically when .NET backend is selected):
- **REST API**: ASP.NET Core Web API (latest .NET LTS)
- **Database**: PostgreSQL (managed DBaaS)
- **Authentication**: OAuth2/OIDC (JWT validation via MSAL / Microsoft.Identity.Web, with IdP abstraction layer)
- **Runtime**: latest .NET LTS, pinned via global.json + exact Docker tag
- **Coding Standards**: NuGet version pinning, exception handling (RFC 7807), .editorconfig + analyzers + nullable, async discipline, Serilog structured logging, OpenAPI/Swagger contract, API performance
- **C# Style & Design Standards**: naming conventions, modern C# idioms, immutability & type design, method/class design
- **Reliability & Safety Standards**: strongly-typed config with startup validation, safe serialization (no insecure deserialization), DI lifetime correctness, resource disposal, UTC time handling, culture-invariant parsing, health checks, graceful shutdown, security headers/HSTS, thread safety

### Data Access approach (select what applies):
1) **Dapper** (Recommended) — parameterized micro-ORM for standard CRUD
2) **Dapper + SQLKata** — add the query builder for complex/portable queries
3) **Dapper + Entity Framework** — add EF for bulk operations or where Dapper is insufficient

Which data-access approach does your project need?

A) Dapper only (recommended default for CRUD/enterprise APIs)
B) Dapper + SQLKata (complex/portable query needs)
C) Dapper + Entity Framework (bulk operations or EF-heavy scenarios)
D) Dapper + SQLKata + Entity Framework (mixed needs)

[Answer]: 
```

### .NET LTS Version Selection Question

This question SHALL be presented when:
- The project has been confirmed to use **.NET / C#** as the backend language
- The current stage is **Application Design** (first design stage)
- The agent detects **two or more active .NET LTS versions** (i.e., versions that are not EOL and not approaching EOL within 6 months) per the Microsoft .NET support calendar

If only **one** active LTS version exists, this question is NOT presented — the single LTS is used automatically.

```markdown
## Question: .NET LTS Version Selection

Multiple active .NET LTS versions were detected:

{list detected LTS versions with their support end dates, e.g.:
- .NET 8 LTS (support ends November 2026)
- .NET 10 LTS (support ends November 2028)}

Which .NET LTS version should this project target?

{dynamically generated options based on detected versions, newest LTS marked as recommended}

[Answer]: 
```

#### LTS Version Selection Enforcement

- The selected version becomes the pinned target for `<TargetFramework>`, `global.json`, and Docker image tags per TECH-NET-05
- The default recommendation is the **newest active LTS** version (not the lowest)
- If the user selects an older LTS, it MUST still satisfy TECH-NET-05 (not EOL within 6 months)

---

### Enforcement Behavior

Based on the user's answer:
- **All options**: The mandatory rules (TECH-NET-01 through TECH-NET-12) become blocking constraints from this stage onward when .NET is the backend language
- The data-access selection determines which packages are expected in generated code:
  - **A**: Dapper only
  - **B**: Dapper + SqlKata
  - **C**: Dapper + Entity Framework (`Npgsql.EntityFrameworkCore.PostgreSQL`)
  - **D**: Dapper + SqlKata + Entity Framework
- Regardless of answer, Entity Framework is **Accepted** only for bulk/complex cases — CRUD MUST use Dapper (TECH-NET-02); `DapperPlus` requires a documented EA exception
- TECH-NET-04 (OAuth2/OIDC + MSAL) and TECH-NET-05 (latest .NET LTS) are **always enforced** regardless of answer when .NET backend is selected
