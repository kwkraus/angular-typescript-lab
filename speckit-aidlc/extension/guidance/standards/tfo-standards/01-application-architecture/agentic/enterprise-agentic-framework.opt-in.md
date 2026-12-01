# Enterprise Agentic AI Framework — Activation

**Extension**: Enterprise Agentic AI Framework

## Mandatory Activation

This extension is **MANDATORY** for all agentic AI application backend projects. When the project is identified as building an agentic AI application backend during Requirements Analysis, this extension SHALL be automatically activated without user opt-in.

### Auto-Activation Criteria

The Enterprise Agentic AI Framework rules are automatically enforced when ANY of the following conditions are detected:

- The project involves building an agentic AI application backend
- The project involves multi-agent orchestration or coordination
- The project involves autonomous agent-to-agent communication
- The project involves LLM-driven workflow execution with multiple agents
- The project involves enterprise agent systems with SOP-driven processes

When auto-activation criteria are met, the model SHALL:
1. Inform the user that the Enterprise Agentic AI Framework rules are being enforced as mandatory constraints
2. Proceed with all AGENTIC-FW rules as blocking constraints
3. Skip the opt-in question — no user confirmation is required

### Opt-Out (Non-Agentic Projects Only)

For projects that do NOT meet the auto-activation criteria above (e.g., non-agentic applications, simple single-LLM integrations, or projects without enterprise agent orchestration requirements), this extension is not loaded and no question is presented.

## Confirmation Prompt (Informational Only)

When auto-activation occurs, the following informational message is presented to the user:

```markdown
## Notice: Enterprise Agentic AI Framework — Mandatory Enforcement

This project has been identified as an agentic AI application backend. The Enterprise Agentic AI SDLC framework rules are **mandatory** and will be enforced as blocking constraints. This covers:

- DSL compliance and meta-model validation
- Governance policies and prompt governance
- SOP traceability and canonical architecture enforcement
- Agent single responsibility and orchestration boundaries
- MCP gateway isolation and tool statelessness
- Retry, exception, and fallback policies
- Human-in-the-loop governance
- Explainability and auditability
- Structured output governance and cost tracking
- Agent turn latency SLAs and quality evaluation
- Agent service identity and delegation chain governance
- Human feedback integration

All AGENTIC-FW rules (AGENTIC-FW-01 through AGENTIC-FW-36) are active.
```
