# Mobile App Screen Architecture — AI Gym Tracker (V1)

**Status: LOCKED**
**Version: 1.0**
**Last Updated: March 2026**

---

## Table of Contents

1. Core UX Principle
2. Navigation Structure
3. Onboarding Flow
4. Home Screen
5. Workout Flow
   - 5.1 Template Select / Empty Start
   - 5.2 Active Workout Screen
   - 5.3 Rest Timer (Bottom Sheet)
   - 5.4 Add Exercise Screen
   - 5.5 Exercise Substitution Flow
   - 5.6 Finish Workout Flow
6. Progress Screen
7. Templates Screen
8. Profile Screen
9. Global UX Rules
10. Expo Router File Structure

---

## 1. Core UX Principle

> ⚡ **Logging a set must take under 2 seconds.**

Every screen, interaction, and component is optimised for this. If a design decision slows down logging, it is wrong.

---

## 2. Navigation Structure

### Tab Bar (5 items)

```
[ Home ] [ Progress ] [ ➕ ] [ Templates ] [ Profile ]
```

- The centre **➕ FAB** starts a workout — it is an action, not a tab
- During an active session, the FAB becomes a **pulsing indicator** that returns the user to the active workout from anywhere in the app
- No "Workout" tab — workout is a flow, not a destination

### Full Architecture

```
Home
  ├── Start Workout (FAB)
  ├── Resume Session (conditional)
  ├── Deload Banner (conditional, 7-day reappear)
  └── Week stats + streak

Workout Flow (FAB triggered)
  ├── Template Select / Empty Start
  ├── Active Workout Screen  ← CORE PRODUCT
  │     ├── Sticky header (timer · session name · ⋯ menu)
  │     ├── Sections: Completed / Current / Up Next
  │     ├── Active set highlight
  │     ├── Weight stepper input
  │     ├── Reps quick-tap row + stepper
  │     ├── Inline plate calculator
  │     ├── Voice logging (hold-to-speak mic)
  │     ├── PR banner (non-blocking, 3 sec)
  │     ├── Rest timer (bottom sheet)
  │     └── Exercise substitution flow
  └── Finish Flow
        ├── Confirmation dialog
        ├── Stimulus rating
        ├── AI narrative (async + polling)
        └── Save + Share

Progress
  ├── Charts (strength · volume · bodyweight)
  ├── Records (PRs per exercise)
  └── History (past sessions → tap for full session view)

Templates
  ├── List (tap to start · long press to edit)
  ├── Edit (drag reorder · swipe delete · inline set/rest edit)
  └── AI-suggested (after 3+ sessions)

Profile
  ├── Training context (goal · experience · days/week · units)
  ├── Body stats (bodyweight tracking)
  ├── Export CSV
  └── App preferences
```

---

## 3. Onboarding Flow

**Trigger:** First launch only. Skippable (skip stores defaults).

### Screen Layout

Single screen, progressive — all 4 questions visible:

```
What's your goal?
  [ Strength ]  [ Hypertrophy ]  [ General Fitness ]

Experience level?
  [ Beginner ]  [ Intermediate ]  [ Advanced ]

Days per week?
  [ 2 ]  [ 3 ]  [ 4 ]  [ 5+ ]

Units?
  [ kg ]  [ lbs ]

[ Continue ]
```

### On Complete

- Calls `POST /onboarding/complete`
- Saves directly to `user_profiles`
- Redirects to Home
- Shows suggested starter template based on goal + days_per_week:

```
Based on your goal:
[ Start Push / Pull / Legs ]
```

### Effects

- Populates AI context immediately
- Improves first session narrative
- Improves first progression suggestions

---

## 4. Home Screen

### Layout

```
[ Good evening, Ankit 👋 ]

[ ▶  START WORKOUT ]                ← dominant CTA, ~50% of visible screen

[ ▶  Push Day (Quick Start) ]       ← last used template, one-tap shortcut

[ ⚡ Resume Push Day — 43 min ]     ← conditional, only if active session exists

────────────────────────────────
📉 DELOAD BANNER (conditional)
Your last 3 sessions show reduced
strength. A deload might help.
[ Learn More ]  [ Dismiss ]
────────────────────────────────

LAST SESSION · 2 days ago
Chest Day · 6 exercises · 14 sets

WEEK AT A GLANCE
Mon ✅  Wed ✅  Fri —
Streak: 8 days 🔥
```

### Rules

