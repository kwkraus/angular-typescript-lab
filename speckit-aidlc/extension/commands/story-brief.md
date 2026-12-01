---
description: "Assess whether a separate user-story ceremony adds value"
---

# Story assessment and approach

Arguments from the workflow:

$ARGUMENTS

Read `.specify\extensions\aidlc\guidance\inception\stories.md` and the active
feature's `spec.md`. Do not change any file. Propose whether a separate story
planning and approval ceremony adds value, defaulting to inclusion when in
doubt. For either decision, explain the rationale and give a concise approach
for producing the mandatory native User Scenarios & Testing section.

At the end of your output emit exactly one bounded JSON object between these
literal markers, with no Markdown fence:

```
AIDLC_STORY_BRIEF_BEGIN
{"include":true,"reason":"...","approach":"...","questions":[]}
AIDLC_STORY_BRIEF_END
```

`include` is a JSON boolean. `reason` and `approach` must be nonempty strings.
`questions` is a JSON array of unresolved, essential questions; use an empty
array only when none are needed. Do not include secrets or unrelated file
contents. Return to the workflow; do not generate stories or request approval.
