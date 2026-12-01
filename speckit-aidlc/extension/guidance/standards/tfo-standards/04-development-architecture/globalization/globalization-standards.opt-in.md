# Globalization & Localization Standards — Opt-In

**Extension**: Multilingual / Globalization / Localization (i18n/L10n)

## Opt-In Prompt

Would you like to enable **Globalization & Localization** standards for this project?

This extension enforces internationalization (i18n) and localization (L10n) rules covering:
- Externalized string management (no hardcoded user-facing text in code)
- Locale-aware date, time, number, and currency formatting
- Unicode and character encoding standards (UTF-8 everywhere)
- Right-to-left (RTL) layout support
- Pluralization and gender-aware translations
- Language detection and fallback chains
- Translation workflow and file structure governance
- Locale-aware database design (collation, timezone storage)
- API internationalization (Accept-Language, Content-Language headers)
- LLM/AI multilingual response governance
- Accessibility in multilingual context (lang attributes, screen reader support)
- Testing standards for multilingual applications
- Static data localization (UI labels, fixed content delivery, caching, versioning)
- Master data localization (dropdowns/reference data with dual-value pattern: locale-independent code + localized display)
- Dynamic content localization (AI/LLM responses, computed messages, notifications, workflow status, staleness rules)

**Enable if**: Your project serves users in multiple languages, regions, or locales — or plans to in the future.

**Skip if**: Your project is English-only with no plans for multilingual support.

---

**Options**:
- **A)** Yes — Enable Globalization & Localization standards
- **B)** No — Skip this extension

