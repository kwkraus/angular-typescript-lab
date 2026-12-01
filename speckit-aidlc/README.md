# AIDLC Inception for Spec Kit

This package implements the agreed Inception sequence using a Spec Kit workflow,
an extension, and a preset. It creates or revises the native feature `spec.md`;
it does not create `aidlc-docs`, a separate project-state file, or an audit
transcript. Application design, technology selection, and unit decomposition
belong to the later Plan phase.

The workflow is a prototype tested with Spec Kit CLI 1.3.1, Python 3.11 or
newer, and the Copilot integration. It requires the Spec Kit **Python** project
scripts, including `.specify\scripts\python\common.py` and
`create_new_feature.py`, and a working Copilot CLI.

## Install

Merging this directory only adds the source package; it does not initialize
Spec Kit or install anything. In an initialized project, first inspect existing
component IDs and destination directories:

```powershell
specify extension list --json
specify preset list --json
specify workflow list
Test-Path .\.specify\extensions\aidlc
Test-Path .\.specify\presets\aidlc
Test-Path .\.specify\workflows\aidlc-inception
Get-ChildItem .\.github\skills\speckit-aidlc-* -ErrorAction SilentlyContinue
```

Stop and resolve any collisions before installing. Spec Kit 1.3.1 refuses a
registered duplicate extension or preset without `--force`, but it can replace
an existing workflow with the same ID without `--force`. Unregistered
destination directories and pre-existing skill names also require inspection;
do not assume installation will preserve or replace them safely. Avoid `--force`
until existing customizations have been reviewed and backed up.

If the Python project scripts are absent, do not reinitialize over the
project. Spec Kit 1.3.1 can add them with
`specify integration upgrade copilot --script py`. This refreshes integration
files and can refuse locally modified managed files; review and back up the
project first, and do not bypass that protection with `--force` automatically.
In an isolated PowerShell-script project this preserved a customized spec
template and the existing PowerShell scripts.

From the project root, after those checks:

```powershell
specify extension add --dev .\speckit-aidlc\extension
specify preset add --dev .\speckit-aidlc\preset
specify workflow add --dev .\speckit-aidlc\workflow
```

The CLI installs the components under `.specify\extensions\aidlc\`,
`.specify\presets\aidlc\`, and `.specify\workflows\aidlc-inception\`, and
registers Copilot skills under `.github\skills\`. The components are installed
copies: later edits to this source directory are not automatically reflected in
an existing installation. Inspect IDs, generated skills, and local changes
before deliberately updating an installation.

For a new project, initialize Spec Kit with the Copilot integration and Python
scripts before installing the package. Existing project instructions are not
replaced: review any legacy AIDLC bootstrap or conflicting Copilot instructions
separately rather than assuming this installation disables them.

## Run and review

To disable Spec Kit 1.3.1's default Copilot `--yolo` dispatch for the current
PowerShell session:

```powershell
$env:SPECKIT_COPILOT_ALLOW_ALL_TOOLS = '0'
specify workflow run aidlc-inception `
  -i "description=Describe the desired feature and known requirements" `
  -i "feature_name=my-feature"
```

The integration's normal permissions and approval policy still apply. The
workflow detects existing source, then performs the following sequence:

| Step | Gate | Reviewed material |
|---|---|---|
| Existing-system context, when brownfield | G01 | Context and constraints |
| Requirements | G02 | Requirements, success criteria, context, clarifications, and feature checklists |
| Story assessment, when ceremony is needed | G03 | Proposed story approach |
| User scenarios | G04, when ceremony is needed | Stories, actors, and acceptance criteria |
| Process route | G05 | Route, full specification, and checklists |

Stories and Given/When/Then acceptance criteria are still required in the
native specification when the separate story ceremony is skipped. Open
clarification markers or questions stop approval; answer them through a revision
rather than guessing. Gates are human reviews, not semantic proof.

In an interactive terminal, follow the gate prompts. For a paused headless run,
use its displayed run ID and supply the **current** gate's verdict, for example:

```powershell
specify workflow resume "<run-id>" -i "g02=approve"
```

Use the corresponding `g01` through `g05` for other gates. Do not provide
verdicts when starting a run or preapprove future gates. To request changes,
reject the current gate and start a fresh run against the same active feature:

```powershell
specify workflow resume "<run-id>" -i "g02=reject"
specify workflow run aidlc-inception `
  -i "feature_mode=existing" `
  -i "description=The original feature request" `
  -i "feedback=The review feedback or clarification answers"
```

Spec Kit resolves the active feature using `.specify\feature.json` or
`SPECIFY_FEATURE_DIRECTORY`; confirm it points to the intended `specs\` feature.
Every revision has fresh reviews. Workflow run state, inputs, and logs remain in
Spec Kit's native `.specify\workflows\runs\` directory and may contain
unredacted inputs and captured agent output; handle them as project data.

## Handoff and enforcement

G05 displays the run ID, active feature path, reviewed specification SHA-256,
and checklist SHA-256. Retain all four values. After approval, before separately
starting Plan, verify that the completed Inception run and the current files
still match those reviewer-recorded values:

```powershell
python .\.specify\extensions\aidlc\scripts\guard.py verify-handoff `
  --run-id "<run-id>" --feature "<feature-path>" `
  --digest "<reviewed-spec-sha256>" --checklist-digest "<reviewed-checklist-sha256>"
```

The check confirms a completed native run and compares current content to the
values supplied by the reviewer; it does **not** cryptographically prove those
values came from that run. It does not itself launch or gate the standalone
Plan command. The workflow ends after G05 and never runs Plan, tasks, or
implementation.

Deterministic, strict workflow shell steps check policy-index integrity,
expected specification sections, scoped changes, clarification markers,
captured brief format, fresh verdicts, and review snapshots. They detect changes
outside the permitted scope after an agent step but do not undo them and are
**not a sandbox**. Standalone Spec Kit or extension commands bypass these
workflow-owned gates; command hooks are not installed.

## Guidance and current limitations

The extension contains adapted common and Inception guidance and a selectively
loaded standards library. `guidance\standards\policy-index.yml` routes to
source-governed opt-ins and dependencies; its triggers are hints, not an
automatic applicability decision. Resiliency, observability, security,
physical tenant isolation, and platform-cluster baselines are mandatory.
Known enterprise platform constraints remain in the specification; unresolved
hosting and cloud choices are clarified rather than invented. Persist or amend
project-wide choices deliberately through the reviewed native constitution;
this workflow does not modify it.

Many retained standards still contain legacy lifecycle and output instructions.
The central guidance treats those instructions as reference-only, but the
library has not been fully reconciled semantically. Review selected policies
and their applicability; structural index validation does not establish
compliance.

The automated integration tests use Spec Kit's real workflow engine with a
deterministic fake Copilot dispatcher. They do not establish real-agent output
quality, authorization behavior, or compatibility with every existing project
customization. When policy files are intentionally changed, regenerate and
check the index before reinstalling:

```powershell
python .\speckit-aidlc\extension\scripts\policy_index.py
python .\speckit-aidlc\extension\scripts\policy_index.py --check
```
