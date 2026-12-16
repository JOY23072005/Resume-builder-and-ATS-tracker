# RAI · Resume Builder AI

> A full-stack AI resume workspace: ATS scoring, grounded AI rewriting, clean
> PDF export and profile-aware job matching. Built with React, FastAPI and
> PostgreSQL, with a warm paper / deep teal design language shared by the app
> and its transactional email.

**Status:** Active development

## Features

### Authentication

- JWT authentication using **HttpOnly cookies**
- Secure cookie-based session management
- Email/password signup and login
- Google OAuth login (Google ID token verification)
- Email verification with OTP
- Forgot password with OTP
- Logout endpoint clears the authentication cookie

### Resume Management

- Create, edit, list and delete resumes
- Multiple resumes per user
- Classic, Modern and Minimal templates with compact / comfortable / spacious
  density and six muted accent colours (ink, navy, blue, teal, green, plum)
- **PDF-accurate previews** - the editor pane renders your draft with the
  exporter's own HTML, so edits show up in the real layout
- **Design & export dialog** - "Continue & export" compares each
  template/density on a fixed sample resume, then saves that design and exports
  the PDF exactly as previewed
- Public resume sharing by slug (opt-in)
- **Synchronous PDF export** via HTML -> PDF (WeasyPrint, xhtml2pdf fallback)
- Ownership checks on every read/write/export endpoint

### AI Features

All AI endpoints live in the same FastAPI service and call Gemini synchronously
(no background job queue):

- `POST /ai/ats-score` - ATS score, matched/missing keywords, suggestions
- `POST /ai/review` - match score breakdown + per-bullet/paragraph fixes with score boosts
- `POST /ai/suggest` - section-specific bullet suggestions
- `POST /ai/summary` - professional summary generation
- `POST /ai/parse-resume` - PDF / DOCX / LaTeX resume parsing and section detection
- `POST /ai/parse-jd` - structured job-description extraction

### Job Matching

- Live remote listings from public Remotive and Arbeitnow APIs (no API key)
- Ranked against keywords extracted from the user's resume
- `GET /jobs/matches` returns match scores, matched skills and a curated fallback
- Short in-process cache keeps provider traffic low; no queue or worker process

## Tech Stack

### Frontend

- React 19 (Vite)
- Tailwind CSS
- React Router
- Axios
- React Hot Toast
- Lucide Icons

### Backend

- Python 3.12
- FastAPI + Uvicorn
- SQLAlchemy 2 (async) + asyncpg
- Alembic
- PostgreSQL
- Pydantic v2 / pydantic-settings
- bcrypt + PyJWT
- google-auth
- httpx → Brevo transactional email API
- Jinja2 + WeasyPrint / xhtml2pdf
- PyMuPDF, python-docx, TexSoup
- google-genai (Gemini)

There is **no Node/Express server, no Redis, no BullMQ, no worker process and no
job-application automation**.

## Architecture

```text
React frontend (Vite)
   |  auth, resume CRUD, export, AI, job matches
   v
FastAPI service  ---TLS + CA------->  Aiven PostgreSQL
   |  JWT httpOnly cookie               users, resumes, resume_data, otp_codes
   |  ownership checks
   |  Jinja2 templates + WeasyPrint (synchronous)
   |  Gemini AI (ATS, suggestions, parsing)
   |  Remotive + Arbeitnow public APIs (jobs)
   v
PDF bytes streamed directly to the browser
```

PDF export is rendered in-request under a semaphore (`PDF_CONCURRENCY`) with a
timeout (`PDF_TIMEOUT_MS`). Nothing is written to disk and there is no polling.

Production uses the existing Aiven PostgreSQL (`defaultdb`) over TLS with the
bundled project CA. There is no database container in the default Docker stack.

## Folder Structure

```text
backend/
  app/
    main.py                 # FastAPI app factory, CORS, lifespan
    prompts.py              # all AI prompt text (edit here to tune AI behaviour)
    core/                   # config, async DB, security, errors, logging
    models/                 # User, Resume, ResumeData, OtpCode
    schemas/                # Pydantic request/response models
    api/
      deps.py               # cookie JWT dependency
      routes/               # auth, user, resume, ai, jobs
    services/
      auth_service.py
      resume_service.py
      email_service.py
      email_templates.py    # RAI branded transactional emails
      jobs_service.py       # live job boards + profile ranking
      google_service.py
      pdf/                  # HTML -> PDF renderer, layout presets, templates
      ai/                   # Gemini client and operations
      parsers/              # PDF, DOCX, LaTeX resume parsers
    schemas/jobs.py         # job listing + match response models
    templates/resume/       # classic.html, modern.html, minimal.html, _macros.html
  alembic/                  # schema migrations (0002 adds the accent column)
  certs/ca.pem              # public Aiven project CA
  tests/                    # pytest suite
  pyproject.toml
  Dockerfile
  .env.example
Frontend/
  src/                      # React app
docker-compose.yml          # FastAPI -> Aiven (no database container)
docker-compose.local.yml    # optional local Postgres for offline development
```

