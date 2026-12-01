---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "nextgendi-standards", "opt_in": "tfo-standards/01-application-architecture/common-tools/nextgendi-standards.opt-in.md", "phases": ["inception", "plan"], "triggers": ["email, mailbox, or document ingestion"]}}
---
# NextGenDI Standards

## Overview

These standards define architecture, configuration, validation, testing, operational, and AI-DLC rules for application teams integrating with NextGenDI.

NextGenDI standards apply when an application needs to ingest emails or documents from Outlook mailboxes or configured mailbox folders and requires validation, attachment handling, conversion, OCR, URN generation, Document Storage integration, AAP reconciliation, notification, reporting, retention, retry, reprocessing, monitoring, or dynamic destination routing.

**Enforcement**: The AI model SHALL check these rules during requirements analysis, design, code generation, testing, and deployment. Progress SHALL be blocked when mandatory NextGenDI integration information, configuration, validation, or operational readiness evidence is missing.

---

## Core Rules

### Rule NGDI-01: Integration Use Case Definition

**Rule**: Every NextGenDI integration SHALL define the document ingestion use case before design starts.

Mandatory conventions:

- Define client name, application name, project name, and business process name.
- Define why NextGenDI is required for this integration.
- Define whether ingestion is based on mailbox, folder, attachment, ZIP/RAR, XML, AAP, DS, notification, reconciliation, or destination routing needs.
- Define the downstream destination or business outcome expected from the ingestion process.
- Verify that the detailed onboarding requirements listed under **Information to share with the NextGenDI team** (see Required Inputs Checklist section) have been shared with the NextGenDI team. If the onboarding details have not been shared, this SHALL be flagged as a blocking requirement — the AIDLC cannot proceed to Application Design or Code Generation until the user confirms the details have been provided to the NextGenDI team.

**Verification**:

- The requirement includes client, application, project, business process, source, and destination.
- The use case clearly explains what NextGenDI will ingest and why.
- The AI-DLC agent identifies whether NextGenDI standards are applicable.
- The onboarding requirements document (`aidlc-docs/requirements/nextgendi-onboarding-requirements.md`) exists and the user has confirmed the details have been shared with the NextGenDI team. If not confirmed, flag as a blocking gap.

---

### Rule NGDI-02: Outlook Authentication Method

**Rule**: Every Outlook email ingestion integration SHALL define the supported authentication method.

Mandatory conventions:

- Choose one supported authentication pattern: ROPC protocol, client credentials, or device flow credentials.
- Capture Azure AD application, permission, credential, and mailbox access requirements where applicable.
- Do not proceed with mailbox ingestion until authentication and access approach is defined.
- Avoid password-dependent approaches unless explicitly approved and required.

**Verification**:

- Authentication method is documented.
- Mailbox access and permission requirements are documented.
- Missing authentication details are flagged as blocking gaps.

---

### Rule NGDI-03: Mailbox Connectivity and Source Folder Configuration

**Rule**: NextGenDI SHALL validate mailbox connectivity and source folder configuration before ingestion is enabled.

Mandatory conventions:

- Perform mailbox connectivity testing before enabling ingestion.
- Define whether ingestion is from Inbox, custom parent folder, or multiple folders within the same mailbox.
- Capture folder names, folder hierarchy, and mailbox ownership.
- Do not enable ingestion for an undefined or untested mailbox/folder configuration.

**Verification**:

- Mailbox connectivity test requirement is documented.
- Source folder configuration is documented.
- Parent folder and multiple-folder requirements are captured where applicable.

---

### Rule NGDI-04: Email Download and Metadata Handling

**Rule**: NextGenDI SHALL define how email body, headers, metadata, and attachments are downloaded and used.

Mandatory conventions:

- Download complete email details with headers and metadata when required.
- Define body format requirements: plain text, HTML, rich text, or combination.
- Define whether inline attachments must be processed.
- Define whether email body must be appended to converted PDF.
- Define whether email details need to be sent to AAP for reconciliation.

