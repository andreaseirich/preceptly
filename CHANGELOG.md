# Changelog – Preceptly

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Sicherheit (2026-12-12) — Django 6.1.4
- `pip-audit` meldete sieben Sicherheitslücken in Django 6.1.3 (u. a. CVE-2026-132092), behoben in 6.1.4. Die CI schlug deshalb fehl und Railway hielt das Deployment zurück.

### Fix (2026-12-12) — Link zur eingestellten EU-Streitbeilegungsplattform entfernt
- Impressum (eigener Abschnitt) und AGB § 9 (deutsch und englisch) verlinkten noch auf die Plattform der EU zur Online-Streitbeilegung, die am 20.07.2025 eingestellt wurde. Der Hinweis zur Verbraucherschlichtung in den AGB bleibt unverändert.

### Datenschutz (2026-12-02) — Weniger personenbezogene Angaben an das Sprachmodell
- Maskierung erweitert (Genitiv, Namen anderer Schüler, gespeicherte Schule und Kontaktwerte, beschriftete Zeilen, Geburtsdaten, Anschriften, Fach und Klassenstufe). Datum, Status und frühere Stunden werden nicht mehr gesendet. Eigene Hinweise und PDFs verlangen eine serverseitig geprüfte Bestätigung. Keine Anonymisierung.

### Fix (2026-12-02) — Aussagen zur KI-Stundenplanung berichtigt
- „KI ohne personenbezogene Daten“ traf nicht zu. Neue Texte auf Startseite, FAQ, README, SECURITY.md und PRD.md, Warnhinweise an den Eingabefeldern, neue Seite `/ai-data/` (Deutsch und Englisch). Datenschutzerklärung und AVV unverändert.

### Fix (2026-12-01) — PDF im Whiteboard blieb auf älteren Geräten leer
- Die Standardfassung von pdf.js 6.3.289 braucht sehr neue Browser-Funktionen (`Map.getOrInsertComputed` u. a.). Auf Safari 18.7 (Gerät eines Elternteils) kam das PDF an, wurde aber nicht gezeichnet. Preceptly liefert jetzt die `legacy`-Fassung derselben Version aus (`pdfjs-dist@6.3.289`, `legacy/build/`), die diese Funktionen selbst mitbringt. Die Dateien sind etwa 112 KB größer.

### Fix (2026-11-28) — Erster Demo-Login des Tages blieb nicht angemeldet
- Die tägliche Auffrischung setzte das Demo-Passwort jedes Mal neu, und damit verwarf Django alle Sitzungen der Demo-Konten. Das Passwort wird jetzt nur noch gesetzt, wenn es nicht (mehr) stimmt. Einzelheiten: `docs/features/feat-demo-daten-verschieben.md`.

### Fix (2026-11-24) — Zweites Kind am selben Eltern-Konto
- Wird für ein weiteres Kind dieselbe E-Mail-Adresse eingeladen oder die Familie von Hand verknüpft, ist das Kind sofort im Portal sichtbar, wenn das Konto schon aktiviert ist. Die Eltern bekommen eine Info-Mail ohne Aktivierungslink (kein zweites Passwort, das das erste überschreibt). Ist das Konto noch nicht aktiviert, werden die übrigen Kinder bei der Aktivierung mit freigeschaltet. Vorher blieb die Verknüpfung inaktiv: keine Mail, das Kind unsichtbar (Familie Charlier).

### Fix (2026-11-24) — Anmelde-Hinweise für Eltern und Schüler
- Einladungs-Mail und Aktivierungsseite nennen die Adresse des Portals (`/portal/login/`) und sagen, dass man sich dort mit der E-Mail-Adresse anmeldet, nicht in der Tutor-Anmeldung. Die Tutor-Anmeldung zeigt oben einen Portal-Hinweis, die Fehlermeldung verweist aufs Portal.

### Feature (2026-11-24) — Bewertungen von Eltern und Schülern (nicht veröffentlicht)
- Eltern, und volljährige Schüler, können im Portal die Terminbuchung bewerten (Sterne, Kommentar, Anzeigename, Pflicht-Einwilligung, jederzeit zurückziehbar). Nach Freigabe in der bestehenden Moderation erscheinen sie im Abschnitt „Stimmen von Eltern und Schülern“ der Startseite; die Tutor-Zahlen bleiben unberührt. Migration `0037` (drei neue Felder). Einzelheiten: `docs/features/feat-portal-bewertungen.md`.
- Datenschutzerklärung: neuer Abschnitt „Bewertungen von Eltern und Schülern“ (Entwurf, Preceptly als Verantwortlicher, Einwilligung, Widerruf); Aktualisierungsdatum 24.11.2026.

### Design (2026-11-22) — Designsystem „Kladde“ veröffentlicht
- Neue Oberfläche für Tutor-App, Portal und öffentliche Seiten (Tokens, Schriften, Icons; hell, dunkel und „Gerät dunkel“), „du“ im Portal, Free-Tarif als weiche Hinweise auf Schülerverträge, Portal nur deutsch. Veröffentlicht als `0f4e7e2` (22.11.2026, 14:10 UTC, ausgeliefert 14:24 UTC). Einzelheiten, Prüfungen und Grenzen: `docs/features/feat-designsystem-kladde.md`.
- Fix: Die Kopfzeile zeigte im dunklen Thema (Gerät dunkel) bis 1100 px Schriftzug und Icon zugleich und lief auf öffentlichen Seiten bei 360 und 390 px seitlich über (Sprachwahl abgeschnitten). Ursache war die Spezifität der Logo-Regeln in `components.css`; Korrektur über `:where()`, Wächter `test_logo_cascade.py`, Browser-Matrix `scripts/browser/header-logo-regression.cjs`.
- Fix: Mobilmenü: Escape schließt das offene Menü und gibt den Fokus zurück, die Überschriften der aufklappbaren Bereiche stehen linksbündig neben dem Symbol; der Bewertungsablauf im Dashboard folgt der Sprache (englische Quelltexte, deutsche Texte unverändert).
- Fix: Feste deutsche `aria-label`, `title`, `placeholder` und ein deutscher Quelltext in der Tutor-App sind übersetzbar (englische Quelltexte, deutsche Texte unverändert); Wächter `test_fixed_texts_i18n.py`.

