# LiftIQ
# Product Requirements Document (V1 — MVP)

**Status: LOCKED**
**Version: 1.0**
**Last Updated: March 2026**

---

## Table of Contents

1. Product Overview
2. Core Product Philosophy
3. Target Users
4. Product Scope (V1 MVP)
5. Core Features
   - 5.1 Workout Logging
   - 5.2 Voice Logging
   - 5.3 Rest Timer
   - 5.4 Workout Templates & Quick Start
   - 5.5 Previous Workout Reference
   - 5.6 Adaptive Progression Suggestions
   - 5.7 Deload Detection
   - 5.8 Plate Calculator
   - 5.9 Exercise Form Guidance
   - 5.10 Exercise Substitution System
   - 5.11 Progress Dashboard
   - 5.12 Stimulus Quality Feedback
   - 5.13 Personal Record Tracking
   - 5.14 End-of-Session AI Narrative
   - 5.15 Exercise Name Normalization
   - 5.16 Data Export
6. Exercise Knowledge Base
7. AI System & Memory Architecture
8. Technical Architecture & Stack
9. Offline Capability
10. Features Deferred to V2+
11. MVP Feature Priority Matrix
12. Revision Log

---

## 1. Product Overview

### 1.1 Vision

This project builds an **AI-assisted workout logging and progress tracking mobile application** designed specifically for **weight training gym users**.

Most existing fitness apps focus only on logging. They lack intelligent feedback, contextual suggestions, and the training insights that experienced lifters depend on.

This application combines:

- Workout logging
- AI-based insights
- Exercise knowledge base
- Personalized recommendations

The goal is an application that behaves like an **experienced gym partner or coach**, helping users track efficiently, understand progress, improve exercise selection, and maintain long-term consistency.

### 1.2 Out of Scope

The following are explicitly out of scope for this product:

- CrossFit
- Yoga / Mobility training
- Dance / Zumba
- Cardio-only training

These may be addressed in separate future projects.

### 1.3 Key Differentiators

| Feature | Generic Fitness Apps | This App |
|---|---|---|
| Workout logging | ✓ | ✓ |
| Voice-based logging | ✗ | ✓ ⭐ |
| Adaptive progression | ✗ | ✓ |
| Deload detection | ✗ | ✓ ⭐ |
| Plate calculator | Rare | ✓ ⭐ |
| Stimulus quality tracking | ✗ | ✓ |
| End-of-session AI narrative | ✗ | ✓ ⭐ |
| Gym-culture-aware AI | ✗ | ✓ |

⭐ = WOW factor feature

---

## 2. Core Product Philosophy

### 2.1 Logging Must Be Extremely Fast

Workout logging must be **faster than writing in a notebook**. If logging is slow or complicated, users abandon the app.

The system supports:
- Quick manual logging with no keyboard during sets
- Voice logging (hold-to-speak)
- Flexible formats — approximate entries allowed
- Smart autofill from previous performance

### 2.2 The App Thinks Like an Experienced Gym Goer

Instead of generic fitness advice, the system reflects real gym culture and lifting practices:

- Compound lifts get heavy, low-rep progression logic
- Isolation exercises are treated differently (reps first, then weight)
- Progression increments respect exercise-specific physiology
- The exercise knowledge base encodes these patterns

### 2.3 Adapt to Real Training Conditions

Real gyms are imperfect. Equipment is occupied, energy varies, rep counts are forgotten, sets go to failure. The application handles these scenarios without friction.

### 2.4 Intelligence Without Overwhelm

AI insights surface at the right moment, not constantly. Users come to train, not to read reports. Every insight must be short, actionable, and feel like advice from a knowledgeable friend.

---

## 3. Target Users

The application is designed for **people who regularly train in a gym with weights** — beginners through advanced trainees.

| Segment | Description | Primary Needs |
|---|---|---|
| Beginner | Learning exercises, building initial strength | Form guidance · Simple tracking · Motivation |
| Intermediate | Training consistently, tracking measurable progress | Progressive overload · Templates · Progress graphs |
| Advanced | Structured programs, high training awareness | Volume analytics · Deload detection · Smart substitutions |

