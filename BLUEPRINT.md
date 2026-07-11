# inlineApp — Project Blueprint

## Overview
B2B SaaS for appointment scheduling. Minimalist queue and appointment management for frontline teams.

## Tech Stack
| Layer | Technology |
|-------|-----------|
| API | Python 3.12+, FastAPI, Uvicorn |
| Frontend | React 18+, Vite, TypeScript |
| Database | PostgreSQL 16 |
| ORM | Prisma (Python client via `prisma-client-python`) |
| Auth | JWT (access + refresh tokens) |
| Infra | Docker Compose, Nginx reverse proxy |

## Monorepo Structure
```
inlineApp/
├── api/                # FastAPI application
│   ├── app/
│   │   ├── main.py         # App entrypoint, CORS, lifespan
│   │   ├── core/           # Config, security, dependencies
│   │   ├── domains/        # Domain modules (see below)
│   │   └── middleware/      # Custom middleware (logging, rate-limit)
│   ├── prisma/
│   │   └── schema.prisma   # Single source of truth for DB schema
│   ├── tests/
│   └── pyproject.toml
├── web/                # React SPA
│   ├── src/
│   │   ├── api/            # API client (axios/fetch wrappers)
│   │   ├── components/     # Shared UI components
│   │   ├── domains/        # Domain modules (mirrors api/domains)
│   │   ├── hooks/          # Custom React hooks
│   │   └── routes/         # Route definitions
│   ├── package.json
│   └── vite.config.ts
├── docker/
│   ├── Dockerfile.api
│   ├── Dockerfile.web
│   └── nginx.conf
├── docker-compose.yml
└── AGENTS.md
```

## Domain Modules
Each domain is self-contained with its own routes, services, and schemas:
```
domains/
├── auth/       # Registration, login, token refresh, password reset
├── users/      # User profiles, roles (admin, manager, staff)
├── services/   # Service catalog (name, duration, price, availability)
└── bookings/   # Appointments, queues, status lifecycle, cancellations
```

## Database Strategy (Database-First with Prisma)
1. All schema changes happen in `api/prisma/schema.prisma`.
2. Workflow: edit schema → `prisma migrate dev` → generate client.
3. Never write raw SQL in application code; use Prisma client exclusively.
4. Migrations are version-controlled in `api/prisma/migrations/`.

## Authentication Flow
```
Client (SPA)                    API (FastAPI)
    │                               │
    │  POST /auth/login             │
    │──────────────────────────────>│
    │  { access_token, refresh_token, expires_in }
    │<──────────────────────────────│
    │                               │
    │  GET /bookings                │
    │  Authorization: Bearer <access>
    │──────────────────────────────>│
    │  200 OK / 401 → refresh flow  │
    │<──────────────────────────────│
```
- **Access token**: short-lived (15 min), carried in `Authorization` header.
- **Refresh token**: long-lived (7 days), stored in `httpOnly` cookie, used at `POST /auth/refresh`.
- Token payload: `{ sub: user_id, role, org_id, exp }`.
- API dependency `get_current_user()` decodes and validates on every protected route.

## Deployment (Home Lab)
```
                    ┌─────────────┐
  Internet ────────>│   Nginx     │ :443 (TLS termination)
                    │  (proxy)    │
                    └──────┬──────┘
                     ┌─────┴─────┐
                     │           │
              ┌──────▼──┐  ┌────▼─────┐
              │  web    │  │   api    │
              │ (static)│  │ (uvicorn)│
              │  :3000  │  │  :8000   │
              └─────────┘  └────┬─────┘
                                │
                          ┌─────▼─────┐
                          │ postgres  │
                          │  :5432    │
                          └───────────┘
```
- Single `docker-compose.yml` orchestrates all services.
- Nginx routes `/api/*` → api container, `/*` → web static files.
- PostgreSQL container on internal Docker network (not exposed to host).
- Volumes: `pg_data` for database persistence.

## Git-First Development
- All development happens in git. No uncommitted code is considered stable.
- `main` branch is always deployable. Feature work happens on `dev` or feature branches.
- Commit messages: lowercase, conventional style (e.g. `add prisma schema and core models`).
- One logical change per commit. Scaffold → config → feature → tests.

## Key Conventions
- **API versioning**: URL prefix `/api/v1/...`.
- **Error format**: `{ "detail": "message", "code": "ERROR_CODE" }`.
- **Pagination**: Cursor-based for bookings, offset for admin lists.
- **Time**: All timestamps stored as UTC, converted to tenant timezone on frontend.
- **Soft deletes**: `deleted_at` timestamp column on all domain tables.
