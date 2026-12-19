# Student Management System Implementation Plan

## Overview

Build a local, demo-ready student management system with a React (Vite) frontend,
a Flask REST API, and SQLite. Admins manage students, courses, enrollments,
attendance, and marks; students can view only their own academic information.
Deliver the Must requirements first, keeping each milestone independently
testable and demoable.

## Scope

### Must

- **Authentication and authorization:** FR-AUTH-01 through FR-AUTH-05
- **Student management:** FR-STU-01, FR-STU-02, FR-STU-03, FR-STU-06, FR-STU-07,
  FR-STU-08
- **Course management:** FR-CRS-01 through FR-CRS-04
- **Enrollment:** FR-ENR-01 through FR-ENR-03
- **Student portal:** FR-PRT-01, FR-PRT-02, FR-PRT-05
- **Admin dashboard:** FR-DSH-01

### Should (after Must features)

- Student filters: FR-STU-04
- Course deletion and unenrollment: FR-CRS-05, FR-ENR-04
- Attendance entry and summaries: FR-ATT-01 through FR-ATT-04, FR-PRT-03
- Marks entry, grades, and student view: FR-MRK-01 through FR-MRK-04, FR-PRT-04
- Password change: FR-AUTH-06
- Recently added students: FR-DSH-03

### Could / deferred

- Student sorting and CSV export: FR-STU-05, FR-STU-09
- Students-by-department chart: FR-DSH-02
- Teacher role and other stretch goals in `requirements.md` section 10

If time is constrained, complete all Must requirements before any Should work.
Then defer Should work in this order: password change, unenrollment/course
deletion, filters, recent-student dashboard list, attendance, and marks. Do not
start Could work until the Must and selected Should acceptance checks pass.

## Technical decisions

- Use the fixed stack and layering in the supplied guides: React 18 with
  JavaScript, Vite, plain CSS, Flask 3, Flask-SQLAlchemy, SQLite, JWT, and
  Marshmallow.
- Keep the API under `/api/v1`; use the documented JSON envelopes and
  authorization rules.
- Follow the documented `backend/` and `frontend/` structures, with backend
  route → service → model separation and frontend API modules, contexts, pages,
  and reusable UI components.
- Use the in-memory SQLite test configuration and pytest for backend tests;
  validate the frontend with its lint and build commands.
- Treat `Student management system/` as the project boundary for this plan.
  Confirm the desired application/repository root and directory layout before
  setup if the project is to live elsewhere.
- The referenced `ui-ux-spec.md` was not present when this plan was drafted.
  Use the supplied frontend guidelines and requirements provisionally, and
  confirm the route/layout details before implementing page layouts.
- Keep all Could items out of the initial delivery. No new packages beyond the
  documented stack without approval.

## Milestones

Each task is intended to take about 15–30 minutes. Estimates include the
milestone's integration check and may change after the first working slice.
Backend tests and the matching manual acceptance check are part of each feature
milestone, not a final-only activity.

### M0 — Setup and walking skeleton (45 min)

**Goal:** Run the frontend and backend together, with the React page proving it
can call Flask.

- [x] Confirm project root, prerequisites, and required folders.
- [x] Set up the Flask app factory, config, CORS, and public health endpoint.
- [x] Create the Vite React app and configure the API URL and health request.
- [x] Run both servers and verify the browser shows “API OK” without CORS errors.
- [x] Add `.gitignore` and safe `.env.example` files; do not commit real secrets.

**Expected files:** `.gitignore`, `AGENTS.md` (if supplied), `README.md`,
`backend/run.py`, `backend/requirements.txt`, `backend/.env.example`,
`backend/app/__init__.py`, `backend/app/config.py`,
`backend/app/extensions.py`, `frontend/package.json`, `frontend/.env.example`,
`frontend/src/main.jsx`, `frontend/src/App.jsx`, health route/page files.

**Acceptance check:** Setup Guide section 5: `/api/v1/health` returns
`{"data":{"status":"ok"}}`; the React page displays “API OK”; both servers run
and the browser reports no CORS error.

### M1 — Database foundation and departments slice (45 min)

**Goal:** Load reproducible demo departments and show them through a working
authenticated API contract and frontend department selection.

- [x] Implement shared model foundations and database constraints from the schema.
- [x] Add a deterministic seed script with departments and the admin account.
- [x] Implement `GET /departments` and its response/error behavior.
- [x] Load departments in a small frontend check (for example, the student form
  department selector when that form is added, or a temporary setup view).
- [ ] Verify a fresh seed and a repeat seed produce usable demo data.

