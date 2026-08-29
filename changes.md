# SIWES Placement Register — Comprehensive Changelog & Improvements

## 1. Executive Summary of Improvements
This document details all business logic refinements, UI/UX upgrades, notification engine implementations, security hardening, bug fixes, and database migrations applied to the SIWES Placement Register project.

---

## 2. Backend & Business Logic Upgrades

### 2.1. SMTP-Powered Email Notification Engine
- **Engine Created**: Implemented `backend/accounts/emails.py` with custom paper-ledger responsive HTML templates (`#FBF9F3` paper tone, `#172554` header ink, monospace category eyebrows, stamped status badges, structured metadata tables, and primary call-to-action buttons).
- **Dual Format**: Every notification generates both formatted HTML and clean plain-text representations.
- **Event Handlers Implemented**:
  1. `send_welcome_email`: Triggered on user registration with login link and role particulars.
  2. `send_application_submitted_notifications`: Triggered on application filing to notify both student and company.
  3. `send_application_status_update_notification`: Dispatched on status transitions (under review, shortlisted, approved, rejected).
  4. `send_interview_invitation_notification`: Dispatched when an interview is scheduled with date, time, venue, and meeting links.
  5. `send_new_message_notification`: Dispatched when a message is sent in an application correspondence thread.
  6. `send_progress_report_notification`: Dispatched when a trainee submits their weekly logbook report.
  7. `send_password_reset_dispatch`: Dispatched when a password reset is requested with a direct token link.
