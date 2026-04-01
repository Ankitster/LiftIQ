# API Endpoint Design — AI Gym Tracker (V1)

**Status: LOCKED**
**Version: 1.0**
**Last Updated: March 2026**

---

## Table of Contents

1. Overview & Principles
2. Authentication
3. Error Format
4. Profile
5. Onboarding
6. Exercises
7. Workouts
8. Sets
9. Templates
10. Progress
11. Records
12. Deload
13. Body Weight
14. AI
15. Sync
16. Backend File Structure

---

## 1. Overview & Principles

### Base URL
```
https://api.yourdomain.com/api/v1
```

### Core Principles

| Principle | Implementation |
|---|---|
| Single-set logging is primary | `POST /sets` is the heartbeat of the app |
| Backend owns intelligence | Progression logic is rule-based in `rule_engine.py` |
| AI is fallback, not default | Gemini called only on edge cases |
| Offline-first | Every write is idempotent, sync is deterministic |
| Minimal surface area | No duplicate responsibilities between endpoints |

### Request Headers (All Protected Endpoints)
```http
Authorization: Bearer <supabase_jwt>
Content-Type: application/json
```

---

## 2. Authentication

Authentication is handled entirely by **Supabase Auth**. No custom auth endpoints.

- Client obtains JWT via Supabase Auth SDK
- JWT sent in `Authorization` header on every request
- Backend validates JWT and extracts `user_id` from token
- All data is scoped to `user_id` — cross-user access is impossible at DB level

Supabase Auth is used exclusively for authentication. The database is fully decoupled and runs on a self-hosted PostgreSQL instance.

No `POST /auth/verify` endpoint. JWT validation happens as middleware on every protected route.

---

## 3. Error Format