## API

All error responses use the envelope `{ "success": false, "message": "..." }`.

### Auth

| Method | Endpoint |
| ------ | -------- |
| POST | `/auth/signup` |
| POST | `/auth/login` |
| POST | `/auth/logout` (auth) |
| POST | `/auth/send-verification-otp` |
| POST | `/auth/verify-email` |
| POST | `/auth/forgot-password` |
| POST | `/auth/verify-reset-otp` |
| POST | `/auth/reset-password` |
| POST | `/auth/google` |

### User

| Method | Endpoint |
| ------ | -------- |
| GET | `/user/me` (auth) |

### Resume

| Method | Endpoint | Notes |
| ------ | -------- | ----- |
| POST | `/resume` (auth) | Create resume, auto-title `Resume N` |
| GET | `/resume` (auth) | List resumes |
| GET | `/resume/{id}` (auth) | Joined resume + data |
| PUT | `/resume/{id}` (auth) | Update metadata, design (template/density/accent) + all sections |
| DELETE | `/resume/{id}` (auth) | Delete resume |
| PATCH | `/resume/{id}/public` (auth) | Toggle public visibility |
| GET | `/resume/r/{slug}` | Public resume (no auth) |
| POST | `/resume/preview` (auth) | HTML for the in-app preview (same renderer as the PDF) |
| POST | `/resume/{id}/export` (auth) | Streams `application/pdf` bytes |

`/resume/preview` returns the HTML the PDF exporter would produce. Send a
`resume` payload to preview an unsaved editor draft; omit it to render the fixed
sample resume the design dialog shows. `template` (`classic`/`modern`/`minimal`),
`density` (`compact`/`comfortable`/`spacious`) and `accent`
(`ink`/`navy`/`blue`/`teal`/`green`/`plum`) override the design; unknown values
are rejected with `422`.

### AI

| Method | Endpoint |
| ------ | -------- |
| POST | `/ai/ats-score` (auth) |
| POST | `/ai/review` (auth) |
| POST | `/ai/suggest` (auth) |
| POST | `/ai/summary` (auth) |
| POST | `/ai/parse-resume` (auth, multipart `file`) |
| POST | `/ai/parse-jd` (auth) |

### Jobs

| Method | Endpoint | Notes |
| ------ | -------- | ----- |
| GET | `/jobs/matches` (auth) | Ranks live jobs against a resume |

Query parameters: `resume_id` (optional, defaults to the most recently updated
resume), `query` (optional free-text filter, max 120 chars) and `limit`
(1–30, default 12). Listings come from the public Remotive and Arbeitnow APIs,
are cached in-process (`JOBS_CACHE_SECONDS`) and fall back to a curated set
when a provider is unavailable. Each job includes `match_score` (0–100) and
`matched_skills` derived from the resume.

### Health

| Method | Endpoint |
| ------ | -------- |
| GET | `/` |
| GET | `/health` |

## Security

- HttpOnly cookies (`jwt`), `SameSite=None` + `Secure` in production, `Lax` in development
- Passwords hashed with bcrypt (existing bcryptjs hashes remain valid)
- Server-side JWT verification (`HS256`, payload key `userId`, 7-day expiry)
- CORS restricted to `CLIENT_URL` with credentials enabled
- Ownership checks scope every resume read/write/export/AI call to its owner
- Google ID token verification via `google-auth`
- Resume templates HTML-escape all user data
- Preview HTML is rendered inside a sandboxed iframe without script permission
- Uploaded parser files are capped at 10 MB and parsed in memory
- AI endpoints are rate-limited per user with an in-process sliding window

## Environment Variables

### Backend (`backend/.env`)

See `backend/.env.example`:

```env
ENV=development
CLIENT_URL=http://localhost:5173
AUTO_CREATE_TABLES=false

# Either DATABASE_URL (takes precedence) or the discrete DB_* values.
# DATABASE_URL=
DB_HOST=
DB_PORT=5432
DB_USER=
DB_PASSWORD=
DB_NAME=defaultdb
DB_SSL=true
DB_CA_PATH=certs/ca.pem
DB_POOL_SIZE=5
DB_MAX_OVERFLOW=5
DB_POOL_TIMEOUT=30
DB_POOL_RECYCLE=1800

JWT_SECRET=
JWT_EXPIRES_DAYS=7
GOOGLE_CLIENT_ID=

# Brevo transactional email (replaces Gmail SMTP)
BREVO_API_KEY=
EMAIL_FROM=
EMAIL_FROM_NAME=RAI Resume Builder
# BREVO_API_URL=https://api.brevo.com/v3/smtp/email
BREVO_VALIDATE_SENDER=true

OTP_EXPIRY_MINUTES=10

GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.0-flash
AI_RATE_LIMIT=30
AI_RATE_WINDOW_SECONDS=60

# Job matching (public boards, in-process cache)
JOBS_TIMEOUT_SECONDS=8
JOBS_CACHE_SECONDS=600

PDF_CONCURRENCY=2
PDF_TIMEOUT_MS=15000
PDF_ENGINE=auto
```

Notes:

- The old Node `DB_HOST`/`DB_PORT`/`DB_USER`/`DB_PASSWORD`/`DB_NAME` variables are
  still supported, so an existing `.env` connects without changes.
- Plain `postgresql://` / `postgres://` URLs (as used by the old Node server)
  are accepted and converted to `postgresql+asyncpg://`; a `sslmode` query
  parameter is honoured and removed before asyncpg sees it.
- TLS is automatic for remote hosts and uses `DB_CA_PATH` with certificate and
  hostname verification. Set `DB_SSL=false` only for local Postgres; the app
  fails fast if TLS is needed but the CA file is missing.
- `ENV=production` enables secure cookies and refuses to start with the default
  `JWT_SECRET`.
- `AUTO_CREATE_TABLES` defaults to `false`; use Alembic for schema changes.
- Email uses the Brevo transactional API (`BREVO_API_KEY`, `EMAIL_FROM` must be
  a verified sender). If email settings are absent, delivery is skipped in dev.
- `PDF_ENGINE=auto` uses WeasyPrint when its native libraries are present and
  falls back to xhtml2pdf otherwise. Use Docker/Linux for WeasyPrint.

### Frontend (`Frontend/.env`)

```env
VITE_BACKEND_URL=http://localhost:8000
VITE_GOOGLE_CLIENT_ID=
```

## Local Setup

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # fill in Aiven DB_* (or DATABASE_URL) and secrets
uvicorn app.main:app --reload --port 8000
```

The backend connects to the existing Aiven PostgreSQL (`defaultdb`) over TLS.
The Alembic history mirrors that live schema:

```bash
# Existing Aiven database that already matches revision 0001
alembic stamp 0001_initial

# Then apply later revisions (0002 adds resumes.accent)
alembic upgrade head
```

Do not skip `upgrade head` on an existing database: the accent column is added
by `0002_accent`, and resumes without it fall back to blue but cannot store a
choice.

Never run `alembic downgrade` against Aiven: `defaultdb` is shared with
unrelated tables (`api_clients`, `chat_logs`, `chat_requests`,
`client_model_access`, plus legacy `ats_scores`/`email_verifications`) that this
app does not manage.

### Frontend

```bash
cd Frontend
npm install
npm run dev
```

### Tests

```bash
cd backend
pytest
```

The suite uses an in-memory-style SQLite database per test and covers auth,
resume CRUD/ownership, synchronous PDF export, AI endpoints, and parsers. SMTP
failures are tested with mocked transports (including the `502` + OTP cleanup
path), so the suite never contacts a real mail server.

## Docker

```bash
docker compose up --build
```

Runs **only the FastAPI backend** (WeasyPrint dependencies are installed in the
image) and reads `backend/.env` to connect to Aiven. There is no Postgres
container in the default stack. The image runs as a non-root user, bundles the
Aiven CA at `/app/certs/ca.pem`, and exposes a `/health` Docker healthcheck.

For offline development with a throwaway local database:

```bash
docker compose -f docker-compose.local.yml up --build
```

That override starts a local Postgres and sets `DATABASE_URL`, `DB_SSL=false`,
and `AUTO_CREATE_TABLES=true` for the backend only.

## Troubleshooting

### Google sign-in shows nothing / "origin is not allowed for the given client ID"

The browser console shows `[GSI_LOGGER]: The given origin is not allowed for the
given client ID.` and Google returns `403` for its button config. The OAuth client
does not trust the page you are running on. Fix it in Google Cloud:

1. **APIs & Services → Credentials → OAuth 2.0 Client IDs** and open the client
   whose ID is in `Frontend/.env` (`VITE_GOOGLE_CLIENT_ID`) and `backend/.env`
   (`GOOGLE_CLIENT_ID`). It must be of type **Web application**.
2. Under **Authorized JavaScript origins** add every origin you serve from,
   scheme and port included and with no trailing slash:
   - `http://localhost:5173` (Vite dev)
   - `https://app.example.com` (production frontend, once deployed)
   `http://localhost:8000` is **not** needed; only the page origin matters.
