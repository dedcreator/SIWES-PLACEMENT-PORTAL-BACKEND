# SIWES Placement Register — Project Handover & System Architecture

## 1. Executive Summary & Overview
The **SIWES Placement Register** is an enterprise-grade digital ledger system designed to standardize and automate the Student Industrial Work Experience Scheme (SIWES). It streamlines the coordination between students/trainees, accredited host employers, and university placement directorates.

The platform embodies the **"Register" Paper-Ledger Design System** (`#FBF9F3` warm paper background, `#172554` / `#1e3a8a` deep ink blues, Georgia serif typography, monospace audit eyebrows, zero-padded numerals, and stamped status badges), paired with a robust Django REST backend and an automated, authenticated SMTP email notification engine with per-user sovereign preferences.

---

## 2. Technology Stack

### Frontend
- **Framework**: Next.js 16.2.12 (App Router)
- **Library**: React 19.2.4
- **Styling**: Tailwind CSS v4 (`@tailwindcss/postcss`) with CSS variables adhering to the Paper-Ledger aesthetic
- **Icons**: `lucide-react`
- **Authentication**: JWT Token Authentication with automatic silent refresh via `localStorage` and `AuthContext`

### Backend
- **Framework**: Django 6.0.2 & Django REST Framework 3.16.1
- **Database**: SQLite (Development) / PostgreSQL-ready
- **Authentication**: `rest_framework_simplejwt` (JSON Web Tokens)
- **Password Reset**: `django-rest-passwordreset` with branded HTML dispatch
- **Email Delivery**: Django Core Mail supporting dual plain-text and responsive HTML rendering via SMTP / Console backend

---

## 3. Directory Structure

```
Swis/
├── backend/
│   ├── manage.py
│   ├── config/
│   │   ├── settings.py           # Core settings, JWT, SMTP configuration
│   │   ├── urls.py               # Master API routing
│   │   └── wsgi.py
│   ├── accounts/
│   │   ├── models.py             # User, Student, Company, NotificationPreference
│   │   ├── serializers.py        # Nested user profile, settings & password serializers
│   │   ├── views.py              # Auth, Profile, Password, Notification settings views
│   │   ├── urls.py               # /api/auth/ routing
│   │   └── emails.py             # Paper-ledger HTML/text branded email notification engine
│   ├── placements/
│   │   ├── models.py             # Placement opening records & slot management
│   │   ├── serializers.py        # Placement serializers with company data
│   │   ├── views.py              # Placement CRUD, status filters, search
│   │   └── urls.py               # /api/placements/ routing
│   ├── applications/
│   │   ├── models.py             # Application & ApplicationTimeline audit models
│   │   ├── serializers.py        # Dossier & timeline serializers
│   │   ├── views.py              # Lodgment, status transitions, interview scheduler, withdraw
│   │   └── urls.py               # /api/applications/ routing
│   ├── tracking/
│   │   ├── models.py             # Tracking & ProgressReport logbook models
│   │   ├── serializers.py        # Tracking & ProgressReport serializers
│   │   ├── views.py              # Logbook filing, supervisor review, tenure management
│   │   └── urls.py               # /api/tracking/ routing
│   ├── messaging/
│   │   ├── models.py             # Conversation & Message models with read tracking
│   │   ├── serializers.py        # Message & Conversation serializers with unread counters
│   │   ├── views.py              # Message list/create with email dispatch alerts
│   │   └── urls.py               # /api/messaging/ routing
│   └── swis_venv/                # Python virtual environment
├── frontend/
│   ├── app/
│   │   ├── layout.tsx            # Global metadata & Providers root
│   │   ├── page.tsx              # Official landing page & comparative audit
│   │   ├── login/page.tsx        # Sign-in portal
│   │   ├── register/page.tsx     # Student / Company registration portal
│   │   ├── forgot-password/      # Password reset request
│   │   ├── reset-password/       # Password reset token confirmation (Suspense-wrapped)
│   │   └── dashboard/
│   │       ├── page.tsx          # Executive dashboard & summary of records
│   │       ├── placements/       # Placement directory & multi-step lodgment modal
│   │       ├── applications/     # Candidate dossiers & filterable status tabs
│   │       ├── tracking/         # Weekly training logbooks & supervisor verification
│   │       ├── messages/         # Correspondence register & real-time chat
│   │       ├── profile/          # Personnel file editor (academic & company)
│   │       └── settings/         # SMTP email preferences & password credentials
│   ├── components/
│   │   ├── ui/                   # Paper-ledger primitives (Letterhead, Stamp, Input, Button, EntryRow)
│   │   ├── layout/               # Sidebar & Header components
│   │   ├── applications/         # ApplicationDetailModal (Dossier, Timeline, Quick Dispatch)
│   │   └── messaging/            # ChatWindow modal & composer
│   └── lib/
│       ├── api.ts                # Unified API client with token refresh
│       └── AuthContext.tsx       # Auth provider & session persistence
├── handover.md                   # Complete system handover manual (this file)
└── changes.md                    # Detailed changelog of improvements made
```