---

## 4. Product Scope (V1 MVP)

The first version focuses on: **Workout Logging + AI Insights**

- Users log workouts quickly
- AI analyses patterns over time
- AI surfaces timely insights and suggestions

The application will **not** function as a full AI coach in V1, but as an **intelligent workout tracker with coaching awareness**.

The product must feel fast, useful, and smart from the very first session.

---

## 5. Core Features

---

### 5.1 Workout Logging

Users can log: exercise name, weight, reps, sets, and optional per-set notes.

**Standard logging:**
```
Bench Press
  60kg × 10
  60kg × 8
  55kg × 8
```

**Flexible / Approximate logging** — rep field is optional:
```
Triceps Pushdown
  38kg × 2 sets   ← rep count unknown, stored as-is
  43kg × 12
```

**Failure sets:**
```
Lateral Raise — 20kg — to failure
```

**Bodyweight exercises:**
```
Pull-ups — Bodyweight + 10kg — 8 reps
```

**RPE logging (optional field):**
```
Squat — 100kg × 5 — RPE 8
```

RPE (Rate of Perceived Exertion, scale 1–10) is never required. Used by AI to improve insight quality.

---

### 5.2 Voice Logging ⭐

Users log sets via voice command, reducing the need to type between sets.

**Interaction:** A large microphone button is displayed on the active exercise screen. The mic activates **only while held** (push-to-talk). This prevents false triggers in noisy gym environments.

**Context-aware parsing:**
```
User says: "60 for 8"

System interprets:
  Exercise: Bench Press  (currently active)
  Weight:   60kg
  Reps:     8
```

**Post-log confirmation card — always shown before committing:**
```
Bench Press — 60kg × 8
✅ Confirm    ✏️ Edit    ❌ Cancel
```

**Confidence levels:**
- `high` → confirm button highlighted
- `medium` → normal confirmation
- `low` → warning indicator shown, user prompted to verify carefully

Set is never committed without explicit confirm.

---

### 5.3 Rest Timer

A configurable rest timer is built into every workout session.

**Behaviour:**
- Starts automatically after each confirmed set (auto-start is toggleable in settings)
- Default rest duration set by exercise type from the knowledge base:
  - Compounds: 2–3 minutes
  - Isolation: 60–90 seconds
- User can override at any time
- +15s / −15s adjustment buttons during countdown
- Bottom sheet UI — keeps workout context visible
- Sound + vibration alert on completion
- Auto-dismisses at zero, returns focus to active set row
- Next set suggestion shown during rest

---

### 5.4 Workout Templates & Quick Start

Users often follow the same routine repeatedly. Templates eliminate re-entering exercises each session.

**Template structure:**
```
Template: Push Day A

1. Bench Press           3 sets · 2 min rest
2. Incline Dumbbell Press  3 sets · 2 min rest
3. Cable Fly             3 sets · 90 sec rest
4. Overhead Press        3 sets · 2 min rest
5. Lateral Raise         4 sets · 60 sec rest
6. Triceps Pushdown      3 sets · 60 sec rest
```

**Quick Start:** Home screen shows a one-tap button for the last used template. Tapping pre-populates all exercises with last-used weights loaded automatically from history.

**Auto-generated templates:** After 3+ sessions, the AI detects recurring exercise patterns and offers to save them as a named template.

---

### 5.5 Previous Workout Reference

When opening an exercise in a session, the last logged performance for that exercise is shown inline — no navigation required.

```
Bench Press

Last workout (3 days ago):
  60kg × 10
  60kg × 8
  55kg × 8
```

---

### 5.6 Adaptive Progression Suggestions

The system suggests target performance based on previous workouts.

**Basic suggestion:**
```
Previous session:  60×10 / 60×8 / 55×8
Suggested target:  Set 1 → 60 × 11
```

**In-session adaptation** — if the user underperforms, later suggestions adjust:
```
Target:   60 × 11
Actual:   60 × 7
→ Next suggestion: 57.5 × 8
```