**Verification**:

- Email metadata requirements are documented.
- Body format requirements are documented.
- Inline attachment and email-body-append requirements are documented where applicable.
- AAP reconciliation requirement is documented where applicable.

---

### Rule NGDI-05: Sender, Subject, and Domain Processing Rules

**Rule**: NextGenDI SHALL define sender, subject, and domain-based inclusion or exclusion rules before ingestion is enabled.

Mandatory conventions:

- Define specific senders, subjects, or domains to ignore where applicable.
- Define configured domains that are allowed for processing where applicable.
- Ensure sender/domain rules are documented at mailbox or project level.
- Do not process unrestricted sources when domain restriction is required.

**Verification**:

- Ignore rules are documented where applicable.
- Approved domain processing rules are documented where applicable.
- Missing sender/domain rules are flagged when the use case requires controlled ingestion.

---

### Rule NGDI-06: Attachment Validation and Rejection

**Rule**: NextGenDI SHALL define all attachment validation and rejection conditions before processing.

Mandatory conventions:

- Define password-protected main attachment handling.
- Define macro-enabled main attachment handling.
- Define embedded link attachment handling.
- Define 0KB attachment handling.
- Define configured email size limit handling.
- Define no-valid-main-attachment handling.
- Define duplicate attachment check within same email.
- Define partial processing requirement when valid and invalid attachments are present together.

**Verification**:

- Validation rules are documented.
- Rejection conditions are documented.
- Duplicate and partial-processing behavior is documented.
- Security-driven attachment rejections are not bypassed without approval.

---

### Rule NGDI-07: Attachment Extraction and File Handling

**Rule**: NextGenDI SHALL define ZIP, RAR, XML, and inline attachment handling requirements where applicable.

Mandatory conventions:

- Define ZIP download and extraction requirement.
- Define RAR ingestion and extraction requirement.
- Define whether XML files are processed as the main extension and passed as-is.
- Define inline attachment processing requirement.
- Define ZIP merging requirement when a single URN is required for all PDFs inside a ZIP folder.

**Verification**:

- ZIP, RAR, XML, inline, and ZIP merging requirements are documented as applicable.
- Unsupported file handling patterns are flagged for architecture review.

---

### Rule NGDI-08: Conversion, OCR, and PDF Processing

**Rule**: NextGenDI SHALL define document conversion, OCR, PDF generation, and email-body append behavior.

Mandatory conventions:

- Define whether main attachment must be converted to PDF.
- Define whether supporting files remain unchanged.
- Define whether email body must be appended to the converted PDF and whether it should be first or last page.
- Define OCR requirement for scanned or image-based documents.
- Define force-processing behavior when attachment or main attachment is missing but conversion is enabled.

**Verification**:

- Conversion requirement is documented.
- OCR requirement is documented where applicable.
- Email-body append configuration is documented where applicable.
- Force-processing behavior is documented where applicable.

---

### Rule NGDI-09: URN Generation, Imprinting, and Reconciliation

**Rule**: NextGenDI SHALL define URN generation, URN skipping, URN imprinting, and URN reconciliation behavior.

Mandatory conventions:

- Define URN range configuration at mailbox or project level.
- Define whether rejected emails should skip URN generation.
- Define URN imprinting position: Top-Left, Top-Middle, Top-Right, Bottom-Left, Bottom-Middle, or Bottom-Right.
- Define URN imprinting font size.
- Define URN reconciliation report/export requirement.
- Define single URN generation for ZIP merging where applicable.

**Verification**:

- URN behavior is documented.
- URN imprint position and font size are documented when imprinting is required.
- URN reconciliation requirement is documented where applicable.

---

### Rule NGDI-10: Document Storage Integration

**Rule**: NextGenDI SHALL define Document Storage integration requirements for email and attachment upload, download, and retention.

