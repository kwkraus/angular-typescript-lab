"""Deterministic stand-in for Copilot during workflow integration tests."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path


def replace_section(text: str, heading: str, replacement: str) -> str:
    pattern = re.compile(rf"(?ms)^## {re.escape(heading)}[^\n]*\n.*?(?=^## |\Z)")
    if pattern.search(text):
        return pattern.sub(lambda _: replacement.rstrip() + "\n\n", text, count=1)
    return text.rstrip() + "\n\n" + replacement.rstrip() + "\n"


def main() -> int:
    prompt = sys.argv[sys.argv.index("-p") + 1]
    match = re.search(r"/speckit-aidlc-(context|requirements|story-brief|stories|route-brief)\b", prompt)
    if not match:
        print(f"unexpected fake Copilot invocation: {prompt[:200]}", file=sys.stderr)
        return 2
    command = match.group(1)
    with Path(os.environ["AIDLC_TEST_LOG"]).open("a", encoding="utf-8") as log:
        log.write(command + "\n")
    if "AIDLC_TEST_PROMPTS" in os.environ:
        with Path(os.environ["AIDLC_TEST_PROMPTS"]).open("a", encoding="utf-8") as log:
            log.write(json.dumps(prompt) + "\n")
    root = Path.cwd()
    feature_value = os.environ.get("SPECIFY_FEATURE_DIRECTORY")
    if not feature_value:
        feature_value = json.loads((root / ".specify" / "feature.json").read_text(encoding="utf-8"))["feature_directory"]
    feature = Path(feature_value)
    if not feature.is_absolute():
        feature = root / feature
    spec_path = feature / "spec.md"
    text = spec_path.read_text(encoding="utf-8")
    mode = os.environ.get("AIDLC_TEST_MODE", "")
    context = """## Context and Constraints

Existing behavior: the calculator supports basic arithmetic when applicable.
Target platform: enterprise multi-tenant Agent + MCP + UI on Kubernetes.
Physical isolation applies to each tenant's data.
Cloud Strategy: multi-cloud
Hosting Model: managed infrastructure
Mandatory policies: resiliency-baseline, observability-baseline,
security-baseline, multi-tenancy-isolation, platform-cluster.
"""
    if command == "context":
        text = replace_section(text, "Context and Constraints", context)
    elif command == "requirements":
        if "Existing behavior: the calculator" not in text:
            text = replace_section(text, "Context and Constraints", context)
        req = """## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The user can add two numeric values.
- **FR-002**: The system reports invalid input without losing the current values.
"""
        if mode == "unresolved-requirements":
            req += "- **FR-003**: [NEEDS CLARIFICATION: Which precision is required?]\n"
        if "add subtraction" in prompt.lower():
            req += "- **FR-003**: The user can subtract one numeric value from another.\n"
        text = replace_section(text, "Requirements", req)
        text = replace_section(text, "Success Criteria", """## Success Criteria *(mandatory)*

- **SC-001**: Users can complete an addition in under 10 seconds.
""")
        text = replace_section(text, "Assumptions", "## Assumptions\n\n- Users enter numeric values.")
        text = replace_section(text, "Clarifications", "## Clarifications\n\n- The feature request specifies the initial scope.")
        text = re.sub(r"\A.*?(?=^## )", "# Feature Specification: Calculator\n\n**Status**: Draft\n\n", text, flags=re.MULTILINE | re.DOTALL)
        if mode == "create-plan":
            (feature / "plan.md").write_text("premature technical plan\n", encoding="utf-8")
        if mode == "create-checklist":
            checklist = feature / "checklists" / "requirements.md"
            checklist.parent.mkdir(exist_ok=True)
            checklist.write_text("# Requirements review\n\n- [ ] Review calculation requirements.\n", encoding="utf-8")
        if mode == "modify-code":
            (root / "src" / "main.py").write_text("changed outside inception\n", encoding="utf-8")
        if mode == "modify-context":
            text = text.replace("Existing behavior: the calculator", "Unapproved change: the calculator")
    elif command == "story-brief":
        include = mode != "skip-stories"
        if mode == "malformed-brief":
            print("AIDLC_STORY_BRIEF_BEGIN\nnot-json\nAIDLC_STORY_BRIEF_END")
            return 0
        brief = {
            "include": include,
            "reason": "The feature directly changes user behavior." if include else "A concise scenario is sufficient.",
            "approach": "Use a user journey with explicit acceptance criteria.",
            "questions": ["What precision is required?"] if mode == "story-questions" else [],
        }
        print("AIDLC_STORY_BRIEF_BEGIN")
        print(json.dumps(brief))
        print("AIDLC_STORY_BRIEF_END")
        if mode == "truncated-brief":
            print("x" * 10000)
        return 0
    elif command == "route-brief":
        brief = {
            "plan_depth": "standard",
            "reason": "The user-facing feature needs a considered implementation approach.",
            "continuation": "End Inception; start Plan separately before later implementation.",
            "questions": ["Who will review the later plan?"] if mode == "route-questions" else [],
        }
        print("AIDLC_ROUTE_BRIEF_BEGIN")
        print(json.dumps(brief))
        print("AIDLC_ROUTE_BRIEF_END")
        if mode == "truncated-route":
            print("x" * 10000)
        return 0
    elif command == "stories":
        text = replace_section(text, "User Scenarios & Testing", """## User Scenarios & Testing *(mandatory)*

### User Story 1 - Add numbers (Priority: P1)

A user adds two numbers and sees the result.

**Acceptance Scenarios**:
1. **Given** two valid numbers, **When** the user adds them, **Then** the correct sum is displayed.
""")
        if mode == "change-requirements":
            text = text.replace("add two numeric values", "multiply two numeric values")
        if mode == "unresolved-stories":
            text = text.replace("the correct sum is displayed", "[NEEDS CLARIFICATION: What result format is required?]")
    spec_path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Completed synthetic {command} stage.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