**Progression rules (from knowledge base):**
- Compounds: progress by weight when top sets are completed cleanly
- Isolation: progress reps first, then weight
- Increments are exercise-specific (2.5kg for bench vs. 1.25kg for lateral raise)
- Deload weeks reset the progression baseline

Progression logic is **rule-based in the backend** (`rule_engine.py`). Gemini is called only as a fallback for edge cases. This keeps the core loop fast and cost-efficient.

---

### 5.7 Deload Detection ⭐

The system monitors multi-session performance trends and automatically detects when a user may be overreaching or due for a deload.

**Detection triggers (2+ signals required):**
- Performance drops across 2+ consecutive sessions on multiple exercises
- Stimulus quality ratings trending downward
- RPE trending upward for the same weights
- User manually logs fatigue or soreness

**User communication — non-intrusive card on Home screen:**
```
📉 Performance dip detected

Your bench, squat and overhead press have dipped
across 3 sessions. A deload might help.

[ Learn More ]  [ Dismiss ]
```

Banner is dismissible. Reappears after 7 days if ignored. Disappears permanently if accepted.

**Deload week mode:** Generates a reduced-intensity version of the user's current routine (~40% volume reduction, ~60% working weight). Session flagged as "Deload Week" in history.

Detection runs inside `POST /workouts/{id}/finish` via `deload_service.py`.

---

### 5.8 Plate Calculator ⭐

When a target weight is entered, the app shows exactly which plates to load on the barbell. Available inline during logging and as a standalone tool.

**Example:**
```
User logs: Bench Press — 82.5kg

🏋️ 20kg bar + 20 + 10 + 2.5 each side
```

Updates instantly as weight changes. Always visible below the active weight field. Works fully offline.

**Configuration (user-editable):**
- Bar weight: 20kg default (options: 15kg, 20kg, custom)
- Available plates: standard set (1.25, 2.5, 5, 10, 15, 20, 25kg per side)
- Unit system: kg or lbs (set in profile)

---

### 5.9 Exercise Form Guidance

Each exercise includes form guidance written in gym-native language, accessible during a session via a bottom sheet.

**Content per exercise:**
- Key form cues (3–5 points)
- Common mistakes to avoid (2–3 points)
- Suggested rep range and feel

**Example — Bench Press:**
```
Cues:
  • Squeeze shoulder blades before unracking
  • Keep feet flat and drive through the floor
  • Bar touches lower chest — not the neck
  • Control the descent — do not drop it
  • Avoid elbows flaring past 75 degrees

Common mistake:
  Benching with a completely flat back. A small arch
  is natural and protective. Flat = shoulder problems.
```

---

### 5.10 Exercise Substitution System

When equipment is occupied, users tap "Replace Exercise" on any exercise card.

**Example:**
```
Can't do Incline Smith Machine Press?

1. Incline Dumbbell Press       ← closest match
2. Incline Barbell Press
3. Incline Machine Chest Press
4. High-to-Low Cable Fly
```

Substitutions are noted in the session log. Progress history for the original and substituted exercise is tracked separately.

---

### 5.11 Progress Dashboard

Three-tab dashboard: Charts · Records · History

**Charts tab:**
- Strength: estimated 1RM per exercise over time (line graph)
- Volume: weekly sets per muscle group (bar chart, low-volume groups flagged)
- Bodyweight: weight over time (line graph)
- Period selector: 30d · 90d · 1y · All
- Empty state: "Log 3 workouts to unlock progress insights"

**Records tab:**
```
Bench Press
  Estimated 1RM    102.5kg    Mar 16
  Best set of 5     90.0kg    Feb 20
  Best set of 10    75.0kg    Mar 10
```

**History tab:**
```
Push Day · Mar 16
6 exercises · 14 sets · 8,200kg · 52 min  →
```

Tap row → full session detail (read-only).

---

### 5.12 Stimulus Quality Feedback

After each session, a single-tap stimulus rating is requested. Takes under 2 seconds.

```
How was the muscle stimulus today?

💤 Low    🔸 Moderate    💪 Good    🔥 Excellent
```

Data is used in deload detection, AI narrative generation, and volume trend analysis.