- **Configurable Backend**: Added dynamic environment variables to `config/settings.py` (`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `DEFAULT_FROM_EMAIL`, `FRONTEND_URL`) with graceful fallback to `console.EmailBackend` in local development.

### 2.2. Notification Preferences Model & API
- **Model Created**: Added `NotificationPreference` model to `backend/accounts/models.py` with granular flags:
  - `email_application_updates` (Default: `True`)
  - `email_new_messages` (Default: `True`)
  - `email_interview_alerts` (Default: `True`)
  - `email_placement_digest` (Default: `True`)
- **Sovereign Opt-Out Logic**: Built `should_send_email(user, preference_key)` helper inside `emails.py` to check user settings before dispatching any email.
- **API Endpoints**:
  - `GET /api/auth/notification-settings/`: Retrieve active notification toggles.
  - `PATCH /api/auth/notification-settings/`: Real-time update of preference flags.

### 2.3. Accounts & Profile Management
- **Nested Serializer Updates**: Updated `UserProfileSerializer` to allow updating both basic user attributes (`first_name`, `last_name`, `email`, `phone`) and role-specific models (`Student`, `Company`) in a single transaction.
- **Password Management**:
  - Created `ChangePasswordSerializer` and `ChangePasswordView` (`POST /api/auth/change-password/`) with old password validation and minimum length checks.
- **Fixed Password Reset Bug**: Resolved missing `get_user_model` import in `CustomPasswordResetView` which previously caused a 500 internal server error.

### 2.4. Applications & Interview Workflow
- **Application Parameters**: `ApplicationViewSet.update_status` now properly accepts and persists `interview_date`, `interview_location`, `company_remarks`, and `notes`.
- **Slot Capacity Automation**: When an application is `approved`, the system checks available slots; if 0 slots remain, the placement status automatically updates to `filled`.
- **Withdraw Action**: Implemented `POST /api/applications/<id>/withdraw/` allowing students to formally withdraw pending or under-review applications.
- **Audit Timeline**: Every status transition logs `created_by`, `status_from`, `status_to`, timestamp, and remarks to `ApplicationTimeline`.

### 2.5. Training Logbook & Progress Review
- **Supervisor Remarks & Review Flag**: Added `supervisor_remarks` and `is_reviewed` to `ProgressReport` model.
- **Supervisor Review Endpoint**: Implemented `POST /api/tracking/<id>/review_report/` for company supervisors and coordinators to verify weekly reports.
- **Tenure Management**: Added support for updating `start_date`, `end_date`, `supervisor_name`, `supervisor_email`, and placement tracking status (`not_started`, `in_progress`, `completed`, `terminated`).

### 2.6. Messaging & Correspondence Upgrades
- **Attachment Support**: Added `attachment` (`FileField`), `attachment_name`, `attachment_size`, and `message_type` (`standard`, `interview_notice`, `document`, `announcement`) to `Message` model.
- **Multipart Upload Support**: Configured `MultiPartParser` on message views for sending PDF/Word documents and images.
- **Dedicated Unread Count API**: Created `GET /api/messaging/unread-count/` returning total unread messages for instant header/sidebar badges.
- **Mark Read API**: Created `POST /api/messaging/<application_id>/mark-read/` to immediately clear unread flags on thread focus.
- **Dynamic Search & Filter**: `GET /api/messaging/conversations/?search=` filters by applicant name, matriculation number, or company title.

---

## 3. Database Migrations Applied

1. **`accounts.0002_notificationpreference`**:
   - Created `NotificationPreference` model with foreign key to `User`.
2. **`messaging.0003_message_is_read`**:
   - Added `is_read` (boolean) to `Message` model.
3. **`messaging.0004_message_attachment_message_attachment_name_and_more`**:
   - Added `attachment`, `attachment_name`, `attachment_size`, and `message_type` fields.
4. **`tracking.0002_progressreport_is_reviewed_and_more`**:
   - Added `is_reviewed` (boolean) and `supervisor_remarks` (text) to `ProgressReport`.
5. **`tracking.0003_alter_tracking_options`**:
   - Configured deterministic default ordering on `Tracking` models.

---

## 4. Frontend & UX/UI Redesign

### 4.1. Design System Alignment ("Register" Paper-Ledger Spec)
- Replaced standard SaaS widgets with the official Paper-Ledger aesthetic:
  - Background: `#FBF9F3`
  - Deep Ink Blue Headings: `#172554` (Georgia serif)
  - Monospace Eyebrows: `ui-monospace` tracking `0.2em` uppercase
  - Stamped Status Badges: `-rotate-1` borders for status tags
  - Shared-Border Ledger Grids for summaries and statistics
  - Zero-padded numerals (`01`, `02`, `03`)

### 4.2. Page Improvements

#### 1. Landing Page (`app/page.tsx`)
- Completely overhauled from generic SaaS landing to official SIWES Registry Letterhead.
- Added institutional header, comparative audit ledger (Traditional paperwork deficiencies vs Placement Register protocol), tripartite role portals, and live SMTP notification architecture callouts.

#### 2. Settings Page (`app/dashboard/settings/page.tsx`)
- Connected live backend API for SMTP email notification preference toggles.
- Built working password change form with validation and instant feedback.
- Displayed verified account identity docket summary.

#### 3. Profile Page (`app/dashboard/profile/page.tsx`)
- Connected full personnel file editor with support for first/last name, phone, email, matriculation number, department, academic level, company name, industry, address, and website.

#### 4. Placements Page (`app/dashboard/placements/page.tsx`)
- Added real-time keyword search and status filter (`all`, `open`, `filled`, `closed`).
- Implemented a 4-step candidate lodgment modal for students (Placement review &rarr; Statement & CV upload &rarr; Confirmation &rarr; Receipt).
- Created placement creation form for employers and coordinators.

#### 5. Applications Page & Modal (`app/dashboard/applications/page.tsx` & `ApplicationDetailModal.tsx`)
- Added status filter tabs (`All`, `Pending`, `Under Review`, `Shortlisted`, `Interview`, `Approved`, `Rejected`, `Withdrawn`) with live counter badges.
- Rebuilt `ApplicationDetailModal` with 3 tabs:
  - **01. Application Dossier**: Student credentials, cover letter, resume download, and interview session particulars.
  - **02. History & Audit Log**: Full visual timeline of status transitions and notes.
  - **03. Quick Dispatch / Chat**: Direct message composer with instant feedback.
- Added interview scheduling fields (date/time, meeting link/location, remarks).
- Added student application withdrawal capability.

#### 6. Logbook & Tracking Page (`app/dashboard/tracking/page.tsx`)
- Trainees can log weekly reports with week number, core accomplishments, challenges, and new skills acquired.
- Supervisors can review and sign off on reports with evaluation remarks.
- Employers/coordinators can edit tenure dates and supervisor particulars.
- **Printable Official Logbook Export**: Integrated `printLogbook()` to generate institutional SIWES training sheets with signature lines.

#### 7. Messaging Page & Chat (`app/dashboard/messages/page.tsx` & `ChatWindow.tsx`)
- **Dual-Pane Register Layout**: Split screen with conversation master docket on left and active thread transcript on right.
- **Dynamic Search & Categorization**: Real-time filtering by text and filter tabs (`All`, `Unread`, `Interview`, `Approved`).
- **File Uploads & Previews**: Upload documents/resumes with chip preview, file size badges, and download links.
- **Quick Formal SIWES Responses**: Pre-canned response buttons for formal invitations, status updates, and acceptance confirmations.
- **Dossier Inspection Modal**: One-click opening of candidate dossier directly from conversation.
- **Printable Correspondence Transcript**: Generates official SIWES stamped correspondence transcripts for institutional records.
- **Sidebar Badge**: Live unread counter badge in sidebar with background polling.

#### 8. Executive Dashboard (`app/dashboard/page.tsx`)
- Executive summary ledger grid with zero-padded numerals.
- Fast registry navigation portals.
- Recent candidate lodgments and featured open placement tables.

#### 9. Sidebar Navigation (`components/layout/Sidebar.tsx`)
- Added live unread count indicator badge for Messages.
- Added **Logbook / Tracking** navigation link.

#### 10. Reset Password Page (`app/reset-password/page.tsx`)
- Wrapped search param reading in `<Suspense>` to ensure Next.js App Router static optimization compatibility.

---

## 5. Automated Test Suite

Implemented 19 automated unit & integration test cases across all apps:
- `accounts.tests.AccountsAPITests` (Student & Company registration, auth, profiles, notification preferences)
- `placements.tests.PlacementsAPITests` (Listing, creation permissions, role validation)
- `applications.tests.ApplicationsAPITests` (Lodgment, timeline logging, full interview/approval workflow, withdrawal)
- `tracking.tests.TrackingAPITests` (Weekly logbook filing, supervisor review & remarks)
- `messaging.tests.MessagingAPITests` (Direct messaging, file attachments, unread counters, mark read, tenant security)

---

## 6. Build & Test Verification
- **Frontend**: `npm run build` completed with `code: 0` (15/15 static pages successfully generated with 0 TypeScript errors).
- **Backend**: `python manage.py test` ran 19 tests with 100% pass rate (`OK`).
- **End-to-End Tests**: All notification handlers, application transitions, logbook submissions, and preferences successfully verified.
