# UI Guidelines — LiftIQ (V1)

**Status: LOCKED**
**Version: 1.0**
**Last Updated: March 2026**

---

## Table of Contents

1. Design Philosophy
2. Theme & Colors
3. Typography
4. Layout & Spacing
5. Components
6. Screen Guidelines
7. Animations & Feedback
8. Loading States
9. Global UX Rules
10. Accessibility
11. Anti-Patterns
12. Reference Apps

---

## 1. Design Philosophy

LiftIQ must feel like a **serious gym tool** — fast, focused, and powerful. Not a wellness app. Not a fitness tracker. A tool built for people who train hard.

### Core Principles

- ⚡ Fast interaction — logging a set takes under 2 seconds
- 🖐️ One-hand usage — thumb-first design throughout
- 🌙 Dark mode only — gym lighting demands it
- 🧠 Minimal cognitive load — user is mid-workout, not reading
- 🏋️ Built for real gym conditions — sweaty hands, loud environment
- 🔥 High-energy, performance-driven feel — not flashy, not decorative

---

## 2. Theme & Colors

### Mode

Dark mode only in V1. No light mode toggle.

### Color Palette

| Purpose | Name | Hex |
|---|---|---|
| Background | Pure Black | `#000000` |
| Card Background | Deep Gray | `#111111` |
| Elevated Card | Dark Gray | `#1A1A1A` |
| Primary Accent | Neon Green | `#22C55E` |
| Primary Bright | Bright Green | `#4ADE80` |
| Secondary Accent | Energy Orange | `#F97316` |
| Highlight / PR | Gold | `#EAB308` |
| Text Primary | White | `#FFFFFF` |
| Text Secondary | Gray | `#9CA3AF` |
| Divider | Subtle Gray | `#1F2937` |
| Error | Red | `#EF4444` |
| Input Border Default | Dark Border | `#1F2937` |
| Input Border Focused | Green | `#22C55E` |
| Success Flash | Flash Green | `#16A34A` |

### Usage Rules

- Black background dominates every screen
- One accent color per screen — never mix green and orange on the same screen
- Neon green is the primary action color — buttons, active states, confirmations
- Orange is for warnings only — low confidence voice, deload banner
- Gold is for PRs only — never use for general UI
- Never use bright colors as backgrounds — accents only on elements

### Update constants/colors.ts

```typescript
export const Colors = {
  background:       '#000000',
  surface:          '#111111',
  surfaceElevated:  '#1A1A1A',
  primary:          '#22C55E',
  primaryBright:    '#4ADE80',
  secondary:        '#F97316',
  pr:               '#EAB308',
  text:             '#FFFFFF',
  textMuted:        '#9CA3AF',
  border:           '#1F2937',
  borderFocused:    '#22C55E',
  error:            '#EF4444',
  success:          '#16A34A',
};
```

---

## 3. Typography

### Font

System default — San Francisco on iOS, Roboto on Android. No custom fonts in V1.

### Type Scale

| Type | Size | Weight | Usage |
|---|---|---|---|
| Screen Title | 22–24px | Bold | Screen headers |
| Section Header | 18–20px | Bold | Section labels |
| Subheading | 16–18px | Medium | Card titles, exercise names |
| Body | 14–16px | Regular | Descriptions, notes |
| Numbers | 20–28px | Bold | Weight, reps — always large |
| Caption | 12–13px | Regular | Timestamps, secondary info |
| Button | 16px | Bold | All button labels |

### Critical Rules

- **Numbers are always larger than labels** — `60 × 10` dominates, the label "Weight" does not exist
- Keep labels minimal — show the data, not the field name
- No long paragraphs anywhere in the app
- Weight and rep numbers are the hero of every workout screen

---

## 4. Layout & Spacing

### Base Unit

8px grid. All spacing is a multiple of 8.

### Spacing Reference

| Element | Value |
|---|---|
| Screen horizontal padding | 16px |
| Card padding | 12–16px |
| Between cards | 8–12px |
| Between elements inside card | 8px |
| Section gap | 24px |
| Bottom safe area | 16px + device inset |

### Layout Rules

- Group related elements tightly — sets belong to exercises, exercises belong to sessions
- Maintain vertical rhythm — consistent spacing throughout
- Avoid clutter — if it doesn't help the user log faster, remove it
- Active elements always have more visual weight than passive ones

---

## 5. Components

---

### 5.1 Buttons

#### Primary Button
```
Background:    #22C55E
Text:          #000000 (black — high contrast on green)
Height:        52px
Border radius: 10px
Width:         Full width
Font:          16px Bold
Press state:   Scale to 0.97, background #16A34A
```