**Expected files:** `backend/seed.py`, `backend/app/models/`,
`backend/app/routes/department_routes.py`, `backend/app/services/`,
`backend/tests/`, `frontend/src/api/client.js`, department API module, and the
relevant form/page when introduced.

**Acceptance check:** `GET /api/v1/departments` returns the documented
department list; the seed provides the documented departments and demo admin.

### M2 — Authentication and authorization API (60 min)

**Goal:** Secure API requests with JWTs and enforce the documented role rules.

- [x] Add login and current-user schemas, services, and routes.
- [x] Add password hashing, 60-minute access tokens, and consistent login errors.
- [x] Add reusable role checks and JSON handlers for validation/JWT/not-found
  errors.
- [x] Test login success, invalid credentials, inactive users, missing tokens,
  and student access to an admin endpoint.
- [x] Verify responses match the API spec without exposing password hashes.

**Expected files:** `backend/app/models/user.py`, auth schemas/service/routes,
`backend/app/utils/security.py`, `backend/app/utils/errors.py`,
`backend/app/utils/responses.py`, `backend/tests/conftest.py`,
`backend/tests/test_auth.py`, `backend/tests/test_authorization.py`.

**Acceptance check:** FR-AUTH-01, FR-AUTH-04, and FR-AUTH-05; API spec sections
2 and 11. Invalid login always returns the same 401 message; unauthorized API
calls return 401 or 403 as specified.

### M3 — Login, session restore, and role-protected UI (60 min)

**Goal:** Let both roles sign in, retain their session on reload, and reach only
their permitted UI routes.

- [x] Add the shared Axios client and auth API functions.
- [x] Build AuthContext, login form, and session restoration through `/auth/me`.
- [x] Add protected routes and role-based redirects for admin and student users.
- [x] Implement logout and the 401/session-expired flow.
- [x] Test login, reload, logout/back navigation, and role redirects in a browser.

**Expected files:** `frontend/src/api/client.js`, `frontend/src/api/auth.js`,
`frontend/src/context/AuthContext.jsx`, `frontend/src/routes/`,
`frontend/src/pages/LoginPage.jsx`, `frontend/src/App.jsx`, and related CSS.

**Acceptance check:** FR-AUTH-01 through FR-AUTH-05; manual checklist
“Authentication” in `testing-and-acceptance.md`.

### M4 — Admin dashboard essentials (45 min)

**Goal:** Give admins a useful landing page backed by live database counts.

- [x] Add dashboard-stat service and admin-only API route.
- [x] Test active-student, course, enrollment, and department counts.
- [x] Build stat cards with loading, error, and empty/success states.
- [x] Verify a student cannot access the dashboard API or page.

**Expected files:** `backend/app/services/dashboard_service.py`,
`backend/app/routes/dashboard_routes.py`, dashboard tests,
`frontend/src/api/dashboard.js`, `frontend/src/pages/admin/DashboardPage.jsx`,
stat-card component and styles.

**Acceptance check:** FR-DSH-01; API spec section 10. Active student count
excludes inactive students.

### M5 — Student list, search, and pagination (60 min)

**Goal:** Let admins find students with case-insensitive search and usable
server-side pagination.

- [x] Add student model relationships and list serialization/schema.
- [x] Implement validated `q`, `page`, and `per_page` query parameters.
- [x] Add backend tests for pagination, search fields, empty results, and access.
- [x] Build the student table, 300 ms debounced search, and pagination controls.
- [x] Verify search resets to page 1 and list states cover loading/error/empty.

**Expected files:** student model/schema/service/routes,
`backend/tests/test_students.py`, `frontend/src/api/students.js`,
`frontend/src/pages/admin/StudentsListPage.jsx`, `frontend/src/hooks/`,
table/pagination/empty-state components and styles.

**Acceptance check:** FR-STU-02 and FR-STU-03; API spec section 4 and the
Students portion of `testing-and-acceptance.md`.

### M6 — Create student and one-time credentials (60 min)

**Goal:** Create a student and login account atomically, then disclose the
temporary password only once.

- [x] Implement student input validation and duplicate email/roll-number checks.
- [x] Create the user and student in one transaction with a hashed generated
  temporary password.
- [x] Test valid creation, duplicate conflicts, validation errors, and
  transaction rollback.
- [x] Build the controlled form with field errors and department selection.
- [x] Show the returned temporary password once with the exact warning and copy
  action; do not persist or log it.

**Expected files:** student schema/service/routes and tests,
`frontend/src/pages/admin/StudentFormPage.jsx`, validators, form components,
and related styles.

**Acceptance check:** FR-STU-01; API spec section 4; duplicate conflicts show
the field-specific messages and the UI shows the one-time password with
“Shown only once”.

### M7 — Student details and academic summary structure (45 min)

