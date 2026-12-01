# NextGenDS Standards - Opt-In

**Extension**: NextGenDS Standards

## Opt-In Prompt

The following question is presented during Requirements Analysis:

## Question: NextGenDS Standards

Should NextGenDS standards be enforced for this project?

Enable this when the application needs to use NextGenDS for document storage, file upload, file download, folder or subfolder management, metadata storage, Postgres upload, file versioning, virus scanning, search, audit logging, monitoring, reporting, storage wrapper integration, retention, archival, or Accenture-hosted/client-hosted storage support.

A) Yes - enable NextGenDS standards and enforce all applicable mandatory rules as blocking constraints
B) No - skip NextGenDS standards because this project does not use NextGenDS
X) Other - please describe after [Answer]: tag below

[Answer]:

---

## Recording the Decision

After the user answers, record the decision in `aidlc-docs/aidlc-state.md` under `## Extension Configuration`:

| Extension Name | Status | Decision Stage |
| --- | --- | --- |
| NextGenDS Standards | Yes / Disabled | Requirements Analysis |

---

## If User Selects Yes

When the user selects Yes, the AI-DLC/Kiro agent SHALL collect or validate the following information before moving forward:

- Client name
- Application name
- Project name
- Business process name
- Storage use case
- Upload and download requirements
- DS API environment
- ESO permission details
- User scopes such as File.Read and File.Write
- Application roles such as Application.Read and Application.Write where applicable
- Client credentials token configuration
- Clientid, applicationid, foldername, and accesskey details
- Root folder, subfolder, and nested folder requirements
- File type, file size, and streaming requirements
- Metadata, search, and advanced search requirements
- Postgres upload and schema mapping requirements where applicable
- Virus scanning and file validation requirements
- File versioning and audit logging requirements
- Storage wrapper and hosting model details
- Security, encryption, network, and access requirements
- Retention, archival, backup, and recovery requirements
- Monitoring, alerting, reporting, and support ownership

## If User Selects No

When the user selects No, the AI-DLC/Kiro agent SHALL record that NextGenDS standards are disabled and SHALL NOT enforce NextGenDS-specific blocking checks.

Other applicable architecture, security, API, testing, deployment, storage, or monitoring standards may still apply.