#### Secondary Button
```
Background:    transparent
Border:        1px solid #1F2937
Text:          #FFFFFF
Height:        48px
Border radius: 10px
Press state:   Background #1A1A1A
```

#### Destructive Button
```
Background:    transparent
Border:        1px solid #EF4444
Text:          #EF4444
Height:        48px
Border radius: 10px
```

#### Icon Button (in-workout actions)
```
Background:    #1A1A1A
Size:          40×40px minimum
Border radius: 8px
Icon color:    #9CA3AF default / #FFFFFF active
```

---

### 5.2 Cards

```
Background:    #111111
Border radius: 12px
Padding:       12–16px
Border:        none (use elevation via shadow or slight color diff)
```

Elevated card (modal, bottom sheet content):
```
Background:    #1A1A1A
Border radius: 16px (top corners only for bottom sheets)
```

---

### 5.3 Weight Stepper

```
[ − ]   60 kg   [ + ]
```

```
Container background:  #1A1A1A
Border radius:         10px
Height:                52px

[ − ] and [ + ] buttons:
  Width:               52px
  Background:          #111111
  Text:                #FFFFFF
  Font:                24px Bold

Center value:
  Font:                22px Bold
  Color:               #FFFFFF
  Unit label:          14px #9CA3AF beside the number

Increment selector (below stepper):
  [ 1.25kg ]  [ 2.5kg ]  [ 5kg ]
  Active:     background #22C55E, text black
  Inactive:   background #1A1A1A, text #9CA3AF
  Height:     32px, border-radius 6px
```

Long press on ± triggers fast scroll.
Tap center number opens fine-tune scroll wheel.

---

### 5.4 Rep Quick-Tap Row

```
6   8   10   12   15   20
```

```
Container:           Horizontal scroll row
Each value:
  Width:             48px minimum
  Height:            44px
  Background:        #1A1A1A (default)
  Background:        #22C55E (selected)
  Text:              #9CA3AF (default) / #000000 (selected)
  Font:              18px Bold
  Border radius:     8px
  Margin between:    8px

Stepper fallback below row:
  Same style as weight stepper
```

---

### 5.5 Input Fields

Used in search and profile screens only — never during active workout.

```
Background:    #1A1A1A
Border:        1px solid #1F2937 (default)
Border:        1px solid #22C55E (focused)
Border radius: 8px
Height:        48px
Padding:       0 16px
Text:          #FFFFFF, 16px Regular
Placeholder:   #9CA3AF
```

---

### 5.6 Tab Bar

```
Background:           #111111
Border top:           1px solid #1F2937
Height:               60px + bottom safe area
Active icon color:    #22C55E
Active label:         #22C55E, 11px
Inactive icon color:  #9CA3AF
Inactive label:       #9CA3AF, 11px

FAB (center — Start Workout):
  Size:               56×56px
  Shape:              Circle
  Background:         #22C55E
  Icon:               + (white, 28px)
  Elevation:          raised above tab bar
  Active session:     pulsing green ring animation
```

---

### 5.7 Bottom Sheet

Used for: rest timer, exercise actions, form guidance, voice confirmation.

```
Handle:           #1F2937, 4×36px, centered, top of sheet
Background:       #1A1A1A
Border radius:    16px top corners only
Backdrop:         #000000 at 60% opacity
Padding:          20px horizontal
```

---

### 5.8 Empty States

Shown when no data exists — first launch, no history, no templates.

```
Layout:           Centered vertically and horizontally
Icon:             48px, color #9CA3AF (muted, no color)
Message:          #9CA3AF, 15px Regular, centered, max 2 lines
CTA button:       Primary button, below message, 160px width minimum

Examples:
  No workouts:    "Log your first workout to see progress"
  No templates:   "Create a template to speed up your workouts"
  No history:     "Complete 3 workouts to unlock insights"
```

No illustrations. No animations. Keep it minimal.

---

### 5.9 Banners & Toasts

#### Deload Banner (Home screen, conditional)
```
Background:    #1A1A1A
Left border:   3px solid #F97316 (orange — warning)
Border radius: 10px
Padding:       14px 16px
Icon:          📉 or warning icon, #F97316
Title:         #FFFFFF, 15px Bold
Body:          #9CA3AF, 13px Regular
Dismiss:       × icon top right, #9CA3AF
```

#### PR Banner (In-session, non-blocking)
```
Background:    #1A1A1A
Left border:   3px solid #EAB308 (gold)
Border radius: 8px
Padding:       10px 14px
Duration:      3 seconds, auto-dismiss
Position:      Above active set row
Animation:     Slide in from top, fade out
Icon:          🏆 gold
Text:          #EAB308, 14px Bold
```

