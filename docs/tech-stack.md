# Tech Stack — AI Gym Tracker (V1)

**Status: LOCKED**
**Version: 1.0**
**Last Updated: March 2026**

---

## Table of Contents

1. Stack Overview
2. Frontend
3. Backend
4. Database
5. AI & External Services
6. Infrastructure
7. Environment Variables
8. Local Development Setup
9. Project Folder Structure
10. Dependency Reference

---

## 1. Stack Overview

| Layer | Technology | Version | Notes |
|---|---|---|---|
| Mobile frontend | React Native + Expo | Expo SDK 52+ | Android-first, iOS in V2 |
| Navigation | Expo Router | v4+ | File-based routing |
| Server state | TanStack Query | v5+ | Caching, sync, offline |
| Local state | Zustand | v5+ | Lightweight UI state |
| Local storage | react-native-mmkv | v3+ | Offline workout queue |
| Backend API | Python FastAPI | v0.115+ | Async, modular |
| Database | PostgreSQL | v16+ | Self-hosted via Docker (local), managed optional in production |
| Auth | Supabase Auth | - | Auth only; JWT-based, no custom auth |
| Narrative delivery | API polling | - | Client polls workout summary for ai_narrative |
| Vector extension | pgvector | v0.7+ | Install now, activate V2 |
| AI engine | Google Gemini API | 1.5 Flash / Pro | Abstracted via ai_service.py |
| Speech-to-text | @react-native-voice/voice | v3+ | On-device STT, Android |
| Background jobs | Celery + Redis | Celery v5+ | Add when needed |
| Dev infrastructure | Docker + Docker Compose | — | Local dev only |
| Production hosting | Railway or Fly.io | — | FastAPI deployment |

---

## 2. Frontend

### Core

```
React Native       — cross-platform mobile framework
Expo SDK 52+       — managed workflow, Android-first
Expo Router v4+    — file-based navigation
TypeScript         — strict mode enabled
```

### State Management

```
TanStack Query v5  — server state, API caching, background sync
Zustand v5         — local UI state (active workout, timers, UI flags)
react-native-mmkv  — fast key-value local storage for offline queue
```

### Key Libraries

```
expo-av                        — audio recording for voice logging
@react-native-voice/voice      — on-device speech-to-text (Android)
expo-haptics                   — haptic feedback on set confirm, PR detection
@gorhom/bottom-sheet           — rest timer bottom sheet
react-native-reanimated        — smooth animations
react-native-gesture-handler   — swipe-to-delete, drag-to-reorder
victory-native                 — progress charts (strength, volume, bodyweight)
expo-notifications             — rest timer background notification
@supabase/supabase-js          - Supabase Auth client (auth only)
```

### Install Commands

```bash
npx create-expo-app@latest gym-tracker --template blank-typescript
cd gym-tracker

npx expo install expo-router expo-constants expo-linking expo-status-bar

npx expo install @tanstack/react-query zustand react-native-mmkv

npx expo install expo-av expo-haptics expo-notifications
npx expo install react-native-reanimated react-native-gesture-handler

npm install @react-native-voice/voice
npm install @gorhom/bottom-sheet
npm install victory-native

npm install @supabase/supabase-js
```

### tsconfig.json (strict mode)

```json
{
  "extends": "expo/tsconfig.base",
  "compilerOptions": {
    "strict": true,
    "paths": {
      "@/*": ["./*"]
    }
  }
}
```

---

## 3. Backend

### Core

```
Python 3.12+
FastAPI v0.115+     — async API framework
Uvicorn             — ASGI server
Pydantic v2         — request/response validation (built into FastAPI)
SQLAlchemy v2       — ORM for PostgreSQL
Alembic             — database migrations
```

### Key Libraries

```
python-jose          — JWT validation
httpx                — async HTTP client (Gemini API calls)
celery               — background job queue (narrative generation)
redis                — Celery broker
python-dotenv        — environment variable loading
google-generativeai  — Gemini API SDK
```