- START WORKOUT button is the dominant element — largest tap target on screen
- Quick Start shows the last used template only — no list, one tap
- Resume banner only shown if an active (unfinished) session exists in local storage
- Deload banner: dismissible, reappears after 7 days if ignored, disappears permanently if accepted
- Stats section is visible but never competes with the primary CTA

### API Calls

- `GET /workouts/active` — check for resume banner
- `GET /deload/status` — check for deload banner

---

## 5. Workout Flow

---

### 5.1 Template Select / Empty Start

Shown after tapping the FAB (when no active session exists).

```
START WORKOUT

──────── TEMPLATES ──────────
Push Day A
Pull Day
Leg Day
─────────────────────────────

[ + Start Empty Workout ]
```

Tapping a template calls `POST /workouts/start` with `template_id`.
Tapping Empty Workout calls `POST /workouts/start` with no template.

**Empty workout first-exercise state:**

```
──────── START HERE ─────────
[ + Add First Exercise ]

Or use a template:
Push Day  /  Pull Day  /  Legs
─────────────────────────────
```

---

### 5.2 Active Workout Screen

> 🔥 This is the core product. This screen must be perfect.

### Sticky Header

```
[ Push Day  |  42 min  |  ⋯ ]
```

- Session name (editable on tap)
- Elapsed timer (always running)
- ⋯ overflow menu → `Finish Workout` / `Discard Workout`
- **No direct Finish button in header** — prevents accidental taps

**Finish confirmation (after tapping Finish in ⋯ menu):**

```
Finish Workout?
4 exercises · 14 sets · 43 min

[ Save & Finish ]   [ Keep Going ]
```

### Screen Sections

```
──────── COMPLETED ──────────
✅ Overhead Press   3 sets      ← collapsed card, tap to expand
✅ Lateral Raise    4 sets

──────── CURRENT ────────────
Bench Press               [Form] [Replace]
Last: 60×10 / 60×8 / 55×8

Set 1   60 × 10   ✅
Set 2   60 × 8    ✅
▶ Set 3  [60] × [_]              ← active row, highlighted

🏋️ 20kg bar + 20 + 10 + 2.5 each side   ← inline plate calculator

[ + Add Set ]
[ 🎤 Hold to log ]

──────── UP NEXT ────────────
Triceps Pushdown            ← preview only, not interactive
[ + Add Exercise ]
```

### Active Set Highlight

The current set row is visually distinct — different background, larger text, cursor auto-focused on reps field. During fatigue, user must never wonder which set they are on.

### Weight Input — Stepper

```
[ − ]   82.5 kg   [ + ]
```

- Tap: ±2.5kg (default increment)
- Long press: fast scroll through values
- Tap the number: opens fine-tune wheel for edge cases
- Increment selector: `[ 1.25kg ]  [ 2.5kg ]  [ 5kg ]`

No keyboard for weight input.

### Reps Input — Quick-Tap Row + Stepper

```
6   8   10   12   15   20
```

Tap a common value → instantly fills reps field. Covers 95% of use cases.

For edge cases:

```
[ − ]  10  [ + ]
```

No keyboard for reps input.

### Inline Plate Calculator

Updates instantly when weight changes. Always visible below the active weight field.

```
🏋️ 20kg bar + 20 + 10 + 2.5 each side
```

Bar weight is configurable in Profile (default 20kg).

### Voice Logging

Large mic button below the active set row.

```
[ 🎤 Hold to log ]
```

- Hold to activate (push-to-talk only — prevents false triggers in noisy gyms)
- Release → transcription sent to `POST /ai/parse-voice`
- Confirmation card appears before committing:

```
Bench Press — 60kg × 8
✅ Confirm    ✏️ Edit    ❌ Cancel
```

- `confidence: low` → warning indicator on confirmation card
- Set is never committed without explicit confirm

### PR Banner (Non-Blocking)

Appears above the active set row after a PR is detected. Auto-dismisses after 3 seconds. Never blocks input. Never opens a modal.

```
🏆 New PR — Bench Press   +3.2% estimated 1RM
```

Haptic feedback: stronger vibration than standard set confirmation.

### Exercise Actions

Each exercise card (current or completed) has:

```
[ Replace Exercise ]   [ View Form ]   [ Remove ]
```

- Replace → opens Substitution Flow (5.5)
- View Form → bottom sheet with form cues and common mistakes
- Remove → confirmation then removes exercise + all its sets

### Swipe & Gesture Rules

- Swipe left on a set row → delete with undo toast:
  ```
  Set deleted  [ Undo ]
  ```
- Auto-scroll after each logged set — keeps active row visible
- Auto-focus moves to next set's reps field after confirmation