#### Undo Toast (After swipe-delete)
```
Background:    #1A1A1A
Border radius: 8px
Padding:       12px 16px
Position:      Bottom of screen, above tab bar
Duration:      4 seconds
Text:          #FFFFFF, 14px
Undo button:   #22C55E, 14px Bold
```

---

## 6. Screen Guidelines

---

### 6.1 Onboarding Screen (T15)

**Purpose:** Capture user preferences in under 60 seconds.

**Layout:**
```
LiftIQ logo / wordmark (top)

What's your goal?
  [ Strength ]  [ Hypertrophy ]  [ General Fitness ]

Experience level?
  [ Beginner ]  [ Intermediate ]  [ Advanced ]

Days per week?
  [ 2 ]  [ 3 ]  [ 4 ]  [ 5+ ]

Units?
  [ kg ]  [ lbs ]

[ CONTINUE ]  ← primary button, fixed at bottom
```

**UI:**
- Selection cards: background `#1A1A1A`, selected border `#22C55E` 2px, selected background `#0F2918`
- Large tap targets — minimum 56px height per option
- Selected state is immediately obvious — green border + slight background tint
- Progress not shown — it's one screen, not a wizard

---

### 6.2 Home Screen (T16)

**Layout:**
```
Good evening, Ankit 👋          ← text secondary
                                 
[ ▶  START WORKOUT ]            ← primary button, large, dominant

[ ▶  Push Day  (Quick Start) ]  ← secondary button, last template

─────────────────────────────
⚡ RESUME — Push Day · 43 min  ← conditional, surface card
─────────────────────────────

📉 DELOAD BANNER               ← conditional, orange left border

LAST SESSION · 2 days ago
Push Day · 6 exercises · 14 sets

THIS WEEK
Mon ✅  Wed ✅  Fri —
Streak: 8 days 🔥
```

**Rules:**
- START WORKOUT button is the dominant element — largest tap target on screen
- Quick Start is second — one tap, no navigation
- Stats are informational only — never compete with the CTA

---

### 6.3 Start Workout Screen (T17)

**Layout:**
```
[ 🔍 Search templates... ]

MY TEMPLATES
  Push Day A          →
  Pull Day            →
  Leg Day             →

[ + Start Empty Workout ]
```

**Rules:**
- Template rows: full width, 64px height, right chevron
- Empty workout at the bottom — secondary action
- No unnecessary chrome

---

### 6.4 Active Workout Screen (T18) — CORE EXPERIENCE

This is the product. Every design decision on this screen must optimise for speed and clarity.

**Visual Tone:** Aggressive. High-contrast. Performance-focused. Minimal but intense.

**Full Layout:**
```
┌─────────────────────────────────┐
│  PUSH DAY  │  42:15  │       ⋯  │  ← sticky header
└─────────────────────────────────┘

──────── COMPLETED ───────────────
  ✅ Overhead Press    3 sets     ← collapsed, tap to expand
  ✅ Lateral Raise     4 sets

──────── CURRENT ─────────────────
  BENCH PRESS                [Form] [↔]
  Last: 60×10 / 60×8 / 55×8

  Set 1   60 × 10   ✅
  Set 2   60 × 8    ✅

▶ SET 3  ← active, highlighted, neon green border
  [ − ]  60 kg  [ + ]
  🏋️ 20kg bar + 20 + 10 each side
  6   8   10   12   15   20
  ─────────────────────────────
  [ + Add Set ]
  [ 🎤 HOLD TO LOG ]

──────── UP NEXT ─────────────────
  Triceps Pushdown
  [ + Add Exercise ]
```

**Active Set Design (most important element in the app):**
```
Container:
  Background:       #0F2918  (very dark green tint)
  Border:           2px solid #22C55E
  Border radius:    10px
  Padding:          14px
  Optional:         subtle green glow (box-shadow)

Set number label:
  Color:            #22C55E
  Font:             13px Bold
  Text:             "SET 3" in caps

Weight display:
  Font:             26px Bold
  Color:            #FFFFFF

Reps quick-tap:
  Selected value:   #22C55E background, black text
```

**Set Row (completed):**
```
Background:         transparent
Text:               Set number #9CA3AF / values #FFFFFF 18px Bold
Checkmark:          #22C55E
Opacity:            0.7 (de-emphasised vs active)
Swipe left:         reveals delete — red background, trash icon
```