### Install

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install fastapi uvicorn[standard] pydantic
pip install sqlalchemy alembic psycopg2-binary
pip install python-jose[cryptography] httpx
pip install python-dotenv celery redis
pip install google-generativeai
```

Or use `requirements.txt`:

```
fastapi==0.115.0
uvicorn[standard]==0.32.0
pydantic==2.9.0
sqlalchemy==2.0.36
alembic==1.13.3
psycopg2-binary==2.9.10
python-jose[cryptography]==3.3.0
httpx==0.27.2
python-dotenv==1.0.1
celery==5.4.0
redis==5.2.0
google-generativeai==0.8.3
```

### Running Locally

```bash
# Start API server
uvicorn app.main:app --reload --port 8000

# Start Celery worker (in separate terminal)
celery -A app.celery_app worker --loglevel=info
```

---

## 4. Database

### PostgreSQL (Self-Hosted for Local Development)

Primary database is PostgreSQL running in Docker for local development.

- Local dev: self-hosted PostgreSQL v16 container
- Production: PostgreSQL on Railway/Fly.io or any managed PostgreSQL provider
- Supabase is not used as the application database
- pgvector extension remains available for V2

### Setup steps:
1. Start the PostgreSQL container via Docker Compose
2. Run the full schema from `database-schema.md`
3. Run the seed script to load `knowledge-base.csv` into `exercises`
4. Copy connection string and auth secrets to `.env`

### Extensions (run once in PostgreSQL)

```sql
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "vector";
```

### Migrations (Alembic)

```bash
# Initialise (first time only)
alembic init alembic

# Create a migration
alembic revision --autogenerate -m "initial schema"

# Run migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

### Seed Script

```bash
python scripts/seed_exercises.py
```

Place `knowledge-base.csv` in `scripts/data/` before running.

---

## 5. AI & External Services

### Google Gemini API

```
Model for speed-sensitive tasks:   gemini-1.5-flash
Model for narrative generation:    gemini-1.5-pro
```

**Setup:**
1. Go to aistudio.google.com
2. Create API key
3. Add to `.env` as `GEMINI_API_KEY`

**Critical architecture rule:**
All services call `app/services/ai_service.py`. Never call Gemini directly from a router or other service. This abstraction allows swapping to GPT-4o, Claude, or a fine-tuned model without rewriting the app.

```python
# CORRECT
from app.services.ai_service import generate_narrative

# WRONG — never do this in routers or other services
import google.generativeai as genai
```

### Supabase Auth

Supabase Auth is used exclusively for authentication. The database is fully decoupled and runs on a self-hosted PostgreSQL instance. The frontend uses `@supabase/supabase-js` for auth, and the backend validates Supabase JWTs on every protected request using `python-jose`.

### Speech-to-Text

`@react-native-voice/voice` uses Android's on-device Google Speech Recognition. No API key required. Works offline for short phrases.

**Upgrade path (V2):** OpenAI Whisper API if accuracy in noisy environments becomes a user complaint. Add `OPENAI_API_KEY` to `.env` and swap the STT call in the voice logging component.

---

## 6. Infrastructure

### Local Development — Docker Compose

Docker is used for local development only. Production uses managed services.

**docker-compose.yml:**

```yaml
version: "3.9"

services:
  api:
    build: ./backend
    ports:
      - "8000:8000"
    volumes:
      - ./backend:/app
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - SUPABASE_JWT_SECRET=${SUPABASE_JWT_SECRET}
    depends_on:
      - db
      - redis
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  db:
    image: pgvector/pgvector:pg16
    ports:
      - "5432:5432"
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: gymtracker
    volumes:
      - pgdata:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  pgdata:
```

**Start local dev:**

```bash
docker compose up --build
```

### Production Deployment

**Backend (FastAPI):** Railway or Fly.io

Railway setup:
1. Connect GitHub repo
2. Set root directory to `/backend`
3. Add environment variables in Railway dashboard
4. Railway auto-detects FastAPI and deploys

Fly.io setup:
```bash
fly launch
fly secrets set GEMINI_API_KEY=... SUPABASE_JWT_SECRET=...
fly deploy
```

