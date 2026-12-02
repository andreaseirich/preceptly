# Preceptly

[![CI](https://github.com/andreaseirich/preceptly/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/andreaseirich/preceptly/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Django](https://img.shields.io/badge/django-6.1-green.svg)](https://www.djangoproject.com/)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Code style: ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![i18n](https://img.shields.io/badge/i18n-English%20%7C%20German-lightgrey.svg)](docs/ARCHITECTURE.md#internationalization-i18n)

**The productivity bridge for educators** – A comprehensive tutoring management system that eliminates administrative overhead and enables tutors to focus on teaching.

**Plans:** Free covers scheduling, conflict detection, billing, and invoicing. Starter adds recurring lessons, blocked times, and the student portal. Pro adds unlimited documents and portal bookings, family access, video meeting rooms, AI-assisted lesson plans (LLM-powered), and reports. Business adds priority support and early access to new features. Subscriptions run through Stripe; details in [PRD.md](PRD.md).

### 🎥 Demo Video

[![Preceptly Demo](https://img.youtube.com/vi/YUsSuPgR1XQ/maxresdefault.jpg)](https://youtu.be/YUsSuPgR1XQ?si=P2ucdtZZjWFqePLB)

*Watch the full demo: [YouTube](https://youtu.be/YUsSuPgR1XQ?si=P2ucdtZZjWFqePLB)*

### 📸 Screenshots

| Dashboard | Week Calendar | Conflicts & Blocked Times | Invoice Generation |
|-----------|--------------|---------------------------|-------------------|
| ![Dashboard](docs/images/dashboard.png) | ![Week Calendar](docs/images/week_calendar.png) | ![Conflicts](docs/images/conflicts_and_blocktimes.png) | ![Invoice](docs/images/invoice_example.png) |

---

## Vision

### The Problem

Private tutors juggle multiple responsibilities: managing student schedules across different contracts, avoiding double bookings, tracking income, and creating lesson plans. This administrative overhead consumes 2–3 hours per week, pulling focus away from what matters most—teaching.

Existing tools are either too simple (generic calendars that ignore contract quotas and travel times) or too complex (full CRM systems with unnecessary features). Tutors need a purpose-built solution that understands their unique workflow.

### The Solution

Preceptly is a domain-specific operating system for tutors that uniquely combines:
- **Intelligent conflict detection** (time overlaps, travel constraints, contract quotas)
- **Automated billing** with invoice generation from taught sessions
- **AI-assisted lesson planning** that runs on a self-hosted model, with best-effort masking of known details
- **Contract-based quota management** ensuring compliance with student agreements

All integrated into a single, coherent workflow that saves tutors hours every week and prevents costly scheduling mistakes.

---

## Live Links

- 🚀 **[Live Application](https://preceptly.de)** – Deployed on Railway
- 👨‍💻 **[Portfolio](https://andreaseirich.github.io/preceptly.html)** – Project details and case study

**Demo Credentials:**
- Premium User: `demo_premium` / `demo123`
- Standard User: `demo_user` / `demo123`

---

## Feature Highlights

### 🎯 **Intelligent Conflict Detection**
Prevents double bookings by detecting time overlaps, travel constraints, and contract quota violations in real-time. Tutors never accidentally overcommit or miss scheduling conflicts.

### 💰 **Automated Billing & Income Tracking**
Generate invoices directly from taught sessions with automatic calculations based on contract rates. Export invoices as PDF; payment workflow (mark paid/undo). Track planned vs. actual income with monthly and yearly overviews for clear financial oversight.

**Revenue definitions (canonical):**
- *Recognized revenue (paid)* = Sum of `Invoice.total_amount` where status = paid
- *Pending revenue (sent)* = Sum of `Invoice.total_amount` where status = sent
- *Total billed* = recognized + pending (paid + sent invoices)

### 🤖 **AI-Powered Lesson Planning** (Pro)
Generate structured lesson plans with a language model. Stored personal fields are not sent to the model; in free text and PDFs the student's name, email addresses and phone numbers are masked on a best-effort basis. Other personal data may remain. The model is configurable (any OpenAI-compatible API); the instance at preceptly.de runs Qwen 2.5 via Ollama on its own hardware in Germany, not at an external AI provider; the application and database are hosted on Railway (USA). Human-in-the-loop editing ensures accountability and quality.

---

## Technical Overview

### Tech Stack

**Backend:**
- **Framework**: Django 6.1 (Python 3.12+)
- **Server**: Daphne (ASGI)
- **Real-time**: Django Channels with a Redis channel layer (WebSockets for video meeting rooms)
- **Database**: PostgreSQL (production), SQLite (development)
- **Cache**: Redis (rate limits, locks)
- **Architecture**: Service layer pattern with clear separation of concerns
- **API**: RESTful endpoints with JSON responses
- **Payments**: Stripe Checkout and customer portal for tutor subscriptions
- **Calendars**: iCloud sync via CalDAV (`caldav`, `icalendar`); read-only import of a Google Calendar through its secret iCal address, and a read-only subscription feed of a tutor's lessons for Google Calendar, iCloud and Outlook (`recurring-ical-events`)

**Frontend:**
- Django Templates with vanilla JavaScript
- Responsive design with mobile support
- Progressive Web App (PWA) capabilities
- Dark mode support
- Video meeting rooms in the browser (WebRTC)

**AI Integration:**
- OpenAI-compatible LLM API (preceptly.de uses a self-hosted Ollama model)
- PII sanitization: names, email addresses and phone numbers are removed before the text is sent to the model
- Mock mode for deterministic demos (`MOCK_LLM=1`)

**DevOps & Quality:**
- CI/CD with GitHub Actions
- Code quality: `ruff` for linting and formatting
- Security: CodeQL scanning, Dependabot
- Internationalization: Full i18n support (English, German)

### Data Model

Preceptly's core data model follows a clear hierarchy:

```
Students ←→ Contracts ←→ Sessions ←→ Invoices
    ↓           ↓            ↓
    └───────────┴────────────┘
         (Quota Management)
```

- **Students**: Contact information, school/grade, subjects
- **Contracts**: Rates, duration, contract period, monthly quotas
- **Sessions**: Date, time, duration, travel time, status (planned/taught)
- **Invoices**: Generated from taught sessions, tracks payment status

The system automatically enforces contract quotas, detects conflicts across all relationships, and generates invoices based on taught sessions.

---

## Quick Start

### One-Command Demo

```bash
./scripts/run_demo.sh
```

Requires Python 3.12+ and `pip install -r requirements.txt` first. Creates `.env` from `.env.example` if missing, runs migrations, loads demo data, and starts the server at `http://127.0.0.1:8000/` with mocked AI (`MOCK_LLM=1`).

### Manual Setup

```bash
git clone https://github.com/andreaseirich/preceptly.git
cd preceptly
python3 -m venv .venv && source .venv/bin/activate  # or venv
pip install -r requirements.txt
cd backend && python manage.py migrate && python manage.py compilemessages
python manage.py load_demo_data  # optional
python manage.py runserver
```

### Deploy on Railway

See [docs/RAILWAY_DEPLOYMENT.md](docs/RAILWAY_DEPLOYMENT.md) for Railway deployment, env vars, and Stripe setup.

### Security & Privacy

See [SECURITY.md](SECURITY.md) for vulnerability reporting and [docs/ETHICS.md](docs/ETHICS.md) for data protection principles.

### Local git setup (optional)

To install a pre-commit hook that blocks forbidden paths (e.g. `.gitignore`, `.cursor/`, `.env`) from being committed:

```bash
./scripts/setup_local_git.sh
```

**Contributing:** Use a local (non-tracked) `.gitignore` for local-only files. The repo does not track `.gitignore`. Hygiene is enforced by the pre-commit hook and CI; forbidden paths must never be committed.

---

## Project Status

Preceptly started as a submission to the **CodeCraze Hackathon** (November 15 – December 15, 2025), an open-innovation challenge focused on creativity, real-world impact, and technology. It is now live at [preceptly.de](https://preceptly.de) and under active development.

**Current Status:**
- ✅ Core scheduling with conflict detection
- ✅ Contract-based quota management
- ✅ Automated billing and invoice generation
- ✅ AI-powered lesson planning (Pro plan)
- ✅ Student/parent portal: booking, rescheduling, messages, homework, calendar feed
- ✅ Video meeting rooms per lesson (WebRTC via Django Channels)
- ✅ iCloud calendar sync (CalDAV)
- ✅ Google Calendar import: the secret iCal address becomes blocked times (read-only, title and time only)
- ✅ Calendar subscription feed for tutors (Google Calendar, iCloud, Outlook); student names are off by default
- ✅ Stripe subscriptions (Free, Starter, Pro, Business)
- ✅ Installable PWA with push notifications
- ✅ Full internationalization (English, German)
- ✅ Production deployment on Railway at [preceptly.de](https://preceptly.de)
- ✅ Comprehensive test coverage
- ✅ Security best practices (CodeQL, Dependabot)

---

## Documentation

- **[Architecture](docs/ARCHITECTURE.md)** – Technical architecture and design decisions
- **[API](docs/API.md)** – Endpoints and usage
- **[Railway Deployment](docs/RAILWAY_DEPLOYMENT.md)** – Deploy, env vars, Stripe
- **[Ethics & Privacy](docs/ETHICS.md)** – Data protection principles
- **[Calendar address and subscription](docs/features/feat-kalender-adresse-und-abo.md)** – Google import and subscription feed: behaviour, security, privacy (German)
- **[Judging Guide](docs/JUDGING_GUIDE.md)** – Reviewer shortcuts and demo flows

---

## License

This project is licensed under the Apache License 2.0 – see the [LICENSE](LICENSE) file for details.

Copyright (c) 2025 Andreas Eirich

---

## Contact

For questions, suggestions, or security concerns, please create an issue in the repository or refer to [SECURITY.md](SECURITY.md) for vulnerability reporting.
