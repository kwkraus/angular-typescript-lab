# Spec-Based Folder Structure — Activation

This standard is mandatory. Spec Kit creates or resolves the active feature
under `specs/`; the workflow's feature name input replaces the old spec-name
question. Requirements and applicable checklists belong in that feature's
native specification and `checklists/` directory. Workflow status and reviews
are recorded by Spec Kit, not in a separate AIDLC state or audit tree.

The implementation layout and the core-first rule remain applicable in the
later Plan and implementation phases. Inception does not create source,
container, infrastructure, or CI/CD scaffolding.

| Rule | Responsibility |
|---|---|
| SPECFOLDER-01 | Topology-appropriate project and feature organization |
| SPECFOLDER-02 | Isolated native feature artifacts |
| SPECFOLDER-03 | Shared reusable functionality in core |
| SPECFOLDER-04 | Check core before implementing |
| SPECFOLDER-05 | Register feature functionality through container entrypoints |

The detailed rules are in `spec-folder-structure.md`. Implementation layout
verification is deferred; this Inception workflow does not claim to enforce it.