**AI insight example (if Low is logged 3+ times for a muscle group):**
```
Your chest stimulus has been rated Low for 3 sessions.
Consider dropping weight 10–15% and focusing on the stretch.
```

---

### 5.13 Personal Record Tracking

PRs are detected automatically on every set log — no manual entry required.

| PR Type | Definition |
|---|---|
| Estimated 1RM | Calculated from weight × reps using the Epley formula |
| Rep PR | Highest weight achieved for a specific rep count |
| Volume PR | Highest total volume (sets × reps × weight) in a single session |

**In-session notification (non-blocking, 3 seconds, never blocks input):**
```
🏆 New PR — Bench Press   +3.2% estimated 1RM
```

Haptic feedback stronger than standard set confirmation.

---

### 5.14 End-of-Session AI Narrative ⭐

After completing a workout, the AI generates a short personalised 3–5 sentence summary.

**Example:**
```
Strong session today. Your bench held steady despite
going heavier on Set 1 — that's a good sign.

Tricep volume was a bit low this week. Consider
adding a set of pushdowns next time.

Consistency: 3 of 3 this week. That's what
progress looks like. 💪
```

**Generation inputs:**
- Exercises performed vs. last session
- PRs hit
- Stimulus quality rating
- Volume per muscle group vs. recent average
- Deload signals (if any)
- User's training history and goals

**Delivery:** Generated asynchronously after session finish. Client polls `GET /workouts/{id}/summary` until `ai_narrative` is available. Show skeleton ("Generating your summary...") while polling.

**Share button:**
```
Push Day 💪
Bench Press PR +3.2%
Consistency: 3/3 this week
Tracked with [LiftIQ]
```

---

### 5.15 Exercise Name Normalization

The system maintains a synonym map. All user-entered variants resolve to a canonical name before storage.

```
"Military Press" = "OHP" = "Shoulder Press" → Barbell Overhead Press
```

Ensures accurate progress tracking regardless of how the user types the exercise name. Custom exercises can be added and manually tagged to a muscle group.

---

### 5.16 Data Export

Users can export complete workout history at any time via Settings → Export Data → Download CSV.

The CSV includes all sessions, exercises, sets, weight, reps, and notes. Importable into Excel or Google Sheets.

**Purpose:** Builds user trust, reduces lock-in anxiety, enables manual migration.

---

## 6. Exercise Knowledge Base

A structured internal dataset that powers AI insights, substitutions, form guidance, rest timer defaults, and progression logic. Seeded from `knowledge-base.csv` on initial database setup. ~150 exercises in V1.

### Schema Per Exercise

| Field | Example |
|---|---|
| Canonical name | Dumbbell Lateral Raise |
| Synonyms | Side raise, Lateral delt raise |
| Primary muscle | Side deltoid |
| Secondary muscles | Front delt, upper traps |
| Typical rep range | 12–20 |
| Progression type | Reps first, then weight |
| Weight increment | 1–2.5kg |
| Fatigue profile | High |
| Progression speed | Slow |
| Category | Isolation |
| Movement pattern | Abduction |
| Equipment | Dumbbell, Cable |
| Substitutes | Cable lateral raise, Machine lateral raise |
| Form cues | [list] |
| Common mistakes | [list] |

---

## 7. AI System & Memory Architecture

### 7.1 What the AI Does

- Parses voice-logged sets into structured data
- Generates adaptive progression suggestions (edge cases only — see 7.3)
- Detects deload signals from performance trends
- Generates end-of-session narratives
- Analyses stimulus quality trends
- Detects exercise synonyms during user input
- Responds to exercise substitution requests

### 7.2 Memory Architecture (V1)

The LLM has no native persistent memory. Context is manually injected into every API call.

**Prompt structure (every AI call):**
```
[System Instructions]
  → Role, tone, gym knowledge rules, output format

[User Profile]
  → Training age · Goal · Experience · Unit preference

[User Context Notes]
  → Plain text from user_context_notes table
  → Example: "Reported shoulder discomfort during lateral raises (March 2026).
               Prefers dumbbells over barbell for pressing movements."

[Recent Workout Data]
  → Last 3–5 sessions from DB, structured as text

[Current Request]
  → The specific task
```

