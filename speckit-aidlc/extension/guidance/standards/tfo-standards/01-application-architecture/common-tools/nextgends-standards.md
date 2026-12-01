---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "nextgends-standards", "opt_in": "tfo-standards/01-application-architecture/common-tools/nextgends-standards.opt-in.md", "phases": ["inception", "plan"], "triggers": ["document storage, upload, download, or retrieval"]}}
---
# NextGenDS Standards

## Overview

These standards define architecture, integration, API, security, storage, metadata, search, testing, and operational rules for application teams integrating with NextGenDS.

NextGenDS standards apply when an application needs centralized document storage, file upload, file download, folder or subfolder management, metadata storage, Postgres upload, file versioning, virus scanning, search, audit logging, monitoring, reporting, storage wrapper integration, or Accenture-hosted/client-hosted storage support.

**Enforcement**: The AI model SHALL check these rules during requirements analysis, design, code generation, testing, and deployment. Progress SHALL be blocked when mandatory NextGenDS integration information, security configuration, API configuration, storage details, or operational readiness evidence is missing.

**Applicability**: A rule is blocking only when the corresponding NextGenDS capability applies to the confirmed project use case. A capability that is not required SHALL be recorded as Not Applicable (N/A) with a brief justification.

---

## Core Rules

### Rule DS-01: Storage Use Case Definition

**Rule**: Every NextGenDS integration SHALL define the storage use case before design starts.

Mandatory conventions:

- Define client name, application name, project name, and business process name.
- Define why NextGenDS is required.
- Define whether the use case is file upload, file download, subfolder management, metadata storage, search, audit, retention, or analytics.
- Define the consuming application and downstream usage of the stored document.

**Verification**:

- Requirement includes client, application, project, business process, and storage purpose.
- The use case explains what files will be stored or retrieved.
- The AI-DLC agent confirms whether NextGenDS standards apply.

---

### Rule DS-02: ESO Permission and API Access

**Rule**: Every NextGenDS API integration SHALL define ESO permission and API access configuration.

Mandatory conventions:

- Identify the DS API environment required, such as test or production.
- Capture required DS AIR ID or ESO App ID where applicable.
- Capture required user scopes such as File.Read and File.Write.
- Capture required application roles such as Application.Read and Application.Write when client credentials flow is used.
- Do not proceed with API integration until required permissions and roles are identified.

**Verification**:

- DS API permission details are documented.
- User scopes are documented.
- Application roles are documented where applicable.
- Missing API permission details are flagged as blocking gaps.

---

### Rule DS-03: Client Credentials Token Configuration

**Rule**: Client credentials based integrations SHALL define token generation configuration before API calls are implemented.

Mandatory conventions:

- Define grant type.
- Define access token URL.
- Define client ID.
- Define client secret handling approach.
- Define scope value.
- Use bearer token authorization for DS API calls.

**Verification**:

- Token configuration is documented.
- Bearer token usage is documented.
- Client secret handling is documented and not hardcoded in generated code.

---

### Rule DS-04: Folder and Access Key Configuration

**Rule**: Every NextGenDS file operation SHALL define folder and access key configuration.

Mandatory conventions:

- Define clientid, applicationid, and foldername values used in endpoints.
- Define accesskey header value or accesskey source.
- Define root folder ownership.
- Define subfolder or nested folder requirement.
- Do not hardcode accesskey values in application code.

**Verification**:

- Folder details are documented.
- Access key usage is documented.
- Subfolder requirement is documented where applicable.
- Hardcoded access keys are not introduced.

---

### Rule DS-05: Upload API Integration

**Rule**: Every upload integration SHALL define upload endpoint, required headers, authorization, request body, and response handling.

Mandatory conventions:

- Use bearer token authorization.
- Include accesskey in request headers.
- Add the file in the request body.
- Update clientid, applicationid, and foldername in the endpoint.
- Capture docId, timestamp, and related response details.
- Store the docId or required document reference at the consuming application side.

**Verification**:

- Upload endpoint pattern is documented.
- Authorization and accesskey header requirements are documented.
- Response handling for docId and timestamp is documented.

---

### Rule DS-06: Download API Integration

**Rule**: Every download integration SHALL define download endpoint, required headers, authorization, docId usage, and file response handling.

Mandatory conventions:

- Use bearer token authorization.
- Include accesskey in request headers.
- Use clientid, applicationid, foldername, and docId in the endpoint where required.
- Use the docId returned from upload or stored document reference.
- Define return type requirement when stream response is required.

**Verification**:

- Download endpoint pattern is documented.
- docId usage is documented.
- Return type expectation is documented where applicable.

---

### Rule DS-07: Subfolder Creation and Nested Folder Handling

**Rule**: Integrations requiring subfolders SHALL define subfolder creation and nested folder handling before implementation.

Mandatory conventions:

- Define root folder name and root folder accesskey provisioned by the DS team.
- Define subfolder path or nested folder structure.
- Use approved subfolder creation API.
- Capture returned upload API endpoint when applicable.

**Verification**:

- Root folder and subfolder structure are documented.
- Accesskey dependency is documented.
- Subfolder creation response handling is documented.

---

### Rule DS-08: Subfolder Upload and Download

**Rule**: Upload and download operations under subfolders SHALL define subfolder endpoint patterns and file reference handling.

Mandatory conventions:

- Define subfolder upload endpoint.
- Define subfolder download endpoint.
- Use bearer token authorization and accesskey header.
- Capture docId and file reference after upload.
- Use docId for download from subfolder where applicable.

**Verification**:

- Subfolder upload and download patterns are documented.
- docId handling is documented.
- Folder and accesskey handling are documented.

---

### Rule DS-09: Upload to Postgres

**Rule**: Integrations uploading data to Postgres through NextGenDS SHALL define schema, table, column, datatype, and sheet mapping requirements.

Mandatory conventions:

- Define whether Postgres upload uses an uploaded document reference or an attached file.
- Define schemaName.
- Define tableName.
- Define columnName and datatype values.
- Define SheetName for spreadsheet-based ingestion where applicable.
- Use docId when uploading via uploaded Azure Blob document reference.

**Verification**:

- Postgres upload pattern is documented.
- Schema and table mapping are documented.
- Column and datatype mapping are documented.
- Sheet name is documented where applicable.

---

### Rule DS-10: File Metadata and Search

**Rule**: Every NextGenDS integration SHALL define metadata and search requirements where stored files need to be identified, indexed, or retrieved.

Mandatory conventions:

- Define metadata fields required for file storage.
- Define metadata indexing requirement.
- Define file content indexing requirement where applicable.
- Define search or advanced search requirement.
- Define whether Azure Cognitive Search or a configured search layer is required.

**Verification**:

- Metadata requirements are documented.
- Search requirements are documented.
- Content indexing requirements are documented where applicable.

---

### Rule DS-11: Virus Scanning and File Validation

**Rule**: Uploaded files SHALL be assessed for virus or malware scanning requirements before storage is finalized.

Mandatory conventions:

- Define virus scanning requirement.
- Define file validation requirements.
- Define temporary storage or scanning flow where applicable.
- Define handling when a file fails scanning or validation.

**Verification**:

- Virus scanning requirement is documented.
- File validation and failure handling are documented.

---

### Rule DS-12: File Versioning and Audit Logging

**Rule**: NextGenDS integrations SHALL define file versioning and audit logging expectations where traceability is required.

Mandatory conventions:

- Define whether file versioning is required.
- Define audit logging requirement for file upload, download, update, and access activities.
- Define audit reporting or retrieval expectation.

**Verification**:

- Versioning requirement is documented.
- Audit logging requirement is documented.
- Traceability expectations are documented.

---

### Rule DS-13: Storage Wrapper and Hosting Model

**Rule**: Every NextGenDS integration SHALL define storage model and wrapper requirements.

Mandatory conventions:

- Define whether storage is Accenture hosted or client hosted.
- Define storage target where known, such as Azure Blob Storage, AWS S3, Google Cloud Storage, Dropbox for Business, SharePoint, Documentum, or file system storage.
- Define file storage wrapper requirement.
- Define client storage integration requirement where files remain in client storage systems.

**Verification**:

- Hosting model is documented.
- Storage target is documented where applicable.
- Wrapper requirement is documented where applicable.

---

### Rule DS-14: Security, Encryption, and Network Controls

**Rule**: NextGenDS integrations SHALL define security, encryption, authentication, authorization, and network requirements.

Mandatory conventions:

- Define authentication and authorization model.
- Define encryption at rest and in transit requirement.
- Define API gateway and network access expectations.
- Define MFA, SailPoint L3, client SSO, or equivalent controls where applicable.
- Define secret and accesskey handling approach.

**Verification**:

- Security model is documented.
- Encryption requirement is documented.
- Network and access requirements are documented.
- Secrets and access keys are not hardcoded.

---

### Rule DS-15: Performance, Streaming, and Scalability

**Rule**: NextGenDS integrations SHALL define performance, file size, streaming, throughput, concurrency, and scalability expectations.

Mandatory conventions:

- Define expected file sizes.
- Define large file streaming requirement.
- Define expected API call volume where known.
- Define throughput and latency expectations where required.
- Define scaling expectations where the application has high-volume usage.

**Verification**:

- File size and streaming needs are documented.
- API volume assumptions are documented.
- Scalability expectations are documented.

---

### Rule DS-16: Retention, Archival, Backup, and Recovery

**Rule**: NextGenDS integrations SHALL define retention, archival, storage tier, backup, and recovery expectations.

Mandatory conventions:

- Define retention period.
- Define long-term archival requirement.
- Define storage tier requirement where applicable.
- Define backup and restore expectation.
- Define disaster recovery expectation for production use.

**Verification**:

- Retention and archival requirements are documented.
- Backup and recovery expectations are documented.
- Storage tier expectations are documented where applicable.

---

### Rule DS-17: Monitoring and Reporting

**Rule**: NextGenDS integrations SHALL define monitoring, alerting, and reporting requirements.

Mandatory conventions:

- Define monitoring requirement.
- Define alerting requirement.
- Define reporting requirement.
- Define support owner and escalation owner.

**Verification**:

- Monitoring and reporting requirements are documented.
- Support ownership is documented.

---

## Reference OpenAPI Specification

This section provides a reference OpenAPI 3.0 specification for integrating with NextGenDS. Application teams SHALL use it as the baseline contract when creating the APIs that integrate with NextGenDS (token generation, upload, and download).

**How to use this reference:**

- Treat it as the canonical shape for the token generation, upload, and download operations described in Rules DS-03, DS-05, and DS-06.
- All host, tenant, client, application, folder, and secret values are expressed as server variables or placeholders (`<fill-your-...>`). Replace them with environment-specific values through configuration; do not hardcode them (see Rules DS-04 and DS-14).
- Obtain a bearer token from the `generateDsApiToken` operation first, then use it as the `bearerAuth` credential for `uploadDocument` and `downloadDocument`.
- Response schemas (`TokenResponse`, `UploadResponse`) are baseline examples. Align field names with the actual DS API responses for your environment and capture `docId` per Rule DS-05.