### Audit (2026-07-11) — Fixes erledigt (2026-07-11)
Three security/quality audits completed; all medium findings fixed. Findings documented in `docs/audits/`:
- [Stripe payment flow audit](docs/audits/2026-07-11-stripe-payment-flow.md) (Fable) — 4 medium findings: webhook idempotency bug, dead price whitelist, double-subscription race, API-version-dependent payment_failed handler
- [Accessibility WCAG 2.1 AA audit](docs/audits/2026-07-11-accessibility-wcag.md) (Opus) — 7 medium findings across PWA modal, landing pricing, invoice detail, meeting lobby
- [Monitoring/logging audit](docs/audits/2026-07-11-monitoring-logging.md) (Sonnet) — no error tracking, silent Stripe events; decision: implement Django mail_admins + SMTP (Option B)

### Audit (2026-07-11) — 2-Wochen-Security-Review — Fixes ausstehend
Security audit over commit range `47f7c72..HEAD` (140 commits), covering Portal-Auth, Meeting/WebRTC-Consumer, file uploads, billing/PDF, e-recht24 webhook, CanonicalDomainMiddleware, dependency bumps. No critical findings. Findings documented in [`docs/audits/2026-07-11-security-2weeks-review.md`](docs/audits/2026-07-11-security-2weeks-review.md):
- **M1** — unauthenticated griefing/DoS via password-reset deactivating portal links (`portal/views.py:531`) — **fix pending**
- **L1** — portal passwords bypass Django validators (`portal/views.py:472`, `:1849`) — fix pending
- **L2** — e-recht24 webhook missing rate-limit / replay protection (`core/erecht24_service.py:204`) — fix pending
- **L3** — tutor upload path missing magic-byte check (`students/views.py:391-428`) — fix pending
- **L4** — no email uniqueness between `contract.email` and Django user email — fix pending
- **L5** — password change does not rotate/invalidate sessions (`portal/views.py:1857`) — fix pending
- **Bug** — `file_exists()` called as method instead of property → portal downloads broken (500) (`portal/views.py:1287`) — **fix pending**

### Fixed
- **Series delete form**: Radio buttons for "delete series / delete single lesson" were placed outside the `<form>` tag and were never submitted — deleting an entire series had no effect. Fixed by moving `<form>` tag before the series info block.
- **Biweekly generation**: Week counter was incremented on each Monday, causing the first week's non-Monday active days to be skipped when start_date falls on a Monday. Generation now uses `(date - start_date).days // 7`, consistent with the matching logic in `recurring_utils.py`.
- **Monthly matching for month-end series**: Sessions generated for months shorter than the start day (e.g. Feb 28/29 for a series starting Jan 31) were never matched by `find_matching_recurring_session` because the utils compared the raw day number. Fixed by applying the same last-day-of-month adjustment in the matcher.
- **Series delete atomicity**: The two `delete()` calls (lessons + RecurringLesson template) in `LessonDeleteView` were not wrapped in a transaction; a failure in the second call would leave the RecurringLesson intact while all lessons were already deleted. Fixed with `transaction.atomic()`.
- **Series delete query scope**: The delete query filtered by `contract + start_time` only, which could accidentally delete unrelated single lessons at the same time. Now uses `get_all_sessions_for_recurring()` (pattern-based matching) for precise scoping.
- **ValueError on invalid calendar URL params**: `get_success_url()` in `LessonUpdateView` and `LessonDeleteView` called `int()` on GET params without error handling, causing a 500 on crafted URLs like `?year=foo`. Now falls back to the lesson's own date on `ValueError`/`TypeError`.
- **ContractForm date validation**: Contracts with `end_date` before `start_date` could be saved without error. Added `clean()` validation.
- **RecurringLessonForm date validation**: Recurring series with `end_date` before `start_date` could be saved without error. Added date check to the existing `clean()`.