**Goal:** Give admins a student detail view with profile and available
course/attendance/marks sections.

- [x] Implement the admin-only student detail endpoint and serialization.
- [x] Add the detail page profile and department information.
- [x] Add course, attendance, and marks sections with clear empty states as
  their backing slices become available.
- [x] Test unknown student IDs, role restrictions, and empty academic records.

**Expected files:** student schema/service/routes and tests,
`frontend/src/api/students.js`, `frontend/src/pages/admin/StudentDetailPage.jsx`,
shared display components and styles.

**Acceptance check:** FR-STU-06; API spec section 4. Empty course/attendance/
marks data is shown as an empty state, not as an error or fabricated value.

### M8 — Edit, deactivate, and reactivate students (60 min)

**Goal:** Maintain student records without changing roll numbers or deleting
historical data.

- [x] Implement update and status-transition service operations.
- [x] Ensure changing email updates the linked login account.
- [x] Test immutable roll number, duplicate email, deactivation/login blocking,
  reactivation, and retained student data.
- [x] Add edit form behavior and read-only roll-number display.
- [x] Add confirmation dialog, status feedback, and success/error toasts.

**Expected files:** student service/schema/routes and tests,
`frontend/src/pages/admin/StudentFormPage.jsx`,
`frontend/src/pages/admin/StudentsListPage.jsx`, confirm dialog/toast components.

**Acceptance check:** FR-STU-07 and FR-STU-08; API spec section 4 and the
student edit/deactivation manual checks.

### M9 — Course list, create, and edit (60 min)

**Goal:** Let admins find and maintain courses while keeping course codes
immutable after creation.

- [ ] Implement course model/schema/service/routes and duplicate-code handling.
- [ ] Test list/search, creation, duplicate code, and update behavior.
- [ ] Build list, search, create, and edit screens with validated forms.
- [ ] Verify code is not editable on update and all list states work.

**Expected files:** course model/schema/service/routes, course tests,
`frontend/src/api/courses.js`, course list/form pages, validators, shared UI/CSS.

**Acceptance check:** FR-CRS-01, FR-CRS-02, and FR-CRS-04; API spec section 5.

### M10 — Course detail and enrollment (60 min)

**Goal:** Show an enrolled-student roster and let admins enroll eligible students.

- [ ] Implement course detail and enrolled-student endpoints.
- [ ] Implement enrollment create with active-student, existence, and duplicate
  checks.
- [ ] Test successful, duplicate, inactive-student, and not-found enrollment.
- [ ] Build the course detail roster and student picker; refresh the roster
  without a full page reload.
- [ ] Add course deletion only if the Must slices are complete and time permits.

**Expected files:** enrollment model/schema/service/routes and tests,
course service/routes/tests, `frontend/src/api/enrollments.js`,
`frontend/src/pages/admin/CourseDetailPage.jsx`, picker/confirm components.

**Acceptance check:** FR-ENR-01 through FR-ENR-03 and FR-CRS-03; API spec
sections 5 and 6. An inactive student cannot be enrolled; duplicates return
409.

### M11 — Student self-service profile and courses (45 min)

**Goal:** Let a student see their own profile and enrolled courses using
token-derived identity only.

- [ ] Implement `/me/profile` and `/me/courses` without accepting client IDs.
- [ ] Test student access, admin denial, and absence of cross-student identifiers.
- [ ] Build student home/profile and course list pages.
- [ ] Verify admin routes cannot be used as a substitute for student self-service.

**Expected files:** `backend/app/routes/me_routes.py`,
`backend/app/services/`, portal tests, `frontend/src/api/`,
`frontend/src/pages/student/MyProfilePage.jsx`,
`frontend/src/pages/student/MyCoursesPage.jsx`, route and layout components.

**Acceptance check:** FR-PRT-01, FR-PRT-02, and FR-PRT-05; API spec section 9.

### M12 — Student filters and recent dashboard list (45 min, Should)

**Goal:** Add the requested secondary discovery views after the core Must flows.

- [ ] Add student department, semester, and status filters combined with search.
- [ ] Add clear-filters behavior and test combined AND semantics.
- [ ] Add the latest-five students to the dashboard endpoint and page.
- [ ] Verify filters reset pagination and the recent list matches seeded data.

**Expected files:** student schema/service/routes/tests,
dashboard service/tests, student list page, dashboard page and API modules.

**Acceptance check:** FR-STU-04 and FR-DSH-03; API spec sections 4 and 10.

### M13 — Attendance entry and summaries (75 min, Should)

**Goal:** Record attendance for an enrolled course roster and show accurate
per-course summaries.

- [ ] Implement roster retrieval and atomic attendance upsert with validation.
- [ ] Test future-date rejection, active enrollment checks, and repeat-save
  behavior without duplicate rows.
