# Data Model: Dashboard Difficulty Filter

## Existing Lesson

Location: [lesson.ts](../../src/app/lessons/lesson.ts).

| Field | Type | Constraints |
|-------|------|-------------|
| id | readonly string | Existing stable unique identifier; unchanged and used for card tracking and navigation. |
| title | readonly string | Existing title; unchanged. |
| summary | readonly string | Existing card summary; unchanged. |
| source | readonly string | Existing learning source reference; unchanged. |
| exercise | readonly string | Existing exercise; unchanged. |
| difficulty | optional readonly LessonDifficulty | New metadata; recognized values are exactly Beginner, Intermediate, Advanced. |

`LessonDifficulty` is the union `'Beginner' | 'Intermediate' | 'Advanced'`. Optionality supports missing metadata; it is not permission to omit the confirmed assignments from the current catalog. Unexpected runtime metadata must not expand the production union or be normalized by filtering.

### Current Catalog Assignments

| Existing order | id | title | difficulty |
|----------------|----|-------|------------|
| 1 | startup | From HTML to Angular | Beginner |
| 2 | components | Components and bindings | Beginner |
| 3 | routing | URLs and the router | Intermediate |
| 4 | services | Services and dependency injection | Advanced |

No identities, content, routes, or ordering change.

## Dashboard Selection

Owner: [LessonList](../../src/app/lessons/lesson-list.ts), not the root store.

| Item | Representation | Invariant |
|------|----------------|-----------|
| DifficultyFilter | All or LessonDifficulty | All is not a lesson difficulty. |
| Fixed options | Readonly tuple in lesson.ts | Exactly All, Beginner, Intermediate, Advanced, in that order; labels and values match exactly. |
| selectedDifficulty | Component-local writable signal | Initializes to All for each dashboard instance. |
| visibleLessons | Computed readonly lesson collection | Derived from the full catalog and selectedDifficulty; never sorted or mutated. |
| Results feedback | Derived count and selected choice | Count is visibleLessons.length; include choice even when two selections have equal counts. |

### Matching Rules

| Selection | Matching behavior |
|-----------|-------------------|
| All | Every catalog entry, including missing or unexpected difficulty. |
| Beginner | Only difficulty strictly equal to Beginner. |
| Intermediate | Only difficulty strictly equal to Intermediate. |
| Advanced | Only difficulty strictly equal to Advanced. |

Missing, empty, differently capitalized, whitespace-padded, and unknown values match none of the three specific filters. No trimming, case folding, inference, or reassignment occurs. Array filtering retains the input order, including for nonadjacent matches.

The DOM change handler accepts a string at the UI boundary and narrows it against fixed options before setting state. An impossible unknown filter choice raises an explicit error; it does not silently select All. Malformed lesson metadata is different: showing it only under All is the explicitly specified domain behavior, not an error fallback.

## State Transitions

| Trigger | Filter/result state | Progress state |
|---------|---------------------|----------------|
| First dashboard entry | All; every lesson visible. | Existing store state. |
| Valid selection change | Replace choice; recompute matching entries; update polite feedback; retain focus. | Unchanged. |
| Reselect current choice | Same choice and cards; no duplication or reorder. | Unchanged. |
| No matching lessons | Selected choice retained; empty results and explanatory message; All remains available. | Unchanged. |
| Explicit completion toggle | Same filter; same matching lessons. | Existing toggle updates shared completion count/state. |
| Leave dashboard | Local filter instance ends. | Root store survives in-app navigation. |
| Return via link or browser Back | New dashboard initializes All. | Existing completion state retained. |
| Full page reload | All. | Existing in-memory progress resets. |

## Relationships and Persistence

The unchanged [LessonStore](../../src/app/lessons/lesson-store.ts) remains the single source for the full catalog and completion IDs. Card inputs still receive the same lesson objects and derived completion state; filtering only determines which cards are rendered. Detail lookup and the header total always use the full catalog. No database, migration, network format, storage key, or URL parameter is introduced.
