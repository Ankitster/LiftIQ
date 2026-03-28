# LiftIQ

LiftIQ is an AI-assisted workout logging app for weight trainers. The project is designed to help users log sessions quickly, track progress over time, and receive smart training support through a FastAPI backend, PostgreSQL data model, and an Expo-based mobile frontend.

## Project Overview

This repository contains the full LiftIQ codebase:

- `frontend/` for the React Native + Expo app
- `backend/` for the FastAPI API, database models, and migrations
- `docs/` for product, API, database, and architecture specifications

The current implementation focus has been backend-first so core APIs and data foundations are stable before UI integration.

## Current Progress

Core implementation is complete through **Task T14 (Core API)**.

- Foundation completed (project setup, DB wiring, auth middleware, seeding)
- Core API completed (profile, onboarding, exercises, workouts, set logging, PR logic)
- Frontend development now moves to screen-by-screen implementation (starting from T15)

## Tech Stack

### Backend (Primary Focus So Far)

- Python 3.12+
- FastAPI
- SQLAlchemy v2
- Alembic
- Pydantic v2
- PostgreSQL
- python-jose (Supabase JWT validation)

### Auth and Data Platform

- Supabase Auth (JWT-based user identity)
- PostgreSQL schema aligned to `docs/database-schema.md`

### Frontend Foundation (Initialized)

- React Native + Expo SDK 52
- Expo Router
- TypeScript (strict mode)
- Zustand + TanStack Query
- react-native-mmkv

## Features Implemented

### Backend APIs

- `GET /api/v1/health` (service health check)
- JWT auth dependency with token validation (`Authorization: Bearer <token>`)
- Profile APIs:
  - `GET /api/v1/profile`
  - `POST /api/v1/profile` (upsert)
- Onboarding APIs:
  - `GET /api/v1/onboarding/status`
  - `POST /api/v1/onboarding/complete`
- Exercise APIs:
  - `GET /api/v1/exercises` (search, filters, pagination)
  - `GET /api/v1/exercises/{id}` (detail)
  - `GET /api/v1/exercises/{id}/last-performance` (authenticated)
  - `GET /api/v1/exercises/{id}/personal-records` (authenticated)
- Workout APIs:
  - `POST /api/v1/workouts/start` (single active session rule)
  - `POST /api/v1/workouts/{id}/finish` (completion, optional stimulus rating, deload signal)
- Set Logging API:
  - `POST /api/v1/sets` (session validation, set insert, session totals update, PR detection)

### Database and Tooling

- SQLAlchemy models for all core tables from the schema
- Alembic initialized with an initial schema migration
- Exercise seed pipeline from `backend/scripts/data/knowledge-base.csv`

## Project Structure

```text
Gym App/
|- backend/
|  |- app/
|  |  |- db/
|  |  |- dependencies.py
|  |  |- main.py
|  |  |- models/
|  |  |- routers/
|  |  |- schemas/
|  |  `- services/
|  |- alembic/
|  |- scripts/
|  |- requirements.txt
|  `- .env.example
|- frontend/
|  |- app/
|  |- components/
|  |- constants/
|  |- hooks/
|  |- lib/
|  |- stores/
|  |- types/
|  `- package.json
|- docs/
|- agents.md
|- Tasks.md
`- README.md
```

## Setup Instructions (Backend Local)

### 1. Prerequisites

- Python 3.12+
- Docker Desktop (recommended for local PostgreSQL)

### 2. Create and activate virtual environment

```bash
cd backend
python -m venv venv
venv\Scripts\activate
```

### 3. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

Create `backend/.env` (or copy from `.env.example`) and set:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/liftiq
SUPABASE_JWT_SECRET=your-supabase-jwt-secret
GEMINI_API_KEY=your-gemini-api-key
REDIS_URL=redis://localhost:6379/0
```

### 5. Start PostgreSQL (Docker)

```bash
docker run -d --name liftiq-db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=liftiq -p 5432:5432 postgres:16
```

### 6. Run migrations

```bash
alembic upgrade head
```

### 7. Seed exercises dataset

```bash
python scripts/seed_exercises.py
```

### 8. Start API server

```bash
uvicorn app.main:app --reload
```

Backend health check:

```bash
curl http://127.0.0.1:8000/api/v1/health
```

Expected response:

```json
{ "status": "ok" }
```

## Next Steps / Roadmap

Development now moves into the **frontend phase**:

- Build core screens (onboarding, home, workout flow)
- Connect frontend hooks/stores to completed backend APIs
- Add UX features (rest timer, voice logging, PR banners)
- Continue with progress/history modules and offline sync

## Contributing

Contributions are welcome. Before making changes:

1. Read `agents.md` and all required docs under `docs/`.
2. Follow the fixed architecture rules (API prefixing, auth flow, schema constraints).
3. Keep changes scoped, typed, and consistent with existing code style.