All errors follow this structure:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Weight must be greater than 0",
    "field": "weight"
  }
}
```

### Standard Error Codes

| Code | HTTP Status | Meaning |
|---|---|---|
| `VALIDATION_ERROR` | 400 | Invalid input field |
| `NOT_FOUND` | 404 | Resource does not exist |
| `UNAUTHORIZED` | 401 | Invalid or missing JWT |
| `FORBIDDEN` | 403 | Resource belongs to another user |
| `CONFLICT` | 409 | Duplicate resource (non-idempotent conflict) |
| `AI_UNAVAILABLE` | 503 | Gemini API unreachable |
| `INTERNAL_ERROR` | 500 | Unexpected server error |

---

## 4. Profile

### GET /profile

Returns the current user's profile.

**Response 200:**
```json
{
  "id": "uuid",
  "name": "Ankit",
  "goal": "hypertrophy",
  "experience_level": "intermediate",
  "days_per_week": 4,
  "unit_system": "kg",
  "age": 26,
  "gender": "male",
  "height_cm": 175,
  "weight_kg": 75
}
```

---

### POST /profile

Creates or updates the user's profile. Used during onboarding and settings updates.

**Request:**
```json
{
  "name": "Ankit",
  "goal": "hypertrophy",
  "experience_level": "intermediate",
  "days_per_week": 4,
  "unit_system": "kg",
  "age": 26,
  "gender": "male",
  "height_cm": 175,
  "weight_kg": 75
}
```

**Response 200:**
```json
{
  "id": "uuid",
  "updated_at": "2026-03-16T10:00:00Z"
}
```

---

## 5. Onboarding

### GET /onboarding/status

Returns whether the user has completed onboarding.

**Response 200:**
```json
{
  "completed": false
}
```

---

### POST /onboarding/complete

Marks onboarding as complete and saves initial profile in one atomic call.

**Request:**
```json
{
  "goal": "hypertrophy",
  "experience_level": "intermediate",
  "days_per_week": 4,
  "unit_system": "kg"
}
```

**Response 200:**
```json
{
  "completed": true,
  "completed_at": "2026-03-16T10:00:00Z",
  "suggested_template": {
    "id": "uuid",
    "name": "Push / Pull / Legs"
  }
}
```

Note: `suggested_template` is returned immediately after onboarding based on goal + days_per_week. This powers the "Based on your goal, try this split" home screen prompt.

---

## 6. Exercises

### GET /exercises

Returns paginated exercise list. Handles both browsing and search.
Synonym normalization is applied server-side — searching "OHP" returns "Barbell Overhead Press".

**Query Parameters:**

| Param | Type | Description |
|---|---|---|
| `q` | string | Search query (optional) |
| `muscle` | string | Filter by primary muscle |
| `limit` | int | Results per page (default: 20) |
| `offset` | int | Pagination offset (default: 0) |

**Example:**
```
GET /exercises?q=bench&muscle=chest&limit=10
```

**Response 200:**
```json
{
  "exercises": [
    {
      "id": "uuid",
      "canonical_name": "Barbell Bench Press",
      "primary_muscle": "chest",
      "category": "compound",
      "equipment": ["barbell", "bench"],
      "typical_rep_min": 4,
      "typical_rep_max": 12
    }
  ],
  "total": 43,
  "limit": 10,
  "offset": 0
}
```

---

### GET /exercises/{id}

Returns full exercise detail including form cues, mistakes, and substitutions.

**Response 200:**
```json
{
  "id": "uuid",
  "canonical_name": "Barbell Bench Press",
  "primary_muscle": "chest",
  "secondary_muscles": ["triceps", "front_deltoid"],
  "category": "compound",
  "movement_pattern": "horizontal_push",
  "typical_rep_min": 4,
  "typical_rep_max": 12,
  "progression_type": "weight_first",
  "weight_increment": 2.5,
  "fatigue_profile": "medium",
  "progression_speed": "medium",
  "equipment": ["barbell", "bench"],
  "form_cues": [
    { "type": "cue", "content": "Squeeze shoulder blades before unracking", "order": 1 },
    { "type": "cue", "content": "Keep feet flat and drive through the floor", "order": 2 },
    { "type": "mistake", "content": "Avoid bouncing bar off chest", "order": 1 }
  ],
  "substitutions": [
    { "id": "uuid", "canonical_name": "Dumbbell Bench Press", "priority": 1 },
    { "id": "uuid", "canonical_name": "Machine Chest Press", "priority": 2 }
  ]
}
```

---

### GET /exercises/{id}/substitutions

Returns substitution list only. Used by the "Can't do this" flow during workout.

**Response 200:**
```json
{
  "substitutions": [
    { "id": "uuid", "canonical_name": "Dumbbell Bench Press", "priority": 1 },
    { "id": "uuid", "canonical_name": "Incline Barbell Press", "priority": 2 },
    { "id": "uuid", "canonical_name": "Machine Chest Press", "priority": 3 }
  ]
}
```

---

### GET /exercises/{id}/last-performance

Returns the last logged sets for this exercise by the current user.
Called for every exercise when a template loads. Must be fast — hits composite index on `(workout_exercise_id, created_at DESC)`.

**Response 200:**
```json
{
  "exercise_id": "uuid",
  "session_name": "Push Day",
  "session_date": "2026-03-14",
  "sets": [
    { "set_number": 1, "weight": 60, "reps": 10, "rpe": 8 },
    { "set_number": 2, "weight": 60, "reps": 8, "rpe": 9 },
    { "set_number": 3, "weight": 55, "reps": 8, "rpe": 8 }
  ]
}
```

Returns `null` if no previous performance exists for this exercise.

---

## 7. Workouts

> ⚠️ **Router Order Rule (CRITICAL):**
> In FastAPI, static routes must be registered BEFORE dynamic routes.
> `/active` and `/history` must appear before `/{id}` in the router file.
>
> ```python
> @router.get("/active")      # ← FIRST
> @router.get("/history")     # ← SECOND
> @router.get("/{id}/summary") # ← AFTER
> ```

---

### POST /workouts/start

Starts a new workout session. Optionally loads a template.

**Request:**
```json
{
  "template_id": "uuid"
}
```

`template_id` is optional. If omitted, an empty session is created.

**Response 201:**
```json
{
  "session_id": "uuid",
  "name": "Push Day",
  "started_at": "2026-03-16T18:00:00Z",
  "exercises": [
    {
      "workout_exercise_id": "uuid",
      "exercise_id": "uuid",
      "canonical_name": "Barbell Bench Press",
      "order_index": 1,
      "default_sets": 3,
      "rest_seconds": 120,
      "last_performance": {
        "session_date": "2026-03-14",
        "sets": [
          { "weight": 60, "reps": 10 },
          { "weight": 60, "reps": 8 }
        ]
      }
    }
  ]
}
```

Note: `last_performance` is eagerly loaded here so the active workout screen has all data in one call.

---

### GET /workouts/active

Returns lightweight active session metadata. Fast — does not include sets.

**Response 200:**
```json
{
  "session_id": "uuid",
  "name": "Push Day",
  "started_at": "2026-03-16T18:00:00Z",
  "status": "active",
  "exercise_count": 5,
  "set_count": 9,
  "elapsed_minutes": 32
}
```

Returns `null` if no active session exists.

---

### GET /workouts/history

Returns paginated workout history. Uses cursor-based pagination for infinite scroll.

**Query Parameters:**

| Param | Type | Description |
|---|---|---|
| `cursor` | uuid | Last session ID from previous page |
| `limit` | int | Sessions per page (default: 20) |

**Response 200:**
```json
{
  "sessions": [
    {
      "id": "uuid",
      "name": "Push Day",
      "started_at": "2026-03-16T18:00:00Z",
      "duration_minutes": 52,
      "total_sets": 14,
      "total_volume": 8200,
      "stimulus_rating": "good"
    }
  ],
  "next_cursor": "uuid",
  "has_more": true
}
```

---

### GET /workouts/{id}/summary

Returns full nested session data. Used for crash recovery and history detail view.

**Response 200:**
```json
{
  "id": "uuid",
  "name": "Push Day",
  "started_at": "2026-03-16T18:00:00Z",
  "ended_at": "2026-03-16T18:52:00Z",
  "status": "completed",
  "stimulus_rating": "good",
  "total_volume": 8200,
  "total_sets": 14,
  "ai_narrative": "Strong session today. Bench improved slightly...",
  "exercises": [
    {
      "workout_exercise_id": "uuid",
      "exercise_id": "uuid",
      "canonical_name": "Barbell Bench Press",
      "order_index": 1,
      "is_substituted": false,
      "sets": [
        { "id": "uuid", "set_number": 1, "weight": 60, "reps": 10, "rpe": 8, "is_failure": false }
      ]
    }
  ]
}
```

Note: `ai_narrative` may be `null` if background job has not yet completed. Client polls `GET /workouts/{id}/summary` until `ai_narrative` is available.

---

### GET /workouts/{id}/exercises

Returns exercises for a session without sets. Lightweight — used for exercise list rendering.

**Response 200:**
```json
{
  "exercises": [
    {
      "workout_exercise_id": "uuid",
      "exercise_id": "uuid",
      "canonical_name": "Barbell Bench Press",
      "order_index": 1,
      "is_substituted": false,
      "original_exercise_id": null
    }
  ]
}
```

---

### POST /workouts/{id}/exercises

Adds an exercise to an active session mid-workout.

**Request:**
```json
{
  "exercise_id": "uuid",
  "order_index": 3
}
```

**Response 201:**
```json
{
  "workout_exercise_id": "uuid",
  "exercise_id": "uuid",
  "canonical_name": "Incline Dumbbell Press",
  "order_index": 3,
  "last_performance": null
}
```

---

### PATCH /workouts/{id}/exercises/{ex_id}

Updates an exercise in a session. Used for reordering and substitution.

**Request (reorder):**
```json
{
  "order_index": 2
}
```

**Request (substitute):**
```json
{
  "substitute_exercise_id": "uuid"
}
```

On substitution, server sets `is_substituted = true` and `original_exercise_id` to the replaced exercise.

**Response 200:**
```json
{
  "workout_exercise_id": "uuid",
  "updated": true
}
```

---

### DELETE /workouts/{id}/exercises/{ex_id}

Removes an exercise and all its sets from the session.

**Response 200:**
```json
{
  "deleted": true,
  "sets_removed": 3
}
```

---

### POST /workouts/{id}/finish

Finishes a workout session. Triggers background jobs non-blocking.

**Request:**
```json
{
  "stimulus_rating": "good",
  "ended_at": "2026-03-16T18:52:00Z"
}
```

**Server Actions (in order):**
1. Sets `status = completed`, `ended_at`
2. Calculates and stores `total_volume`, `total_sets`
3. Stores `stimulus_rating`
4. Runs `deload_service` — inserts `deload_events` row if triggered
5. Enqueues narrative generation as background job
6. Returns immediately

**Response 200:**
```json
{
  "session_id": "uuid",
  "total_volume": 8200,
  "total_sets": 14,
  "duration_minutes": 52,
  "narrative_status": "generating"
}
```

Client shows a skeleton while polling `GET /workouts/{id}/summary` until `ai_narrative` is available.

---

## 8. Sets

### POST /sets ← CORE ENDPOINT

The heartbeat of the app. Logs a single set in real-time. Returns progression suggestion and PR detection in one response.

**Idempotency:** `client_set_id` is required. If a set with this ID already exists, the existing record is returned silently — no error, no duplicate insert.

**Request:**
```json
{
  "client_set_id": "uuid",
  "workout_exercise_id": "uuid",
  "set_number": 1,
  "weight": 60,
  "reps": 10,
  "is_failure": false,
  "is_warmup": false,
  "rpe": 8,
  "notes": null
}
```

**Response 201:**
```json
{
  "set": {
    "id": "uuid",
    "client_set_id": "uuid",
    "set_number": 1,
    "weight": 60,
    "reps": 10,
    "is_failure": false,
    "is_warmup": false,
    "rpe": 8
  },
  "next_suggestion": {
    "weight": 60,
    "reps": 11,
    "rationale": "rep_progression"
  },
  "pr_detected": null
}
```

**PR detected example:**
```json
{
  "pr_detected": {
    "type": "estimated_1rm",
    "value": 102.5,
    "previous_value": 99.3,
    "delta_percent": 3.2
  }
}
```

**Progression Logic (server-side, rule-based):**
```
rule_engine.py
  → if last top set completed all reps cleanly → suggest +1 rep (isolation) or +weight (compound)
  → if current set underperformed vs target → suggest reduced weight next set
  → if edge case (new exercise, insufficient history) → call Gemini as fallback
