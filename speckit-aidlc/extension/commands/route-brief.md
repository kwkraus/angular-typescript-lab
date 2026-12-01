---
description: "Propose the process continuation for an AIDLC specification"
---

# Process routing

Arguments from the workflow:

$ARGUMENTS

Read the approved specification. Do not change any file. Propose a process
continuation and an appropriate depth for a separate, later Plan phase based on
the feature's scope, risk, and uncertainty. Describe only process activities:
do not select technologies, propose an architecture, create a plan, or start a
later command. The user must explicitly start any subsequent phase.

At the end of your output emit exactly one bounded JSON object between these
literal markers, with no Markdown fence:

```
AIDLC_ROUTE_BRIEF_BEGIN
{"plan_depth":"standard","reason":"...","continuation":"...","questions":[]}
AIDLC_ROUTE_BRIEF_END
```

`plan_depth` must be `minimal`, `standard`, or `comprehensive`; `reason` and
`continuation` must be nonempty strings. `questions` contains only essential,
unanswered process questions. Do not include secrets or unrelated file content.
Return to the workflow; it owns the route review.
