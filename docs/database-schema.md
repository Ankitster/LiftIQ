# Database Schema — AI Gym Tracker (V1)

**Status: LOCKED**
**Version: 1.0**
**Last Updated: March 2026**

---

## Table of Contents

1. Design Principles
2. Extensions
3. Users & Profile
4. Exercise Knowledge Base
5. Workout System
6. Templates
7. Personal Records
8. Body Stats
9. Onboarding
10. Deload Events
11. Indexes
12. Triggers
13. Table Relationship Overview
14. Key Design Decisions

---

## 1. Design Principles

### Normalize Core Data
`workout_sessions`, `workout_exercises`, and `workout_sets` are separate tables. No nested JSON for critical data.

### Optimize for Read Patterns
Most common queries:
- Get last workout performance for an exercise (progress reference, template load)
- Get all sets for a session (active workout, summary)
- Get strength progress over time (progress charts)

Indexes are designed around these patterns.

### Support Offline Sync
Every write-able record tracks:
- `is_synced` — whether the record has been pushed to the server
- `client_updated_at` — client-side timestamp for conflict resolution

### Use Supabase Auth
No custom `users` table. All foreign keys reference `auth.users(id)` directly.

---

## 2. Extensions

```sql
CREATE EXTENSION IF NOT EXISTS "pgcrypto";  -- gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS "vector";    -- pgvector, activate in V2
```

---

## 3. Users & Profile

### user_profiles

```sql
CREATE TABLE user_profiles (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES auth.users(id) ON DELETE CASCADE,

    name            TEXT,
    age             INT,
    gender          TEXT,

    height_cm       FLOAT,
    weight_kg       FLOAT,

    experience_level TEXT,   -- beginner / intermediate / advanced
    goal             TEXT,   -- strength / hypertrophy / maintenance
    days_per_week    INT,

    unit_system     TEXT DEFAULT 'kg',  -- kg / lbs

    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW()
);
```

---

### user_context_notes

Stores persistent facts about the user for AI context injection.
Injected into every Gemini API call as plain text. No vector search in V1.

```sql
CREATE TABLE user_context_notes (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID REFERENCES auth.users(id) ON DELETE CASCADE,

    note        TEXT NOT NULL,
    source      TEXT,   -- user_input / ai_detected

    created_at  TIMESTAMP DEFAULT NOW()
);
```

**Example rows:**
```
"Left shoulder discomfort during lateral raises (March 2026)"
"Prefers dumbbells over barbell for pressing movements"
"Following PPL split, 4 days per week"
```

---

## 4. Exercise Knowledge Base

### exercises

Core knowledge base. Seeded from `knowledge-base.csv` on initial setup. ~150 exercises in V1.

```sql
CREATE TABLE exercises (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    name                TEXT NOT NULL,
    canonical_name      TEXT NOT NULL,

    primary_muscle      TEXT,
    secondary_muscles   TEXT[],

    category            TEXT,   -- compound / isolation
    movement_pattern    TEXT,   -- push / pull / squat / hinge / carry / isolation

    typical_rep_min     INT,
    typical_rep_max     INT,

    progression_type    TEXT,   -- reps_first / weight_first
    weight_increment    FLOAT,  -- kg increment per progression step

    fatigue_profile     TEXT,   -- low / medium / high
    progression_speed   TEXT,   -- slow / medium / fast

    equipment           TEXT[], -- barbell / dumbbell / cable / machine / bodyweight

    created_at          TIMESTAMP DEFAULT NOW()
);
```

---

### exercise_synonyms

Maps user-entered names to canonical exercise names.

```sql
CREATE TABLE exercise_synonyms (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    exercise_id UUID REFERENCES exercises(id) ON DELETE CASCADE,

    synonym     TEXT NOT NULL
);
```

**Example rows:**
```
"Military Press"    → Barbell Overhead Press
"OHP"               → Barbell Overhead Press
"Shoulder Press"    → Barbell Overhead Press
```

---

### exercise_substitutions

Defines substitute exercises ranked by quality of match.

```sql
CREATE TABLE exercise_substitutions (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    exercise_id             UUID REFERENCES exercises(id) ON DELETE CASCADE,
    substitute_exercise_id  UUID REFERENCES exercises(id) ON DELETE CASCADE,

    priority                INT,  -- lower = better match

    CONSTRAINT unique_substitution UNIQUE (exercise_id, substitute_exercise_id)
);
```

---

### exercise_form_cues

Form guidance per exercise. Separate rows for cues and common mistakes.

```sql
CREATE TABLE exercise_form_cues (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    exercise_id UUID REFERENCES exercises(id) ON DELETE CASCADE,

    type        TEXT,   -- cue / mistake
    content     TEXT,
    order_index INT
);
```

**Example rows for Barbell Bench Press:**
```
type=cue,     "Squeeze shoulder blades before unracking",   order=1
type=cue,     "Keep feet flat and drive through the floor", order=2
type=cue,     "Bar touches lower chest, not the neck",      order=3
type=mistake, "Avoid bouncing the bar off the chest",       order=1
type=mistake, "Do not let elbows flare past 75 degrees",    order=2
```

