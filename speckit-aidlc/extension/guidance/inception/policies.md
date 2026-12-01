# Policy selection during specification

The generated `policy-index.yml` is a routing lookup, not a replacement for the
policy text. Its `source` activation means the companion opt-in contains the
actual activation conditions; it does not mean optional. Consult the companion
before deciding applicability, including conditional mandatory activation.
Use the index's triggers as routing hints, not exhaustive or automatically
executed rules. When applicability is uncertain, consult the companion rather
than silently excluding it. Follow the dependency links for selected policies.
The workflow checks the index, local Markdown links, and library contents for
structural errors and drift before authoring; it does not decide policy
applicability or prove semantic compliance.

This workspace's permanent platform context is an enterprise multi-tenant
AI/agentic platform (Agent + MCP + UI), on managed Kubernetes, with physical
tenant data separation. Resiliency, observability, security, multi-tenancy, and
platform-cluster baselines are mandatory. Do not ask whether to enable them or
re-ask the fixed topology or tenancy strategy. Read their rules when expressing
relevant requirements and identify unresolved requirement-level questions.
In Context and Constraints, explicitly name the five policy IDs
`resiliency-baseline`, `observability-baseline`, `security-baseline`,
`multi-tenancy-isolation`, and `platform-cluster`.

Read existing project-wide hosting and cloud choices from the reviewed
constitution before asking. If absent, ask; do not treat Kubernetes availability
on several providers as a decision to use every provider.
Record each decision in Context and Constraints as `Cloud Strategy: ...` and
`Hosting Model: ...`, or use a specific clarification marker when unknown.

Select additional standards using their original opt-in conditions, including
mandatory or conditionally mandatory rules. Preserve those conditions even when
their technical checks happen later. React framework-specific questions require
explicit user confirmation; existing React code alone is not confirmation.
For example, the enterprise agentic framework's companion requires automatic
activation when its agentic-backend or orchestration criteria are met.
Defer framework, styling, state-management, database, infrastructure, and
other implementation choices to Plan.

The retained policy files contain legacy lifecycle and output instructions.
They are reference material for substantive policy, not an alternative
controller: ignore instructions to create `aidlc-docs`, audit/state files,
ask a legacy gate, run sync, or advance to a subsequent phase. Resolve
conflicts with the permanent platform context and this workflow explicitly;
never silently disable a mandatory rule.
