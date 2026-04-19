# 🏥 MediCore — Hospital Management System

Production-grade full-stack hospital management system.

**Backend**: FastAPI · PostgreSQL 16 · SQLAlchemy Async 2.0 · Argon2 · JWT · Alembic  
**Frontend**: React 18 · Vite · React Router · Axios  
**Deploy**: Render (backend + DB) · Vercel (frontend)

---

## Quick Start (Local)

### Prerequisites
- Python 3.11+
- Node 20+
- PostgreSQL 16
- Docker (optional)

### 1. Clone and configure

```bash
git clone https://github.com/YOUR_USERNAME/hospital-management.git
cd hospital-management
```

### 2. Backend setup

```bash
cd backend
cp .env.example .env
# Edit .env — set DATABASE_URL and SECRET_KEY

# Generate a strong secret:
python -c "import secrets; print(secrets.token_hex(32))"

pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
# → API running at http://localhost:8000
# → Swagger docs at http://localhost:8000/docs
```

### 3. Frontend setup

```bash
cd frontend
cp .env.example .env.local
# Set VITE_API_URL=http://localhost:8000/api/v1

npm install
npm run dev
# → http://localhost:5173
```

---

## Deploy to GitHub + Render + Vercel

### Step 1 — Push to GitHub

```bash
git init
git add .
git commit -m "feat: initial hospital management system"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/hospital-management.git
git push -u origin main
```

### Step 2 — Deploy Backend on Render

1. Go to [render.com](https://render.com) → New → Blueprint
2. Connect your GitHub repo
3. Render auto-detects `backend/render.yaml`
4. Set environment variables in the Render dashboard:
   - `SECRET_KEY` — generate with `python -c "import secrets; print(secrets.token_hex(32))"`
   - `CORS_ORIGINS` — add your Vercel frontend URL after step 3
   - `APP_ENV` — set to `production`
5. Click **Apply** — Render creates the web service + PostgreSQL database
6. Migrations run automatically on deploy via `alembic upgrade head`
7. Note your Render URL: `https://hospital-api.onrender.com`

### Step 3 — Deploy Frontend on Vercel

```bash
npm install -g vercel
cd frontend
vercel --prod
```

When prompted:
- Set `VITE_API_URL` = `https://hospital-api.onrender.com/api/v1`

Or via Vercel dashboard:
1. New Project → Import your GitHub repo
2. **Root Directory**: `frontend`
3. **Build Command**: `npm run build`
4. **Output Directory**: `dist`
5. **Environment Variables**: `VITE_API_URL` = your Render API URL
6. Deploy

### Step 4 — Update CORS on Render

After Vercel gives you a URL (e.g., `https://medicore.vercel.app`):
1. Go to Render dashboard → your API service → Environment
2. Set `CORS_ORIGINS` = `https://medicore.vercel.app`
3. Redeploy

---

## Project Structure

```
hospital-management/
├── backend/                    # FastAPI API
│   ├── app/
│   │   ├── core/              # config, security, database, exceptions
│   │   ├── models/            # 9 SQLAlchemy ORM models
│   │   ├── schemas/           # 10 Pydantic v2 schema files
│   │   ├── services/          # 6 business logic services
│   │   ├── dependencies/      # FastAPI DI: auth, db session
│   │   ├── api/v1/endpoints/  # 11 API routers
│   │   └── main.py            # App factory + lifespan
│   ├── alembic/               # Database migrations
│   ├── scripts/               # entrypoint.sh
│   ├── Dockerfile
│   ├── render.yaml            # Render deployment config
│   └── requirements.txt
│
├── frontend/                   # React + Vite SPA
│   ├── src/
│   │   ├── api/               # Axios client with interceptors
│   │   ├── components/        # Reusable UI + layout components
│   │   ├── context/           # Auth context + JWT management
│   │   ├── hooks/             # useApi hook
│   │   ├── pages/             # Patient / Doctor / Admin pages
│   │   ├── styles/            # Global CSS design system
│   │   ├── App.jsx            # Root router
│   │   └── main.jsx           # Entry point
│   ├── vercel.json            # Vercel SPA routing
│   └── package.json
│
├── .github/workflows/ci.yml   # GitHub Actions CI
└── README.md
```

---

## API Endpoints

| Method | Path | Role | Description |
|--------|------|------|-------------|
| POST | /api/v1/auth/register | Public | Register patient or doctor |
| POST | /api/v1/auth/login | Public | Login, receive JWT |
| GET | /api/v1/auth/me | Auth | Current user |
| GET | /api/v1/doctors/ | Public | Search doctors |
| GET | /api/v1/slots/available | Public | Available slots |
| POST | /api/v1/slots/generate | Doctor/Admin | Generate slots |
| POST | /api/v1/appointments/ | Patient | Book appointment (atomic) |
| GET | /api/v1/appointments/ | Auth (scoped) | List appointments |
| PATCH | /api/v1/appointments/{id}/cancel | Patient/Admin | Cancel |
| PATCH | /api/v1/appointments/{id}/confirm | Doctor/Admin | Confirm |
| PATCH | /api/v1/appointments/{id}/complete | Doctor/Admin | Complete |
| POST | /api/v1/payments/{id}/confirm | Auth | Process payment |
| GET | /api/v1/admin/stats | Admin | Dashboard stats |
| GET | /api/v1/audit-logs/ | Admin | Immutable audit trail |

Full interactive docs: `https://your-api.onrender.com/docs`

---

## Architecture Decisions

### Why Slot rows as the lock target?
`SELECT FOR UPDATE NOWAIT` on the `slots` table row means only ONE concurrent transaction can book a slot. All others get `OperationalError` instantly — converted to HTTP 409. Zero double-bookings, zero application-level race windows.

### Why Alembic instead of `create_all()`?
Every schema change is versioned, reversible, and CI-tested before hitting production. `alembic downgrade -1` lets you roll back any migration in < 30 seconds.

### Why `postgres://` URL conversion?
Render injects `DATABASE_URL` as `postgres://...`. asyncpg requires `postgresql+asyncpg://...`. The `async_database_url` property in `config.py` converts this automatically — no manual env var editing needed.

---

## Environment Variables

### Backend
| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `SECRET_KEY` | JWT signing key (64 hex chars) | Required |
| `CORS_ORIGINS` | Comma-separated allowed origins | `http://localhost:5173` |
| `APP_ENV` | `development`, `staging`, `production` | `development` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT expiry | `60` |
| `DOCS_URL` | Swagger UI path (empty to disable) | `/docs` |

### Frontend
| Variable | Description |
|----------|-------------|
| `VITE_API_URL` | Backend API base URL |