Mandatory conventions:

- Define whether emails and attachments must be uploaded to Document Storage.
- Define whether emails and attachments must be downloaded from Document Storage.
- Define custom blob storage retention using Document Storage where applicable.
- Define DS-generated references required by downstream systems.

**Verification**:

- DS upload/download requirement is documented.
- Retention configuration is documented where applicable.
- Missing DS details are flagged when DS integration is required.

---

### Rule NGDI-11: Notification Configuration

**Rule**: NextGenDI SHALL define success, rejection, combined notification, template, recipient, communication address, and From address behavior.

Mandatory conventions:

- Define whether success notification is enabled.
- Define whether rejection notification is enabled.
- Define whether combined notification is enabled.
- Define mailbox-level notification template.
- Define whitelisting rejection template configuration where applicable.
- Define additional recipients or distribution lists.
- Define communication address mapping when notifications should not go to the original sender.
- Define different From address mailboxes where required.

**Verification**:

- Notification type is documented.
- Template and recipient configuration is documented.
- From address and communication address mapping are documented where applicable.

---

### Rule NGDI-12: Destination Routing and Extra Metadata

**Rule**: NextGenDI SHALL define destination routing and extra metadata configuration before output delivery.

Mandatory conventions:

- Define whether destination is dynamically configured through API-based configuration.
- Define destination system, endpoint, payload, and routing rules.
- Define hardcoded extra metadata fields at project or mailbox level where required.
- Do not hardcode destination or metadata values in application code when configuration is supported.

**When API-based integration for dynamic output is used**, the application team MUST provide the following connectivity details to NextGenDI:

- Authorization URL
- Authorization Scope
- Authorization Client ID
- Authorization Client Secret
- Endpoint Interface URL

If Document Storage (DS) is also used:

- DS Token URL
- DS Scope
- DS Client ID
- DS Secret
- Target Folder URLs and Access Keys
- Client Name, Flow Name, and Step ID metadata

**Application team responsibility:**

- Create/register the destination application/API in their target environment.
- Provide OAuth credentials (Client ID, Secret, Scope, Token URL).
- Share the API endpoint that NextGenDI will invoke.
- Define the payload contract/schema expected by their API.

The destination API endpoint itself is governed by the application's own API contracts, integration-patterns, and security extensions — not by NextGenDI rules.

**Verification**:

- Destination routing behavior is documented.
- Extra metadata fields are documented where applicable.
- Hardcoded values are limited to approved metadata configuration only.
- If API-based integration is used: OAuth credentials, endpoint URL, and payload contract are documented and provided to the NextGenDI team.

---

### Rule NGDI-13: Reporting, Reconciliation, and Retention

**Rule**: NextGenDI SHALL define operational reports, reconciliation exports, and retention/purging expectations.

Mandatory conventions:

- Define email reconciliation report and export requirement.
- Define URN reconciliation report and export requirement.
- Define mailbox summary report requirement.
- Define 90-day rolling data purging requirement.
- Define custom blob storage retention using DS where applicable.

**Verification**:

- Required reports are documented.
- Retention and purging requirements are documented.
- Reconciliation ownership is documented where applicable.

---

### Rule NGDI-14: Retry, Auto Reprocessing, Monitoring, and Alerts

**Rule**: NextGenDI SHALL define retry, stuck-stage auto reprocessing, monitoring, and alerting requirements.

Mandatory conventions:

- Define email processing retry requirement, including retry up to three times per execution where applicable.
- Define auto reprocessing from stuck stage requirement.
- Define support monitoring and alert requirement.
- Define support owner and escalation owner.
- Define reporting or status visibility needed for failed and reprocessed emails.

**Verification**:

- Retry and auto reprocessing behavior is documented.
- Monitoring and alerting requirements are documented.
- Support ownership is documented.

---

### Rule NGDI-15: Post-Processing Source Email Handling

