---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "globalization-standards", "opt_in": "tfo-standards/04-development-architecture/globalization/globalization-standards.opt-in.md", "phases": ["inception", "plan"], "triggers": ["localization, internationalization, or locale-sensitive data"]}}
---
# Globalization & Localization Standards

## Overview

Rules governing internationalization (i18n), localization (L10n), and globalization (g11n) for applications that serve users across multiple languages, regions, and locales. These standards ensure applications are built "world-ready" from the start — making localization a configuration change rather than a rewrite.

**Enforcement**: Applied during Application Design, Functional Design, NFR Design, Code Generation, and Code Review stages when the application serves multilingual or multi-regional users.

---


## Rule G11N-01: Externalized String Management

**Rule**: All user-facing text MUST be externalized into resource files — NEVER hardcoded in source code. This includes UI labels, error messages, notifications, email templates, and AI/LLM system prompts.

**Requirements**:
- All user-visible strings stored in locale-specific resource files (JSON, YAML, or `.po`/`.mo` files)
- Resource file structure: one file per locale (e.g., `messages.en.json`, `messages.fr.json`, `messages.ar.json`)
- String keys use dot-notation namespacing: `{module}.{context}.{descriptor}` (e.g., `leave.approval.success_message`)
- No string concatenation for building user-facing messages — use parameterized templates with named placeholders
- Default locale (fallback) MUST be defined — typically `en-US`

**Resource File Structure**:
```
locales/
├── en-US/
│   ├── messages.json       # General UI strings
│   ├── errors.json         # Error messages
│   ├── notifications.json  # Email/push notification templates
│   └── prompts.json        # LLM system prompts (per locale)
├── fr-FR/
│   ├── messages.json
│   ├── errors.json
│   ├── notifications.json
│   └── prompts.json
├── ar-SA/
│   └── ...
└── _metadata.json          # Supported locales, completion status, last updated
```

**Anti-patterns (REJECT)**:
```python
# ❌ Hardcoded string
return {"message": "Your leave request has been approved"}

# ❌ String concatenation for messages
message = "Hello " + user_name + ", your request #" + str(request_id) + " is approved"

# ✅ Externalized with parameters
return {"message": t("leave.approval.success", name=user_name, request_id=request_id)}
```

**Verification**:
- No user-facing strings hardcoded in source code (controllers, services, templates)
- Resource files exist for the default locale with complete coverage
- String keys follow consistent namespacing convention
- Parameterized templates use named placeholders (not positional)
- LLM prompts are locale-aware (prompt templates externalized per language)

---

## Rule G11N-02: Locale-Aware Date, Time, and Number Formatting

**Rule**: All date, time, number, and currency values MUST be formatted according to the user's locale. Internal storage MUST use locale-independent formats (ISO 8601, decimal).

**Storage (Internal/API)**:
| Data Type | Storage Format | Example |
|-----------|---------------|---------|
| Date/Time | ISO 8601 UTC | `2026-01-15T10:30:00Z` |
| Numbers | Decimal (no locale formatting) | `1234567.89` |
| Currency | Amount + ISO 4217 code (separate fields) | `amount: 1234.56, currency: "USD"` |
| Timezone | IANA timezone identifier | `America/New_York` |

**Display (User-Facing)**:
| Data Type | en-US | de-DE | ar-SA |
|-----------|-------|-------|-------|
| Date | 01/15/2026 | 15.01.2026 | ١٥/٠١/٢٠٢٦ |
| Time | 10:30 AM | 10:30 | ١٠:٣٠ ص |
| Number | 1,234,567.89 | 1.234.567,89 | ١٬٢٣٤٬٥٦٧٫٨٩ |
| Currency | $1,234.56 | 1.234,56 € | ١٬٢٣٤٫٥٦ ر.س |

