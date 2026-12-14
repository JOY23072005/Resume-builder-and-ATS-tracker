# Resume Builder AI

> A full-stack AI-powered Resume Builder built with React, FastAPI and PostgreSQL.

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
- Classic and Modern templates with compact / comfortable / spacious density
- Public resume sharing by slug (opt-in)
- **Synchronous PDF export** via HTML -> PDF (WeasyPrint, xhtml2pdf fallback)
- Ownership checks on every read/write/export endpoint

### AI Features

All AI endpoints live in the same FastAPI service and call Gemini synchronously
(no background job queue):

- `POST /ai/ats-score` - ATS score, matched/missing keywords, suggestions
- `POST /ai/suggest` - section-specific bullet suggestions
- `POST /ai/summary` - professional summary generation
- `POST /ai/parse-resume` - PDF / DOCX / LaTeX resume parsing and section detection
- `POST /ai/parse-jd` - structured job-description extraction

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
- aiosmtplib (Gmail SMTP)
- Jinja2 + WeasyPrint / xhtml2pdf
- PyMuPDF, python-docx, TexSoup
- google-genai (Gemini)

There is **no Node/Express server, no Redis, no BullMQ, no worker process and no
job-application automation**.

## Architecture

```text
React frontend (Vite)
   |  auth, resume CRUD, export, AI
   v
FastAPI service  ------------------>  PostgreSQL
   |  JWT httpOnly cookie               users, resumes, resume_data, otp_codes
   |  ownership checks
   |  Jinja2 templates + WeasyPrint (synchronous)
   |  Gemini AI (ATS, suggestions, parsing)
   v
PDF bytes streamed directly to the browser
```

PDF export is rendered in-request under a semaphore (`PDF_CONCURRENCY`) with a
timeout (`PDF_TIMEOUT_MS`). Nothing is written to disk and there is no polling.

## Folder Structure

```text
backend/
  app/
    main.py                 # FastAPI app factory, CORS, lifespan
    core/                   # config, async DB, security, errors, logging
    models/                 # User, Resume, ResumeData, OtpCode
    schemas/                # Pydantic request/response models
    api/
      deps.py               # cookie JWT dependency
      routes/               # auth, user, resume, ai
    services/
      auth_service.py
      resume_service.py
      email_service.py
      google_service.py
      pdf/                  # HTML -> PDF renderer, layout presets, templates
      ai/                   # Gemini client, prompts, operations
      parsers/              # PDF, DOCX, LaTeX resume parsers
    templates/resume/       # classic.html, modern.html, _macros.html
  alembic/                  # initial schema migration
  tests/                    # pytest suite
  pyproject.toml
  Dockerfile
  .env.example
Frontend/
  src/                      # React app
docker-compose.yml          # Postgres + FastAPI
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
| PUT | `/resume/{id}` (auth) | Update metadata + all sections |
| DELETE | `/resume/{id}` (auth) | Delete resume |
| PATCH | `/resume/{id}/public` (auth) | Toggle public visibility |
| GET | `/resume/r/{slug}` | Public resume (no auth) |
| POST | `/resume/{id}/export` (auth) | Streams `application/pdf` bytes |

### AI

| Method | Endpoint |
| ------ | -------- |
| POST | `/ai/ats-score` (auth) |
| POST | `/ai/suggest` (auth) |
| POST | `/ai/summary` (auth) |
| POST | `/ai/parse-resume` (auth, multipart `file`) |
| POST | `/ai/parse-jd` (auth) |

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
- Uploaded parser files are capped at 10 MB and parsed in memory
- AI endpoints are rate-limited per user with an in-process sliding window

## Environment Variables

### Backend (`backend/.env`)

See `backend/.env.example`:

```env
ENV=development
PORT=8000
CLIENT_URL=http://localhost:5173
AUTO_CREATE_TABLES=true
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/resume_builder
DB_SSL=false
DB_CA_PATH=
JWT_SECRET=
JWT_EXPIRES_DAYS=7
GOOGLE_CLIENT_ID=
EMAIL_USER=
EMAIL_PASS=
SMTP_HOST=smtp.gmail.com
SMTP_PORT=465
EMAIL_FROM=
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.0-flash
AI_RATE_LIMIT=30
AI_RATE_WINDOW_SECONDS=60
PDF_CONCURRENCY=2
PDF_TIMEOUT_MS=15000
PDF_ENGINE=auto
```

Notes:

- Plain `postgresql://` / `postgres://` URLs (as used by the old Node server)
  are accepted and converted to `postgresql+asyncpg://`.
- Set `DB_SSL=true` for hosted Postgres; set `DB_CA_PATH` to verify a CA bundle.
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
cp .env.example .env   # fill in secrets
uvicorn app.main:app --reload --port 8000
```

On a fresh database, tables are created at startup (`AUTO_CREATE_TABLES=true`)
or via `alembic upgrade head`. For an existing database that already matches
the schema, use `alembic stamp head`.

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
resume CRUD/ownership, synchronous PDF export, AI endpoints, and parsers.

## Docker

```bash
docker compose up --build
```

Runs PostgreSQL and the FastAPI backend (WeasyPrint dependencies are installed
in the backend image).

## Migration Notes

- The legacy Node/Express backend, Redis/BullMQ queues, Puppeteer worker, and
  standalone `resume-ai-service` microservice were removed.
- API paths and response shapes were kept compatible with the React frontend;
  the only intentional client change is direct blob download from
  `POST /resume/{id}/export`.
- `DELETE /resume/{id}` and `PATCH /resume/{id}/public` now enforce ownership.

## License

MIT