---

## 5. Workout System

### workout_sessions

One row per workout session.

```sql
CREATE TABLE workout_sessions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES auth.users(id) ON DELETE CASCADE,

    name            TEXT,   -- Push Day / Custom / etc.

    started_at      TIMESTAMP,
    ended_at        TIMESTAMP,

    status          TEXT,   -- active / completed

    stimulus_rating TEXT,   -- low / moderate / good / excellent
    is_deload       BOOLEAN DEFAULT FALSE,

    total_volume    FLOAT,  -- calculated on finish, stored for History screen
    total_sets      INT,    -- calculated on finish, stored for History screen

    ai_narrative    TEXT,   -- generated async, delivered via Supabase Realtime

    created_at          TIMESTAMP DEFAULT NOW(),
    updated_at          TIMESTAMP DEFAULT NOW(),
    client_updated_at   TIMESTAMP,

    is_synced       BOOLEAN DEFAULT FALSE
);
```

---

### workout_exercises

Exercises within a session. Middle layer between sessions and sets.

```sql
CREATE TABLE workout_exercises (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    session_id              UUID REFERENCES workout_sessions(id) ON DELETE CASCADE,
    exercise_id             UUID REFERENCES exercises(id),

    order_index             INT,

    is_substituted          BOOLEAN DEFAULT FALSE,
    original_exercise_id    UUID REFERENCES exercises(id),

    created_at          TIMESTAMP DEFAULT NOW(),
    client_updated_at   TIMESTAMP
);
```

---

### workout_sets

The most important table. One row per set logged.

```sql
CREATE TABLE workout_sets (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_set_id       UUID UNIQUE,  -- client-generated, enforces idempotency

    workout_exercise_id UUID REFERENCES workout_exercises(id) ON DELETE CASCADE,

    set_number          INT,

    weight              FLOAT,
    reps                INT,    -- NULL = unknown reps (flexible logging)

    is_failure          BOOLEAN DEFAULT FALSE,
    is_warmup           BOOLEAN DEFAULT FALSE,

    rpe                 FLOAT,  -- optional, 1–10 scale
    notes               TEXT,

    created_at          TIMESTAMP DEFAULT NOW(),
    client_updated_at   TIMESTAMP,

    is_synced           BOOLEAN DEFAULT FALSE
);
```

**Supported logging use cases:**

| Scenario | How stored |
|---|---|
| Normal set | `weight=60, reps=10` |
| Unknown reps | `weight=38, reps=NULL` |
| Failure set | `weight=20, reps=NULL, is_failure=true` |
| Warmup set | `weight=40, reps=10, is_warmup=true` |
| With RPE | `weight=100, reps=5, rpe=8` |
| Bodyweight | `weight=0, reps=8` (or weight=NULL) |

---

## 6. Templates

### templates

```sql
CREATE TABLE templates (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID REFERENCES auth.users(id) ON DELETE CASCADE,

    name        TEXT,

    created_at  TIMESTAMP DEFAULT NOW()
);
```

---

### template_exercises

```sql
CREATE TABLE template_exercises (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    template_id UUID REFERENCES templates(id) ON DELETE CASCADE,
    exercise_id UUID REFERENCES exercises(id),

    order_index     INT,
    default_sets    INT,
    rest_seconds    INT
);
```

**Note on weight:** Template exercises do not store weight. Weight is always loaded from the user's last performance for that exercise at session start via:

```sql
SELECT weight
FROM workout_sets ws
JOIN workout_exercises we ON ws.workout_exercise_id = we.id
JOIN workout_sessions s ON we.session_id = s.id
WHERE s.user_id = $1
  AND we.exercise_id = $2
  AND s.status = 'completed'
ORDER BY s.started_at DESC
LIMIT 1;
```

This query is covered by `idx_sets_progress`.

---

## 7. Personal Records

### personal_records

```sql
CREATE TABLE personal_records (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id     UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    exercise_id UUID REFERENCES exercises(id),

    type        TEXT,   -- estimated_1rm / rep_pr / volume
    value       FLOAT,
    reps        INT,    -- NULL for estimated_1rm and volume PRs

    achieved_at TIMESTAMP
);
```

**Unique constraints — handles NULL reps correctly:**

```sql
-- Rep PRs (reps is not null): one record per user/exercise/type/rep_count
CREATE UNIQUE INDEX unique_rep_pr
ON personal_records(user_id, exercise_id, type, reps)
WHERE reps IS NOT NULL;

-- 1RM and volume PRs (reps is null): one record per user/exercise/type
CREATE UNIQUE INDEX unique_1rm_pr
ON personal_records(user_id, exercise_id, type)
WHERE reps IS NULL;
```

**Why two separate indexes:** PostgreSQL treats NULL != NULL in standard UNIQUE constraints. Without partial indexes, multiple 1RM PR rows could be inserted for the same exercise.

---

## 8. Body Stats

### body_weight_logs