```yaml
openapi: 3.0.3
info:
  title: NextGenDS Upload and Download APIs
  description: >
    OpenAPI specification for the NextGenDS (Document Storage) upload/download APIs

    Authentication flow:
      1. Call "Generate DS API Token" (Azure AD) to obtain a bearer token.
      2. Use that token as the Bearer credential for "Upload Document" and "Download Document".
  version: "1.0.0"

servers:
  - url: https://login.microsoftonline.com/{tenantId}/oauth2/v2.0
    description: Azure AD OAuth 2.0 token endpoint
    variables:
      tenantId:
        default: "<fill-your-tenant-id>"
        description: Azure AD tenant id
  - url: "{dsBaseUrl}/api/v1"
    description: Document Storage (DS) API gateway
    variables:
      dsBaseUrl:
        default: https://<api-gateway-host>/ds/<env>
        description: DS API gateway base URL (host + environment path)

tags:
  - name: Authentication
    description: Token generation for the DS API
  - name: Document Storage
    description: Upload and download of unstructured documents

paths:
  /token:
    post:
      operationId: generateDsApiToken
      tags:
        - Authentication
      summary: Generate DS API Token
      description: >
        Requests an OAuth 2.0 access token from Azure AD using the
        client_credentials grant. The returned access_token is used as the
        Bearer token for the upload and download operations.
      servers:
        - url: https://login.microsoftonline.com/{tenantId}/oauth2/v2.0
          variables:
            tenantId:
              default: "<fill-your-tenant-id>"
              description: Azure AD tenant id
      requestBody:
        required: true
        content:
          application/x-www-form-urlencoded:
            schema:
              $ref: "#/components/schemas/TokenRequest"
      responses:
        "200":
          description: Token successfully issued
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/TokenResponse"
        "400":
          description: Invalid request (e.g. bad grant or missing parameters)
        "401":
          description: Invalid client credentials

  /client/{clientId}/application/{applicationId}/folder/{dsFolder}:
    post:
      operationId: uploadDocument
      tags:
        - Document Storage
      summary: Upload Document
      description: Uploads an unstructured document to the specified DS folder.
      security:
        - bearerAuth: []
      parameters:
        - $ref: "#/components/parameters/AccessKeyHeader"
        - $ref: "#/components/parameters/ClientId"
        - $ref: "#/components/parameters/ApplicationId"
        - $ref: "#/components/parameters/DsFolder"
      requestBody:
        required: true
        content:
          multipart/form-data:
            schema:
              type: object
              properties:
                file:
                  type: string
                  format: binary
                  description: The document to upload
              required:
                - file
      responses:
        "200":
          description: Document uploaded successfully
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/UploadResponse"
        "401":
          description: Missing or invalid bearer token / access key
        "413":
          description: Uploaded file exceeds the allowed size

  /client/{clientId}/application/{applicationId}/folder/{dsFolder}/docId/{docId}:
    post:
      operationId: downloadDocument
      tags:
        - Document Storage
      summary: Download Document
      description: Downloads a previously uploaded document by its document id.
      security:
        - bearerAuth: []
      parameters:
        - $ref: "#/components/parameters/AccessKeyHeader"
        - $ref: "#/components/parameters/ClientId"
        - $ref: "#/components/parameters/ApplicationId"
        - $ref: "#/components/parameters/DsFolder"
        - $ref: "#/components/parameters/DocId"
        - name: returnType
          in: query
          required: true
          description: Response delivery format
          schema:
            type: string
            enum:
              - Stream
            default: Stream
      responses:
        "200":
          description: Document content stream
          content:
            application/octet-stream:
              schema:
                type: string
                format: binary
        "401":
          description: Missing or invalid bearer token / access key
        "404":
          description: Document not found

components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT
      description: Bearer token obtained from the "Generate DS API Token" operation.

  parameters:
    AccessKeyHeader:
      name: accessKey
      in: header
      required: true
      description: DS access key
      schema:
        type: string
    ClientId:
      name: clientId
      in: path
      required: true
      description: DS client id (GUID)
      schema:
        type: string
        format: uuid
    ApplicationId:
      name: applicationId
      in: path
      required: true
      description: DS application id (GUID)
      schema:
        type: string
        format: uuid
    DsFolder:
      name: dsFolder
      in: path
      required: true
      description: Target DS folder name
      schema:
        type: string
    DocId:
      name: docId
      in: path
      required: true
      description: Document identifier
      schema:
        type: string

  schemas:
    TokenRequest:
      type: object
      required:
        - grant_type
        - client_id
        - client_secret
        - scope
      properties:
        grant_type:
          type: string
          default: client_credentials
        client_id:
          type: string
          description: ESO client id
        client_secret:
          type: string
          description: ESO client secret
        scope:
          type: string
          description: DS API scope (e.g. api://<ds-app-id>/.default)
    TokenResponse:
      type: object
      properties:
        token_type:
          type: string
          example: Bearer
        expires_in:
          type: integer
          description: Token lifetime in seconds
        access_token:
          type: string
          description: The bearer token to use for DS API calls
    UploadResponse:
      type: object
      properties:
        docId:
          type: string
          description: Identifier assigned to the uploaded document
        status:
          type: string
        message:
          type: string
```