**Rules**:
- Store ALL dates/times in UTC internally — convert to user's timezone at display layer
- NEVER format dates/numbers in backend business logic — formatting is a presentation concern
- Use locale-aware formatting libraries (Python: `babel`, JS: `Intl`, Angular: `DatePipe` with locale)
- Currency amounts MUST store amount and currency code separately (never `"$1,234"` as a string)
- Week start day varies by locale (Sunday in US, Monday in Europe, Saturday in Middle East) — honor locale

**Verification**:
- All date/time stored in ISO 8601 UTC format in database and API responses
- No locale-specific date/number formatting in backend code
- Frontend uses locale-aware formatters (not manual string formatting)
- Currency stored as numeric amount + ISO 4217 code (not pre-formatted string)
- Timezone conversion happens at display layer (not storage)

---

## Rule G11N-03: Unicode and Character Encoding

**Rule**: The entire application stack MUST support Unicode (UTF-8) end-to-end. No component may assume ASCII-only input.

**Requirements**:
- **Database**: UTF-8 encoding on all text columns (PostgreSQL: `ENCODING 'UTF8'`, collation `en_US.utf8` or `C.UTF-8`)
- **API**: All HTTP responses include `Content-Type: application/json; charset=utf-8`
- **Source code**: All source files saved as UTF-8 (no BOM)
- **Input validation**: Accept Unicode characters in names, addresses, descriptions (not just `[a-zA-Z]`)
- **String operations**: Use Unicode-aware string functions (length, comparison, case conversion)
- **Search**: Use locale-aware collation for sorting and searching (case-insensitive, accent-insensitive where appropriate)

**Anti-patterns (REJECT)**:
```python
# ❌ ASCII-only name validation
if not re.match(r'^[a-zA-Z\s]+$', name):
    raise ValueError("Invalid name")

# ✅ Unicode-aware validation
if not name.strip() or len(name) > 200:
    raise ValueError("Name must be 1-200 characters")
# Allow: José, François, محمد, 田中太郎, Müller
```

**Verification**:
- Database uses UTF-8 encoding
- No ASCII-only regex for user input validation (names, addresses, descriptions)
- API responses specify UTF-8 charset
- String length checks use character count (not byte count)
- Search and sort use locale-appropriate collation

---

## Rule G11N-04: Right-to-Left (RTL) Layout Support

**Rule**: Applications supporting RTL languages (Arabic, Hebrew, Farsi, Urdu) MUST implement bidirectional text rendering and mirrored layouts.

**Requirements**:
- HTML `dir` attribute set dynamically based on locale (`dir="rtl"` for Arabic/Hebrew)
- CSS uses logical properties (`margin-inline-start` instead of `margin-left`)
- Icons with directional meaning are mirrored (arrows, navigation indicators)
- Form layouts adapt to text direction (labels, input alignment)
- Mixed content (LTR text within RTL context) uses Unicode bidi control characters or `dir="auto"`

**CSS Logical Properties** (MANDATORY for RTL support):
```css
/* ❌ Physical properties — break in RTL */
.container { margin-left: 16px; padding-right: 8px; text-align: left; }

/* ✅ Logical properties — adapt automatically */
.container { margin-inline-start: 1rem; padding-inline-end: 0.5rem; text-align: start; }
```

**Verification**:
- `dir` attribute is set on `<html>` or container elements based on locale
- CSS uses logical properties (inline-start/end, block-start/end) — not physical (left/right)
- Directional icons are mirrored for RTL locales
- Mixed-direction content renders correctly (e.g., English product names in Arabic text)
- If RTL locales are not supported, this rule is N/A with documented rationale

---

## Rule G11N-05: Pluralization and Gender-Aware Translations

**Rule**: Translations MUST handle pluralization rules and gender agreement correctly per locale. Simple singular/plural (`count == 1`) is insufficient for many languages.