### Added
- **404 tests**: Additional tests for /lessons/, /students/ non-existent paths.
- **i18n tests**: `test_weekday_short_german_in_week_view`, `test_public_booking_no_reschedule_list_in_data_section`.
- **CSRF + i18n on booking page**: Language form uses request.get_full_path for next; meta csrf-token + getCsrfToken() for AJAX; base.html gets next + csrf meta.
- **Localized date/weekday**: weekday_display, month_label, weekday short (Mon→Mo) use gettext; SHORT_DATE_FORMAT for dates; week dialog uses document.lang for toLocaleDateString.
- **Jump to date**: German translation "Zum Datum springen:" added.
- **404 handling**: Custom handler404 returns HTML (i18n) or JSON for API; templates/404.html; no 500 on non-existent URLs.
- **Reschedule list removed**: Existing-bookings list and reschedule modal removed from public booking (step 2b). Reschedule only via inline calendar (tap on own lesson). list_reschedulable API removed.
- **i18n booking page**: Language switcher on public booking; German translations for all booking strings (tap to reschedule, Confirm Reschedule, Booked, Loading, etc.).
- **Series reschedule fix**: recurrence_weekdays was overwritten by HiddenInput when editing; fixed so "Edit entire series" works. edit_scope radios moved inside form so scope=series is submitted. On conflict: atomic rollback, clear error. Tests: updates_all_instances, respects_scope_single, is_atomic_on_conflict.
- **Repo hygiene without .gitignore/.cursorrules**: .gitignore, .cursorrules, .githooks removed from repo. scripts/repo_hygiene_check.sh enforces denylist; CI fails on forbidden paths. scripts/setup_local_git.sh installs pre-commit hook (staged-guard).
- **Tap entry to reschedule in calendar**: Own planned lessons in Public Booking week calendar are clickable; tap enters inline Reschedule Mode, pick new slot, confirm. Backend: busy_intervals include lesson_id and reschedulable for own lessons.
- **Repo hygiene & Cursor Rules**: .cursor/ and tool artefacts excluded; .cursorrules with Master Prompt + hygiene policy; CI hygiene check; cursor_master_prompt.txt removed.
- **Reschedule (Umbuchung)**: Students can reschedule their own planned lessons on Public Booking. List existing bookings, select lesson, choose new time slot; same rules as booking (working hours, conflicts, duration). Atomic, logged, rate-limited.
- **Contract unit duration for booking**: Time slots and booking validation use contract.unit_duration_minutes. One click selects full block; wrong duration rejected.
- **Public Booking step 1: name search with suggestions**: Imprecise name (e.g. first name only) shows similar student suggestions; no match offers create-new flow.
- **Public Booking week calendar own/other**: After verify, own lessons show with student name; other slots show "Booked" (anonymous). Session stores verified student for week API.
- **Public Booking authentication with student codes**: Privacy-friendly two-factor auth for Public Booking
  - Each student has a unique, stable booking code (12 chars, no ambiguous characters)
  - Code is stored hashed (SHA-256); plaintext shown only at generation/regeneration
  - Step 1: Name. Step 2: Code (or "Create new student"). Access only with correct name+code
  - Neutral error messages (never reveal if student exists)
  - Rate limiting (IP + tutor_token) against brute force
  - Regenerate button on student detail page; code column in student list
  - Contract Booking (token link) unchanged and compatible

### Changed
- **Public Booking flow**: Name-only search removed; verification requires name + code
- **Student model**: Added `booking_code_hash` field (excluded from admin)

## [0.10.3] - 2026-01-30

### Changed
- **Django Admin disabled**: The Django Admin interface is not exposed. `/admin/` returns 404. `django.contrib.admin` is not in INSTALLED_APPS. This simplifies the application and avoids an additional attack surface.
- **Documentation**: run_demo.sh now auto-creates `.env` from `.env.example` if missing for better reproducibility. validate.sh no longer requires gitignored docs (PHASES.md, CHECKPOINTS.md).

### Added
- **Test**: `test_admin_disabled.py` verifies that `/admin/` and `/admin/login/` return 404.

## [0.10.2] - 2026-01-21

### Added
- **Recurring lesson creation from lesson form**: When creating a lesson, users can now select "Repeat this lesson" to create a recurring series directly from the lesson creation form
  - LessonCreateView now creates a RecurringLesson when `is_recurring` is checked
  - Automatically generates all lessons for the series based on selected weekdays
  - Form validation ensures recurrence_type and weekdays are selected when creating a series
- **Series editing with weekday selection**: When editing a lesson that belongs to a series, users can now change which weekdays are included
  - Selecting "Edit entire series" shows weekday checkboxes
  - Only lessons on selected weekdays are updated; lessons on deselected weekdays are deleted
  - New lessons are automatically created for newly selected weekdays
- **Management commands for lesson deletion**:
  - `delete_all_lessons_for_anita`: Deletes all lessons for Anita
  - `delete_lessons_for_anita_tuesdays`: Deletes lessons for Anita on Tuesdays from a specific date
  - `delete_future_lessons_for_chris`: Deletes all future lessons for Chris
- **Travel time display in calendar**: Travel time is now visible in the calendar and lesson overview
  - Week view shows travel time before and after lessons visually
  - Lesson list includes a "Travel Time" column
  - Lesson detail view shows total time including travel time

### Changed
- **Date/time input formatting**: All date and time input fields now use proper HTML5 format attributes
  - DateInput widgets use `format="%Y-%m-%d"` for correct HTML5 date rendering
  - TimeInput widgets use `format="%H:%M"` for correct HTML5 time rendering
  - DateTimeInput widgets use `format="%Y-%m-%dT%H:%M"` for datetime-local inputs
  - JavaScript in base.html ensures proper formatting even when values are pre-filled from URL parameters
- **Navigation bar improvements**: Made navigation bar more compact
  - Logout button shows only icon (🚪) with tooltip
  - Language selector shows only "DE" or "EN" instead of full names
  - Reduced padding for better space utilization
- **Series editing workflow**: Improved series editing experience
  - Edit scope selection (single lesson vs. entire series) is now properly submitted with the form
  - Hidden input field ensures edit_scope value is always sent, even when radio buttons are outside the form
  - JavaScript updates hidden field when radio selection changes

### Fixed
- **Series creation**: Fixed issue where creating a recurring lesson from the lesson form only created a single lesson
  - LessonCreateView now properly creates RecurringLesson and generates all lessons
  - First lesson is no longer duplicated
