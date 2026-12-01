# NextGenDI Standards - Opt-In

**Extension**: NextGenDI Standards
**Enforcement**: Requirements Analysis, Application Design, Code Generation

## Opt-In Prompt

The following questions are presented together during Requirements Analysis:

## Question 1: Email and Document Ingestion

Does this project require an email or document ingestion capability as part of its architecture?

**NextGenDI (Next Generation Document Ingestion or Document Integrator)** is a reusable, enterprise-grade platform for ingesting emails and documents from Outlook mailboxes. NextGenDI handles mailbox connectivity, email download, attachment validation, conversion to PDF, OCR, URN generation, Document Storage integration, notifications, reconciliation, reporting, retention, retry, and dynamic destination routing.

NextGenDI is an external shared service — the consuming application does not build ingestion logic. Instead, the application team provides onboarding requirements and configuration details to the NextGenDI team.

A) Yes — this project will use NextGenDI for email/document ingestion (enforce NextGenDI onboarding standards)
B) No — this project does not require email or document ingestion
X) Other — please describe after [Answer]: tag below

[Answer]:

## Question 2: Destination API Integration (if using NextGenDI)

Will the consuming application provide its own API endpoint for NextGenDI to push processed documents and metadata to?

A) Yes — the application will provide a destination API endpoint for NextGenDI to invoke
B) No — not applicable

[Answer]:

---

## Recording the Decision

After the user answers, record the decision in `aidlc-docs/aidlc-state.md` under `## Extension Configuration`:

| Extension Name | Status | Decision Stage |
| --- | --- | --- |
| NextGenDI Standards | Yes / Disabled | Requirements Analysis |

---

## If Question 1 = Yes (Email/Document Ingestion)

When the user selects Yes, the AI-DLC/Kiro agent SHALL generate a **NextGenDI Onboarding Requirements** document at:

`aidlc-docs/requirements/nextgendi-onboarding-requirements.md`

This document lists the onboarding information that the application team needs to share with the NextGenDI team. The agent SHALL output the list exactly as shown below — do not interpret, expand, or generate additional requirements from these items:

- Client name
- Application name
- Project name
- Business process name
- Outlook mailbox details
- Authentication method: ROPC, client credentials, or device flow credentials
- Mailbox connectivity and permission validation
- Inbox, custom parent folder, or multiple-folder ingestion requirement
- Email metadata, headers, and body format requirements
- Sender, subject, domain inclusion and exclusion rules
- Attachment type, size, count, ZIP, RAR, XML, and inline attachment requirements
- Rejection rules for password-protected, macro-enabled, embedded-link, 0KB, oversized, duplicate, or invalid attachments
- Conversion, OCR, email-body append, and PDF processing requirements
- URN range, URN skip, URN imprint position, URN imprint font size, and URN reconciliation requirements
- Document Storage upload/download and custom retention requirements
- AAP reconciliation requirement
- Notification type, templates, recipients, communication address mapping, and From address mailbox configuration
- Dynamic destination configuration and extra metadata fields
- Email reconciliation, URN reconciliation, mailbox summary, retention, and purging requirements
- Retry, auto reprocessing, support monitoring, alerting, and support ownership
- Delete, move, or retain behavior after successful processing

The user reviews this list and shares the details with the NextGenDI team through their onboarding channel.

---

## If Question 2 = Yes (Destination API)

The application team is responsible for:

- Creating/registering the destination application/API in their target environment.
- Providing OAuth credentials (Client ID, Secret, Scope, Token URL) to the NextGenDI team.
- Sharing the API endpoint URL that NextGenDI will invoke.
- Defining the payload contract/schema expected by their API.

The following destination API connectivity details MUST be collected and provided to NextGenDI:

- Authorization URL
- Authorization Scope
- Authorization Client ID
- Authorization Client Secret
- Endpoint Interface URL

If Document Storage (DS) is also used alongside the destination API:

- DS Token URL
- DS Scope
- DS Client ID
- DS Secret
- Target Folder URLs and Access Keys
- Client Name, Flow Name, and Step ID metadata

## If Question 2 = No (Destination API)

No additional action is required from the application team for destination routing. NextGenDI will handle output delivery through its own configured channels (e.g., Document Storage) without requiring the application to expose an endpoint.

---

## If Question 1 = No (Email/Document Ingestion)

When the user selects No, the AI-DLC/Kiro agent SHALL record that NextGenDI standards are disabled and SHALL NOT enforce NextGenDI-specific blocking checks.

Other applicable architecture, security, testing, deployment, notification, reporting, or platform standards may still apply.