**Pluralization Categories** (per CLDR):
| Language | Categories | Example |
|----------|-----------|---------|
| English | one, other | 1 item, 2 items |
| Arabic | zero, one, two, few, many, other | 0 عناصر, 1 عنصر, 2 عنصران, 3 عناصر, 11 عنصرًا, 100 عنصر |
| Polish | one, few, many, other | 1 element, 2 elementy, 5 elementów, 22 elementy |
| Japanese | other (no plural) | 1個, 2個, 100個 |

**Implementation**:
```python
# ❌ Broken pluralization (fails for Arabic, Polish, etc.)
message = f"{count} item{'s' if count != 1 else ''}"

# ✅ Correct — use ICU MessageFormat or equivalent
from babel.numbers import format_compact_decimal
from babel.messages import Catalog

# Message format: "{count, plural, one {# item} other {# items}}"
message = t("items.count", count=count)  # Library handles CLDR plural rules
```

**Gender Agreement** (where applicable):
```json
// messages.fr.json
{
  "user.welcome": "{gender, select, male {Bienvenu} female {Bienvenue} other {Bienvenu(e)}} {name}"
}
```

**Verification**:
- Pluralization uses CLDR plural rules (not simple singular/plural logic)
- ICU MessageFormat or equivalent library handles plural categories
- Languages with complex plural rules (Arabic, Polish, Russian) are tested
- Gender-aware messages use select/choice patterns where grammatically required

---

## Rule G11N-06: Language Detection and Fallback Chain

**Rule**: The application MUST detect the user's preferred language and implement a graceful fallback chain when translations are incomplete.

**Detection Priority** (highest to lowest):
1. User's explicit language preference (stored in profile/settings)
2. `Accept-Language` HTTP header (browser/client preference)
3. Tenant/organization default language
4. Application default language (e.g., `en-US`)

**Fallback Chain**:
```
Requested: fr-CA (French Canadian)
Fallback 1: fr-FR (French France) — same language, different region
Fallback 2: fr (French generic)
Fallback 3: en-US (application default)
```