**Database:** PostgreSQL (self-hosted locally via Docker; managed PostgreSQL optional in production)

**Frontend:** Expo EAS Build

```bash
npm install -g eas-cli
eas login
eas build --platform android
```

---

## 7. Environment Variables

### Backend `.env`

```env
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/liftiq

# Supabase
SUPABASE_URL=https://[project-ref].supabase.co
SUPABASE_JWT_SECRET=your-jwt-secret

# AI
GEMINI_API_KEY=your-gemini-api-key

# Redis (for Celery)
REDIS_URL=redis://localhost:6379/0

# App
ENVIRONMENT=development   # development | production
DEBUG=true
```

### Frontend `.env`

```env
EXPO_PUBLIC_SUPABASE_URL=https://[project-ref].supabase.co
EXPO_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
EXPO_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
```

Note: All Expo public env vars must be prefixed with `EXPO_PUBLIC_`. They are bundled into the app at build time and visible to the client — never put secret keys here.

---

## 8. Local Development Setup

### Prerequisites

```
Node.js 20+
Python 3.12+
Docker Desktop
Android Studio (for Android emulator) or physical Android device
Expo Go app (for quick testing on device)
```

### First-Time Setup

```bash
# 1. Clone the repo
git clone https://github.com/your-username/gym-tracker.git
cd gym-tracker

# 2. Set up frontend
cd frontend
npm install
cp .env.example .env          # fill in Supabase Auth and API keys

# 3. Set up backend
cd ../backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # fill in all keys

# 4. Start local database + Redis
cd ..
docker compose up db redis -d

# 5. Run database migrations
cd backend
alembic upgrade head

# 6. Seed exercise knowledge base
python scripts/seed_exercises.py

# 7. Start backend
uvicorn app.main:app --reload --port 8000

# 8. Start frontend (new terminal)
cd ../frontend
npx expo start
```

### Daily Development

```bash
# Terminal 1 — backend
cd backend && uvicorn app.main:app --reload

# Terminal 2 — Celery worker (only needed when testing narrative generation)
cd backend && celery -A app.celery_app worker --loglevel=info

# Terminal 3 — frontend
cd frontend && npx expo start

# Terminal 4 — Docker (database + Redis)
docker compose up db redis
```

---

## 9. Project Folder Structure