```sql
CREATE TABLE body_weight_logs (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID REFERENCES auth.users(id) ON DELETE CASCADE,

    weight      FLOAT,
    logged_at   TIMESTAMP DEFAULT NOW()
);
```

---

## 9. Onboarding

### onboarding_state

One row per user. Created on first launch.

```sql
CREATE TABLE onboarding_state (
    user_id         UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,

    completed       BOOLEAN DEFAULT FALSE,
    completed_at    TIMESTAMP
);
```

---

## 10. Deload Events

Created by `deload_service.py` inside `POST /workouts/{id}/finish` when detection triggers.

```sql
CREATE TABLE deload_events (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES auth.users(id) ON DELETE CASCADE,

    detected_at     TIMESTAMP DEFAULT NOW(),

    dismissed       BOOLEAN DEFAULT FALSE,
    dismissed_at    TIMESTAMP,

    accepted        BOOLEAN DEFAULT FALSE
);
```

**Banner reappear rule:** After dismiss, banner reappears after 7 days if performance continues to drop. Checked via `GET /deload/status` on app open.

---

## 11. Indexes

```sql
-- Sessions: user lookups (home screen, history)
CREATE INDEX idx_sessions_user
ON workout_sessions(user_id);

-- Sessions: history tab (user + date ordered)
CREATE INDEX idx_sessions_user_date
ON workout_sessions(user_id, started_at DESC);

-- Workout exercises: session lookups
CREATE INDEX idx_exercises_session
ON workout_exercises(session_id);

-- Sets: exercise lookups
CREATE INDEX idx_sets_exercise
ON workout_sets(workout_exercise_id);

-- Sets: progress queries (strength charts, last performance, progression suggestions)
CREATE INDEX idx_sets_progress
ON workout_sets(workout_exercise_id, created_at DESC);

-- Sets: offline sync queue
CREATE INDEX idx_sets_unsynced
ON workout_sets(is_synced) WHERE is_synced = FALSE;

-- Exercises: canonical name lookup (synonym normalization)
CREATE INDEX idx_exercise_canonical
ON exercises(canonical_name);

-- Exercise synonyms: synonym lookup during search
CREATE INDEX idx_synonyms
ON exercise_synonyms(synonym);

-- Deload events: user + date (banner status check)
CREATE INDEX idx_deload_user
ON deload_events(user_id, detected_at DESC);
```

---

## 12. Triggers

`updated_at` columns do not auto-update without triggers. Apply to all tables that have this column.

```sql
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER user_profiles_updated
BEFORE UPDATE ON user_profiles
FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER sessions_updated
BEFORE UPDATE ON workout_sessions
FOR EACH ROW EXECUTE FUNCTION update_updated_at();
```

---

## 13. Table Relationship Overview

```
auth.users (Supabase managed)
  ├── user_profiles
  ├── user_context_notes
  ├── onboarding_state
  ├── deload_events
  ├── body_weight_logs
  ├── personal_records
  ├── templates
  │     └── template_exercises → exercises
  └── workout_sessions
        └── workout_exercises → exercises
              └── workout_sets

exercises
  ├── exercise_synonyms
  ├── exercise_substitutions
  └── exercise_form_cues
```

---

## 14. Key Design Decisions

### Why workout_exercises exists as a middle layer

Instead of `session → sets directly`, the schema uses `session → exercises → sets` because:
- Supports exercise substitution (tracks original + substituted exercise)
- Preserves exercise order within a session
- Enables cleaner analytics per exercise per session
- Allows exercise-level metadata (is_substituted, order_index) without polluting sets

### Why reps can be NULL

Supports real gym logging scenarios:
- `"38kg × 2 sets"` — user did 2 sets but forgot rep count
- Failure sets — no rep count by definition
- Partial data is better than no data

### Why total_volume and total_sets are stored on workout_sessions

These are computed and stored when a session finishes rather than aggregated at read time. The History screen shows these values for every session in a list — recalculating on every render across all sessions would be expensive.

### Why client_set_id enforces idempotency

The active workout screen logs sets in real-time over potentially unreliable connections. Without idempotency, a retry after a timeout could insert duplicate sets. `client_set_id` is generated on the client and enforced unique server-side — silent deduplication, no error on retry.

### Why client_updated_at is separate from created_at

For offline sync conflict resolution. A set logged offline at 18:11 and edited at 18:45 needs `client_updated_at = 18:45` so the server knows which version to trust. `created_at` is immutable and cannot serve this purpose.

### Why no vector DB in V1

User context is small enough (injuries, preferences, notes) to inject directly into the Gemini prompt as plain text via `user_context_notes`. Vector search becomes valuable when retrieving relevant memories from hundreds of unstructured conversation turns — a V2 problem. `pgvector` extension is installed from day one but not used until V2.

### Why no JSON blobs anywhere

Storing sets or exercises as JSON blobs would make:
- Querying individual sets impossible without parsing
- Indexing impossible
- Progress analytics slow and brittle

All data is in normalised, indexed, queryable columns.