### Auto-save (Crash Recovery)

Every confirmed set is saved to MMKV local storage instantly. No batching. No delay.

If the app is closed, crashes, or the phone restarts mid-workout, the session is fully restored on next open. Home screen shows:

```
⚡ Resume Push Day — 43 min — 14 sets
```

---

### 5.3 Rest Timer (Bottom Sheet)

Appears automatically after each confirmed set. Does not take over the full screen — bottom sheet keeps workout context visible.

```
──────── REST ───────────────
         01 : 23

    [ −15 ]       [ +15 ]

        [ Skip ]

Next: Set 3 → 60 × 9
─────────────────────────────
```

- Auto-starts immediately after set confirm
- Auto-dismisses at 0:00, returns focus to active set row
- Sound + vibration alert on completion
- Next set suggestion shown during rest

**Auto Rest Timer Toggle (in Profile / Preferences):**

```
Auto Rest Timer:  [ ON / OFF ]
```

- ON (default): starts automatically after every set
- OFF: user taps to start manually

---

### 5.4 Add Exercise Screen

Opened via `[ + Add Exercise ]` during an active workout or template edit.

```
[ 🔍 Search exercises... ]

──────── SUGGESTED ──────────
[ Chest (current) ]           ← "same muscle as current" shortcut
Incline DB Press
Cable Fly

──────── RECENT ─────────────
Triceps Pushdown
Lateral Raise
Pull-ups

──────── MUSCLE FILTER ──────
[Chest] [Back] [Legs]
[Shoulders] [Arms] [Core]
```

- "Same Muscle as Current" shortcut removes thinking entirely mid-workout
- Muscle filter buttons let user browse without typing
- Search handles synonym normalisation server-side
- API: `GET /exercises?q=&muscle=&limit=`

---

### 5.5 Exercise Substitution Flow

Triggered by tapping `[ Replace Exercise ]` on any exercise card.

```
Can't do Incline Smith Machine Press?

SUBSTITUTES:
1. Incline Dumbbell Press       ← closest match
2. Incline Barbell Press
3. Incline Machine Chest Press
4. High-to-Low Cable Fly

[ Keep Original ]
```

- Substitution is noted in session log
- Progress history tracked separately per exercise
- API: `GET /exercises/{id}/substitutions`
- On select: `PATCH /workouts/{id}/exercises/{ex_id}` with `substitute_exercise_id`

---

### 5.6 Finish Workout Flow

Three sequential steps after confirming finish.

**Step 1 — Stimulus Rating**

```
How was the muscle stimulus today?

💤 Low    🔸 Moderate    💪 Good    🔥 Excellent
```

Single tap. Takes under 2 seconds.

**Step 2 — AI Narrative**

```
Strong session today. Your bench held
steady despite going heavier on Set 1.

Tricep volume was a bit low this week.
Consider adding a set next time.

Consistency: 3 of 3 this week. 💪

                              [ 📤 Share ]
```

- Narrative generated asynchronously; client polls `GET /workouts/{id}/summary` for `ai_narrative`
- Skeleton shown while generating:
  ```
  Generating your summary...
  ```
- Share button outputs formatted text:
  ```
  Push Day 💪
  Bench Press PR +3.2%
  Consistency: 3/3 this week
  Tracked with [App Name]
  ```

**Step 3 — Save**

Session saved. User returned to Home screen.

---

## 6. Progress Screen

Three tabs: Charts · Records · History

### Charts Tab

Loads each chart independently — tab renders progressively.

**Strength Chart**
- Line graph: estimated 1RM over time per exercise
- Exercise selector dropdown
- Period selector: 30d · 90d · 1y · All
- API: `GET /progress/strength?exercise_id=&period=`

**Volume Chart**
- Bar chart: weekly sets per muscle group
- Low-volume groups flagged visually (⚠️)
- API: `GET /progress/volume?period=`

**Bodyweight Chart**
- Line graph: bodyweight over time
- API: `GET /body-weight?period=`

**Empty State (fewer than 3 sessions):**

```
Log 3 workouts to unlock progress insights
```

### Records Tab

```
Bench Press
  Estimated 1RM    102.5kg    Mar 16
  Best set of 5     90.0kg    Feb 20
  Best set of 10    75.0kg    Mar 10

Squat
  Estimated 1RM    140.0kg    Mar 12
```

- API: `GET /records`
- Grouped by exercise
- Tapping an exercise opens its strength chart

### History Tab

