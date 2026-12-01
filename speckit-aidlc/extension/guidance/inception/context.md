# Existing-system context

For a brownfield feature, inspect the relevant existing behavior, business
rules, users, integrations, and constraints. Distinguish evidence from
inference; identify unknowns instead of assuming behavior. Summarize findings in
the native specification's Context and Constraints section.

Describe the existing system only as needed to understand the request. Do not
propose a target architecture, choose technologies, define components, or
create a separate reverse-engineering output tree. The workflow owns G01.

Distinguish observed behavior from the mandated target platform. Include the
mandatory policy IDs `resiliency-baseline`, `observability-baseline`,
`security-baseline`, `multi-tenancy-isolation`, and `platform-cluster`. Record
the already known decisions as `Cloud Strategy: ...` and `Hosting Model: ...`.
If either is not known, record a specific `[NEEDS CLARIFICATION: ...]` marker
instead of assuming an answer. Use the reviewed constitution and supplied
feature input before asking.