---

## Stage Applicability Matrix

| DS Rule | Requirements | Design | Code Gen | Build and Test | Deployment |
|---------|:---:|:---:|:---:|:---:|:---:|
| DS-01 (Storage Use Case Definition) | ✓ | N/A | N/A | N/A | N/A |
| DS-02 (ESO Permission and API Access) | ✓ | N/A | N/A | N/A | N/A |
| DS-03 (Client Credentials Token Configuration) | ✓ | N/A | ✓ | N/A | N/A |
| DS-04 (Folder and Access Key Configuration) | ✓ | N/A | ✓ | N/A | N/A |
| DS-05 (Upload API Integration) | N/A | ✓ | ✓ | ✓ | N/A |
| DS-06 (Download API Integration) | N/A | ✓ | ✓ | ✓ | N/A |
| DS-07 (Subfolder Creation and Nested Folder Handling) | N/A | ✓ | ✓ | ✓ | N/A |
| DS-08 (Subfolder Upload and Download) | N/A | ✓ | ✓ | ✓ | N/A |
| DS-09 (Upload to Postgres) | N/A | ✓ | ✓ | ✓ | N/A |
| DS-10 (File Metadata and Search) | N/A | ✓ | N/A | ✓ | N/A |
| DS-11 (Virus Scanning and File Validation) | N/A | N/A | N/A | ✓ | ✓ |
| DS-12 (File Versioning and Audit Logging) | N/A | N/A | N/A | ✓ | ✓ |
| DS-13 (Storage Wrapper and Hosting Model) | N/A | ✓ | N/A | N/A | N/A |
| DS-14 (Security, Encryption, and Network Controls) | N/A | ✓ | ✓ | N/A | ✓ |
| DS-15 (Performance, Streaming, and Scalability) | N/A | N/A | N/A | ✓ | ✓ |
| DS-16 (Retention, Archival, Backup, and Recovery) | N/A | N/A | N/A | N/A | ✓ |
| DS-17 (Monitoring and Reporting) | N/A | N/A | N/A | N/A | ✓ |

---

## Required Inputs Checklist

Before NextGenDS standards can be satisfied, the application team SHALL provide:

- Client name
- Application name
- Project name
- Business process name
- Storage use case
- Upload and download requirements
- DS API environment
- ESO permission details
- User scopes and application roles
- Client ID, token URL, scope, and client secret handling approach
- Clientid, applicationid, foldername, and accesskey details
- Root folder and subfolder requirements
- File type and file size expectations
- Metadata and search requirements
- Postgres upload and schema mapping requirements where applicable
- Virus scanning and file validation requirements
- Versioning and audit logging requirements
- Hosting model and storage wrapper requirements
- Security, encryption, network, and access requirements
- Retention, archival, backup, and recovery requirements
- Monitoring, alerting, reporting, and support ownership

---

## Cross References

- Security standards for ESO, Azure AD, bearer token, MFA, SailPoint L3, client SSO, secret handling, encryption, and network controls.
- API standards for upload, download, subfolder, Postgres upload, authorization, headers, and response handling.
- Storage standards for file storage, metadata storage, content indexing, storage wrappers, retention, and archival.
- Testing standards for upload, download, subfolder, metadata, virus scanning, file versioning, search, performance, and recovery scenarios.
- Monitoring standards for alerts, reporting, audit logs, support ownership, and operational readiness.
- Reference OpenAPI specification `01.DS Upload -Stage- Unstructured.openapi.yaml` for the token generation, upload, and download API contract (see the Reference OpenAPI Specification section above).