```
gym-tracker/
│
├── frontend/                         ← React Native + Expo
│   ├── app/
│   │   ├── _layout.tsx               ← root layout, tab bar
│   │   ├── index.tsx                 ← Home screen
│   │   ├── workout/
│   │   │   ├── index.tsx             ← Template select / empty start
│   │   │   ├── active.tsx            ← Active workout screen (CORE)
│   │   │   └── finish.tsx            ← Finish flow
│   │   ├── progress/
│   │   │   ├── _layout.tsx           ← Charts / Records / History tabs
│   │   │   ├── charts.tsx
│   │   │   ├── records.tsx
│   │   │   └── history/
│   │   │       ├── index.tsx
│   │   │       └── [id].tsx
│   │   ├── templates/
│   │   │   ├── index.tsx
│   │   │   └── [id]/
│   │   │       ├── index.tsx
│   │   │       └── exercises.tsx
│   │   ├── profile/
│   │   │   └── index.tsx
│   │   └── onboarding/
│   │       └── index.tsx
│   ├── components/                   ← reusable UI components
│   │   ├── workout/
│   │   │   ├── SetRow.tsx
│   │   │   ├── ExerciseCard.tsx
│   │   │   ├── RestTimer.tsx
│   │   │   ├── PlateCalculator.tsx
│   │   │   ├── VoiceMicButton.tsx
│   │   │   └── PRBanner.tsx
│   │   ├── progress/
│   │   │   ├── StrengthChart.tsx
│   │   │   └── VolumeChart.tsx
│   │   └── shared/
│   │       ├── WeightStepper.tsx
│   │       └── RepQuickTap.tsx
│   ├── hooks/                        ← TanStack Query hooks
│   │   ├── useWorkout.ts
│   │   ├── useSets.ts
│   │   ├── useExercises.ts
│   │   └── useProgress.ts
│   ├── stores/                       ← Zustand stores
│   │   ├── workoutStore.ts           ← active session state
│   │   └── timerStore.ts             ← rest timer state
│   ├── lib/
│   │   ├── supabase.ts               ← Supabase Auth client init
│   │   ├── api.ts                    ← axios/fetch base config
│   │   └── mmkv.ts                   ← MMKV storage instance
│   ├── types/                        ← TypeScript types
│   └── constants/                    ← colours, spacing, enums
│
├── backend/                          ← Python FastAPI
│   ├── app/
│   │   ├── main.py                   ← FastAPI app init, middleware, CORS
│   │   ├── dependencies.py           ← JWT validation, get_current_user
│   │   ├── routers/
│   │   │   ├── profile.py
│   │   │   ├── onboarding.py
│   │   │   ├── exercises.py
│   │   │   ├── workouts.py           ← ⚠️ static routes before /{id} routes
│   │   │   ├── sets.py               ← POST /sets is the core endpoint
│   │   │   ├── templates.py
│   │   │   ├── progress.py
│   │   │   ├── records.py
│   │   │   ├── deload.py
│   │   │   ├── body_weight.py
│   │   │   ├── ai.py
│   │   │   └── sync.py
│   │   ├── services/
│   │   │   ├── ai_service.py         ← Gemini abstraction (NEVER call Gemini elsewhere)
│   │   │   ├── rule_engine.py        ← deterministic progression logic
│   │   │   ├── pr_service.py         ← PR detection on every set log
│   │   │   ├── deload_service.py     ← runs inside finish endpoint
│   │   │   ├── narrative_service.py  - background job, narrative fetched via polling
│   │   │   └── sync_service.py       ← upsert logic for /sync
│   │   ├── models/                   ← SQLAlchemy table models
│   │   ├── schemas/                  ← Pydantic request/response schemas
│   │   ├── db.py                     - database connection and session management
│   │   └── celery_app.py             ← Celery configuration
│   ├── alembic/                      ← database migrations
│   ├── scripts/
│   │   ├── seed_exercises.py         ← seeds knowledge-base.csv into DB
│   │   └── data/
│   │       └── knowledge-base.csv
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
│
├── docs/                             ← engineering specification
│   ├── prd.md
│   ├── tech-stack.md
│   ├── screen-architecture.md
│   ├── database-schema.md
│   ├── api-endpoints.md
│   └── Dataset/
│       ├── knowledge-base.json
│       ├── knowledge-base.csv
│       ├── run1.json
│       ├── run2.json
│       ├── run3.json
│       ├── combine.py
│       ├── validate.py
│       └── to_csv.py
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

---

## 10. Dependency Reference

### Why Each Key Decision Was Made

| Decision | Reason |
|---|---|
| Expo over bare React Native | Managed workflow reduces infra complexity for V1. OTA updates. Easy Android build. |
| Expo Router over React Navigation | File-based routing scales better. Cleaner folder structure. Better TypeScript support. |
| TanStack Query over Redux | Built for server state. Handles caching, background sync, and offline automatically. |
| Zustand over Context API | Lightweight. No boilerplate. Ideal for transient UI state like active workout. |
| react-native-mmkv over AsyncStorage | 10x faster. Synchronous reads. Critical for offline set logging with no latency. |
| FastAPI over Django/Flask | Async by default. Built-in Pydantic validation. Ideal for I/O-heavy LLM calls. |
| Self-hosted PostgreSQL over platform-coupled DB | Full control of schema, infra parity with local Docker, no platform lock-in for data layer. |
| Gemini over GPT-4 | Cost-effective at scale. Flash model is fast enough for real-time use cases. Abstracted so it can be swapped. |
| @react-native-voice over Whisper | Free, on-device, no latency, works offline. Whisper is the V2 upgrade path if accuracy is insufficient. |
| Railway/Fly.io over AWS | Zero-config deployment for a single FastAPI service. AWS is overkill for V1. |