**Rules**:
- Fallback MUST be automatic and silent (user doesn't see error for missing translation)
- Missing translations fall back to the next locale in the chain (not blank/empty)
- Log missing translations at DEBUG level for translation coverage tracking
- Never display raw translation keys to users (always have a fallback value)
- Locale negotiation follows BCP 47 (e.g., `en-US`, `fr-CA`, `ar-SA`)

**Verification**:
- Language detection follows the priority chain (profile → header → tenant → default)
- Fallback produces a user-visible string (never blank or raw key)
- Missing translations are logged for coverage tracking
- BCP 47 locale codes are used consistently
- Unsupported locales gracefully fall back (not error)

---

## Rule G11N-07: Translation Workflow and File Governance

**Rule**: Translation files MUST be governed with clear ownership, completeness tracking, and change management.

**Requirements**:
- Translation files are version-controlled alongside source code
- A metadata file tracks: supported locales, completion percentage per locale, last updated date
- New strings added to default locale MUST be flagged for translation (tracked in backlog or CI)
- Translation changes follow the same PR/review process as code changes
- Machine-translated content MUST be reviewed by a human translator before production use
- Context comments MUST be provided for translators (max string length, where it appears, tone)

**Metadata File** (`locales/_metadata.json`):
```json
{
  "defaultLocale": "en-US",
  "supportedLocales": ["en-US", "fr-FR", "ar-SA", "de-DE", "es-ES"],
  "localeStatus": {
    "en-US": { "completion": 100, "lastUpdated": "2026-06-01" },
    "fr-FR": { "completion": 95, "lastUpdated": "2026-05-28" },
    "ar-SA": { "completion": 80, "lastUpdated": "2026-05-15" },
    "de-DE": { "completion": 90, "lastUpdated": "2026-05-20" },
    "es-ES": { "completion": 85, "lastUpdated": "2026-05-22" }
  },
  "minimumCompletionForRelease": 90
}
```

**Verification**:
- Translation files are committed to version control
- Metadata file tracks supported locales and completion percentages
- No locale below minimum completion threshold is deployed to production
- New untranslated strings are tracked (CI warning or backlog ticket)
- Context/comments are provided for translator reference

---

## Rule G11N-08: Locale-Aware Database Design

**Rule**: Database schema MUST support multilingual content storage and locale-aware querying.

**Patterns for Multilingual Data**:

**Pattern A — Separate Translation Table** (recommended for many locales):
```sql
-- Base table (locale-independent data)
CREATE TABLE products (
    id UUID PRIMARY KEY,
    sku VARCHAR(50) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Translation table (locale-specific data)
CREATE TABLE product_translations (
    product_id UUID REFERENCES products(id),
    locale VARCHAR(10) NOT NULL,  -- BCP 47: 'en-US', 'fr-FR'
    name VARCHAR(200) NOT NULL,
    description TEXT,
    PRIMARY KEY (product_id, locale)
);
```

**Pattern B — JSONB Column** (simpler for few translatable fields):
```sql
CREATE TABLE categories (
    id UUID PRIMARY KEY,
    name JSONB NOT NULL,  -- {"en-US": "Electronics", "fr-FR": "Électronique"}
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Database Rules**:
- All timestamps stored as `TIMESTAMPTZ` (timestamp with timezone) — never `TIMESTAMP` without timezone
- Text columns use `VARCHAR` or `TEXT` (UTF-8 capable) — never `CHAR` with fixed width for multilingual content
- Collation configured per-column or per-database for locale-aware sorting
- Locale codes stored as BCP 47 strings (`en-US`, not `english` or `1`)

**Verification**:
- Multilingual content uses a defined pattern (translation table or JSONB)
- All timestamps use timezone-aware types
- No fixed-width CHAR columns for translatable text
- Locale-aware collation is configured for text search/sort
- Locale identifiers follow BCP 47 format

---

## Rule G11N-09: API Internationalization

**Rule**: APIs MUST support locale negotiation and return locale-appropriate responses.

**Request Headers**:
- Clients send `Accept-Language` header with preferred locale(s)
- API respects `Accept-Language` for: error messages, validation messages, enum display values
- If locale is not supported, fall back gracefully (per G11N-06)

**Response Headers**:
- API returns `Content-Language` header indicating the locale of the response content
- Pagination, sorting, and filtering honor locale-appropriate collation

**API Design**:
```python
# FastAPI locale detection
from fastapi import Request, Depends

def get_locale(request: Request) -> str:
    """Extract locale from Accept-Language header with fallback."""
    accept_lang = request.headers.get("accept-language", "en-US")
    # Parse and match against supported locales
    return negotiate_locale(accept_lang, SUPPORTED_LOCALES, default="en-US")

@app.get("/api/v1/policies")
async def list_policies(locale: str = Depends(get_locale)):
    policies = await policy_service.list(locale=locale)
    return {"data": policies, "locale": locale}
```

**Error Response Localization**:
```json
// Accept-Language: fr-FR
{
  "type": "https://errors.example.com/validation",
  "title": "Échec de la validation",
  "status": 400,
  "errors": {
    "email": ["L'adresse e-mail est requise"],
    "startDate": ["La date de début doit être dans le futur"]
  }
}
```

**Verification**:
- API reads `Accept-Language` header for locale detection
- API returns `Content-Language` header in responses
- Error messages and validation messages are locale-aware
- Unsupported locales fall back gracefully (not 400 error)
- Locale parameter is available via dependency injection throughout the request lifecycle

---

## Rule G11N-10: LLM/AI Multilingual Response Governance

**Rule**: AI/LLM systems MUST respond in the user's language and maintain consistent tone/terminology across locales.

**Requirements**:
- LLM system prompts MUST be locale-specific (stored in `locales/{locale}/prompts.json`)
- Agent responses MUST match the language of the user's most recent message
- If the user switches language mid-conversation, the agent MUST follow (language detection per message)
- Domain terminology (HR terms, policy names, workflow labels) MUST use locale-appropriate terms from a controlled glossary
- LLM output MUST NOT mix languages within a single response (unless quoting a proper noun)
- Fallback: if LLM cannot generate in the requested language, respond in the default locale with a disclosure (e.g., "I'm responding in English as [language] is not yet fully supported")

**Glossary Management**:
```json
// locales/glossary.json
{
  "leave_balance": {
    "en-US": "leave balance",
    "fr-FR": "solde de congés",
    "ar-SA": "رصيد الإجازات",
    "de-DE": "Urlaubsguthaben"
  },
  "marital_status": {
    "en-US": "marital status",
    "fr-FR": "état civil",
    "ar-SA": "الحالة الاجتماعية",
    "de-DE": "Familienstand"
  }
}
```

**Verification**:
- LLM prompts are externalized per locale (not English-only)
- Agent responses match the user's language
- Language switching mid-conversation is handled correctly
- Domain glossary exists with consistent terminology per locale
- No mixed-language responses (single language per response)
- Fallback disclosure is provided when a language is unsupported

---

## Rule G11N-11: Accessibility in Multilingual Context

**Rule**: Multilingual applications MUST maintain accessibility compliance (WCAG 2.1 AA) across all supported locales.

**Requirements**:
- `lang` attribute set on `<html>` element matching the current locale
- Language changes within a page use `lang` attribute on the specific element (e.g., `<span lang="fr">Bonjour</span>` within an English page)
- Screen readers use the `lang` attribute to switch pronunciation — it MUST be accurate
- Form labels and ARIA descriptions are localized (not English-only)
- Error messages announced by screen readers are in the user's language
- RTL layouts maintain keyboard navigation order (logical, not visual)
- Focus management works correctly in both LTR and RTL modes

**Verification**:
- `<html lang="...">` matches the active locale
- Inline language changes use per-element `lang` attribute
- Form labels and ARIA attributes are localized
- Keyboard navigation works in both LTR and RTL
- Screen reader testing covers at least 2 locales (one LTR, one RTL if supported)

---

## Rule G11N-12: Multilingual Testing Standards

**Rule**: Applications with multilingual support MUST include locale-specific test scenarios.

**Required Test Categories**:
- **String expansion testing**: Verify UI handles longer translations (German/French are 30-40% longer than English). No text overflow, truncation, or layout break.
- **RTL layout testing**: If RTL locales supported, test full UI flow in RTL mode
- **Character rendering**: Verify correct display of: CJK characters, Arabic script, Devanagari, diacritics (é, ü, ñ), emoji
- **Date/number formatting**: Verify locale-appropriate formatting for each supported locale
- **Fallback testing**: Verify missing translations fall back gracefully (not blank, not raw keys)
- **Pseudo-localization**: Use pseudo-locale (e.g., `en-XA`) during development to catch hardcoded strings — characters replaced with accented equivalents: `[Ŧĥîś ïś â ţéšţ]`
- **Input testing**: Verify user input accepts: Arabic names, CJK characters, diacritics, emoji in name/description fields

**Pseudo-Localization Example**:
```
Original (en-US): "Your leave request has been approved"
Pseudo (en-XA):   "[Ýöûŗ ľéàvé ŗéqûéšţ ĥàš ƀééñ àppŗövéð !!! !!!]"
```
If you see English text without accents in pseudo-locale → it's hardcoded and needs extraction.

**Verification**:
- String expansion tests verify no UI overflow for longest supported locale
- RTL tests cover navigation, forms, and data display (if RTL supported)
- Fallback tests verify no blank or raw key shown to users
- Pseudo-localization is used during development to catch hardcoded strings
- Character rendering tests cover non-Latin scripts
- Input validation accepts Unicode names and content

---

## Rule G11N-13: Static Data Localization (UI Labels and Fixed Content)

**Rule**: All static user-facing content (UI labels, button text, form headers, tooltips, placeholders, help text, navigation items) MUST be managed through the externalized string system (G11N-01) with additional governance for deployment, versioning, and delivery.

**Static Data Classification**:
| Content Type | Examples | Update Frequency | Delivery Mechanism |
|---|---|---|---|
| UI Labels | "Submit", "Cancel", "Dashboard", "Settings" | Rarely (per release) | Bundled in app build or lazy-loaded JSON |
| Form Elements | Field labels, placeholders, validation messages | Per feature release | Bundled with component |
| Help Text / Tooltips | Contextual guidance, field descriptions | Monthly | Lazy-loaded, cacheable |
| Legal / Compliance Text | Terms of service, privacy notices, disclaimers | Quarterly or on legal change | Separate resource, versioned |
| Email / Notification Templates | Subject lines, body text, CTA buttons | Per campaign or feature | Template service, not bundled |

**Delivery and Caching**:
- Static label bundles MUST be cacheable with long TTL (minimum 24 hours for production)
- Cache-busting MUST use content hash in filename or ETags (not timestamp-based)
- Label bundle updates MUST be deployable WITHOUT full application redeployment (decoupled from code release)
- CDN delivery SHOULD be used for static label bundles in multi-region deployments
- Bundle size optimization: split by module/route (lazy-load labels per feature, not one giant file)

**Versioning**:
- Label bundles MUST be versioned (semantic or content-hash)
- Clients MUST check for updated bundles on app initialization (background refresh, not blocking)
- Breaking label changes (key renamed/removed) follow API deprecation rules — old keys maintained for 1 release cycle

```python
# ✅ Static label delivery pattern (FastAPI)
@app.get("/api/v1/labels/{locale}/{module}")
async def get_labels(locale: str, module: str):
    """Serve locale-specific labels for a UI module. Cacheable."""
    labels = await label_service.get_bundle(locale=locale, module=module)
    return JSONResponse(
        content=labels,
        headers={
            "Cache-Control": "public, max-age=86400",  # 24hr cache
            "ETag": labels["_hash"],
        }
    )
```

**Verification**:
- All UI labels are served from externalized resources (not hardcoded in templates)
- Label bundles are cacheable (Cache-Control or ETag headers present)
- Labels can be updated without full app redeployment
- Bundle is split by module (not a single monolithic file)
- Breaking label changes maintain backward compatibility for 1 release cycle

---

## Rule G11N-14: Master Data Localization (Dropdowns and Reference Data)

**Rule**: All master/reference data that appears in dropdowns, selection lists, or categorization UIs MUST support multilingual display values while maintaining a locale-independent internal code for storage and API communication.

**Master Data Structure** (Dual-Value Pattern):
```
┌─────────────────────────────────────────────────────────────┐
│  MASTER DATA: Locale-Independent Code + Locale Display Value │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Storage/API:  code = "FULL_TIME"  (never changes)          │
│  Display:      en-US = "Full-Time"                          │
│                fr-FR = "Temps plein"                         │
│                ar-SA = "دوام كامل"                           │
│                de-DE = "Vollzeit"                            │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Rules**:
- Master data MUST separate **internal code** (locale-independent, used in storage/API) from **display value** (localized, used in UI)
- Internal codes MUST be stable, uppercase, snake_case identifiers (e.g., `FULL_TIME`, `MATERNITY_LEAVE`, `PENDING_APPROVAL`)
- Display values MUST be stored in locale-specific translation resources — NOT hardcoded in frontend code
- APIs MUST return both `code` and `displayValue` (in requested locale) for all master data
- Dropdowns MUST submit the **code** (not the display text) — storage is always locale-independent
- Adding a new master data value MUST NOT require code deployment — configuration/database change only

**Database Pattern**:
```sql
-- Master data table (locale-independent)
CREATE TABLE ref_employee_types (
    code VARCHAR(50) PRIMARY KEY,     -- 'FULL_TIME', 'PART_TIME', 'CONTRACT'
    sort_order INT NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Master data translations
CREATE TABLE ref_employee_types_i18n (
    code VARCHAR(50) REFERENCES ref_employee_types(code),
    locale VARCHAR(10) NOT NULL,       -- 'en-US', 'fr-FR'
    display_value VARCHAR(200) NOT NULL,
    description TEXT,
    PRIMARY KEY (code, locale)
);
```

**API Pattern**:
```python
# ✅ Master data API endpoint
@app.get("/api/v1/reference/{type}")
async def get_reference_data(
    type: str,       # e.g., "employee-types", "leave-types", "departments"
    locale: str = Depends(get_locale),
):
    """Return master data with localized display values. Cacheable."""
    items = await reference_service.get_all(type=type, locale=locale)
    return {
        "type": type,
        "locale": locale,
        "items": [
            {"code": item.code, "displayValue": item.display_value, "sortOrder": item.sort_order}
            for item in items
        ]
    }
```

**Caching Strategy**:
- Master data API responses MUST be cached (TTL: 1 hour for standard reference data)
- Cache invalidation MUST be triggered when admin adds/modifies master data values
- Frontend SHOULD cache dropdown values locally (session-level) and refresh on navigation or after TTL
- Different master data types MAY have different TTLs based on change frequency:
  | Data Type | Cache TTL | Invalidation Trigger |
  |---|---|---|
  | Countries, currencies | 24 hours | Admin update |
  | Employee types, leave types | 1 hour | Admin update |
  | Departments, teams | 30 minutes | Org change event |
  | Status codes (workflow) | 1 hour | Configuration change |

**Verification**:
- All dropdown/reference data uses dual-value pattern (code + localized display)
- Internal codes are locale-independent (not translated text stored in DB)
- APIs return both `code` and `displayValue` for master data
- Form submissions send `code` (never display text)
- Adding new master data values requires no code deployment
- Master data APIs are cacheable with defined TTL
- Cache invalidation is triggered on admin changes
- Fallback: if locale translation is missing, display default locale value (not blank)

---

## Rule G11N-15: Dynamic Content Localization (Runtime-Generated Content)

**Rule**: All dynamically generated content (AI/LLM responses, computed messages, personalized notifications, workflow-generated communications) MUST be delivered in the user's locale with proper classification, caching, and quality controls.

**Dynamic Content Classification**:
| Content Type | Source | Locale Strategy | Caching | Example |
|---|---|---|---|---|
| AI/Agent Responses | LLM generation | Generate in user's locale (per G11N-10) | Per-request (no cache) | "Your leave balance is 12 days" |
| Computed Messages | Template + data | Template localized, data formatted per locale | Template cached, data fresh | "Request #12345 approved on 15/01/2026" |
| Personalized Notifications | Template + user context | Template localized, user data inserted | Template cached | "Hi {name}, your {type} is ready" |
| Workflow Status Messages | State machine output | Mapped to locale-specific status labels | Status labels cached | "Pending Manager Approval" |
| Error Messages (dynamic) | Validation + business rules | Error templates localized with field data | Template cached | "{field} must be between {min} and {max}" |
| Reports / Summaries | Aggregation + LLM | Generated in user's locale | TTL-based (5-30 min) | AI-generated weekly summary |

**Rules for Each Type**:

**AI/Agent Responses**:
- Generated fresh per request in user's locale (per G11N-10)
- MUST NOT be cached across users (personalized content)
- MUST NOT mix languages within a single response
- Domain terminology MUST use glossary terms (per G11N-10)

**Computed Messages (Template-Based)**:
- Templates are localized strings with named placeholders (per G11N-01)
- Data values (dates, numbers, currencies) formatted per locale at render time (per G11N-02)
- Template rendering MUST be server-side for backend notifications / client-side for UI
- NEVER concatenate localized fragments — use complete templates

```python
# ❌ WRONG — string concatenation breaks in RTL and reordering languages
message = t("request") + " #" + str(request_id) + " " + t("approved_on") + " " + format_date(date)

# ✅ CORRECT — complete template with named placeholders
message = t("request.approved", request_id=request_id, date=format_date(date, locale))
# Template: "Request #{request_id} approved on {date}" (en-US)
# Template: "تمت الموافقة على الطلب #{request_id} بتاريخ {date}" (ar-SA)
```

**Workflow Status Messages**:
- Workflow states stored as locale-independent codes (e.g., `PENDING_APPROVAL`, `COMPLETED`)
- Display mapping stored in master data translations (per G11N-14)
- Status labels are cacheable (same as master data TTL)
- Status transitions that generate notifications MUST use locale-aware notification templates

**Personalized Notifications** (Email, Push, SMS):
- Notification templates stored per locale in resource files
- User's locale preference determines which template to use
- Fallback to tenant default locale if user's locale template is missing
- Template variables populated at send-time with locale-formatted values
- Preview/test mode MUST render in all supported locales for QA

```python
# ✅ Notification rendering
async def send_notification(user_id: str, template_key: str, data: dict):
    user = await user_service.get(user_id)
    locale = user.locale_preference or tenant_default_locale

    template = await template_service.get(template_key, locale=locale)
    
    # Format data values per locale
    formatted_data = {
        "name": user.display_name,
        "date": format_date(data["date"], locale=locale),
        "amount": format_currency(data["amount"], data["currency"], locale=locale),
    }
    
    rendered = template.render(**formatted_data)
    await notification_sender.send(user_id, rendered)
```

**Dynamic Content Staleness Rules**:
| Content Type | Max Staleness | Refresh Strategy |
|---|---|---|
| AI responses | 0 (always fresh) | Generate per request |
| Computed dashboards | 5 minutes | Background refresh + serve stale |
| Notification templates | 1 hour (TTL) | Cache with invalidation on update |
| Workflow status labels | 1 hour (TTL) | Same as master data |
| Reports/summaries | 30 minutes | Regenerate on demand or TTL |
| Error message templates | 24 hours | Bundled with label deployment |

**Verification**:
- AI responses are generated in user's locale (never cached cross-user)
- Computed messages use complete localized templates (no string concatenation)
- Workflow status codes map to localized display values via master data
- Notification templates exist per supported locale
- Dynamic content freshness follows defined staleness rules
- Data values within dynamic content are formatted per user's locale
- Fallback chain applies when locale-specific template is missing
- No mixed-language content in dynamically generated messages

---

## Stage Applicability Matrix

| G11N Rule | Requirements | App Design | Functional Design | NFR Design | Code Gen | Code Review |
|-----------|:---:|:---:|:---:|:---:|:---:|:---:|
| G11N-01 (Externalized Strings) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| G11N-02 (Date/Number Formatting) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| G11N-03 (Unicode/UTF-8) | N/A | ✓ | N/A | N/A | ✓ | ✓ |
| G11N-04 (RTL Support) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| G11N-05 (Pluralization/Gender) | N/A | N/A | ✓ | N/A | ✓ | ✓ |
| G11N-06 (Language Detection/Fallback) | ✓ | ✓ | N/A | N/A | ✓ | ✓ |
| G11N-07 (Translation Workflow) | N/A | ✓ | N/A | N/A | ✓ | ✓ |
| G11N-08 (Database Design) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| G11N-09 (API Internationalization) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| G11N-10 (LLM Multilingual) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| G11N-11 (Accessibility + i18n) | N/A | N/A | N/A | ✓ | ✓ | ✓ |
| G11N-12 (Multilingual Testing) | N/A | N/A | N/A | ✓ | N/A | ✓ |
| G11N-13 (Static Data Localization) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| G11N-14 (Master Data Localization) | N/A | ✓ | ✓ | N/A | ✓ | ✓ |
| G11N-15 (Dynamic Content Localization) | N/A | ✓ | ✓ | ✓ | ✓ | ✓ |


## Actual implementations may use any approved i18n libraries in tech stack as defined in `approved-tech-stack.md`.