```

---

### PATCH /sets/{id}

Edits a logged set. Used when user corrects weight or reps after logging.

**Request:**
```json
{
  "weight": 62.5,
  "reps": 9,
  "rpe": 8.5
}
```

All fields optional — only provided fields are updated.

**Response 200:**
```json
{
  "id": "uuid",
  "updated": true
}
```

---

### DELETE /sets/{id}

Deletes a set. Used by swipe-to-delete on the active workout screen.

**Response 200:**
```json
{
  "deleted": true
}
```

---

## 9. Templates

### GET /templates

Returns all templates for the current user.

**Response 200:**
```json
{
  "templates": [
    {
      "id": "uuid",
      "name": "Push Day A",
      "exercise_count": 6,
      "created_at": "2026-01-10T00:00:00Z"
    }
  ]
}
```

---

### POST /templates

Creates a new template.

**Request:**
```json
{
  "name": "Push Day A",
  "exercises": [
    { "exercise_id": "uuid", "order_index": 1, "default_sets": 3, "rest_seconds": 120 },
    { "exercise_id": "uuid", "order_index": 2, "default_sets": 3, "rest_seconds": 90 }
  ]
}
```

**Response 201:**
```json
{
  "id": "uuid",
  "name": "Push Day A"
}
```

---

### PATCH /templates/{id}

Updates template name.

**Request:**
```json
{
  "name": "Push Day B"
}
```

**Response 200:**
```json
{ "updated": true }
```

---

### DELETE /templates/{id}

Deletes a template. Does not affect past workout history.

**Response 200:**
```json
{ "deleted": true }
```

---

### POST /templates/{id}/exercises

Adds an exercise to a template.

**Request:**
```json
{
  "exercise_id": "uuid",
  "order_index": 4,
  "default_sets": 3,
  "rest_seconds": 90
}
```

**Response 201:**
```json
{
  "template_exercise_id": "uuid"
}
```

---

### PATCH /templates/{id}/exercises/{ex_id}

Updates an exercise in a template. Used for reorder, default sets, rest time changes.

**Request:**
```json
{
  "order_index": 2,
  "default_sets": 4,
  "rest_seconds": 120
}
```

All fields optional.

**Response 200:**
```json
{ "updated": true }
```

---

### DELETE /templates/{id}/exercises/{ex_id}

Removes an exercise from a template.

**Response 200:**
```json
{ "deleted": true }
```

---

## 10. Progress

Each endpoint loads independently. The Progress tab renders charts as they arrive.

All endpoints accept a `period` query parameter: `7d`, `30d`, `90d`, `1y`, `all` (default: `90d`).

---

### GET /progress/strength

Returns estimated 1RM trend for a specific exercise over time.

**Query Parameters:** `exercise_id` (required), `period`

**Response 200:**
```json
{
  "exercise_id": "uuid",
  "canonical_name": "Barbell Bench Press",
  "period": "90d",
  "data_points": [
    { "date": "2026-01-05", "estimated_1rm": 85.0 },
    { "date": "2026-01-12", "estimated_1rm": 87.5 },
    { "date": "2026-03-16", "estimated_1rm": 102.5 }
  ]
}
```

---

### GET /progress/volume

Returns weekly set volume grouped by muscle group.

**Query Parameter:** `period`

**Response 200:**
```json
{
  "period": "30d",
  "weeks": [
    {
      "week_start": "2026-03-10",
      "muscle_groups": [
        { "muscle": "chest", "sets": 14 },
        { "muscle": "back", "sets": 18 },
        { "muscle": "legs", "sets": 9, "flagged": true }
      ]
    }
  ]
}
```

`flagged: true` when sets are below minimum effective volume threshold from the knowledge base.

---

### GET /progress/consistency

Returns workout frequency data for calendar view and streak calculation.

**Query Parameter:** `period`

**Response 200:**
```json
{
  "streak_days": 8,
  "sessions_this_week": 3,
  "sessions_this_month": 12,
  "calendar": [
    { "date": "2026-03-10", "trained": true },
    { "date": "2026-03-11", "trained": false },
    { "date": "2026-03-14", "trained": true },
    { "date": "2026-03-16", "trained": true }
  ]
}
```

---

## 11. Records

### GET /records

Returns all personal records for the current user, grouped by exercise.

**Response 200:**
```json
{
  "records": [
    {
      "exercise_id": "uuid",
      "canonical_name": "Barbell Bench Press",
      "prs": [
        { "type": "estimated_1rm", "value": 102.5, "achieved_at": "2026-03-16" },
        { "type": "rep_pr", "reps": 5, "value": 90.0, "achieved_at": "2026-02-20" },
        { "type": "rep_pr", "reps": 10, "value": 75.0, "achieved_at": "2026-03-10" }
      ]
    }
  ]
}
```

---

## 12. Deload

Deload detection runs automatically inside `POST /workouts/{id}/finish` via `deload_service.py`. These endpoints manage the resulting deload events.

---

### GET /deload/status

Returns active deload event if one exists and has not been dismissed. Called on app open to determine if banner should show.

**Response 200 (active deload):**
```json
{
  "active": true,
  "event_id": "uuid",
  "detected_at": "2026-03-16T18:52:00Z",
  "message": "Your bench, squat and overhead press have dipped across 3 sessions. A deload might help.",
  "next_check_at": null
}
```

**Response 200 (no active deload):**
```json
{
  "active": false
}
```

---

### POST /deload/{id}/dismiss

User dismisses the banner. Sets `dismissed = true`, schedules recheck after 7 days.

**Response 200:**
```json
{
  "dismissed": true,
  "reappear_after": "2026-03-23T18:52:00Z"
}
```

---

### POST /deload/{id}/accept

User accepts deload week recommendation.

**Response 200:**
```json
{
  "accepted": true,
  "message": "Your next session weights will be reduced by ~40%. Take it easy this week."
}
```

---

## 13. Body Weight

### POST /body-weight

Logs a bodyweight entry.

**Request:**
```json
{
  "weight": 75.5,
  "logged_at": "2026-03-16T08:00:00Z"
}
```

**Response 201:**
```json
{
  "id": "uuid",
  "weight": 75.5,
  "logged_at": "2026-03-16T08:00:00Z"
}
```

---

### GET /body-weight

Returns bodyweight history for chart.

**Query Parameter:** `period` (default: `90d`)

**Response 200:**
```json
{
  "entries": [
    { "weight": 76.0, "logged_at": "2026-01-01" },
    { "weight": 75.5, "logged_at": "2026-03-16" }
  ],
  "unit": "kg"
}
```

---

## 14. AI

### POST /ai/parse-voice

Parses a voice transcript into structured set data. Called after hold-to-speak mic release.

**Request:**
```json
{
  "transcript": "60 for 8",
  "exercise_context": "Barbell Bench Press",
  "session_id": "uuid"
}
```

**Response 200:**
```json
{
  "parsed": true,
  "weight": 60,
  "reps": 8,
  "exercise_name": "Barbell Bench Press",
  "confidence": "high"
}
```

**Confidence Levels and Frontend Behavior:**

| Confidence | UX Behavior |
|---|---|
| `high` | Confirmation card shown, confirm button highlighted |
| `medium` | Confirmation card shown normally |
| `low` | Confirmation card shown with warning indicator — user prompted to verify carefully |

**Failed parse:**
```json
{
  "parsed": false,
  "confidence": "low",
  "raw_transcript": "sixty for... something"
}
```

---

## 15. Sync

### POST /sync

Single batch endpoint for all offline data. Used when the app comes back online after offline logging.

`/sets/bulk` does not exist. All batch operations go through `/sync`.

**Idempotency:** All records include `client_set_id` (sets) or match on `id`. Server upserts — safe to call multiple times.

**Request:**
```json
{
  "device_id": "uuid",
  "last_synced_at": "2026-03-16T17:00:00Z",
  "sessions": [
    {
      "id": "uuid",
      "name": "Push Day",
      "started_at": "2026-03-16T18:00:00Z",
      "status": "active",
      "client_updated_at": "2026-03-16T18:45:00Z",
      "exercises": [
        {
          "id": "uuid",
          "exercise_id": "uuid",
          "order_index": 1,
          "client_updated_at": "2026-03-16T18:10:00Z",
          "sets": [
            {
              "client_set_id": "uuid",
              "set_number": 1,
              "weight": 60,
              "reps": 10,
              "is_failure": false,
              "is_warmup": false,
              "rpe": 8,
              "client_updated_at": "2026-03-16T18:11:00Z"
            }
          ]
        }
      ]
    }
  ]
}
```

**Server Behavior:**
1. Only processes records with `client_updated_at` newer than `last_synced_at`
2. Upserts all sessions, exercises, sets
3. Returns synced IDs and server timestamp for next sync

**Response 200:**
```json
{
  "synced": {
    "sessions": ["uuid"],
    "exercises": ["uuid"],
    "sets": ["uuid"]
  },
  "conflicts": [],
  "server_time": "2026-03-16T18:52:00Z"
}
```

`server_time` becomes the `last_synced_at` value for the next sync call.

---

## 16. Backend File Structure

```
app/
├── main.py                   ← FastAPI app init, middleware, CORS
├── dependencies.py           ← JWT validation, get_current_user
│
├── routers/
│   ├── profile.py
│   ├── onboarding.py
│   ├── exercises.py
│   ├── workouts.py           ← ⚠️ static routes registered before /{id} routes
│   ├── sets.py               ← POST /sets is the core endpoint
│   ├── templates.py
│   ├── progress.py
│   ├── records.py
│   ├── deload.py
│   ├── body_weight.py
│   ├── ai.py
│   └── sync.py
│
├── services/
│   ├── ai_service.py         ← Gemini abstraction layer (swappable)
│   ├── rule_engine.py        ← deterministic progression logic
│   ├── pr_service.py         ← PR detection on every set log
│   ├── deload_service.py     ← runs inside finish endpoint
│   ├── narrative_service.py  ← background job, fetched by client polling
│   └── sync_service.py       ← handles upsert logic for /sync
│
├── models/                   ← SQLAlchemy table models
├── schemas/                  ← Pydantic request/response schemas
└── db.py                     ← database connection and SQLAlchemy session setup
```

**Key Principle:** `ai_service.py` is an abstraction layer. All other services call `ai_service.py`, never Gemini directly. Swapping to GPT-4o or Claude requires changes only in `ai_service.py`.

---

## Final Route Summary

```
/api/v1/

GET    /profile
POST   /profile

GET    /onboarding/status
POST   /onboarding/complete

GET    /exercises
GET    /exercises/{id}
GET    /exercises/{id}/substitutions
GET    /exercises/{id}/last-performance

POST   /workouts/start
GET    /workouts/active                          ← registered before /{id}
GET    /workouts/history
GET    /workouts/{id}/summary
GET    /workouts/{id}/exercises
POST   /workouts/{id}/exercises
PATCH  /workouts/{id}/exercises/{ex_id}
DELETE /workouts/{id}/exercises/{ex_id}
POST   /workouts/{id}/finish

POST   /sets
PATCH  /sets/{id}
DELETE /sets/{id}

GET    /templates
POST   /templates
PATCH  /templates/{id}
DELETE /templates/{id}
POST   /templates/{id}/exercises
PATCH  /templates/{id}/exercises/{ex_id}
DELETE /templates/{id}/exercises/{ex_id}

GET    /progress/strength
GET    /progress/volume
GET    /progress/consistency
GET    /records

GET    /deload/status
POST   /deload/{id}/dismiss
POST   /deload/{id}/accept

POST   /body-weight
GET    /body-weight

POST   /ai/parse-voice

POST   /sync
```

**Total endpoints: 37**