```
Push Day · Mar 16
6 exercises · 14 sets · 8,200kg · 52 min     →

Pull Day · Mar 14
5 exercises · 12 sets · 6,400kg · 44 min     →

Leg Day · Mar 12
5 exercises · 16 sets · 12,000kg · 58 min    →
```

- Cursor-based infinite scroll
- API: `GET /workouts/history?cursor=&limit=20`
- Tap row → full session detail view (read-only, uses `GET /workouts/{id}/summary`)

---

## 7. Templates Screen

### Template List

```
Push Day A               → [ Start ]
Pull Day                 → [ Start ]
Leg Day                  → [ Start ]

[ + Create Template ]
```

- Tap `Start` → calls `POST /workouts/start` with `template_id`
- Long press → enters edit mode
- AI-suggested template shown after 3+ sessions:
  ```
  💡 Based on your history:
  [ Save as Push / Pull / Legs ]
  ```

### Template Edit Screen

```
Push Day A

Bench Press           ↕  ✏️  🗑️
Incline DB Press      ↕  ✏️  🗑️
Cable Fly             ↕  ✏️  🗑️
Overhead Press        ↕  ✏️  🗑️
Lateral Raise         ↕  ✏️  🗑️
Triceps Pushdown      ↕  ✏️  🗑️

[ + Add Exercise ]
```

- ↕ drag handle to reorder
- ✏️ tap to edit default sets and rest time per exercise
- 🗑️ swipe or tap to delete (with undo toast)
- APIs: `PATCH /templates/{id}/exercises/{ex_id}`, `DELETE /templates/{id}/exercises/{ex_id}`

---

## 8. Profile Screen

### Training Context (AI Brain Input)

```
MY TRAINING

Goal:            Hypertrophy  ▾
Experience:      Intermediate ▾
Days / week:     4            ▾
Units:           kg           ▾
```

This section feeds the AI directly — changes here improve insight quality immediately.

### Body Stats

```
BODY WEIGHT
Current: 75.5 kg
[ + Log Today's Weight ]

[ View Weight Chart → ]
```

### Data & Settings

```
Export Data       → Download CSV
Bar Weight        → 20kg  ▾
Auto Rest Timer   → ON / OFF
Dark Mode         → ON / OFF
```

---

## 9. Global UX Rules

### One-Hand Usage
All primary interactions reachable with the right thumb. Critical tap targets (set confirm, mic button, stepper) are in the lower two-thirds of the screen.

### Big Tap Targets
Gym environment = sweaty hands. All interactive elements minimum 44×44pt. Set confirmation checkmark is oversized by design.

### No Keyboard During Workout
Weight input: stepper with increment selector.
Reps input: quick-tap row + stepper fallback.
Exercise search: the only acceptable keyboard use during a workout — user is not mid-set.

### Dark Mode Default
Gym lighting favours dark UI. Dark mode is the default. Light mode available in preferences.

### Offline First — No Spinners During Workout
Every action during an active workout reads from and writes to local storage (MMKV) first. Network calls are non-blocking. No loading spinner ever appears during the core logging loop.

### Haptic Feedback
- Set confirmed → standard vibration
- PR detected → stronger vibration
- Rest timer complete → distinctive pulse
- Swipe to delete → light tap

### Auto-Focus and Auto-Scroll
- After set confirmed: cursor moves to next set's reps field automatically
- After new set added: screen scrolls to keep the active row visible at all times

---

## 10. Expo Router File Structure

```
app/
├── _layout.tsx                    ← root layout, tab bar definition
├── index.tsx                      ← Home screen
│
├── workout/
│   ├── index.tsx                  ← Template Select / Empty Start
│   ├── active.tsx                 ← Active Workout Screen (core)
│   └── finish.tsx                 ← Finish Flow (rating → narrative → save)
│
├── progress/
│   ├── _layout.tsx                ← tab layout (Charts / Records / History)
│   ├── charts.tsx
│   ├── records.tsx
│   └── history/
│       ├── index.tsx              ← History list
│       └── [id].tsx               ← Session detail (read-only)
│
├── templates/
│   ├── index.tsx                  ← Template list
│   └── [id]/
│       ├── index.tsx              ← Template detail / edit
│       └── exercises.tsx          ← Exercise editor within template
│
├── profile/
│   └── index.tsx                  ← Profile + settings
│
└── onboarding/
    └── index.tsx                  ← First launch only
```

**Key notes:**
- `workout/active.tsx` is the most critical file in the codebase
- `[id].tsx` notation is Expo Router's dynamic route syntax
- Onboarding is a separate route — redirected away from on subsequent launches via `GET /onboarding/status`