- [ ] Build course/date selection, default-present roster, bulk shortcuts, and
  save/reload behavior.
- [ ] Add admin and student attendance summaries, including the no-classes case.
- [ ] Verify percentages are rounded to one decimal and Low means below 75%.

**Expected files:** attendance model/schema/service/routes, student summary
service as needed, attendance tests, `frontend/src/api/attendance.js`,
admin attendance page, student attendance page, shared styles.

**Acceptance check:** FR-ATT-01 through FR-ATT-04 and FR-PRT-03; API spec
sections 7 and 9.

### M14 — Marks entry, grades, and student view (75 min, Should)

**Goal:** Save assessment marks in bulk and show computed course percentages
and grades to admins and students.

- [ ] Implement marks roster and atomic upsert with assessment/range validation.
- [ ] Unit-test grade boundaries, aggregate percentage, and no-marks behavior.
- [ ] Build assessment selection and bulk marks entry with field-level errors.
- [ ] Add admin and student marks views and verify persisted values after reload.

**Expected files:** mark model/schema/service/routes, grade calculation utility,
marks tests, `frontend/src/api/marks.js`, admin marks page,
student marks page, constants and styles.

**Acceptance check:** FR-MRK-01 through FR-MRK-04 and FR-PRT-04; API spec
sections 8 and 9.

### M15 — Password change and optional Should operations (45 min, Should)

**Goal:** Complete account maintenance and safe unenrollment where time permits.

- [ ] Implement and test own-password change with current-password verification.
- [ ] Add the password-change form and field-level errors if included.
- [ ] If time permits, implement confirmed unenrollment and cascading attendance/
  marks cleanup; test that history for other enrollments is unaffected.
- [ ] If time permits, implement course deletion only when there are no
  enrollments.

**Expected files:** auth schema/service/routes and tests,
`frontend/src/api/auth.js`, account/settings page or form,
enrollment/course services and tests, course detail UI if optional operations
are included.

**Acceptance check:** FR-AUTH-06, FR-ENR-04, and FR-CRS-05, only for the
operations included in the agreed scope.

### M16 — Acceptance, accessibility, and handoff (60 min)

**Goal:** Verify the integrated app against the required manual checks and
prepare it for another student to run and demo.

- [ ] Run all backend tests, frontend lint, and production build.
- [ ] Complete the manual checklist for every implemented requirement and
  record any intentionally deferred items.
- [ ] Check 360 px, 768 px, and 1280 px layouts, keyboard operation, labels,
  focus, contrast, loading/error/empty states, and browser console.
- [ ] Confirm generic server errors, no committed secrets, role/ownership checks,
  and no sensitive response fields.
- [ ] Update README setup/demo instructions and capture the required screenshots.
- [ ] Rehearse the five-minute demo and update the progress log.

**Expected files:** relevant tests and styles, root `README.md`,
`testing-and-acceptance.md` progress/check marks, and `plan.md`.

**Acceptance check:** All applicable checks in `testing-and-acceptance.md`;
`pytest -q`, `npm run lint`, and `npm run build` pass; README supports a fresh
local setup.

## Risks and unknowns

- **Missing UI specification:** `ui-ux-spec.md` is referenced but absent.
  Confirm page routes/layout details before implementing page-level UI.
- **Project layout:** The current project folder contains the supplied Markdown
  documents only. Confirm whether setup files should be created in this folder
  or another project directory before M0.
- **Time versus scope:** The documented Must and Should scope may exceed the
  stated 10-hour build window. Complete Must work first and apply the deferral
  order above rather than compressing tests.
- **SQLite cascade behavior:** Enable SQLite foreign keys or explicitly remove
  child rows; test unenrollment cleanup before relying on database cascade.
- **Temporary password handling:** Return it only in the create response and
  show it once in the UI; never persist or log it.
- **JWT in local storage:** This is the documented learning-project trade-off.
  Avoid unsafe HTML rendering, never log tokens, and enforce authorization in
  the API regardless of UI visibility.
- **Schema changes:** `db.create_all()` does not migrate existing databases.
  Use the documented reset/seed workflow during development and avoid applying
  it to any database with data to preserve.

## Progress log

- Plan drafted from the supplied requirements, API, schema, setup, workflow,
  frontend, backend, and testing documents; approved before implementation.
- M0 complete: Python 3.13, Flask health endpoint, Vite/React health screen,
  restricted CORS, and local setup files are in place. Backend test, frontend
  lint/build, and browser API check pass.
- Next: M1 database foundation and departments slice. Confirm the missing
  `ui-ux-spec.md` before implementing page layouts.