**Exercise Header:**
```
Name:               #FFFFFF, 18px Bold, uppercase or title case
Last performance:   #9CA3AF, 13px, "Last: 60×10 / 60×8"
Action buttons:     [Form] [↔ Replace] — icon buttons, #9CA3AF
```

**Sticky Header:**
```
Background:         #000000
Session name:       #FFFFFF, 16px Bold
Timer:              #22C55E, 16px Mono Bold
⋯ menu:             Opens bottom sheet with Finish / Discard
Border bottom:      1px solid #1F2937
```

**Interaction Flow:**
1. User enters weight (stepper) → plate calculator updates instantly
2. User taps rep count (quick-tap row) → set row fills
3. Confirm tap → row flashes green → haptic → next set auto-focuses
4. Rest timer bottom sheet appears automatically
5. Timer completes → sheet dismisses → back to active set

---

### 6.5 Rest Timer — Bottom Sheet (T19)

```
Handle bar (top)

         01 : 23
    ←large mono font, #FFFFFF, 48px Bold→

  [ −15s ]          [ +15s ]

         [ Skip ]

  Next: Set 3 → 60 × 9
  ←#9CA3AF, 14px→
```

```
Timer color:        #22C55E when > 30s remaining
Timer color:        #F97316 when ≤ 30s remaining
Timer color:        #EF4444 when ≤ 10s remaining
Background:         #1A1A1A
Sheet height:       ~40% of screen
```

Auto-starts after set confirm. Auto-dismisses at 0. Alert on completion: sound + strong haptic.

---

### 6.6 Add Exercise Screen (T20)

```
[ 🔍 Search exercises... ]

[ Chest (current) ]            ← same muscle shortcut, green pill

──────── SUGGESTED ───────────
Incline DB Press
Cable Fly

──────── RECENT ──────────────
Triceps Pushdown
Lateral Raise

──────── FILTER ──────────────
[Chest] [Back] [Legs] [Shoulders] [Arms] [Core]

──────── RESULTS ─────────────
Exercise rows...
```

**Filter pills:**
```
Active:    #22C55E background, #000000 text, 32px height
Inactive:  #1A1A1A background, #9CA3AF text, 32px height
Border radius: 16px (full pill)
```

**Exercise row:**
```
Height:        56px
Name:          #FFFFFF, 15px
Muscle tag:    #9CA3AF, 12px
Chevron:       #9CA3AF right side
```

---

### 6.7 Voice Logging — Confirmation Card

Appears as a bottom sheet after hold-to-speak release.

```
─────────────────────────────
Bench Press — 60kg × 8

  ✅ Confirm    ✏️ Edit    ❌ Cancel
─────────────────────────────
```

**Confidence visual:**
```
high:    Border #22C55E, Confirm button highlighted green
medium:  Border #1F2937, normal layout
low:     Border #F97316, warning icon ⚠️, text "Check before confirming"
```

---

### 6.8 Finish Workout Flow

**Step 1 — Confirmation dialog:**
```
Finish Workout?
4 exercises · 14 sets · 43 min

[ Save & Finish ]    [ Keep Going ]
```

**Step 2 — Stimulus rating:**
```
How was the stimulus today?

💤 Low    🔸 Moderate    💪 Good    🔥 Excellent

← Large tappable cards, one tap, auto-advances →
```

**Step 3 — AI Narrative:**
```
─────────────────────────────
Strong session today. Bench
held steady. Tricep volume
slightly low — add a set
next time. 3 of 3 this week 💪

                    [ 📤 Share ]
─────────────────────────────
[ Done ]
```

Narrative skeleton while generating:
```
─────────────────────────────
Generating your summary...
████████░░░░░░░░░░░░░░░░  ← animated skeleton bar
─────────────────────────────
```

---

### 6.9 Progress Screen (T26–T28)

**Three tabs:** Charts · Records · History

**Charts tab:**
```
[ Bench Press ▾ ]   [ 90d ▾ ]   ← dropdowns, top of screen
Line graph — #22C55E line on #111111 background
Grid lines: #1F2937 subtle
Labels: #9CA3AF
```

**Records tab:**
```
Bench Press
  Estimated 1RM    102.5kg    Mar 16   🏆
  Best set of 5     90.0kg    Feb 20
```

**History tab:**
```
Push Day · Mar 16
6 exercises · 14 sets · 8,200kg · 52 min    →
─────────────────────────────────────────────
Pull Day · Mar 14
5 exercises · 12 sets · 6,400kg · 44 min    →
```

Row height: 72px. Tap to open full session detail.

**Empty state:**
```
📊  (muted icon)
Log 3 workouts to unlock insights
[ Start First Workout ]
```

