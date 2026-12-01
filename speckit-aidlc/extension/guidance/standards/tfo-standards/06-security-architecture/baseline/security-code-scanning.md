---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "security-code-scanning", "opt_in": "tfo-standards/06-security-architecture/baseline/security-code-scanning.opt-in.md", "phases": ["inception", "plan"], "triggers": ["source scanning, dependency vulnerabilities, or software supply chain"]}}
---
# Security Code Scanning Extension

## Overview

Implementation-level security scanning rules covering the [OWASP Top 10:2025](https://owasp.org/Top10/2025/) and the DIYA vulnerability checklist, extended with additional detection categories. These complement the Security Baseline governance rules (SECURITY-01 through SECURITY-20) with actionable detection patterns, framework-specific code examples, and automated scanning guidance that developers and reviewers follow when writing or reviewing code.

**Enforcement**: Applied during Code Generation and Code Review stages. Findings are classified as Critical, High, Medium, or Low severity. Critical and High findings are blocking.

---

## Rule SECSCAN-01: Cross-Site Scripting (XSS) Prevention

**Rule**: All application code MUST be scanned for XSS vulnerabilities with framework-specific detection patterns:

**Angular**:
- NEVER use `[innerHTML]` with unsanitized user input
- NEVER use `bypassSecurityTrustHtml()`, `bypassSecurityTrustScript()`, or `bypassSecurityTrustUrl()` without prior validation
- Use `[textContent]` for displaying user-supplied text
- Use `DomSanitizer.sanitize(SecurityContext.HTML, input)` when HTML rendering is required

```typescript
// ❌ XSS vulnerable
[innerHTML]="userInput"
this.sanitizer.bypassSecurityTrustHtml(userInput)

// ✅ Safe
[textContent]="userInput"
this.sanitizer.sanitize(SecurityContext.HTML, userInput)
```

**Python (FastAPI/Django)**:
- NEVER return raw user input in HTML responses without escaping
- Use template engines with auto-escaping enabled (Jinja2 `autoescape=True`)
- Sanitize user content with `bleach.clean()` or equivalent before storage

```python
# ❌ XSS vulnerable
return HTMLResponse(f"<p>{user_input}</p>")

# ✅ Safe
from markupsafe import escape
return HTMLResponse(f"<p>{escape(user_input)}</p>")
```

**Node.js**:
- NEVER use `res.send()` with unsanitized user input in HTML context
- Use template engines with auto-escaping (EJS, Handlebars with `{{{ }}}` awareness)
- Sanitize with DOMPurify or equivalent server-side

```javascript
// ❌ XSS vulnerable
res.send(`<p>${req.query.name}</p>`);

// ✅ Safe
const sanitized = DOMPurify.sanitize(req.query.name);
res.send(`<p>${sanitized}</p>`);
```

**React**:
- NEVER use `dangerouslySetInnerHTML` with unsanitized user input
- React auto-escapes JSX expressions `{variable}` — this is safe for text
- Use DOMPurify when HTML rendering from user content is required

```jsx
// ❌ XSS vulnerable
<div dangerouslySetInnerHTML={{ __html: userInput }} />

// ✅ Safe — React auto-escapes text
<p>{userInput}</p>

// ✅ Safe — sanitized HTML when rendering is needed
import DOMPurify from 'dompurify';
<div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(userInput) }} />
```

**Java (Spring Boot / Thymeleaf)**:
- Use Thymeleaf's `th:text` (auto-escapes) — NEVER use `th:utext` with user input
- For REST APIs returning HTML fragments, sanitize with OWASP Java HTML Sanitizer

```java
// ❌ XSS vulnerable (unescaped output)
// Thymeleaf: <p th:utext="${userInput}"></p>

// ✅ Safe (auto-escaped)
// Thymeleaf: <p th:text="${userInput}"></p>

// ✅ Safe — programmatic sanitization for REST
import org.owasp.html.PolicyFactory;
import org.owasp.html.Sanitizers;
PolicyFactory policy = Sanitizers.FORMATTING.and(Sanitizers.LINKS);
String safe = policy.sanitize(userInput);
```

**Verification**:
- No `[innerHTML]` usage with unsanitized user input in Angular templates
- No `bypassSecurityTrust*` calls without documented validation logic
- Template engines have auto-escaping enabled
- User-generated content is sanitized before rendering in any HTML context
- Content Security Policy (CSP) is configured to block inline scripts

---

## Rule SECSCAN-02: CSRF Protection Enforcement

**Rule**: All state-changing operations MUST have Cross-Site Request Forgery protection:

**Angular**:
- Configure `HttpClientXsrfModule` with custom cookie and header names
- Verify XSRF token is included in all POST/PUT/DELETE requests

```typescript
// ✅ Required in app.config.ts or module
provideHttpClient(withXsrfConfiguration({
  cookieName: 'XSRF-TOKEN',
  headerName: 'X-XSRF-TOKEN'
}))
```

**Python (FastAPI)**:
- Use CSRF middleware or custom token validation on all state-changing endpoints
- Set `SameSite=Strict` or `SameSite=Lax` on session cookies
- Validate `Origin` or `Referer` headers as defense-in-depth (not sole defense)

```python
# ✅ SameSite cookie configuration
response.set_cookie(
    key="session_id",
    value=session_token,
    httponly=True,
    secure=True,
    samesite="strict"
)
```

**Node.js**:
- Use `csrf-csrf` (signed double-submit cookie) for stateless/SPA backends, or `csrf-sync`
  (synchroniser token) when server-side sessions are already in use
- `csurf` MUST NOT be used — deprecated and archived, with a cookie-mode token-forgery
  flaw affecting all published versions
- Register `cookie-parser` BEFORE the CSRF middleware (and after `express-session` if present)
- Resolve the token from exactly one location — never chain fallbacks with `||` or `??`

```javascript
// ❌ Deprecated and vulnerable — flag any occurrence
const csrf = require('csurf');
app.use(csrf({ cookie: { sameSite: 'strict', secure: true, httpOnly: true } }));

// ✅ Stateless / SPA backend — signed double-submit cookie
const cookieParser = require('cookie-parser');
const { doubleCsrf } = require('csrf-csrf');

const { doubleCsrfProtection, generateCsrfToken } = doubleCsrf({
  getSecret: () => process.env.CSRF_SECRET,        // strong, from secret store — see CONFIG-02
  getSessionIdentifier: (req) => req.session.id,   // required: binds token to the session
  cookieName: '__Host-psifi.x-csrf-token',         // keep the __Host- prefix in production
  cookieOptions: { sameSite: 'strict', path: '/', secure: true, httpOnly: true },
  getCsrfTokenFromRequest: (req) => req.headers['x-csrf-token'],  // single source, no fallthrough
});

app.use(cookieParser());
app.get('/csrf-token', (req, res) => res.json({ csrfToken: generateCsrfToken(req, res) }));
app.use(doubleCsrfProtection);   // non-GET/HEAD/OPTIONS routes below are protected

// ✅ Session-based app — prefer the synchroniser token pattern instead
// const { csrfSynchronisedProtection } = require('csrf-sync');
```

**.NET**:
- Apply `[ValidateAntiForgeryToken]` on all POST/PUT/DELETE actions
- Configure antiforgery with SameSite cookies

```csharp
// ✅ Required on state-changing endpoints
[HttpPost]
[ValidateAntiForgeryToken]
public IActionResult Create([FromBody] Order order)
```

**Java (Spring Boot)**:
- Spring Security enables CSRF by default — do NOT disable it without justification
- For SPAs using JWT: CSRF can be disabled IF tokens are NOT stored in cookies (stored in memory/headers only)

```java
// ❌ CSRF disabled without justification
http.csrf().disable();

// ✅ CSRF enabled (Spring Security default)
http.csrf(csrf -> csrf.csrfTokenRepository(CookieCsrfTokenRepository.withHttpOnlyFalse()));

// ✅ Acceptable: CSRF disabled for stateless JWT API (tokens in Authorization header, not cookies)
http.csrf(csrf -> csrf.disable())  // ONLY if auth uses Bearer tokens, NOT cookies
    .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS));
```

**React**:
- Read CSRF token from cookie and include in request headers
- Use axios interceptors or fetch wrappers to auto-attach CSRF tokens

```jsx
// ✅ Auto-attach CSRF token in React
import axios from 'axios';

axios.defaults.xsrfCookieName = 'XSRF-TOKEN';
axios.defaults.xsrfHeaderName = 'X-XSRF-TOKEN';
axios.defaults.withCredentials = true;
```

**Additional Requirements**:
- CSRF tokens MUST include a timestamp to limit lifetime
- No sensitive operations via GET requests
- Session IDs MUST NOT appear in URLs (no URL rewriting)
- Double-submit cookie pattern is acceptable as an alternative
- Deprecated CSRF middleware (`csurf`) MUST NOT be present in dependencies — see SECSCAN-17
- Multipart form submissions MUST include and validate CSRF tokens

**Verification**:
- All POST/PUT/DELETE endpoints have CSRF protection
- Session cookies set `SameSite` attribute (Strict or Lax)
- No state-changing operations accept GET requests
- CSRF token configuration exists in the application setup
- Double-submit or synchronizer token pattern is implemented
- No dependency on `csurf`; Node.js services use `csrf-csrf` or `csrf-sync`

---

## Rule SECSCAN-03: File Upload Security

**Rule**: All file upload endpoints MUST implement comprehensive validation:

**Requirements**:
- **MIME type validation**: Check `Content-Type` header AND file magic bytes — never trust extension alone
- **Extension allowlist**: Only permit explicitly allowed file extensions (reject by default)
- **File size limits**: Enforce maximum file size at both gateway and application level
- **Filename sanitization**: Generate unique filenames — never use user-supplied filenames directly
- **Storage isolation**: Store uploads outside the web root (or in object storage with no public listing)
- **Antivirus scanning**: Integrate AV scanning for production file upload endpoints handling user content
- **No execution**: Uploaded files MUST NOT be executable — strip execute permissions

```python
# ✅ Python/FastAPI file upload validation
ALLOWED_EXTENSIONS = {'.pdf', '.png', '.jpg', '.jpeg', '.doc', '.docx'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

@app.post("/upload")
async def upload_file(file: UploadFile):
    # Check size
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(413, "File too large")

    # Check extension
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, "File type not allowed")

    # Check magic bytes (MIME)
    import magic
    mime = magic.from_buffer(contents, mime=True)
    if mime not in ALLOWED_MIME_TYPES:
        raise HTTPException(400, "Invalid file content")

    # Generate unique filename
    safe_name = f"{uuid4()}{ext}"
    # Store outside web root
    save_path = UPLOAD_DIR / safe_name
```

**Verification**:
- File upload endpoints validate MIME type via magic bytes (not just extension)
- An extension allowlist rejects unexpected file types
- Maximum file size is enforced
- User-supplied filenames are never used directly (unique names generated)
- Upload storage is outside the web-accessible directory
- No uploaded file has execute permissions

**Java (Spring Boot)**:
```java
// ✅ Spring Boot file upload validation
@PostMapping("/upload")
public ResponseEntity<?> uploadFile(@RequestParam("file") MultipartFile file) {
    // Check size (also configure in application.properties: spring.servlet.multipart.max-file-size=10MB)
    if (file.getSize() > 10 * 1024 * 1024) {
        return ResponseEntity.status(413).body("File too large");
    }

    // Check extension
    String originalName = file.getOriginalFilename();
    String ext = originalName.substring(originalName.lastIndexOf('.')).toLowerCase();
    Set<String> allowedExtensions = Set.of(".pdf", ".png", ".jpg", ".jpeg", ".doc", ".docx");
    if (!allowedExtensions.contains(ext)) {
        return ResponseEntity.badRequest().body("File type not allowed");
    }

    // Check magic bytes (Apache Tika)
    Tika tika = new Tika();
    String detectedMime = tika.detect(file.getInputStream());
    if (!ALLOWED_MIME_TYPES.contains(detectedMime)) {
        return ResponseEntity.badRequest().body("Invalid file content");
    }

    // Generate unique filename — never use user-supplied name
    String safeName = UUID.randomUUID() + ext;
    Path savePath = Paths.get(UPLOAD_DIR, safeName);
    Files.copy(file.getInputStream(), savePath);
    return ResponseEntity.ok("Uploaded");
}
```

---

## Rule SECSCAN-04: Hardcoded Credentials and Empty Password Detection

**Rule**: The codebase MUST be scanned for hardcoded secrets and empty/null password vulnerabilities:

**Regex Scanning Patterns**:
```
# Hardcoded secrets (scan entire codebase)
password\s*=\s*["'][^"']+["']
api[_-]?key\s*=\s*["'][^"']+["']
secret\s*=\s*["'][^"']+["']
connectionString\s*=\s*["'][^"']+["']
token\s*=\s*["'][^"']+["']

# Empty/null passwords (critical — enables authentication bypass)
password\s*=\s*["']["']
"password"\s*:\s*""
password\s*=\s*None
password\s*=\s*null
```

**Empty Password Guard**:
- Authentication logic MUST reject null, empty, or whitespace-only passwords BEFORE any validation logic
- This applies to all authentication endpoints and service-to-service credential validation

```python
# ❌ No empty password guard
def authenticate(username: str, password: str) -> bool:
    return auth_service.validate(username, password)

# ✅ Guard against null/empty
def authenticate(username: str, password: str) -> bool:
    if not password or not password.strip():
        raise HTTPException(400, "Password is required")
    return auth_service.validate(username, password)
```

**Config File Scanning**:
- Scan `appsettings.json`, `.env`, `config.ini`, `secret.ini`, `docker-compose.yml` for empty password values
- Flag any `"password": ""` or `password=` with empty value

**Verification**:
- No hardcoded passwords, API keys, or connection strings in source code
- No empty/null password values in configuration files
- Authentication endpoints reject empty/whitespace passwords before processing
- Secrets are loaded from environment variables or a secrets manager
- Regex scan of codebase finds zero matches for credential patterns

**Java (Spring Boot)**:
```java
// ❌ Hardcoded credentials
String password = "admin123";
String apiKey = "sk-abc123def456";
String connectionString = "jdbc:postgresql://host:5432/db?user=admin&password=secret";

// ❌ Empty password not rejected
public boolean authenticate(String username, String password) {
    return userService.validate(username, password); // accepts empty password
}

// ✅ Safe — credentials from environment/vault
@Value("${spring.datasource.password}")
private String dbPassword;  // Loaded from application.yml / env var / vault

// ✅ Guard against empty password
public boolean authenticate(String username, String password) {
    if (password == null || password.isBlank()) {
        throw new BadCredentialsException("Password is required");
    }
    return userService.validate(username, password);
}
```

**Java config file scanning** — check `application.yml` / `application.properties`:
```yaml
# ❌ Hardcoded secrets in config (committed to source)
spring:
  datasource:
    password: mysecretpassword

# ✅ Safe — placeholder resolved from environment
spring:
  datasource:
    password: ${DB_PASSWORD}
```

---

## Rule SECSCAN-05: Hidden Field Security

**Rule**: Sensitive data MUST NOT be stored in HTML hidden form fields:

**Prohibited hidden field content**:
- User roles or permission levels
- Prices, discounts, or financial amounts
- User IDs, account numbers, or internal identifiers
- Access control flags or feature toggles
- Session tokens (use cookies instead)

```html
<!-- ❌ Sensitive data in hidden fields (attacker can modify via DevTools) -->
<input type="hidden" name="userRole" value="admin">
<input type="hidden" name="itemPrice" value="99.99">
<input type="hidden" name="userId" value="1234">

<!-- ✅ Acceptable: non-sensitive values (CSRF tokens, UI state hints) -->
<input type="hidden" name="_csrf" [value]="csrfToken">
<input type="hidden" name="returnUrl" value="/dashboard">
```

**Server-side enforcement**:
- NEVER trust hidden field values — always re-fetch sensitive data from the database
- Prices MUST be looked up server-side at order time (not taken from form submission)
- Roles/permissions MUST be derived from the authenticated session (not from form fields)

```python
# ❌ Trusting hidden field price
price = float(request.form["itemPrice"])  # attacker can change this
order.total = price * quantity

# ✅ Server-authoritative price
product = await db.products.get(product_id)
order.total = product.price * quantity  # price from database
```

**Verification**:
- No sensitive data (roles, prices, IDs, access flags) in HTML hidden fields
- Server-side code does not trust hidden field values for security-critical decisions
- Prices and permissions are always re-fetched from authoritative sources

---

## Rule SECSCAN-06: HTML5 Form Validation Bypass Detection

**Rule**: State-changing forms MUST NOT disable HTML5 validation without server-side enforcement:

**Detection Patterns**:
```html
<!-- ❌ Form validation disabled -->
<form action="/submit" novalidate>
<input type="submit" formnovalidate>

<!-- ✅ Validation enabled (Angular reactive forms) -->
<form [formGroup]="myForm" (ngSubmit)="onSubmit()">
  <input type="email" formControlName="email" required>
  <button type="submit" [disabled]="myForm.invalid">Submit</button>
</form>
```

**Rules**:
- `novalidate` is PROHIBITED on forms that perform state-changing operations (create, update, delete)
- `formnovalidate` is PROHIBITED on submit buttons for state-changing submissions
- **Exception**: `formnovalidate` is acceptable on "Save Draft" buttons for temporary non-committed state
- Server-side validation MUST exist regardless of client-side validation state — client validation is convenience, not security

**Verification**:
- No `novalidate` attribute on state-changing forms
- No `formnovalidate` on submit buttons without documented "draft save" justification
- Server-side validation exists for all form submissions regardless of client-side settings

---

## Rule SECSCAN-07: Content Keyword Scanning

**Rule**: The codebase MUST be scanned for sensitive keywords leaking to logs, URLs, or API responses:

**Password Keywords** — scan for leakage:
```
# Regex: (password|pwd|pass|passwd)\s*(=|:|\+)
# For each match, verify the value does NOT flow to: log output, API response, URL parameter

# ❌ Password in logs
logger.info(f"User password: {password}")
console.log("pass:", req.body.pass)

# ❌ Password in response
return {"pwd": user_pwd}

# ❌ Password in URL
redirect(f"/auth?token={password}")
```

**Username Keywords** — prevent enumeration:
```
# ❌ Username in error message (enables enumeration)
return Unauthorized(f"User '{username}' not found")

# ✅ Generic error (no enumeration)
return Unauthorized("Invalid credentials")
```

**Storage Keywords** — browser storage audit:
```javascript
// ❌ Sensitive data in browser storage
localStorage.setItem('authToken', token);
sessionStorage.setItem('password', userPassword);
localStorage.setItem('userSSN', ssn);

// ✅ In-memory only for tokens
@Injectable({ providedIn: 'root' })
export class AuthService {
  private token: string | null = null; // in-memory, not localStorage
}

// ✅ Acceptable: non-sensitive preferences
localStorage.setItem('theme', 'dark');
```

**Verification**:
- No password/secret values appear in log output
- No username/email in authentication error messages (prevents enumeration)
- No sensitive data (tokens, PII) stored in `localStorage` or `sessionStorage`
- Error messages to users are generic — no internal details

---

## Rule SECSCAN-08: Dockerfile Security and Hardening

**Rule**: All Dockerfiles MUST follow supply chain security and hardening standards:

**Base Image Pinning**:
```dockerfile
# ❌ Mutable tags (supply chain attack risk)
FROM ubuntu:latest
FROM node:latest
FROM python:3.11

# ✅ Exact version or digest pinning
FROM ubuntu:22.04
FROM node:20.11.0-alpine
FROM python:3.11.7-slim
FROM ubuntu@sha256:abc123...  # Gold standard: immutable digest
```

**Package Version Pinning**:
```dockerfile
# ❌ Unpinned packages
RUN apt-get install -y curl
RUN pip install requests
RUN npm install express

# ✅ Exact version pinning
RUN apt-get install -y curl=7.81.0-1ubuntu1 && rm -rf /var/lib/apt/lists/*
RUN pip install requests==2.31.0
# npm: use package-lock.json with npm ci
RUN npm ci --production
```

**Sensitive Directory Protection**:
```dockerfile
# ❌ Sensitive host directories
COPY /etc/ /app/config/
ADD /root/.ssh/id_rsa /app/
VOLUME /var/run/docker.sock
COPY .env /app/.env  # Bakes secrets into image layer

# ✅ Safe patterns
COPY ./src /app/src
# Use Docker secrets or env injection at runtime
# Use multi-stage builds
FROM node:20.11.0 AS builder
COPY package*.json ./
RUN npm ci
FROM node:20.11.0-alpine AS production
COPY --from=builder /app/dist ./dist
```

**Additional Requirements**:
- Use multi-stage builds to prevent build-time secrets in final image
- Use private/trusted registries — avoid pulling directly from public Docker Hub in production
- Run containers as non-root user (`USER nonroot`)
- Use `.dockerignore` to exclude secrets, `.git`, and unnecessary files

**Verification**:
- No `FROM image:latest` or unpinned base images
- All installed packages have explicit version pins
- No sensitive host directories copied or mounted
- `.env` files are not copied into image layers
- Multi-stage builds separate build tools from production image
- Container runs as non-root user
- `.dockerignore` excludes secrets and unnecessary files

---

## Rule SECSCAN-09: SSRF Prevention

**Rule**: All outbound HTTP requests from the application MUST be protected against Server-Side Request Forgery:

**Rules**:
- NEVER allow user-supplied URLs to be fetched by the backend without validation
- Implement a URL allowlist for outbound requests (permitted domains/IPs)
- Block access to internal metadata endpoints (e.g., `169.254.169.254`, `metadata.google.internal`)
- Block access to private IP ranges (`10.x.x.x`, `172.16-31.x.x`, `192.168.x.x`, `127.0.0.1`, `::1`)
- Validate URL scheme (allow only `https://` — block `file://`, `ftp://`, `gopher://`, `dict://`)
- Resolve DNS and validate the resolved IP BEFORE making the request (prevent DNS rebinding)

```python
# ❌ SSRF vulnerable — user controls the URL
@app.post("/fetch")
async def fetch_url(url: str):
    response = await httpx.get(url)  # attacker can target internal services
    return response.json()

# ✅ Safe — allowlist validation
import ipaddress
from urllib.parse import urlparse

ALLOWED_DOMAINS = {"api.example.com", "cdn.example.com"}
BLOCKED_RANGES = [
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("169.254.0.0/16"),  # metadata
]

def validate_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme != "https":
        return False
    if parsed.hostname not in ALLOWED_DOMAINS:
        return False
    # Resolve and check IP
    resolved_ip = ipaddress.ip_address(socket.gethostbyname(parsed.hostname))
    if any(resolved_ip in network for network in BLOCKED_RANGES):
        return False
    return True
```

**Verification**:
- No user-supplied URLs are fetched without validation
- URL allowlist or domain validation exists for outbound requests
- Private/internal IP ranges are blocked
- Cloud metadata endpoints (169.254.169.254) are explicitly blocked
- Only `https://` scheme is permitted for user-influenced outbound calls
- DNS resolution is validated before connection

**Java (Spring Boot)**:
```java
// ❌ SSRF vulnerable — user controls the URL
@PostMapping("/fetch")
public ResponseEntity<?> fetchUrl(@RequestParam String url) {
    String result = restTemplate.getForObject(url, String.class); // attacker targets internal services
    return ResponseEntity.ok(result);
}

// ✅ Safe — allowlist validation
private static final Set<String> ALLOWED_DOMAINS = Set.of("api.example.com", "cdn.example.com");
private static final List<String> BLOCKED_PREFIXES = List.of("10.", "172.16.", "192.168.", "127.", "169.254.");

public boolean isUrlSafe(String url) throws Exception {
    URL parsed = new URL(url);
    if (!"https".equals(parsed.getProtocol())) return false;
    if (!ALLOWED_DOMAINS.contains(parsed.getHost())) return false;
    String ip = InetAddress.getByName(parsed.getHost()).getHostAddress();
    return BLOCKED_PREFIXES.stream().noneMatch(ip::startsWith);
}
```

---

## Rule SECSCAN-10: PII and Privacy Violation Detection

**Rule**: Application code MUST be scanned for PII leakage in logs, error responses, and storage:

**Detection Patterns**:
```python
# ❌ PII in logs
logger.info(f"User registered: {email}, SSN: {ssn}")
logger.warning(f"Auth failed for: {username}")
print(sys.exc_info()[2])  # stack trace with potentially sensitive context

# ✅ Safe logging (case ID only)
logger.error(f"Auth failure [caseId:{case_id}]")
logger.info(f"User registered [userId:{user_id}]")  # internal ID, not PII
```

**Rules**:
- Passwords MUST NEVER appear in log output (any level)
- Email, SSN, credit card numbers, full names MUST NOT appear in logs
- Stack traces MUST NOT be returned in API responses to clients
- Error responses MUST use generic messages with a correlation/case ID for server-side lookup
- Log files MUST be access-controlled (need-to-know basis)
- Server response headers MUST NOT reveal technology/version (`Server`, `X-Powered-By`, `X-AspNet-Version`)

**Server Header Removal**:
```python
# FastAPI/Starlette
@app.middleware("http")
async def remove_server_headers(request, call_next):
    response = await call_next(request)
    response.headers.pop("server", None)
    response.headers.pop("x-powered-by", None)
    return response
```

**Java (Spring Boot) — PII Detection**:
```java
// ❌ PII in logs
log.info("User registered: email={}, ssn={}", email, ssn);
log.warn("Auth failed for user: {}", username);
log.error("Exception: ", exception);  // stack trace may contain PII in context

// ✅ Safe — case ID only, no PII
log.info("User registered [userId={}]", userId);
log.error("Auth failure [correlationId={}]", correlationId);
log.error("Processing error [caseId={}]", caseId, exception);  // server-side only, not in response
```

**Java — Error response without internals**:
```java
// ❌ Stack trace in response
@ExceptionHandler(Exception.class)
public ResponseEntity<?> handleException(Exception ex) {
    return ResponseEntity.status(500).body(Map.of("error", ex.getMessage(), "trace", ex.getStackTrace()));
}

// ✅ Safe — generic message with correlation ID
@ExceptionHandler(Exception.class)
public ResponseEntity<?> handleException(Exception ex, HttpServletRequest request) {
    String correlationId = request.getHeader("X-Correlation-ID");
    log.error("Unhandled exception [correlationId={}]", correlationId, ex);  // server-side log only
    return ResponseEntity.status(500).body(Map.of(
        "error", "Internal server error",
        "correlationId", correlationId
    ));
}
```

**Verification**:
- No PII (email, SSN, credit card, full name) in log output
- No passwords in log output at any log level
- No stack traces in API responses returned to clients
- Error responses use generic messages with correlation IDs
- Server headers do not reveal technology stack or version information
- Production environment has debug mode disabled

---

## Rule SECSCAN-11: System Information Leak Prevention

**Rule**: Production applications MUST NOT expose internal system details:

**Detection Patterns** (scan for these and ensure they don't reach clients):
```python
# Python
print(sys.exc_info())
print(traceback.format_exc())
return JSONResponse({"error": str(exception)})  # may leak internals

# Node.js
res.send(err.stack)
res.json({ error: err.stack })

# .NET
return Content(ex.StackTrace);
Console.WriteLine(ex.StackTrace);  # acceptable for server logs, not responses

# Java
return ResponseEntity.ok(exception.getStackTrace());  // ❌ stack trace in response
throw new ResponseStatusException(HttpStatus.INTERNAL_SERVER_ERROR, exception.getMessage());  // ❌ may leak internals
```

**Java (Spring Boot) — Safe Error Handling**:
```java
// ❌ System info leak
@ExceptionHandler(Exception.class)
public ResponseEntity<?> handle(Exception ex) {
    return ResponseEntity.status(500).body(ex.getMessage());  // leaks internal details
}

// ✅ Safe — generic response, details server-side only
@ExceptionHandler(Exception.class)
public ResponseEntity<?> handle(Exception ex) {
    log.error("Unhandled exception", ex);  // full details server-side
    return ResponseEntity.status(500).body(Map.of("error", "Internal server error"));
}

// ✅ Disable Swagger/OpenAPI in production (application.properties)
// springdoc.api-docs.enabled=false
// springdoc.swagger-ui.enabled=false
// OR conditionally: @Profile("!prod") on the OpenAPI config class
```

**Rules**:
- Production `DEBUG` flag MUST be `False` / `NODE_ENV=production`
- Exception details are logged server-side but NEVER returned to the client
- Server-identifying headers MUST be removed: `Server`, `X-Powered-By`, `X-AspNet-Version`, `X-AspNetMvc-Version`
- Error responses MUST return a generic message + correlation ID (not internal details)
- API documentation endpoints (Swagger/OpenAPI) MUST be disabled or access-controlled in production

**Verification**:
- No stack traces or exception messages in API responses
- Debug mode is disabled in production configuration
- Server-identifying headers are stripped from responses
- Swagger/OpenAPI UI is not publicly accessible in production
- Generic error messages are returned with correlation IDs for server-side lookup

---

## Rule SECSCAN-12: Rate Limiting Implementation

**Rule**: Public-facing API endpoints MUST implement rate limiting with framework-specific middleware:

**Python (FastAPI)**:
```python
# ✅ Using slowapi or custom middleware
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/v1/login")
@limiter.limit("5/minute")  # stricter for auth endpoints
async def login(request: Request):
    ...

@app.get("/api/v1/users")
@limiter.limit("100/minute")  # standard for read endpoints
async def list_users(request: Request):
    ...
```

**Node.js**:
```javascript
// ✅ express-rate-limit
const rateLimit = require('express-rate-limit');

const loginLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 5, // 5 attempts per window
  message: { error: 'Too many login attempts. Try again later.' }
});

const apiLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 100
});

app.use('/api/auth/login', loginLimiter);
app.use('/api/', apiLimiter);
```

**Java (Spring Boot)**:
```java
// ✅ Using Bucket4j or Resilience4j rate limiting
@Bean
public FilterRegistrationBean<RateLimitFilter> rateLimitFilter() {
    // Configure per-endpoint rate limits
    Bandwidth limit = Bandwidth.classic(100, Refill.intervally(100, Duration.ofMinutes(1)));
    Bucket bucket = Bucket.builder().addLimit(limit).build();
    // Apply to all API endpoints
}

// ✅ Using Spring Cloud Gateway rate limiter (gateway-level)
@Bean
public RouteLocator routes(RouteLocatorBuilder builder) {
    return builder.routes()
        .route("api-rate-limit", r -> r.path("/api/**")
            .filters(f -> f.requestRateLimiter(c -> c.setRateLimiter(redisRateLimiter())))
            .uri("lb://backend-service"))
        .build();
}
```

**React (frontend — complementary)**:
```javascript
// ✅ Client-side retry with backoff on 429 responses
async function fetchWithRetry(url, options, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    const response = await fetch(url, options);
    if (response.status === 429) {
      const retryAfter = response.headers.get('Retry-After') || Math.pow(2, i);
      await new Promise(resolve => setTimeout(resolve, retryAfter * 1000));
      continue;
    }
    return response;
  }
  throw new Error('Rate limited — max retries exceeded');
}
```

**Rules**:
- Authentication endpoints: maximum 5 attempts per 15-minute window per IP
- Standard API endpoints: maximum 100 requests per minute per IP/user
- Expensive operations (report generation, file processing): maximum 10 per hour
- Rate limit responses MUST include `Retry-After` header
- Per-user AND per-IP limits (both enforced)

**Verification**:
- Rate limiting middleware is configured on all public-facing endpoints
- Authentication endpoints have stricter limits than general API endpoints
- Rate limit responses include `Retry-After` header (HTTP 429)
- Both per-IP and per-user limits are enforced
- Expensive operations have dedicated lower limits

---

## Rule SECSCAN-13: MIME Sniffing and Security Header Enforcement

**Rule**: All responses MUST include security headers preventing MIME sniffing and other browser-based attacks:

**Required Headers** (in addition to SECURITY-04 baseline):
- `X-Content-Type-Options: nosniff` — prevents browsers from MIME-sniffing responses
- Remove `Server`, `X-Powered-By`, `X-AspNet-Version` — prevents technology fingerprinting

**Python (FastAPI)**:
```python
@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers.pop("server", None)
    response.headers.pop("x-powered-by", None)
    return response
```

**Node.js**:
```javascript
// ✅ Helmet sets all security headers including nosniff
const helmet = require('helmet');
app.use(helmet());
```

**Java (Spring Boot)**:
```java
// ✅ Spring Security sets security headers by default
@Configuration
@EnableWebSecurity
public class SecurityConfig {
    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        http.headers(headers -> headers
            .contentTypeOptions(Customizer.withDefaults())       // X-Content-Type-Options: nosniff
            .frameOptions(frame -> frame.deny())                  // X-Frame-Options: DENY
            .httpStrictTransportSecurity(hsts -> hsts
                .includeSubDomains(true)
                .maxAgeInSeconds(31536000))
        );
        return http.build();
    }
}

// ✅ Remove server header in application.properties
// server.server-header=  (empty = removed)
```

**.NET (ASP.NET Core)**:
```csharp
// ✅ Drop the Kestrel "Server" header at host configuration
builder.WebHost.ConfigureKestrel(options => options.AddServerHeader = false);

var app = builder.Build();

// ✅ Set security headers globally via middleware (applied before endpoints)
app.Use(async (context, next) =>
{
    var headers = context.Response.Headers;
    headers["X-Content-Type-Options"] = "nosniff";
    headers["X-Frame-Options"] = "DENY";
    headers["Referrer-Policy"] = "strict-origin-when-cross-origin";
    headers["Content-Security-Policy"] = "default-src 'self'";
    // Strip technology-fingerprinting headers if present
    headers.Remove("Server");
    headers.Remove("X-Powered-By");
    headers.Remove("X-AspNet-Version");
    await next();
});

// ✅ HSTS + HTTPS redirection (HSTS is applied in non-Development environments)
if (!app.Environment.IsDevelopment())
{
    app.UseHsts(); // Strict-Transport-Security: max-age=31536000; includeSubDomains
}
app.UseHttpsRedirection();
```
```text
// ✅ Remove the X-Powered-By / X-AspNet-Version headers at the server level (web.config, if IIS-hosted):
// <httpProtocol><customHeaders><remove name="X-Powered-By" /></customHeaders></httpProtocol>
// <system.web><httpRuntime enableVersionHeader="false" /></system.web>
```

**React**:
```javascript
// Security headers are set by the BACKEND or web server (nginx), not by React itself.
// Verify in nginx.conf serving the React build:
// add_header X-Content-Type-Options "nosniff" always;
// add_header X-Frame-Options "DENY" always;
// add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
// add_header Referrer-Policy "strict-origin-when-cross-origin" always;
```

**Verification**:
- `X-Content-Type-Options: nosniff` is set on all responses
- Server-identifying headers are removed from responses
- Security header middleware is applied globally (not per-route)
- Headers are verified in integration/E2E tests

---

## Rule SECSCAN-14: SQL Injection Detection Patterns

**Rule**: The codebase MUST be scanned for SQL injection vulnerabilities with language-specific detection patterns. String-concatenated SQL is a critical security defect regardless of context.

**Detection Patterns**:

**Python**:
```python
# ❌ SQL injection vulnerable
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
cursor.execute("SELECT * FROM users WHERE name = '" + name + "'")
query = f"DELETE FROM orders WHERE order_id = {request.args['id']}"
db.execute("UPDATE users SET role = '%s'" % role)

# ✅ Safe — parameterized queries
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
session.query(User).filter(User.id == user_id)
stmt = select(User).where(User.id == bindparam('user_id'))
```

**Node.js**:
```javascript
// ❌ SQL injection vulnerable
db.query(`SELECT * FROM users WHERE id = ${userId}`);
db.query("SELECT * FROM users WHERE name = '" + name + "'");

// ✅ Safe — parameterized queries
db.query("SELECT * FROM users WHERE id = $1", [userId]);
knex('users').where('id', userId);
```

**Java (Spring Boot / JDBC / JPA)**:
```java
// ❌ SQL injection vulnerable
String sql = "SELECT * FROM users WHERE id = " + userId;
jdbcTemplate.queryForObject("SELECT * FROM users WHERE name = '" + name + "'", User.class);
entityManager.createQuery("SELECT u FROM User u WHERE u.email = '" + email + "'");

// ✅ Safe — parameterized queries
jdbcTemplate.queryForObject("SELECT * FROM users WHERE id = ?", new Object[]{userId}, User.class);
entityManager.createQuery("SELECT u FROM User u WHERE u.email = :email").setParameter("email", email);
userRepository.findByEmail(email); // Spring Data JPA — safe by default
```

**React (frontend — indirect SQL risk via API calls)**:
```javascript
// ❌ Constructing filter queries client-side passed to backend unsafely
fetch(`/api/users?filter=${userInput}`);  // Backend must not use this in raw SQL

// ✅ Safe — structured data to backend
fetch('/api/users', { method: 'POST', body: JSON.stringify({ filter: userInput }) });
```

**.NET**:
```csharp
// ❌ SQL injection vulnerable
command.CommandText = $"SELECT * FROM Users WHERE Id = {userId}";
command.CommandText = "SELECT * FROM Users WHERE Name = '" + name + "'";

// ✅ Safe — parameterized queries
command.Parameters.AddWithValue("@id", userId);
connection.QueryAsync<User>("SELECT * FROM Users WHERE Id = @Id", new { Id = userId });
```

**Regex Scanning Patterns** (apply to all languages):
```
# String interpolation in SQL context
(execute|query|raw|sql)\s*\(.*(\$\{|f"|\.format\(|%s.*%|\+\s*[a-zA-Z])
# Direct concatenation with user input
"SELECT.*\+.*req\.|"DELETE.*\+.*param|"UPDATE.*\+.*input
```

**Verification**:
- No string concatenation, f-strings, or template literals in SQL statements
- All database queries use parameterized/prepared statements
- ORM raw query escape hatches are flagged and reviewed
- Regex scan of codebase finds zero SQL injection patterns
- Dynamic query building uses query builder patterns (not string concatenation)

---

## Rule SECSCAN-15: OSS License Scanning

**Rule**: All third-party dependencies MUST be scanned for license compliance. Prohibited or copyleft licenses that force source disclosure are a blocking security finding.

**Prohibited Licenses** (MUST NOT be present in dependency tree):
- GPL (v2, v3) — forces source disclosure
- LGPL — forces source disclosure for linked libraries in some jurisdictions
- AGPL — forces source disclosure for network-accessible software
- SSPL (Server Side Public License) — forces disclosure of service code
- Oracle Technology Network License
- .NET Framework 4 EULA (legacy — use MIT-licensed .NET Core/.NET 5+)
- Any "Non-Commercial Use Only" license

**Permitted Licenses**:
- MIT
- Apache 2.0
- BSD (2-clause, 3-clause)
- ISC
- MPL 2.0 (with documented understanding of file-level copyleft)
- CC0 / Public Domain

**Rules**:
- All production dependencies MUST undergo Black Duck OSS scan before deployment
- The scan MUST include transitive dependencies (not just direct)
- A Software Bill of Materials (SBOM) MUST be maintained and updated on every dependency change
- Any dependency with a prohibited license MUST be replaced before release
- Policy violations MUST be resolved within 30 calendar days
- Dependencies MUST be current: major version N or N-1; minor version N to N-4. Libraries with known CVEs MUST be updated regardless of version policy
- OSS governance process MUST be initiated at least 2 months before the planned release date

**Verification**:
- Black Duck (or equivalent) OSS scan is completed and passed
- No prohibited/copyleft licenses exist in the dependency tree
- An SBOM exists and includes transitive dependencies
- All dependencies are within version currency policy (major N/N-1, minor N/N-4)
- No dependency has a known unpatched CVE
- OSS policy violations are resolved within 30 days

---

## Rule SECSCAN-16: Certificate Validation Disabled Detection

**Rule**: Application code MUST be scanned for patterns that disable SSL/TLS certificate validation. Disabling certificate verification is a critical security defect that enables man-in-the-middle attacks.

**Detection Patterns**:

**Python**:
```python
# ❌ Certificate validation disabled
requests.get(url, verify=False)
httpx.get(url, verify=False)
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

# Suppressing warnings about disabled verification
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
```

**Node.js**:
```javascript
// ❌ Certificate validation disabled
process.env.NODE_TLS_REJECT_UNAUTHORIZED = '0';
const agent = new https.Agent({ rejectUnauthorized: false });
axios.get(url, { httpsAgent: new https.Agent({ rejectUnauthorized: false }) });
```

**.NET**:
```csharp
// ❌ Certificate validation disabled
ServicePointManager.ServerCertificateValidationCallback = (sender, cert, chain, errors) => true;
handler.ServerCertificateCustomValidationCallback = HttpClientHandler.DangerousAcceptAnyServerCertificateValidator;
```

**Java (Spring Boot / HttpClient)**:
```java
// ❌ Certificate validation disabled
TrustManager[] trustAllCerts = new TrustManager[]{ new X509TrustManager() {
    public void checkClientTrusted(X509Certificate[] chain, String authType) {}
    public void checkServerTrusted(X509Certificate[] chain, String authType) {}
    public X509Certificate[] getAcceptedIssuers() { return new X509Certificate[0]; }
}};
SSLContext.getInstance("TLS").init(null, trustAllCerts, null);

// ❌ Hostname verification disabled
HttpsURLConnection.setDefaultHostnameVerifier((hostname, session) -> true);

// ✅ Safe — use default trust store
HttpClient client = HttpClient.newBuilder()
    .sslContext(SSLContext.getDefault())
    .build();
```

**Regex Scanning Patterns**:
```
# Python
verify\s*=\s*False
CERT_NONE
check_hostname\s*=\s*False
disable_warnings.*InsecureRequestWarning

# Node.js
NODE_TLS_REJECT_UNAUTHORIZED.*0
rejectUnauthorized\s*:\s*false

# .NET
DangerousAcceptAnyServerCertificateValidator
ServerCertificateValidationCallback.*true

# Java
TrustManager.*checkServerTrusted.*\{\s*\}
setDefaultHostnameVerifier.*true
trustAllCerts
```

**Rules**:
- Certificate validation MUST NEVER be disabled in production code
- `verify=False` (Python), `rejectUnauthorized: false` (Node.js), or equivalent MUST NOT appear in production code
- Suppressing SSL warnings is also prohibited (it hides the disabled validation)
- For local development with self-signed certs, use environment-gated configuration (never compile-time flags)
- If a test environment requires self-signed certificates, use a local CA trust store — not disabled validation

**Verification**:
- No `verify=False`, `rejectUnauthorized: false`, or equivalent in production code
- No SSL warning suppression (`disable_warnings`, `NODE_TLS_REJECT_UNAUTHORIZED=0`)
- Regex scan of codebase finds zero certificate-bypass patterns
- Local/dev certificate handling uses environment variables or local CA trust, not disabled validation

---

## Rule SECSCAN-17: Dependency Vulnerability Scanning

**Rule**: Project dependencies MUST be scanned for known security vulnerabilities (CVEs). Dependencies with known Critical or High severity vulnerabilities are a blocking finding.

**Scanning Commands** (per language):

**Python**:
```bash
pip audit                         # Scans installed packages against PyPI advisory DB
safety check --full-report        # Alternative: Safety DB scanner
```

**Node.js**:
```bash
npm audit                         # Scans package-lock.json against npm advisory DB
npm audit --audit-level=high      # Fail only on high/critical
```

**.NET**:
```bash
dotnet list package --vulnerable   # Lists packages with known vulnerabilities
```

**Java**:
```bash
mvn dependency-check:check        # OWASP Dependency-Check Maven plugin
gradle dependencyCheckAnalyze     # Gradle equivalent
```

**React (frontend)**:
```bash
npm audit                         # Scans React project package-lock.json
npm audit --audit-level=high      # Fail on high/critical only
yarn audit                        # Yarn equivalent
```

**Rules**:
- Dependency vulnerability scanning MUST run in the CI pipeline on every build
- Critical/High severity vulnerabilities are blocking — build MUST fail
- Medium severity vulnerabilities MUST be remediated within 30 days
- Low severity vulnerabilities MUST be remediated within 90 days
- A `pip audit` / `npm audit` / `dotnet list package --vulnerable` equivalent MUST pass with zero Critical/High findings before merge
- Transitive dependencies MUST be included in the scan (not just direct deps)
- False positives MUST be documented with justification (not silently suppressed)

**Verification**:
- CI pipeline includes a dependency vulnerability scan step
- No Critical or High CVEs exist in the dependency tree
- Medium/Low CVEs are tracked with remediation timelines
- Transitive dependencies are included in the scan
- Any suppressed/ignored findings have documented justification

---

## Rule SECSCAN-18: Insecure Deserialization Detection

**Rule**: Application code MUST be scanned for unsafe deserialization of untrusted data. Deserializing untrusted input without validation can lead to remote code execution.

**Detection Patterns**:

**Python**:
```python
# ❌ Insecure deserialization — arbitrary code execution
import pickle
data = pickle.loads(untrusted_input)
data = pickle.load(open(user_supplied_file, 'rb'))

import yaml
data = yaml.load(untrusted_input)  # yaml.load without Loader is unsafe
data = yaml.unsafe_load(untrusted_input)

eval(user_input)
exec(user_input)

# ✅ Safe alternatives
import json
data = json.loads(untrusted_input)  # JSON cannot execute code

import yaml
data = yaml.safe_load(untrusted_input)  # safe_load restricts types

# If pickle is needed (internal only): use hmac signature verification
import hmac
if hmac.compare_digest(received_sig, computed_sig):
    data = pickle.loads(verified_payload)
```

**Java (Spring Boot)**:
```java
// ❌ Insecure deserialization
ObjectInputStream ois = new ObjectInputStream(untrustedStream);
Object obj = ois.readObject();  // attacker can inject malicious objects

// ❌ XML External Entity + deserialization
XMLDecoder decoder = new XMLDecoder(untrustedStream);
Object obj = decoder.readObject();

// ✅ Safe — use JSON with explicit types
ObjectMapper mapper = new ObjectMapper();
mapper.activateDefaultTyping(mapper.getPolymorphicTypeValidator(), ObjectMapper.DefaultTyping.NON_FINAL);
MyDTO dto = mapper.readValue(jsonInput, MyDTO.class);  // bound to specific class

// ✅ Safe — if ObjectInputStream needed, use allowlist filter
ObjectInputFilter filter = ObjectInputFilter.Config.createFilter("com.myapp.*;!*");
ois.setObjectInputFilter(filter);
```

**Node.js**:
```javascript
// ❌ Insecure deserialization
const obj = eval('(' + userInput + ')');
const data = require('node-serialize').unserialize(userInput);

// ✅ Safe — JSON.parse with schema validation
const data = JSON.parse(userInput);
const validated = schema.validate(data);  // Joi, Zod, or Ajv
```

**.NET**:
```csharp
// ❌ Insecure deserialization
BinaryFormatter bf = new BinaryFormatter();
object obj = bf.Deserialize(untrustedStream);  // BANNED in .NET 5+

// ✅ Safe — use System.Text.Json with typed deserialization
var dto = JsonSerializer.Deserialize<MyDTO>(jsonInput);
```

**Verification**:
- No `pickle.loads()`, `yaml.load()` (without safe_load), `eval()`, or `exec()` on untrusted input
- No `ObjectInputStream.readObject()` on untrusted streams without input filters
- No `BinaryFormatter` usage (banned in modern .NET)
- No `node-serialize` or `eval()` for deserialization in Node.js
- JSON deserialization uses typed/schema-validated targets

---

## Rule SECSCAN-19: Path Traversal / Directory Traversal Detection

**Rule**: Application code MUST be scanned for file access patterns that use user-supplied paths without sanitization. Path traversal allows attackers to read/write arbitrary files on the server.

**Detection Patterns**:

**Python**:
```python
# ❌ Path traversal vulnerable
file_path = f"/data/files/{request.args['filename']}"
content = open(file_path).read()  # attacker sends "../../etc/passwd"

# ❌ Even with os.path.join, still vulnerable
path = os.path.join(BASE_DIR, user_input)  # user_input = "/etc/passwd" bypasses join

# ✅ Safe — resolve and validate
from pathlib import Path
requested = (Path(BASE_DIR) / user_input).resolve()
if not str(requested).startswith(str(Path(BASE_DIR).resolve())):
    raise HTTPException(403, "Access denied")
content = requested.read_text()
```

**Java (Spring Boot)**:
```java
// ❌ Path traversal vulnerable
String filePath = "/data/files/" + request.getParameter("filename");
File file = new File(filePath);  // attacker sends "../../etc/passwd"

// ✅ Safe — canonicalize and validate
Path basePath = Paths.get("/data/files").toRealPath();
Path requested = basePath.resolve(userInput).normalize().toRealPath();
if (!requested.startsWith(basePath)) {
    throw new AccessDeniedException("Path traversal attempt");
}
```

**Node.js**:
```javascript
// ❌ Path traversal vulnerable
const filePath = path.join('/data/files', req.params.filename);
fs.readFile(filePath, callback);  // attacker sends "../../../etc/passwd"

// ✅ Safe — resolve and validate
const basePath = path.resolve('/data/files');
const requested = path.resolve(basePath, req.params.filename);
if (!requested.startsWith(basePath)) {
    return res.status(403).send('Access denied');
}
```

**Verification**:
- No file read/write operations use user input directly in the path
- All user-supplied filenames are canonicalized (resolved) before use
- Resolved paths are validated to remain within the expected base directory
- No `../` sequences pass through to file system operations

---

## Rule SECSCAN-20: Open Redirect Detection

**Rule**: Application code MUST be scanned for redirect/forward logic using unvalidated user-supplied URLs. Open redirects enable phishing attacks by abusing trust in the application's domain.

**Detection Patterns**:

**Python (FastAPI)**:
```python
# ❌ Open redirect vulnerable
@app.get("/redirect")
async def redirect_user(url: str):
    return RedirectResponse(url)  # attacker sends url=https://evil.com

# ✅ Safe — allowlist validation
ALLOWED_REDIRECT_HOSTS = {"app.example.com", "www.example.com"}

@app.get("/redirect")
async def redirect_user(url: str):
    parsed = urlparse(url)
    if parsed.hostname not in ALLOWED_REDIRECT_HOSTS:
        raise HTTPException(400, "Invalid redirect URL")
    return RedirectResponse(url)

# ✅ Safe — relative paths only (no external redirects)
@app.get("/redirect")
async def redirect_user(path: str):
    if path.startswith(('http://', 'https://', '//')):
        raise HTTPException(400, "External redirects not allowed")
    return RedirectResponse(f"/{path.lstrip('/')}")
```

**Java (Spring Boot)**:
```java
// ❌ Open redirect vulnerable
@GetMapping("/redirect")
public void redirect(@RequestParam String url, HttpServletResponse response) {
    response.sendRedirect(url);  // attacker sends url=https://evil.com
}

// ✅ Safe — allowlist validation
@GetMapping("/redirect")
public void redirect(@RequestParam String url, HttpServletResponse response) {
    URI uri = URI.create(url);
    if (!ALLOWED_HOSTS.contains(uri.getHost())) {
        throw new BadRequestException("Invalid redirect");
    }
    response.sendRedirect(url);
}
```

**Node.js**:
```javascript
// ❌ Open redirect vulnerable
app.get('/redirect', (req, res) => {
    res.redirect(req.query.url);
});

// ✅ Safe — relative paths only
app.get('/redirect', (req, res) => {
    const target = req.query.url;
    if (target.startsWith('http') || target.startsWith('//')) {
        return res.status(400).send('External redirects not allowed');
    }
    res.redirect('/' + target.replace(/^\/+/, ''));
});
```

**React**:
```jsx
// ❌ Open redirect via client-side navigation
window.location.href = params.get('returnUrl');  // attacker controls returnUrl

// ✅ Safe — validate before redirect
const returnUrl = params.get('returnUrl');
if (returnUrl && returnUrl.startsWith('/') && !returnUrl.startsWith('//')) {
    navigate(returnUrl);  // React Router — relative only
}
```

**Verification**:
- No redirect/forward operations use unvalidated user-supplied URLs
- Redirect targets are validated against an allowlist of permitted domains
- Or redirects are restricted to relative paths only (no external URLs)
- URL validation blocks protocol-relative URLs (`//evil.com`)

---

## Rule SECSCAN-21: Mass Assignment / Over-posting Detection

**Rule**: Application code MUST be scanned for patterns where request bodies are bound directly to database models without an explicit field allowlist. Mass assignment allows attackers to set fields they should not control.

**Detection Patterns**:

**Python (FastAPI)**:
```python
# ❌ Mass assignment — request body bound directly to ORM model
@app.post("/users")
async def create_user(request: Request):
    data = await request.json()
    user = User(**data)  # attacker can set is_admin=True, role="superuser"
    db.add(user)

# ✅ Safe — explicit DTO with allowed fields only
class CreateUserRequest(BaseModel):
    name: str
    email: str
    # is_admin NOT included — cannot be set via API

@app.post("/users")
async def create_user(payload: CreateUserRequest):
    user = User(name=payload.name, email=payload.email, is_admin=False)
    db.add(user)
```

**Java (Spring Boot)**:
```java
// ❌ Mass assignment — binding directly to entity
@PostMapping("/users")
public User createUser(@RequestBody User user) {
    return userRepository.save(user);  // attacker sets user.setAdmin(true)
}

// ✅ Safe — explicit DTO
@PostMapping("/users")
public User createUser(@RequestBody CreateUserDTO dto) {
    User user = new User();
    user.setName(dto.getName());
    user.setEmail(dto.getEmail());
    user.setAdmin(false);  // server-controlled
    return userRepository.save(user);
}
```

**Node.js**:
```javascript
// ❌ Mass assignment — spreading request body into model
app.post('/users', async (req, res) => {
    const user = await User.create(req.body);  // attacker sets role: "admin"
});

// ✅ Safe — pick only allowed fields
app.post('/users', async (req, res) => {
    const { name, email } = req.body;  // destructure only allowed fields
    const user = await User.create({ name, email, role: 'user' });
});
```

**.NET**:
```csharp
// ❌ Mass assignment — binding directly to entity
[HttpPost]
public IActionResult Create([FromBody] User user) {
    _context.Users.Add(user);  // attacker sets IsAdmin = true
}

// ✅ Safe — explicit DTO with [Bind] or separate class
[HttpPost]
public IActionResult Create([FromBody] CreateUserDto dto) {
    var user = new User { Name = dto.Name, Email = dto.Email, IsAdmin = false };
    _context.Users.Add(user);
}
```

**Verification**:
- No API endpoint binds request bodies directly to ORM/database entities
- Dedicated DTOs/request models exist for all create/update endpoints
- Sensitive fields (roles, permissions, prices, internal flags) are never settable from request data
- Server-controlled fields are explicitly set in application code

---

## Rule SECSCAN-22: Broken Authentication Pattern Detection

**Rule**: Application code MUST be scanned for authentication implementation patterns that weaken session security.

**Detection Patterns**:

**Session tokens in URLs**:
```python
# ❌ Session token in URL (leaks via Referer header, logs, browser history)
redirect(f"/dashboard?session_id={token}")
return f"<a href='/profile?auth={session_token}'>Profile</a>"

# ✅ Safe — tokens in cookies or Authorization header only
response.set_cookie("session_id", token, httponly=True, secure=True, samesite="strict")
```

**Missing session invalidation**:
```python
# ❌ Logout doesn't invalidate session server-side
@app.post("/logout")
async def logout():
    return {"message": "Logged out"}  # session still valid on server!

# ✅ Safe — invalidate session on logout
@app.post("/logout")
async def logout(session_id: str = Cookie()):
    await session_store.delete(session_id)  # server-side invalidation
    response = JSONResponse({"message": "Logged out"})
    response.delete_cookie("session_id")
    return response
```

**Session fixation (not regenerating after auth)**:
```java
// ❌ Session fixation — same session ID before and after auth
@PostMapping("/login")
public void login(HttpServletRequest request, @RequestBody Credentials creds) {
    if (authService.validate(creds)) {
        request.getSession().setAttribute("user", creds.getUsername());
        // Session ID not regenerated! Attacker who set it before auth can use it
    }
}

// ✅ Safe — regenerate session ID after authentication
@PostMapping("/login")
public void login(HttpServletRequest request, @RequestBody Credentials creds) {
    if (authService.validate(creds)) {
        request.getSession().invalidate();  // destroy old session
        HttpSession newSession = request.getSession(true);  // new ID
        newSession.setAttribute("user", creds.getUsername());
    }
}
```

**Verification**:
- No session tokens appear in URLs, query parameters, or HTML links
- Logout endpoints invalidate the session server-side (not just client-side cookie deletion)
- Session IDs are regenerated after successful authentication
- Session cookies use httpOnly, secure, and SameSite attributes
- No predictable session ID generation patterns

---

## Rule SECSCAN-23: Insecure Randomness Detection

**Rule**: Application code MUST be scanned for use of weak/predictable random number generators in security-sensitive operations. Weak RNGs produce predictable values that attackers can guess.

**Detection Patterns**:

**Python**:
```python
# ❌ Insecure — predictable random for security operations
import random
token = ''.join(random.choices(string.ascii_letters, k=32))  # predictable!
session_id = str(random.randint(0, 999999))
reset_code = random.randint(100000, 999999)

# ✅ Safe — cryptographic randomness
import secrets
token = secrets.token_urlsafe(32)
session_id = secrets.token_hex(16)
reset_code = secrets.randbelow(900000) + 100000
```

**Java**:
```java
// ❌ Insecure — predictable random
Random rand = new Random();
String token = String.valueOf(rand.nextInt());  // predictable seed
String sessionId = UUID.randomUUID().toString();  // UUID v4 uses SecureRandom — this is OK

// But: ❌ seeded Random for tokens
Random seeded = new Random(System.currentTimeMillis());  // predictable!

// ✅ Safe — cryptographic randomness
SecureRandom secureRand = new SecureRandom();
byte[] tokenBytes = new byte[32];
secureRand.nextBytes(tokenBytes);
String token = Base64.getUrlEncoder().encodeToString(tokenBytes);
```

**Node.js**:
```javascript
// ❌ Insecure — Math.random() is NOT cryptographic
const token = Math.random().toString(36).substring(2);
const resetCode = Math.floor(Math.random() * 900000) + 100000;

// ✅ Safe — crypto module
const crypto = require('crypto');
const token = crypto.randomBytes(32).toString('hex');
const resetCode = crypto.randomInt(100000, 999999);
```

**.NET**:
```csharp
// ❌ Insecure — System.Random is predictable
var rand = new Random();
var token = rand.Next().ToString();

// ✅ Safe — cryptographic randomness
using var rng = RandomNumberGenerator.Create();
var tokenBytes = new byte[32];
rng.GetBytes(tokenBytes);
var token = Convert.ToBase64String(tokenBytes);
```

**Security-sensitive operations requiring cryptographic RNG**:
- Session ID generation
- Password reset tokens
- CSRF tokens
- API keys / secrets
- OTP / verification codes
- Encryption key generation
- Nonce/IV generation

**Verification**:
- No `random.random()`, `Math.random()`, `new Random()`, or equivalent in security-sensitive code
- All token/key/secret generation uses cryptographic RNGs (`secrets`, `SecureRandom`, `crypto.randomBytes`, `RandomNumberGenerator`)
- Code review flags any non-cryptographic random usage near auth/token/session logic

---

## Security Scan Report Template

**Rule**: Security scan results MUST be documented using a standardized report format:

```markdown
# Security Scan Report

**Project**: [Project Name]
**Scan Date**: [ISO 8601 Date]
**Scanned By**: [Reviewer / Automated Tool]
**Status**: [PASS / FAIL / NEEDS REVIEW]

## Executive Summary
- Total Findings: X
- Critical: X | High: X | Medium: X | Low: X

## Findings by Severity

### Critical (Immediate action required)
| # | Category | Location | Issue | OWASP Ref |
|---|----------|----------|-------|-----------|
| 1 | [Category] | file:line | [Description] | A0X:2025 |

> **OWASP Ref**: cite the OWASP Top 10:2025 category (A01–A10). See the "OWASP Reference Mapping" appendix in `security-baseline.md` for the SECURITY-rule-to-category mapping.

### High / Medium / Low
[Same table format]

## Compliance Summary

| Category | Status | Issues |
|----------|--------|--------|
| XSS Prevention | ✅/⚠️/❌ | X |
| CSRF Protection | ✅/⚠️/❌ | X |
| File Upload Security | ✅/⚠️/❌ | X |
| Credentials/Empty Password | ✅/⚠️/❌ | X |
| Hidden Field Security | ✅/⚠️/❌ | X |
| HTML5 Validation Bypass | ✅/⚠️/❌ | X |
| Content Keyword Leaks | ✅/⚠️/❌ | X |
| Dockerfile Hardening | ✅/⚠️/❌ | X |
| SSRF Prevention | ✅/⚠️/❌ | X |
| PII/Privacy Violations | ✅/⚠️/❌ | X |
| System Information Leak | ✅/⚠️/❌ | X |
| Rate Limiting | ✅/⚠️/❌ | X |
| Security Headers/MIME | ✅/⚠️/❌ | X |
| SQL Injection | ✅/⚠️/❌ | X |
| OSS License Compliance | ✅/⚠️/❌ | X |
| Certificate Validation | ✅/⚠️/❌ | X |
| Dependency Vulnerabilities | ✅/⚠️/❌ | X |
| Insecure Deserialization | ✅/⚠️/❌ | X |
| Path Traversal | ✅/⚠️/❌ | X |
| Open Redirect | ✅/⚠️/❌ | X |
| Mass Assignment | ✅/⚠️/❌ | X |
| Broken Auth Patterns | ✅/⚠️/❌ | X |
| Insecure Randomness | ✅/⚠️/❌ | X |
| Authentication & Session | ✅/⚠️/❌ | X |

## Pre-Deployment Checklist
- [ ] All Critical findings resolved
- [ ] All High findings resolved or risk-accepted
- [ ] Security scan report stored in project documentation
- [ ] Security sign-off obtained
```

---

## Stage Applicability Matrix

| SECSCAN Rule | Requirements | App Design | Functional Design | NFR Design | Code Gen | Code Review |
|--------------|:---:|:---:|:---:|:---:|:---:|:---:|
| SECSCAN-01 (XSS) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-02 (CSRF) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| SECSCAN-03 (File Upload) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| SECSCAN-04 (Credentials) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-05 (Hidden Fields) | N/A | N/A | ✓ | N/A | ✓ | ✓ |
| SECSCAN-06 (Form Validation) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-07 (Keyword Scan) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-08 (Dockerfile) | N/A | N/A | N/A | ✓ | ✓ | ✓ |
| SECSCAN-09 (SSRF) | N/A | ✓ | N/A | N/A | ✓ | ✓ |
| SECSCAN-10 (PII/Privacy) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-11 (System Leak) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-12 (Rate Limiting) | N/A | ✓ | N/A | ✓ | ✓ | ✓ |
| SECSCAN-13 (MIME/Headers) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-14 (SQL Injection) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-15 (OSS License) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-16 (Cert Validation) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-17 (Dep Vulnerabilities) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-18 (Deserialization) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-19 (Path Traversal) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-20 (Open Redirect) | N/A | N/A | N/A | N/A | ✓ | ✓ |
| SECSCAN-21 (Mass Assignment) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| SECSCAN-22 (Broken Auth) | N/A | ✓ | N/A | N/A | ✓ | ✓ |
| SECSCAN-23 (Insecure Random) | N/A | N/A | N/A | N/A | ✓ | ✓ |
