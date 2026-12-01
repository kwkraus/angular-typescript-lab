# Domain Knowledge — Project Context Extension

## What This Extension Provides

Project-specific context that the AI uses alongside TfO standards during code generation:
- Domain terminology and entity relationships unique to your business
- Business rules that no TfO standard can define (they're specific to your application)
- Integration contracts with external systems
- Domain events and workflows that drive system behavior
- Data sensitivity classifications (which of YOUR fields need security treatment)
- API consumers and their version expectations
- Known constraints and tech debt the AI should work around

## Relationship to TfO Standards

This extension **complements** TfO standards — it does NOT replace or override them.

- TfO standards define **HOW** to build (error formats, security patterns, API design)
- This extension defines **WHAT** you're building (your domain, entities, business rules)

If an entry in this file contradicts a TfO rule, the TfO rule wins.

## When to Enable

Enable this extension when your team has project-specific context that the AI needs
to generate correct, domain-aligned code. Skip it for generic utilities or proof-of-concepts
where no domain knowledge exists.

## Opt-In Prompt

```markdown
## Question: Domain Knowledge
Does your project have documented domain context (business rules, entity models,
integration contracts, or team conventions) that should guide code generation?

A) Yes — Load project-specific domain knowledge
   (Team must populate `domain-knowledge-baseline.md` with their context.
   TfO standards remain mandatory; domain knowledge adds project-specific guidance on top.)

B) No — Skip domain knowledge (use TfO standards only, no project-specific context)
   (Suitable for generic utilities, PoCs, or early-stage projects without documented domain.)

[Answer]:
```