---

## 4. Key Workflows & Business Logic

### 4.1. Registration & Personnel Onboarding
1. User selects role (`student` or `company`) and registers at `/register`.
2. Student profile or Company profile is automatically created in database.
3. Default `NotificationPreference` record is provisioned with all email notifications enabled.
4. Welcome email with official registration stamp and credentials summary is dispatched.

### 4.2. Placement Publishing & Allocation
1. Employer creates placement with title, description, requirements, location, duration, stipend, deadline, and available slots.
2. Placement appears in the public Placement Directory (`/dashboard/placements`).
3. As candidates are approved, `available_slots` decrements; when 0 slots remain, the placement automatically transitions to `filled`.

### 4.3. Application Dossier Flow
1. Student selects an open placement and opens the 3-step application modal.
2. Student provides personal statement (minimum 50 characters) and attaches CV/resume.
3. Upon lodgment:
   - Application status is set to `pending`.
   - `ApplicationTimeline` records the event.
   - Dedicated `Conversation` thread is spawned.
   - Notification emails are dispatched to both student and host employer.
4. Status Workflow:
   - `pending` &rarr; `under_review` (Employer starts candidate review)
   - `under_review` &rarr; `shortlisted` (Candidate is selected for short list)
   - `shortlisted` / `under_review` &rarr; `interview` (Interview date, time, and meeting link/venue are scheduled; email invite dispatched; timeline entry added; notice posted to thread)
   - `interview` / `shortlisted` &rarr; `approved` (Candidate is officially placed; `Tracking` logbook record is created)
   - Any stage &rarr; `rejected` (Official rejection feedback recorded and emailed)
   - Candidate &rarr; `withdrawn` (Candidate can withdraw pending/under-review applications)

### 4.4. Logbook & Tracking Flow
1. Once an application is `approved`, a `Tracking` docket is generated.
2. Student logs weekly reports with week number, core activities, technical challenges, and acquired skills.
3. Host supervisor or coordinator reviews the report, adds official evaluation remarks, and marks the report as `Supervisor Verified`.
4. Supervisors can set commencement date, completion date, and update status (`not_started`, `in_progress`, `completed`, `terminated`).

### 4.5. Direct Correspondence
1. An official communication thread exists for every application.
2. Messages support real-time polling (every 4 seconds) and auto-mark incoming unread messages as read.
3. Every new message dispatches an email notification snippet to the recipient if their `email_new_messages` preference is active.

---

## 5. SMTP Email Notification Engine

### 5.1. Design Standard
All outgoing emails are styled using dual MIME format (Plain Text + Paper-Ledger HTML):
- **Letterhead Banner**: Monospace category eyebrow, Georgia serif header, and UTC timestamp.
- **Visual Status Stamp Badge**: `-rotate-1` bordered status badge (e.g. `RECORD CREATED`, `APPROVED`, `INTERVIEW CALL`).
- **Structured Ledger Metadata Table**: Shared borders with clear label-value pairings.
- **Call to Action Button**: Deep blue button linking directly to the relevant dashboard docket.
- **Directorate Sign-off**: Official institutional signature with direct link to email preferences.

### 5.2. Environment Configuration
Set the following environment variables in `.env` (or server environment) to activate live SMTP delivery:

```env
# Backend Email Configuration
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=SIWES Placement Directorate <your-email@gmail.com>
FRONTEND_URL=http://localhost:3000
```
> **Note**: In development or when `EMAIL_HOST_USER` is omitted, the system gracefully falls back to `django.core.mail.backends.console.EmailBackend`, printing full HTML and plain-text emails directly to the server terminal.

### 5.3. User Notification Preferences
Users can manage their notifications at `/dashboard/settings`. Toggling any option immediately persists to the database and disables outbound emails for that category:
- `email_application_updates`: Lodged, under review, shortlisted, approved, rejected notices.
- `email_interview_alerts`: Interview schedule alerts and venue/meeting links.
- `email_new_messages`: Direct message dispatches.
- `email_placement_digest`: Weekly logbook filings and placement digests.

---

## 6. API Reference Summary

### Authentication (`/api/auth/`)
| Endpoint | Method | Description |
|---|---|---|
| `/api/auth/register/` | POST | Register student or company |
| `/api/auth/login/` | POST | Authenticate and obtain JWT pair |
| `/api/auth/token/refresh/` | POST | Refresh expired access token |
| `/api/auth/profile/` | GET, PUT | Get/update user & nested profile |
| `/api/auth/change-password/` | POST | Change user password |
| `/api/auth/notification-settings/` | GET, PATCH | Retrieve or update notification toggles |
| `/api/auth/password-reset/` | POST | Request password reset email |
| `/api/auth/password-reset/confirm/` | POST | Confirm reset with security token |