**User context notes** are written to the `user_context_notes` PostgreSQL table when:
- User mentions injury or discomfort
- AI detects a persistent trend (e.g., consistently low stimulus)
- User explicitly sets a preference

This covers the "shoulder pain memory" use case without vector embeddings.

### 7.3 Progression Logic

Progression suggestions are **rule-based** in `rule_engine.py`, not AI calls:

```
POST /sets
  → rule_engine.py
      → simple case (add 1 rep / increase weight) → deterministic
      → edge case (new exercise, insufficient history) → Gemini fallback
```

This keeps the core logging loop fast and cost-efficient. Gemini is not called on every set.

### 7.4 AI Model Allocation

| Task | Model | Rationale |
|---|---|---|
| Voice input parsing | Gemini 1.5 Flash | Fast, cheap, low latency |
| End-of-session narrative | Gemini 1.5 Pro | Higher quality text |
| Progression edge cases | Gemini 1.5 Flash | Occasional fallback only |
| Deload detection | Rule-based | More reliable than AI for this |
| Synonym detection | Rule-based + lookup | Deterministic preferred |

### 7.5 AI Abstraction Layer

All services call `ai_service.py`, never Gemini directly. This allows swapping to GPT-4o, Claude, or a fine-tuned model without rewriting the application.

### 7.6 Vector DB (V2)

`pgvector` extension is installed from day one but not activated in V1. Structured context notes are sufficient for V1 memory needs. Vector search becomes valuable in V2 when long-term context retrieval across many sessions is needed.

---

## 8. Technical Architecture & Stack

### 8.1 Frontend — React Native + Expo

**Android-first, iOS in V2.**

| Library | Purpose |
|---|---|
| Expo Router | File-based navigation |
| TanStack Query | Server state, caching, offline sync |
| Zustand | Local UI state |
| react-native-mmkv | Fast local storage for offline queue |

### 8.2 Backend — Python FastAPI

Async, modular. Well-suited for LLM API calls (I/O heavy).

**Structure:**
```
app/
├── routers/         ← workouts, sets, exercises, ai, templates, profile, sync
├── services/        ← ai_service, rule_engine, pr_service, deload_service,
│                       narrative_service, sync_service
├── models/          ← SQLAlchemy table models
├── schemas/         ← Pydantic request/response validation
└── main.py
```

Add Celery + Redis for background jobs when needed (narrative generation is the first candidate).

### 8.3 Database - PostgreSQL (Self-Hosted)

PostgreSQL is the primary application database, decoupled from Supabase.
Supabase Auth is used exclusively for authentication. The database is fully decoupled and runs on a self-hosted PostgreSQL instance.

- Supabase Auth is retained exclusively for authentication
- Database runs locally via Docker in development
- Production uses PostgreSQL on Railway/Fly.io or another managed provider
- pgvector installed from day one, activated in V2
- Use Alembic for migrations

### 8.4 AI Engine - Google Gemini API

Abstracted behind `ai_service.py`. Gemini 1.5 Flash for speed-sensitive tasks, Gemini 1.5 Pro for narrative generation.

Rate limit AI endpoints from day one — LLM calls are expensive at scale.

### 8.5 Speech-to-Text — @react-native-voice/voice

On-device STT via Android's Google Speech API. Free, low latency, offline capable.

Upgrade path: OpenAI Whisper API in V2 if accuracy in noisy environments becomes a user complaint.

> **Note:** Expo Speech API is text-to-speech only, not speech-to-text. Do not use it for voice logging.

### 8.6 Infrastructure

- **Local dev:** Docker Compose (FastAPI + PostgreSQL)
- **Production:** Railway or Fly.io for FastAPI + PostgreSQL; any managed PostgreSQL provider is acceptable

### 8.7 Full Stack Summary

