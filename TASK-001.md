# TASK-001: Bootstrap API with FastAPI + Prisma + Docker

## Objective
Get a running FastAPI connected to PostgreSQL via Prisma, with JWT auth scaffolding and Docker Compose orchestration.

## Sub-steps

### 1. Prisma Schema (`api/prisma/schema.prisma`)
- Datasource: postgresql, env DATABASE_URL
- Generator: client (prisma-client-python)
- Models:
  - `Organization`: id (UUID), name, created_at, updated_at, deleted_at
  - `User`: id (UUID), email (unique), password_hash, name, role (enum: ADMIN, MANAGER, STAFF), org_id (FK), created_at, updated_at, deleted_at
  - `RefreshToken`: id (UUID), token (unique), user_id (FK), expires_at, created_at, revoked

### 2. Dependencies (`api/pyproject.toml`)
- fastapi, uvicorn[standard], prisma-client-python, python-jose[cryptography], passlib[bcrypt], pydantic-settings, python-multipart, email-validator

### 3. Core Module (`api/app/core/`)
- `config.py`: Pydantic Settings — DATABASE_URL, JWT_SECRET, JWT_ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS
- `security.py`: create_access_token(), create_refresh_token(), decode_token(), hash_password(), verify_password()
- `deps.py`: get_current_user() dependency — decodes Bearer token, fetches user from Prisma

### 4. Auth Domain (`api/app/domains/auth/`)
- `router.py`: POST /api/v1/auth/register, POST /api/v1/auth/login, POST /api/v1/auth/refresh
- `schemas.py`: RegisterRequest, LoginRequest, TokenResponse (Pydantic models)

### 5. App Entrypoint (`api/app/main.py`)
- FastAPI(title="inlineApp API", version="1.0.0")
- CORS middleware (allow SPA origin)
- Lifespan: init Prisma client on startup, disconnect on shutdown
- Include auth router under /api/v1 prefix

### 6. Docker (`docker-compose.yml`, `docker/Dockerfile.api`)
- Services: api (uvicorn, port 8000), db (postgres:16, volume pg_data)
- Dockerfile.api: python:3.12-slim, install prisma + deps, copy app, run prisma generate + migrate deploy on start

## Verification
- `docker compose up` → API responds at `localhost:8000/docs`
- POST /api/v1/auth/register creates user
- POST /api/v1/auth/login returns access + refresh tokens
- GET /api/v1/auth/refresh with refresh token returns new access token

## Notes
- All timestamps UTC
- UUID primary keys
- Soft deletes via deleted_at
- API versioning: /api/v1/ prefix