---

### 6.10 Templates Screen (T29)

**List view:**
```
Push Day A          [ ▶ Start ]
Pull Day            [ ▶ Start ]
Leg Day             [ ▶ Start ]

[ + Create Template ]
```

**Edit mode (long press to enter):**
```
Push Day A

≡  Bench Press           ✏️  🗑️
≡  Incline DB Press      ✏️  🗑️
≡  Cable Fly             ✏️  🗑️

[ + Add Exercise ]
```

`≡` is drag handle — `#9CA3AF`
Swipe left on exercise to delete (undo toast appears).

---

### 6.11 Profile Screen

```
MY TRAINING
  Goal          Hypertrophy      ▾
  Experience    Intermediate     ▾
  Days/week     4                ▾
  Units         kg               ▾

BODY WEIGHT
  Current: 75.5 kg
  [ + Log Today ]

SETTINGS
  Bar weight        20kg    ▾
  Auto rest timer   ON ●
  Export data       →
```

Row style: `#111111` background, `#FFFFFF` label, `#9CA3AF` value, chevron or toggle.

---

## 7. Animations & Feedback

### Haptics

| Event | Haptic |
|---|---|
| Set logged | Light impact |
| PR detected | Heavy impact |
| Rest timer complete | Medium + notification |
| Swipe to delete | Light impact |
| Button press | Selection feedback |

### Animations

- **Set confirm flash:** Row background briefly flashes `#16A34A` for 300ms, returns to normal
- **PR banner:** Slide in from top (200ms), auto-dismiss fade (150ms)
- **Active set pulse:** Subtle green glow pulse every 2s — slow, not distracting
- **FAB active session:** Pulsing green ring at 1.5s interval
- **Rest timer color shift:** Smooth color transition green → orange → red
- **Page transitions:** Default Expo Router transitions — no custom needed

### Rules

- Animations must complete in under 300ms
- Never delay a user action with animation
- Functional animations only — no decorative motion
- Haptic feedback is more important than visual animation during workout

---

## 8. Loading States

### Principles

- **Never block the workout logging flow** — offline-first means no spinners during a session
- Use skeleton screens for initial data loads
- Use small inline indicators for background refreshes
- Optimistic updates everywhere — show the result immediately, sync in background

### Skeleton Screen

```
Background blocks:   #1A1A1A, animated shimmer left to right
Border radius:       matches the component being loaded
Used for:            exercise list, history, progress charts
```

### Inline Loader

```
Small activity indicator:  #22C55E, 16px
Position:                  Inline with content, never full-screen
Used for:                  Background sync, AI narrative generating
```

### Optimistic Updates

- Set logged → show in UI immediately, sync to backend in background
- If sync fails → mark row with subtle error indicator, retry silently
- Never show an error during a set — show it after the workout

---

## 9. Global UX Rules (Non-Negotiable)

```
✅ No keyboard during workout — stepper + quick-tap only
✅ Max 2 taps to log a set
✅ Always show last performance on exercise open
✅ Active set always visible on screen (auto-scroll)
✅ Dark mode only
✅ Minimum 44×44px touch targets (48px preferred)
✅ Numbers are always larger than labels
✅ Optimistic updates — never wait for API to show logged data
✅ Offline-first — no spinners during workout flow
✅ One-hand thumb reachability for all primary actions
```

---

## 10. Accessibility

- Minimum contrast ratio: 4.5:1 for body text, 3:1 for large text
- All interactive elements minimum 44×44px touch target
- Readable in gym lighting (bright outdoor) and dark gym conditions
- No reliance on color alone to convey state — use icons + color together
- Font sizes never below 12px

---

## 11. Anti-Patterns (Never Do These)

```
❌ Keyboard input during active workout
❌ Touch targets smaller than 44×44px
❌ Bright or colorful backgrounds
❌ Over-animation or decorative motion
❌ Full-screen loading spinners during workout
❌ Blocking UI while waiting for API response
❌ Showing field labels like "Weight:" or "Reps:" — show the values
❌ More than one primary action per screen
❌ Modal dialogs during the core logging flow
❌ Cluttered screens — if in doubt, remove it
❌ Long text paragraphs anywhere in the app
```

---

## 12. Reference Apps

Study these for interaction patterns — not visual copying:

- **Strong App** — logging speed, set row design
- **Hevy App** — exercise library, history format
- **Apple Fitness** — polish level, feedback quality

Use for inspiration and benchmark only. LiftIQ must feel distinct.

---

**Document Owner: Ankit**
**Status: Locked — Ready for Development**