| Layer | Technology |
|---|---|
| Mobile frontend | React Native + Expo |
| Navigation | Expo Router |
| State management | Zustand + TanStack Query |
| Local storage | react-native-mmkv |
| Backend API | Python FastAPI |
| Database | PostgreSQL (self-hosted local, managed optional in production) |
| Vector extension | pgvector (install now, use V2) |
| Auth | Supabase Auth |
| AI engine | Google Gemini (abstracted via ai_service.py) |
| Speech-to-text | @react-native-voice/voice |
| Background jobs | Celery + Redis (when needed) |
| Dev infra | Docker Compose |
| Production hosting | Railway / Fly.io |

---

## 9. Offline Capability

### Works Fully Offline
- Manual workout logging (sets, reps, weight, notes)
- Rest timer
- Plate calculator
- Exercise form guidance (cached after first load)
- Previous workout data (cached locally)

### Sync Behaviour
- Every confirmed set saved to MMKV instantly — no batching, no delay
- On reconnection, sync queue pushes to `POST /api/v1/sync` automatically
- Conflict resolution: `client_updated_at` timestamp determines which version to trust
- Offline logs are always trusted (user was there)

### Requires Connectivity
- AI narrative generation (post-session, non-blocking)
- Voice logging transcription
- Progress dashboard for large history

---

## 10. Features Deferred to V2+

| Feature | Reason Deferred |
|---|---|
| Workout split generator | Complex AI validation; not core to daily logging loop |
| CSV import from other apps | High parsing variability; manual onboarding sufficient |
| Vector DB memory | Structured context notes adequate for V1 |
| TTS Gym Bro motivator | Nice-to-have; not core to MVP |
| AI narrative tone customisation | Ship with one tone first |
| AI form analysis via camera | Major ML complexity; high-value V2 feature |
| Wearable integration | Out of current scope |
| Automatic rep counting | Requires device sensor integration |
| Community features | Not relevant to solo-use tracking loop |
| Live AI workout coach | V3+ feature |
| OCR import from notebooks | Lower priority than camera form analysis |
| OpenAI Whisper STT | Upgrade if accuracy complaints arise |

---

## 11. MVP Feature Priority Matrix

| Priority | Feature | Complexity | Impact |
|---|---|---|---|
| P0 — Must Ship | Workout logging (manual, flexible, RPE, bodyweight) | Low | Critical |
| P0 — Must Ship | Previous workout reference | Low | Critical |
| P0 — Must Ship | Plate calculator ⭐ | Low | High |
| P0 — Must Ship | Rest timer | Low | High |
| P0 — Must Ship | Workout templates & quick start | Medium | High |
| P0 — Must Ship | Exercise name normalization | Medium | Critical |
| P0 — Must Ship | Personal record tracking | Medium | High |
| P0 — Must Ship | Onboarding (4-question flow) | Low | High |
| P1 — Core MVP | Voice logging ⭐ | Medium | High |
| P1 — Core MVP | Adaptive progression suggestions | Medium | High |
| P1 — Core MVP | End-of-session AI narrative ⭐ | Medium | High |
| P1 — Core MVP | Exercise substitution | Medium | Medium |
| P1 — Core MVP | Exercise form guidance | Medium | Medium |
| P2 — Full MVP | Progress dashboard | Medium | High |
| P2 — Full MVP | Deload detection ⭐ | Medium | High |
| P2 — Full MVP | Stimulus quality feedback | Low | Medium |
| P2 — Full MVP | Data export (CSV) | Low | Medium |
| P2 — Full MVP | Crash recovery / session restore | Low | Critical |

---

## 12. Revision Log

| Version | Date | Summary |
|---|---|---|
| 1.0 (original) | Initial | Original PRD draft |
| 1.0 (final) | March 2026 | Added: rest timer, workout templates, plate calculator, end-of-session AI narrative, bodyweight/RPE logging, data export, onboarding flow, crash recovery. Confirmed WOW factors: voice logging, deload detection, plate calculator, AI narrative. Removed from MVP: split generator, CSV import. Updated tech stack: added Supabase Auth, Expo Router, TanStack Query, react-native-mmkv, clarified STT library. Added AI memory architecture, progression logic approach, async narrative fetch via API polling. |