3. Save, wait a couple of minutes, then hard-reload the app. The Identity
   Services script caches its config per page load.
4. While the OAuth consent screen is in **Testing**, add your Google account under
   **Test users**; otherwise Google refuses the sign-in after account selection.

No redirect URI is required for the JavaScript button flow. `VITE_GOOGLE_CLIENT_ID`
is compiled in at startup, so restart `npm run dev` after changing it, and
rebuild the frontend after changing it for a deployment.

If the backend rejects the credential it now answers `401` with
`Google sign-in could not be verified` (previously a generic `500`), and the
server log records the underlying `google-auth` error.

### Sign-in fails with "Token used too early ... check your clock" in the log

The Google popup completes (account chooser, consent, credential) and
`POST /auth/google` still answers `401`, while the log shows:

```
Google credential rejected (InvalidValue): Token used too early, 1797361030 < 1797361032
```

The computer is only seconds behind Google — but `google-auth` compares the
token's `iat` claim with **zero tolerance** by default, so even a 1–3 second lag
is enough. The verifier now passes `clock_skew_in_seconds=60`
(`app/services/google_service.py`), which is safe because Google ID tokens are
valid for an hour. Enabling OS time sync is still worthwhile so certificates and
other signed requests stay healthy:

```powershell
Set-Service w32time -StartupType Automatic
Start-Service w32time
w32tm /resync /force   # Administrator PowerShell
```

Note that the `[GSI_LOGGER]: The given origin is not allowed` message and a `403`
on `accounts.google.com/gsi/button` can appear while sign-in works anyway; the
`POST /auth/google` status in the Network tab is the result that matters.

### OTP email returns 502 / "Unable to send email right now"

The API returns `502` and deletes the unsent OTP when Brevo delivery fails, so a
bad mail configuration cannot leave a valid code behind. Check the key and
sender without printing secrets:

```bash
cd backend
python scripts/check_email.py          # validate BREVO_API_KEY (read-only)
python scripts/check_email.py --send   # also send a test email to EMAIL_FROM
```

Create the v3 API key at Brevo → **SMTP & API → API Keys** (prefix `xkeysib-`)
and set `BREVO_API_KEY`. `EMAIL_FROM` must be an **active sender** under
**Senders & IP → Senders**, or an address on an authenticated domain.

Important: Brevo can accept the API call with a `2xx` and then reject the message
asynchronously (`error: sender ... is not valid`). With
`BREVO_VALIDATE_SENDER=true` (default) the backend checks active senders and
authenticated domains first, so an invalid `EMAIL_FROM` returns `502` instead of
a false “sent”. The server log records Brevo's status/code/message only, never
the API key. You can also inspect delivery events in
**Brevo → Transactional → Logs**.

## Migration Notes

- The legacy Node/Express backend, Redis/BullMQ queues, Puppeteer worker, and
  standalone `resume-ai-service` microservice were removed.
- API paths and response shapes were kept compatible with the React frontend;
  the only intentional client change is direct blob download from
  `POST /resume/{id}/export`.
- `DELETE /resume/{id}` and `PATCH /resume/{id}/public` now enforce ownership.
- Models, services, and the Alembic baseline were aligned with the live Aiven
  schema: `timestamp without time zone` (naive UTC), nullable columns/defaults,
  `otp`/`purpose`/`density` column widths, unique `google_id`, and the 5-entry
  `section_order` default so new resumes render their sections in the editor.
- Saving a resume now always bumps `resumes.updated_at`, matching the old Node
  behaviour for content-only edits.
- `/health` returns `503` with the error envelope when the database is
  unreachable and logs only the failure type (no connection strings).
- Transactional email moved from Gmail SMTP (`aiosmtplib`) to the Brevo v3 HTTP
  API (`BREVO_API_KEY` + verified `EMAIL_FROM`). Delivery failures still return
  `502` and delete the unsent OTP; tests use `httpx.MockTransport`.

## License

MIT