**Rule**: NextGenDI SHALL define whether source emails are deleted, moved, retained, or otherwise handled after successful processing.

Mandatory conventions:

- Define delete or move behavior after successful processing.
- Define retention behavior for processed source emails.
- Ensure post-processing action happens only after successful processing or configured handoff criteria are met.

**Verification**:

- Post-processing email action is documented.
- Successful processing or handoff criteria are documented.

---

## Stage Applicability Matrix

| NGDI Rule | Requirements | Design | Code Gen | Build and Test | Deployment |
|-----------|:---:|:---:|:---:|:---:|:---:|
| NGDI-01 (Integration Use Case Definition) | ✓ | ✓ | N/A | N/A | N/A |
| NGDI-02 (Outlook Authentication Method) | ✓ | N/A | N/A | N/A | ✓ |
| NGDI-03 (Mailbox Connectivity and Source Folder) | ✓ | N/A | N/A | N/A | ✓ |
| NGDI-04 (Email Download and Metadata) | ✓ | N/A | N/A | ✓ | N/A |
| NGDI-05 (Sender, Subject, Domain Rules) | ✓ | N/A | N/A | ✓ | N/A |
| NGDI-06 (Attachment Validation and Rejection) | ✓ | ✓ | N/A | ✓ | N/A |
| NGDI-07 (Attachment Extraction and File Handling) | ✓ | ✓ | N/A | ✓ | N/A |
| NGDI-08 (Conversion, OCR, and PDF Processing) | ✓ | ✓ | N/A | ✓ | N/A |
| NGDI-09 (URN Generation and Imprinting) | ✓ | ✓ | N/A | ✓ | N/A |
| NGDI-10 (Document Storage Integration) | ✓ | ✓ | N/A | N/A | ✓ |
| NGDI-11 (Notification Configuration) | ✓ | N/A | N/A | ✓ | N/A |
| NGDI-12 (Destination Routing and Extra Metadata) | ✓ | ✓ | N/A | ✓ | N/A |
| NGDI-13 (Reporting, Reconciliation, Retention) | ✓ | N/A | N/A | ✓ | ✓ |
| NGDI-14 (Retry, Reprocessing, Monitoring, Alerts) | ✓ | N/A | N/A | ✓ | ✓ |
| NGDI-15 (Post-Processing Source Email Handling) | ✓ | N/A | N/A | N/A | ✓ |

---

## Required Inputs Checklist

Before NextGenDI standards can be satisfied, the application team SHALL share the following details with the NextGenDI team through the appropriate onboarding channel.

The application team is responsible for:

1. Gathering the required information listed below.
2. Sharing the details directly with the NextGenDI team (via onboarding request, intake form, or direct coordination).
3. Confirming that the NextGenDI team has received and acknowledged the information.

Once confirmed, the AI-DLC agent records the handoff as complete — it does not store or validate the actual values.

**Information to share with the NextGenDI team:**

- Client name
- Application name
- Project name
- Business process name
- Outlook mailbox details
- Authentication method
- Mailbox connectivity test requirement
- Source folder configuration
- Sender, subject, or domain rules
- Email body format requirement
- Metadata requirement
- Attachment types and file size limits
- ZIP, RAR, XML, inline attachment, and partial-processing requirements
- Rejection rules for password-protected, macro-enabled, embedded-link, 0KB, oversized, duplicate, or invalid attachments
- Conversion, OCR, email-body append, and PDF handling requirements
- URN range, URN skipping, URN imprinting, and URN reconciliation requirements
- DS upload/download and custom retention requirements
- AAP reconciliation requirement
- Notification type, templates, recipients, communication address, and From address requirements
- Dynamic destination and extra metadata configuration
- Reporting and reconciliation requirements
- Data purging and retention requirements
- Retry, auto reprocessing, monitoring, alerting, and support ownership
- Post-processing delete or move behavior for source emails