- **Series editing**: Fixed issue where editing a series only updated the selected lesson
  - Edit scope is now correctly read from form data
  - Matching RecurringLesson is found using original lesson instance before form changes
  - Weekday changes are properly applied: deselected weekdays are removed, selected weekdays are updated
- **Date form pre-filling**: Fixed issue where date forms were not pre-filled when creating lessons from calendar or generating invoices
  - JavaScript in base.html now formats and fills date/datetime-local fields from URL parameters
  - Existing field values are reformatted to correct HTML5 format if needed

## [0.10.1] - 2025-12-09

### Changed
- **Documentation**: Adapted all documentation for CodeCraze Hackathon submission
  - README.md: Updated hackathon references, added "How Preceptly Fits CodeCraze Criteria" section, removed explicit GIF requirement
  - DEVPOST.md: Completely rewritten with CodeCraze structure (Inspiration, What it does, How we built it, Challenges, Accomplishments, What we learned, What's next)
  - SECURITY.md: Added note about hackathon demos running in MOCK_LLM mode
  - ARCHITECTURE.md: Added "Hackathon Demo Architecture" section, corrected drag-to-create references to click-to-create
  - CHECKPOINTS.md: Updated "Jury-Ready" to "Hackathon-Ready"
  - JUDGING_GUIDE.md: Updated hackathon name, corrected drag-to-create to click-to-create
  - VIDEO_SCRIPT.md: Neutralized "judges" reference
  - cursor_master_prompt.txt: Updated hackathon name from "Teca-Hacks" to "CodeCraze Hackathon"

## [0.10.0] - 2025-12-09

### Added
- Deployment entrypoint script (migrate + optional collectstatic) for container runs; compose healthcheck hitting `/health/`.
- CI workflow with Python 3.12, ruff checks, compileall, and Django tests.
- UX: ARIA labels for key buttons; cached conflict checks on lessons; UX note in `docs/UX.md`.
- Sanitizer regex for email/phone plus additional unit tests.

### Changed
- Secure defaults in settings: DEBUG default off, ALLOWED_HOSTS default localhost/127.0.0.1, CSRF trusted origins via env, SECURE_* flags via env; env example expanded.
- AI client: rate-limit backoff with jitter, timeout logging, fail-fast when live mode lacks API key.
- Requirements fully pinned including gunicorn.
- Documentation: README/SECURITY/ARCHITECTURE updated for secure env-first deployment, click-to-create calendar, AI resilience, timezone note.

### Fixed
- Billing invoice creation wrapped in transactions with row locking; double invoicing guarded by tests.

## [0.9.5] - 2025-12-09

### Fixed
- **Finance planned amount**: Planned amount now uses unit-based rate (no duration multiplier); tests added for 45-minute units and 90-minute lessons.
- **Invoice payer address**: Invoice creation no longer requires a student address; payer_address falls back to empty string.
- **Calendar UX copy**: Week view note clarifies click-to-create (no drag-to-create).

### Changed
- **Settings hardening**: SECRET_KEY/DEBUG/ALLOWED_HOSTS moved to env helpers; database is env-first via `DATABASE_URL` (dj-database-url) with SQLite fallback; STATIC_ROOT set for deployments.
- **AI config naming**: README aligns with default model `gpt-3.5-turbo`.
- **Docs**: README/DEPLOYMENT/SECURITY/ARCHITECTURE updated for env-first settings, static files, and database guidance; `.env.example` added.

### Added
- **Tests**: Coverage for finance planned amount, invoice address fallback, env helpers, and calendar template note.

## [0.9.4] - 2025-12-08

### Added
- **LLM Mock Mode**: Mock responses from `docs/llm_samples.json` when `MOCK_LLM=1` or the API key is missing; tests cover env-driven behavior.
- **PII Sanitizer**: Sanitizes AI context before prompt creation; prompts rebuilt to consume sanitized data.
- **Deterministic Demo**: New fixture `backend/fixtures/demo_data.json`, `.env.example`, and executable `scripts/run_demo.sh` for one-command startup; `scripts/smoke_demo.sh` for health checks.
- **Health Endpoint**: `/health/` JSON response with dedicated test; CI enforces `MOCK_LLM=1`.
- **Docs**: Added `docs/VIDEO_SCRIPT.md` for the demo script.

### Changed
- **Documentation Refresh**: README, DEVPOST, SECURITY, and ARCHITECTURE updated to describe mock mode, privacy safeguards, demo flow, and deterministic data.

## [0.9.3] - 2025-12-04

### Security
- **urllib3 Security Update**: Upgraded urllib3 to >=2.6.0 to fix CVE (unbounded decompression chain vulnerability)
  - Fixed security vulnerability in urllib3 2.5.0 that allowed malicious servers to cause high CPU usage and memory allocation
  - Updated requirements.txt to require urllib3>=2.6.0

### Added
- **Security Policy**: Added `SECURITY.md` with vulnerability reporting guidelines and security best practices
- **Dependabot Configuration**: Configured Dependabot for automated dependency updates (Python packages and GitHub Actions)
- **CodeQL Code Scanning**: Added CodeQL workflow for automated security analysis of Python codebase
- **Security Documentation**: Enhanced README with security section and references to SECURITY.md
- **ETHICS.md Enhancement**: Added security and data protection section with guidelines for handling sensitive data

### Changed
- **README.md**: Added dedicated "Security" section with vulnerability reporting guidelines and security feature overview

## [0.9.2] - 2025-12-04

### Changed
- **Language Consistency**: All user-facing texts converted to English
  - All view messages, form help texts, and docstrings translated to English
  - Weekday names in calendar view changed from German to English
  - Demo data seed command output and comments translated
  - All code comments and docstrings use English
- **Code Quality**: Removed all hardcoded German strings from UI code
  - Forms use `gettext_lazy()` for all user-facing strings
  - View messages use translation functions
  - Only i18n translation files contain German translations

### Fixed
- **Security Documentation**: DEPLOYMENT.md already correctly documents production settings
  - DEBUG=False, SECRET_KEY from environment variables clearly documented
  - Security checklist included in deployment guide

### Technical
- **Conflict Detection**: Verified single source of truth for conflict detection
  - All views use `LessonConflictService.check_conflicts()` consistently
  - No duplicate conflict logic found

## [0.9.1] - 2025-12-04

### Refactored
- **Module Structure**: Split large modules into smaller, domain-focused files for better maintainability
  - `lessons/views.py` (500 lines) → `views_crud.py`, `views_calendar.py`, `views_conflicts.py`
  - `lessons/services.py` (272 lines) → `conflict_service.py`, `query_service.py`
  - Original module names maintained as backward-compatible re-exports
- **Code Organization**: Improved separation of concerns with domain-specific modules

### Changed
- **ARCHITECTURE.md**: Updated project structure documentation to reflect new module organization

## [0.9.0] - 2025-12-04

### Changed
- **Documentation**: All public-facing documentation (README, ARCHITECTURE, PHASES, CHECKPOINTS, ETHICS, DEPLOYMENT, DEVPOST) rewritten in English for jury-readiness
- **README**: Enhanced screenshot section with placeholder structure and 2-minute demo tour
- **ARCHITECTURE.md**: German section headers translated to English

### Added
- **Linting & Formatting**: Added `ruff` and `black` configuration in `pyproject.toml`
- **Linting Script**: Created `scripts/lint.sh` for automated code quality checks
- **CI/CD**: Added GitHub Actions workflow (`.github/workflows/ci.yml`) for automated testing and linting
- **Screenshot Placeholders**: Created `docs/images/` directory structure for screenshots

### Technical Debt
- Code quality improvements: Linting configuration ensures consistent code style
- CI pipeline: Automated quality checks on every push/pull request

## [0.8.9] - 2025-12-04

### Fixed
- **Income calculation consistent with billing system**:
  - IncomeSelector now uses the same calculation logic as InvoiceService
  - Formula: `units = lesson_duration_minutes / contract_unit_duration_minutes`, `amount = units * hourly_rate`
  - For lessons in invoices: amounts are taken from InvoiceItems (Single Source of Truth)
  - All calculation methods updated: `get_monthly_income`, `get_income_by_status`, `get_billing_status`, `get_monthly_planned_vs_actual`
- **Correct Euro formatting**:
  - New template filter `|euro` for currency formatting
  - Format: 2 decimal places, German notation (comma, thousand separators)
  - Example: `Decimal('90')` → "90,00 €", `Decimal('1234.56')` → "1.234,56 €"
  - All amounts in income overview and dashboard now use `|euro` filter
- **Billing status logic corrected**:
  - `get_billing_status()`: Billed lessons regardless of status (from InvoiceItems)
  - Not billed: Lessons with status TAUGHT without InvoiceItem

### Tests
- 8 new tests for income calculation and formatting
- Tests verify: calculation matches InvoiceService, amounts from InvoiceItems are used, formatting correct

---

## [0.8.8] - 2025-12-04

### Fixed
- **Status reset when deleting invoices**:
  - `Invoice.delete()` method overridden to automatically reset all lessons with status PAID to TAUGHT
  - Works both with direct `invoice.delete()` and via `InvoiceService.delete_invoice()`
  - Simplified logic: Since a lesson can only appear in one invoice, no check for other invoices is needed
  - `InvoiceService.delete_invoice()` simplified, as logic is now in the model

### Tests
- 5 new tests for status reset when deleting
- Tests for: single lesson, multiple lessons, direct delete() call, only PAID lessons are reset

---

## [0.8.7] - 2025-12-04

### Added
- **Management command `reset_paid_lessons`**:
  - Resets all lessons with status PAID to TAUGHT
  - Option `--delete-invoices`: Also deletes associated invoices and InvoiceItems
  - Option `--dry-run`: Only shows what would be changed without making changes
  - Usage: `python manage.py reset_paid_lessons [--delete-invoices] [--dry-run]`
  - Useful for bulk operations or corrections

### Tests
- 4 tests for `reset_paid_lessons` command
- Tests for: status reset, deleting invoices, dry-run, no PAID lessons

---

## [0.8.6] - 2025-12-04

### Changed
- **Automatic invoice creation**:
  - No more manual individual selection of lessons (no checkbox selection)
  - All TAUGHT lessons in the period are automatically included in the invoice
  - Form only shows period and optional contract filter
  - Preview shows all available lessons that are automatically included
- **Restriction: One lesson only in one invoice**:
  - `get_billable_lessons()` excludes lessons that are already in an InvoiceItem
  - Technically via `exclude(invoice_items__isnull=False)`
  - A lesson cannot appear in two invoices

### Fixed
- **Only TAUGHT lessons billable**:
  - `get_billable_lessons()` only filters lessons with status TAUGHT
  - Lessons with status PLANNED or PAID are excluded
  - `create_invoice_from_lessons()` automatically uses `get_billable_lessons()`

### Tests
- 6 new tests for automatic invoice creation
- Tests for: only TAUGHT lessons, automatic selection of all lessons, no double assignment, status transitions

---

## [0.8.5] - 2025-12-04

### Fixed
- **Invoice calculation corrected**:
  - Calculation now based on units instead of hours
  - Formula: `units = lesson_duration_minutes / contract_unit_duration_minutes`, `amount = units * hourly_rate`
  - Example: 90 min at 45 min/unit and 12€/unit → 24€ (instead of previous hour calculation)
  - Total amount is the sum of all InvoiceItems

### Added
- **Status transitions for invoices**:
  - Lessons are automatically set to PAID when creating an invoice
  - Lessons are reset to TAUGHT when deleting an invoice (only if not in other invoices)
- **Invoices deletable**:
  - InvoiceDeleteView with confirmation page
  - Delete button in invoice detail view
  - Safe delete view (POST only, CSRF)

### Tests
- 5 new tests for invoice calculation and status transitions
- Tests for correct unit calculation (90 min / 45 min = 2 units)
- Tests for status transitions TAUGHT → PAID and PAID → TAUGHT
- Tests for correct handling of lessons in multiple invoices

---

## [0.8.4] - 2025-12-04

### Added
- **Extended recurrence patterns for recurring lessons**:
  - `recurrence_type` field in RecurringLesson (weekly/biweekly/monthly)
  - Weekly: as before, every week on marked weekdays
  - Every 2 weeks: every second week on marked weekdays
  - Monthly: every month on the same calendar day, if that day is a selected weekday
  - RecurringLessonService supports all three recurrence types
  - Form extended with recurrence type selection with explanations

### Tests
- 6 tests for various recurrence patterns (weekly, biweekly, monthly)
- Tests for automatic status setting for all recurrence types

---

## [0.8.3] - 2025-12-04

### Added
- **Conflict detail view**: 
  - ConflictDetailView shows all colliding lessons and blocked times
  - Clickable "Details" link in calendar for conflicts
  - Clear list with date, time, student, location and edit links
- **Lesson detail view**:
  - LessonDetailView with complete lesson information
  - "Conflicts" section shows all colliding lessons
  - Links to edit colliding lessons

### Changed
- **Calendar shows all lessons**: 
  - Filtering for past lessons removed
  - Past and future lessons are displayed
  - Past lessons visually grayed out (opacity: 0.7), but clickable
  - All lessons are editable

### Tests
- 4 tests for conflict details and calendar with past lessons

---

## [0.8.2] - 2025-12-04

### Fixed
- **Calendar month display**: CalendarView now uses exclusively year/month from URL parameters
  - Central variable `current_month_date = date(year, month, 1)` for all calculations
  - Month name (month_label) is correctly derived from displayed month
  - No more use of 'today' for month calculation
  - Template uses month_label instead of month_names slice
  - CreateView uses year/month from request as fallback for initial date

### Tests
- 3 new tests for calendar month display (including December test)

---

## [0.8.1] - 2025-12-04

### Changed
- **Status automation for all lesson creations**:
  - RecurringLessonService now uses LessonStatusService for automatic status setting
  - Lessons from recurring lessons automatically get correct status (past → TAUGHT, future → PLANNED)
  - Removed: Hard-set status 'planned' for recurring lessons
- **Status no longer manually selectable**:
  - Status field removed from LessonForm (only automatically set)
  - Status is no longer displayed in normal lesson form
  - Only automatic mechanism decides status when saving
- **Calendar date synchronization**:
  - Month name in calendar corresponds to displayed month (year/month parameter)
  - Default date in create form corresponds to clicked day (date parameter)
  - Redirect after create/update leads back to correct month (year/month from request)

### Tests
- 6 new tests for status automation for recurring lessons and manual creation
- 3 tests for calendar date synchronization

### Documentation
- ARCHITECTURE.md: Status automation for all lesson creations documented
- ARCHITECTURE.md: Note that status is not manually selectable in form
- README.md: Automatic status management mentioned

---

## [0.8.0] - 2025-12-04

### Added
- **LessonStatusService**: Automatic status setting for lessons
  - Past lessons (end_datetime < now) with status PLANNED → TAUGHT
  - Future lessons without status → PLANNED
  - PAID/CANCELLED are not overwritten
  - Integration in LessonCreateView and LessonUpdateView
  - bulk_update_past_lessons() for batch updates
- **Billing system**: Billing system with invoices
  - Invoice and InvoiceItem models
  - InvoiceService for billing workflow
  - UI for selecting lessons and creating invoices
  - InvoiceDocumentService for HTML document generation
  - Lessons are set to status PAID after invoice assignment
- **Extended financial view**:
  - Distinction between billed and unbilled lessons
  - get_billing_status() in IncomeSelector
  - Display in IncomeOverviewView

### Tests
- 5 tests for LessonStatusService (past/future lessons, PAID/CANCELLED protection, bulk_update)
- 5 tests for billing (Invoice model, InvoiceService, InvoiceItems persistence)

### Documentation
- ARCHITECTURE.md: LessonStatusService, Invoice/InvoiceItem, InvoiceService, InvoiceDocumentService documented
- ARCHITECTURE.md: Billing workflow described
- README.md: Automatic status management and billing system mentioned

---

## [0.7.1] - 2025-12-04

### Changed
- **Calendar as central UI**: Calendar is now the primary interface for lesson management
  - Lesson list view removed from navigation (endpoints remain for API/debugging)
  - Click on day in calendar opens form to create with pre-filled date
  - Click on existing lesson opens edit form
  - Redirect back to calendar after create/update
- **Calendar shows only future lessons**: 
  - Lessons in the past are no longer displayed in the calendar
  - Blocked times in the past are also hidden
  - Financial/income views continue to show all lessons (including past)
- **Recurring lessons better integrated**:
  - Button "Create recurring lesson" in calendar header
  - Link "Create recurring lesson" on contract detail page
  - Automatic generation of lessons after creating a RecurringLesson
  - Redirect to calendar after generation
  - Note in RecurringLesson form explains functionality

### Tests
- 3 new tests for calendar filtering (past lessons are hidden)
- Tests for calendar integration (create with date parameter, redirect)

### Documentation
- ARCHITECTURE.md: Calendar as central UI documented
- README.md: Calendar view and recurring lessons mentioned
- API.md: Calendar endpoints documented

---

## [0.7.0] - 2025-12-04

### Added
- **RecurringLesson model**: New entity for repeating lessons (recurring lessons)
  - Weekday selection (Mon-Sun as boolean fields)
  - Period (start_date, end_date)
  - Automatic generation of lessons over a period
- **RecurringLessonService**: Service for generating lessons from recurring lessons
  - Generates lessons for all activated weekdays in the period
  - Skips already existing lessons
  - Optionally checks conflicts
  - Preview function without saving
- **Calendar view**: Monthly calendar for lessons and blocked times
  - CalendarView with month grid (7 columns: Mon-Sun)
  - Display of lessons with time and student
  - Conflict marking
  - Display of blocked times
  - Navigation between months
- **UI for recurring lessons**: CRUD views and templates
  - List, detail, form, delete
  - Button to generate lessons from series
  - Preview of lessons to be created

### Tests
- 8 new tests for RecurringLesson, RecurringLessonService and CalendarService
- Tests for single/multiple weekdays, contract boundaries, conflicts, calendar grouping

### Documentation
- ARCHITECTURE.md: RecurringLesson and CalendarService documented
- API.md: Endpoints for recurring lessons and calendar added

---

## [0.6.2] - 2025-12-04

### Removed
- **Contract.planned_units_per_month**: Field completely removed
  - Migration created to remove field from database
  - Removed from ContractForm, templates and seed_demo_data
  - Planned units are managed exclusively via ContractMonthlyPlan

---

## [0.6.1] - 2025-12-04

### Fixed
- **Monthly contract planning**: Removal of limitation to current date
  - Planned units can now be recorded for all months between start_date and end_date
  - Regardless of whether the month is in the past or future
  - New helper function `iter_contract_months()` for consistent month generation
  - Correction of logic for deleting plans outside contract period

### Tests
- 5 new tests for future, past and overlapping contracts
- Tests explicitly check that no limitation to current date exists

### Documentation
- ARCHITECTURE.md: Clarification that monthly plans are generated for the entire contract period

---

## [0.6.0] - 2025-12-04

### Added
- **ContractMonthlyPlan model**: New entity for explicit monthly planning of planned units per contract
  - Allows uneven distribution over the year (e.g., more units during exam periods)
  - Unique constraint on (contract, year, month)
- **Monthly planning in contract views**: 
  - Formset integration for editing planned units per month
  - Automatic generation of month rows when creating/editing contracts
  - Handling of period changes (new months are added, old ones removed)
- **IncomeSelector extension**:
  - New method `get_monthly_planned_vs_actual()` for comparison of planned vs. actual
  - Calculation of planned_units, planned_amount, actual_units, actual_amount per month
- **Income overview extended**: 
  - Display of planned vs. actual units and income in monthly view
  - Difference calculation (difference_units, difference_amount)

### Changed
- `Contract.planned_units_per_month`: Marked as deprecated (use ContractMonthlyPlan)
- `IncomeOverviewView`: Extended with planned_vs_actual data
- `contract_form.html`: Template extended with formset for monthly planning

### Tests
- 8 new tests for ContractMonthlyPlan, generation of monthly plans and IncomeSelector comparison

### Documentation
- `docs/ARCHITECTURE.md`: ContractMonthlyPlan documented, IncomeSelector extended
- Planned units are no longer evenly distributed, but explicitly recorded per month

### Phase
- New functionality: Monthly contract planning

---

## [0.5.0] - 2025-12-04

### Added
- UI/UX polishing: Improved templates with consistent navigation, clear conflict display, premium badges
- Demo/Seed data: Management command `seed_demo_data` for demo scenario
  - 3 demo students with different profiles
  - Associated contracts (private and via institute)
  - Multiple lessons (including conflict for demonstration)
  - Blocked times
  - 1 premium user with generated lesson plan
- Validation script: `scripts/validate.sh` for automatic checks (Django Check, Tests, TODO comments, Debug output)
- Documentation: DEVPOST.md created for hackathon submission

### Changed
- README.md: Revised with demo data instructions, validation script, improved feature description
- docs/ETHICS.md: Extended with section on demo data and privacy
- docs/PHASES.md: Phase 5 marked as completed
- docs/CHECKPOINTS.md: Checkpoint 5 added
- Templates: Improved display of conflicts, premium badges, consistent buttons

### Phase
- Phase 5 – Polishing, Validation & Hackathon Refinement completed

---

## [0.4.0] - 2025-12-04

### Added
- **Premium features**:
  - `apps.core.utils.is_premium_user()` - Utility function for premium checks
  - Premium gating in views and templates
  - UI notices for non-premium users
- **AI app** (`apps.ai`):
  - `apps.ai.client.LLMClient` - Low-level client for LLM API communication (OpenAI-compatible)
  - `apps.ai.prompts` - Prompt building for structured lesson plans
  - `apps.ai.services.LessonPlanService` - High-level service for lesson plan generation
- **LessonPlan generation**:
  - Context collection (student, lesson, previous lessons)
  - Structured prompt building with system and user prompts
  - LLM API integration with error handling
  - Storage as LessonPlan model with metadata (model name, creation timestamp)
- **UI integration**:
  - Button "Generate lesson plan with AI" in lesson detail view (premium only)
  - Display of generated plans
  - Premium notice for non-premium users
- **Configuration**:
  - LLM settings via environment variables (LLM_API_KEY, LLM_API_BASE_URL, LLM_MODEL_NAME, LLM_TIMEOUT_SECONDS)
  - No secrets in code
- **Tests**:
  - 12 tests for premium gating, prompt building, services and client
  - Mock tests for LLM calls (no real API calls in tests)
  - Error scenarios tested
- **Dependencies**:
  - `requests` for HTTP API communication

### Changed
- `backend/tutorflow/settings.py` - LLM configuration added
- `apps/lessons/views.py` - LessonDetailView extended with lesson plan display
- `apps/lessons/templates/lessons/lesson_detail.html` - Template for lesson plan generation
- `docs/ARCHITECTURE.md` - AI architecture documented
- `docs/ETHICS.md` - AI usage, privacy and Human-in-the-Loop documented
- `docs/API.md` - Premium endpoint documented
- `docs/PHASES.md` - Phase 4 marked as completed
- `docs/CHECKPOINTS.md` - Checkpoint 4 documented
- `requirements.txt` - requests added

### Phase
- Phase 4 – Premium & AI Features completed

---

## [0.3.0] - 2025-12-04

### Added
- **CRUD functions** for all core entities:
  - Student (List, Detail, Create, Update, Delete Views)
  - Contract (List, Detail, Create, Update, Delete Views)
  - Lesson (List, Detail, Create, Update, Delete, Month View)
  - BlockedTime (List, Detail, Create, Update, Delete Views)
  - Location (List, Detail, Create, Update, Delete Views)
- **Conflict detection**:
  - `apps.lessons.services.LessonConflictService` - Central service class for conflict detection
  - Time block calculation including travel times
  - Check for overlap with other lessons and blocked times
  - Conflict marking in Lesson model (`has_conflicts` property, `get_conflicts()` method)
- **Planning logic**:
  - `apps.lessons.services.LessonQueryService` - Service for lesson queries
  - Month view for lessons
  - Queries for today's and upcoming lessons
- **Income overview**:
  - Dashboard view with overview of today's/upcoming lessons and conflicts
  - IncomeOverview view with monthly/yearly view
  - Integration of IncomeSelector in views
- **Basic UI**:
  - Navigation between all areas
  - Basic templates for all CRUD operations
  - Dashboard template with conflict display
- **Tests**:
  - 7 new tests for conflict detection and services
  - Tests for time block calculation, conflicts with lessons and blocked times, queries

### Changed
- `apps.lessons.models.Lesson` - Extended with conflict detection methods
- `backend/tutorflow/urls.py` - URLs for all apps included
- `docs/ARCHITECTURE.md` - Conflict logic and income calculation documented
- `docs/API.md` - Implemented views documented
- `docs/PHASES.md` - Phase 3 marked as completed
- `docs/CHECKPOINTS.md` - Checkpoint 3 documented

### Phase
- Phase 3 – Core Features (Planning & Income) completed

---

## [0.2.1] - 2025-12-04

### Changed
- Correction of incorrect dates: All occurrences of `2025-01-27` in documentation were corrected to the correct date `2025-12-04` (Europe/Berlin)
- `docs/CHECKPOINTS.md` - Dates in Checkpoint 1 and 2 corrected
- `CHANGELOG.md` - Version dates corrected

---

## [0.2.0] - 2025-12-04

### Added
- Domain models implemented:
  - `apps.locations.Location` - Lesson location management with optional coordinates
  - `apps.students.Student` - Student management with contact data, school, subjects
  - `apps.contracts.Contract` - Contract management with fee, duration, period
  - `apps.lessons.Lesson` - Lesson planning with status tracking and travel times
  - `apps.blocked_times.BlockedTime` - Blocked time management
  - `apps.lesson_plans.LessonPlan` - AI-generated lesson plans
  - `apps.core.UserProfile` - User extension with premium flag
- `apps.core.selectors.IncomeSelector` - Service layer for income calculations
- Admin interfaces for all models
- Migrations for all apps
- 14 unit tests for models and services

### Changed
- `docs/ARCHITECTURE.md` - Data model details added
- `docs/PHASES.md` - Phase 2 marked as completed
- `docs/CHECKPOINTS.md` - Checkpoint 2 documented
- `backend/tutorflow/settings.py` - All apps registered in INSTALLED_APPS

### Phase
- Phase 2 – Domain Data Model & Migrations completed

---

## [0.1.0] - 2025-12-04

### Added
- Initial project setup
- Django 5.2.9 project initialized
- Basic repository structure created:
  - `backend/` - Django project
  - `backend/apps/` - Feature apps
  - `backend/tutorflow/` - Project configuration (settings, urls)
  - `docs/` - Documentation
  - `scripts/` - Validation scripts
- Documentation created:
  - `README.md` - Project description and setup instructions
  - `docs/ARCHITECTURE.md` - Architecture overview
  - `docs/ETHICS.md` - Ethical-Christian guidelines
  - `docs/PHASES.md` - Development phases overview
  - `docs/CHECKPOINTS.md` - Progress log
  - `docs/API.md` - API documentation (placeholder)
- `requirements.txt` with Django 5.2.9
- Virtual environment setup
- `CHANGELOG.md` - This file

### Phase
- Phase 1 – Project Setup & Architecture Foundations started
