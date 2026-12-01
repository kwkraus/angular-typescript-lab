# Security Code Scanning Extension

## Opt-In Prompt

Would you like to enable **Security Code Scanning** rules for this project?

This extension enforces implementation-level security scanning patterns covering the OWASP Top 10 and DIYA vulnerability checklist, including:
- Cross-Site Scripting (XSS) prevention with framework-specific detection patterns
- CSRF protection enforcement (anti-forgery tokens, SameSite cookies, double-submit pattern)
- File upload security (MIME validation, size limits, antivirus, storage isolation)
- Hardcoded credentials and empty/null password detection with regex scanning
- Hidden field security (no sensitive data in HTML hidden inputs)
- HTML5 form validation bypass detection (`novalidate` / `formnovalidate`)
- Content keyword scanning (password/username/storage keywords in logs, URLs, responses)
- Dockerfile hardening (digest pinning, package version pinning, sensitive directory detection)
- SSRF prevention (URL allowlisting, metadata endpoint blocking)
- PII/privacy violation detection in logs and responses
- System information leak prevention (stack traces, server headers, debug output)
- Rate limiting with framework-specific middleware guidance
- SQL injection detection patterns (string-concatenated queries, parameterization enforcement)
- OSS license scanning (prohibited/copyleft license detection, SBOM, dependency currency)
- Certificate validation disabled detection (TLS bypass patterns)
- Dependency vulnerability scanning (CVE detection, remediation SLAs)
- Insecure deserialization detection (pickle, ObjectInputStream, eval, BinaryFormatter)
- Path traversal / directory traversal detection (user-supplied file paths without canonicalization)
- Open redirect detection (unvalidated redirect URLs enabling phishing)
- Mass assignment / over-posting detection (request body bound directly to DB models)
- Broken authentication pattern detection (session fixation, tokens in URLs, missing invalidation)
- Insecure randomness detection (Math.random/random.random used for security operations)
- Standardized security scan report template
- Technology-specific scan patterns for Angular, React, Python, Java Spring Boot, Node.js, and .NET

**Enable if**: Your project has application code that needs security scanning during code generation and code review stages.

**Skip if**: Your project has no application code (infrastructure-only) or you rely on a separate external security scanning tool with its own rule set.

---

**Options**:
- **A)** Yes — Enable Security Code Scanning
- **B)** No — Skip this extension