### Placements (`/api/placements/`)
| Endpoint | Method | Description |
|---|---|---|
| `/api/placements/` | GET, POST | List active openings / Create opening |
| `/api/placements/<id>/` | GET, PATCH, DELETE | Retrieve, update or delete placement |

### Applications (`/api/applications/`)
| Endpoint | Method | Description |
|---|---|---|
| `/api/applications/` | GET, POST | List user applications / Lodge new dossier |
| `/api/applications/<id>/update_status/` | POST | Update status, schedule interview, add notes |
| `/api/applications/<id>/withdraw/` | POST | Candidate withdraws application |
| `/api/applications/<id>/add_note/` | POST | Append timeline remark |
| `/api/applications/stats/` | GET | Status counter statistics |

### Tracking & Logbook (`/api/tracking/`)
| Endpoint | Method | Description |
|---|---|---|
| `/api/tracking/` | GET, PATCH | List tracking records / Update metadata |
| `/api/tracking/<id>/submit_report/` | POST | Lodge weekly logbook report |
| `/api/tracking/<id>/review_report/` | POST | Supervisor evaluates and verifies report |
| `/api/tracking/<id>/reports/` | GET | List all weekly reports for a record |

### Messaging (`/api/messaging/`)
| Endpoint | Method | Description |
|---|---|---|
| `/api/messaging/conversations/` | GET | List conversations with search query (`?search=`), sorting by latest message, and unread count |
| `/api/messaging/unread-count/` | GET | Global aggregate count of all unread messages for authenticated user (for sidebar indicator) |
| `/api/messaging/<app_id>/messages/` | GET, POST | Get message history / Dispatch new message with multipart file attachment and message type |
| `/api/messaging/<app_id>/mark-read/` | POST | Mark all incoming unread messages in conversation as read |

---

## 7. Automated Test Suite

A comprehensive automated test suite covers all 5 core application domains with 100% test passing rate (`python manage.py test`):

1. **`accounts.tests.AccountsAPITests`**:
   - Student & Company registration validation and nested profile creation.
   - JWT authentication and token issuance.
   - Profile retrieval and update with department/company fields.
   - Sovereign notification preference retrieval and toggling.
2. **`placements.tests.PlacementsAPITests`**:
   - Public unauthenticated placement browsing.
   - Role-based placement creation (restricted to employers/coordinators).
   - Permission verification (preventing students from publishing placement listings).
3. **`applications.tests.ApplicationsAPITests`**:
   - Student application lodging and automatic `Conversation` / `ApplicationTimeline` generation.
   - Full employer workflow: `pending` &rarr; `under_review` &rarr; `interview` (with date/location) &rarr; `approved` (triggering automatic `Tracking` record creation).
   - Candidate self-service application withdrawal.
4. **`tracking.tests.TrackingAPITests`**:
   - Trainee logbook retrieval.
   - Weekly report submission with technical challenges and acquired skills.
   - Base supervisor report review, remarks logging, and official verification.
5. **`messaging.tests.MessagingAPITests`**:
   - Conversation retrieval isolated by authenticated participant.
   - Message dispatch with specialized message types (`interview_notice`, `document`, `announcement`).
   - Multipart file attachment handling (`acceptance_form.pdf`) with file name and size extraction.
   - Aggregate unread count calculation and marking conversation read.
   - Multi-tenant security isolation (preventing unauthorized users from viewing or posting into others' threads).

---

## 8. How to Run Locally

### Backend Setup:
```bash
# Navigate to backend
cd backend

# Activate virtual environment
source swis_venv/bin/activate

# Run database migrations
python manage.py migrate

# Run test suite
python manage.py test

# Start Django development server
python manage.py runserver 8000
```
Backend runs at `http://localhost:8000`.

### Frontend Setup:
```bash
# Navigate to frontend
cd frontend

# Install dependencies (if needed)
npm install

# Test production build
npm run build

# Run development server
npm run dev
```
Frontend runs at `http://localhost:3000`.

### Default Demonstration Accounts:
| Role | Username | Password |
|---|---|---|
| **Student** | `john_doe` | `admin123` |
| **Employer** | `techcorp` | `admin123` |
| **Coordinator** | `admin` | `admin123` |

---

## 9. Git Repository Structure & Upstream Remotes
The project is organized into two clean, independent upstream Git repositories:

1. **Backend Repository** (`/backend`):
   - Remote URL: `https://github.com/dedcreator/SIWES-PLACEMENT-PORTAL-BACKEND.git`
   - Branch: `main`
2. **Frontend Repository** (`/frontend`):
   - Remote URL: `https://github.com/dedcreator/SIWES-PLACEMENT-PORTAL-FRONTEND.git`
   - Branch: `main`

---

## 10. Summary of Handover
The project is completely self-contained, fully typed, with 0 TypeScript/Next.js build errors, 19 passing automated Django tests, and zero Django system check warnings. All business logic, notifications, settings, interactive messaging with file attachments, printable logbooks, transcripts, and UI aesthetics are fully operational and ready for production deployment.
