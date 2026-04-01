# Build Tasks — V1

## Phase 1 — Foundation (do these first, in order)
- [ ] T01: Initialise Expo project with TypeScript and Expo Router
- [ ] T02: Set up Supabase Auth client (auth only)
- [ ] T03: Set up FastAPI project structure per tech-stack.md
- [ ] T04: Run database migrations from database-schema.md
- [ ] T05: Seed exercises table from knowledge-base.csv
- [ ] T06: Implement JWT middleware in FastAPI

## Phase 2 — Core API
- [ ] T07: POST /api/v1/profile and GET /api/v1/profile
- [ ] T08: GET/POST /api/v1/onboarding
- [ ] T09: GET /api/v1/exercises (search + filter)
- [ ] T10: GET /api/v1/exercises/{id}
- [ ] T11: GET /api/v1/exercises/{id}/last-performance
- [ ] T12: POST /api/v1/workouts/start
- [ ] T13: POST /api/v1/sets (core endpoint — PR detection + progression)
- [ ] T14: POST /api/v1/workouts/{id}/finish

## Phase 3 — Core Screens
- [ ] T15: Onboarding screen
- [ ] T16: Home screen
- [ ] T17: Template select screen
- [ ] T18: Active workout screen (weight stepper + reps quick-tap)
- [ ] T19: Rest timer (bottom sheet)
- [ ] T20: Add exercise screen

## Phase 4 — WOW Features
- [ ] T21: Voice logging (hold-to-speak + confirmation card)
- [ ] T22: Plate calculator (inline)
- [ ] T23: PR banner (non-blocking)
- [ ] T24: End-of-session AI narrative (polling-based delivery)
- [ ] T25: Deload detection service

## Phase 5 — Progress & Polish
- [ ] T26: Progress charts screen
- [ ] T27: Personal records screen
- [ ] T28: History screen
- [ ] T29: Templates screen with drag-reorder
- [ ] T30: Offline sync (MMKV queue + POST /sync)
