# Feature Specification: Dashboard Difficulty Filter

**Feature Branch**: `kwkraus-implemented-converged` (existing branch; no branch hook configured)

**Created**: 2026-11-30

**Status**: Draft

**Input**: User description: "Add a difficulty filter dropdown to the Angular Typescript Lab dashboard. The options are All, Beginner, Intermediate, and Advanced. Selecting a difficulty shows only dashboard cards with that difficulty; All shows every card. Preserve existing card navigation, content, ordering, and responsive behavior. Use the planned redlined dashboard screenshot as placement guidance when it is supplied; do not treat the screenshot as a substitute for written requirements."

## Clarifications

### Session 2026-11-30

- Q: How should filtering treat cards whose difficulty is missing or is not exactly Beginner, Intermediate, or Advanced? → A: Show them only under All; specific difficulty filters require exact, case-sensitive values with no extra whitespace.
- Q: When a learner leaves the dashboard and returns through a lesson link, site navigation, or browser Back, what should happen to the selected difficulty? → A: Reset to All on every dashboard re-entry and on full page reload.
- Q: After the difficulty changes, how should screen-reader users learn that the visible lessons have changed? → A: Keep focus on the dropdown and announce the result count and selected difficulty without interrupting current speech, including when there are zero matches.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Find lessons by difficulty (Priority: P1)

As a learner, I want to select a difficulty so that I can focus on lessons appropriate to my experience.

**Why this priority**: Filtering to a chosen difficulty is the feature's primary value.

**Independent Test**: Open the dashboard and select each difficulty. Compare the visible lesson titles and their order with the confirmed assignments below.

**Acceptance Scenarios**:

1. **Given** a newly opened dashboard, **When** the learner opens the difficulty dropdown, **Then** All is selected and the options are exactly All, Beginner, Intermediate, and Advanced, in that order.
2. **Given** the dashboard shows all four lessons, **When** Beginner is selected, **Then** only From HTML to Angular and Components and bindings are shown, in that order.
3. **Given** any current selection, **When** Intermediate is selected, **Then** only URLs and the router is shown.
4. **Given** any current selection, **When** Advanced is selected, **Then** only Services and dependency injection is shown.
5. **Given** a difficulty is selected, **When** another difficulty is selected, **Then** the new selection replaces the old filter immediately without a separate apply action.
6. **Given** cards with missing difficulty or values such as `beginner`, ` Beginner `, or `Expert`, **When** All is selected, **Then** those cards remain visible in their existing positions; selecting any specific difficulty excludes them.

---

### User Story 2 - Restore all lessons without changing them (Priority: P2)

As a learner, I want to return to the full dashboard and use lesson cards as before, without losing progress or changing lesson order.

**Why this priority**: Filtering must not disrupt the existing learning journey.

**Independent Test**: Mark a lesson complete, hide it with a different difficulty, then select All. Verify its content, completion state, position, and destination remain unchanged.

**Acceptance Scenarios**:

1. **Given** a difficulty filter is active, **When** All is selected, **Then** every lesson is restored in the original order: From HTML to Angular; Components and bindings; URLs and the router; Services and dependency injection.
2. **Given** a filtered card is visible, **When** its lesson link is activated, **Then** the learner reaches the same lesson detail destination as before filtering.
3. **Given** a completed lesson is hidden by filtering, **When** it becomes visible again, **Then** it remains complete and its title, summary, and controls are unchanged.
4. **Given** any filter selection, **When** a visible lesson's completion control is activated, **Then** completion toggles as before and the header continues to report progress against all four lessons, not just visible lessons.
5. **Given** a filter hides a lesson, **When** that lesson's existing detail URL is opened directly, **Then** it remains accessible; filtering does not restrict lesson access.
6. **Given** a specific difficulty was selected before leaving the dashboard, **When** the learner returns through a lesson return link, site navigation, or browser Back, **Then** All is selected and every card is shown in its original order, while lesson progress is preserved until refresh.

---

### User Story 3 - Use the filter across screen sizes and input methods (Priority: P2)

As a learner, I want an easy-to-find, accessible filter that works on narrow and wide screens without disrupting the dashboard.

**Why this priority**: The new control must remain usable wherever the existing dashboard is usable.

**Independent Test**: At a wide viewport and a narrow mobile viewport, locate and operate the dropdown using both pointer and keyboard input, and verify the cards retain their existing responsive layout.

**Acceptance Scenarios**:

1. **Given** a wide dashboard, **When** it is displayed, **Then** the dropdown sits above the card grid at the right side of the introductory area, near the supporting paragraph, following the supplied redlined screenshot's placement guidance.
2. **Given** a narrow dashboard, **When** it is displayed, **Then** the control may wrap below the introductory text but remains before the cards, visible and usable without overlap, clipped text, or horizontal scrolling.
3. **Given** keyboard-only navigation, **When** the learner focuses and operates the filter, **Then** focus is visible, every option is selectable, and the same filtering behavior occurs as with pointer input.
4. **Given** assistive technology is used, **When** the filter receives focus, **Then** it has the accessible name Difficulty and exposes its current selection.
5. **Given** a screen-reader user changes difficulty, **When** the results update, **Then** focus remains on the dropdown and the updated result count and selected difficulty are announced without interrupting current speech, including zero matches.

### Edge Cases

- If a selected difficulty has no matching lessons, show no lesson cards and a clear no-matching-lessons message; keep the dropdown usable so All restores the full list.
- Repeatedly switching filters, including reselecting the current option, must not duplicate cards, reorder matching cards, or change completion state.
- A single matching card retains existing card presentation and responsive grid behavior; filtering must not introduce a separate card layout.
- A full page refresh returns the dropdown to All and retains the existing behavior of resetting in-memory lesson progress.
- Existing unknown-lesson and unknown-page handling remains unchanged, regardless of filter selection.
- Missing, empty, differently capitalized, whitespace-padded, or unrecognized difficulty values match no specific difficulty, but their cards remain available under All without changing their metadata.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The dashboard MUST provide one dropdown labeled Difficulty with exactly these options in this order and capitalization: All, Beginner, Intermediate, Advanced. All MUST be selected on initial dashboard entry, every re-entry after navigating away (including lesson return links, site navigation, and browser Back), and full page refresh.
- **FR-002**: Selecting Beginner, Intermediate, or Advanced MUST show all and only cards assigned to that difficulty. The visible results MUST update without a separate apply action or full page reload.
- **FR-003**: Selecting All MUST show every dashboard card, regardless of difficulty.
- **FR-004**: The current lessons MUST use the user-confirmed assignments: From HTML to Angular = Beginner; Components and bindings = Beginner; URLs and the router = Intermediate; Services and dependency injection = Advanced.
- **FR-005**: Filtering MUST preserve the relative order of matching cards. All MUST restore the original complete ordering defined in User Story 2.
- **FR-006**: Existing card titles, summaries, links, completion controls, and lesson detail content MUST remain unchanged. Difficulty badges or other new card content are outside this feature's scope.
- **FR-007**: Filtering MUST NOT modify lesson completion state or redefine the global completion count or total. Completion toggles MUST retain their existing behavior.
- **FR-008**: Existing lesson navigation, direct detail URLs, dashboard return links, root navigation, and missing-lesson and missing-page behavior MUST remain intact.
- **FR-009**: The dropdown MUST follow the supplied screenshot's placement guidance: above the cards, at the right side of the introductory area on wider screens. On narrow screens it MUST remain before the cards and may wrap below the introductory text. The red rectangle and arrow are annotations, not UI content.
- **FR-010**: The existing dashboard and card styling and responsive grid behavior MUST be preserved. The new control MUST NOT cause overlap, clipping, or horizontal scrolling at supported viewport sizes.
- **FR-011**: The dropdown MUST have a visible Difficulty label, the accessible name Difficulty, keyboard-operable selection, an exposed current selection, and a visible focus indicator. Changing difficulty MUST retain focus on the dropdown and announce the updated result count and selected difficulty to screen-reader users without interrupting current speech, including zero matches. Essential state MUST NOT rely on color alone.
- **FR-012**: When no lessons match the selection, the dashboard MUST show an explanatory empty-state message instead of cards, while retaining the dropdown and its All option.
- **FR-013**: The only recognized lesson difficulty values MUST be exactly `Beginner`, `Intermediate`, and `Advanced`, with case-sensitive matching and no whitespace trimming or automatic reassignment. Cards with missing or any other difficulty value MUST appear under All and MUST NOT appear under a specific difficulty.

### Key Entities

- **Lesson**: An existing learning item with stable identity, title, summary, navigation destination, learning content, and completion state. Each current lesson is assigned exactly one recognized difficulty: `Beginner`, `Intermediate`, or `Advanced`. Missing or unexpected metadata on other lesson data is handled according to FR-013.
- **Difficulty selection**: The dashboard's single active choice: All or one lesson difficulty. All is a filter choice, not a lesson difficulty.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For all four dropdown choices, 100% of visible cards match the expected membership and original relative ordering. With the current lessons, the counts are All = 4, Beginner = 2, Intermediate = 1, Advanced = 1.
- **SC-002**: Learners can switch from any difficulty to another, or restore all lessons, with one selection and no separate confirmation action; the visible results settle within one second.
- **SC-003**: Across a complete cycle through all four options, 100% of existing lesson destinations, card content, completion controls, and previously recorded completion states remain unchanged except for explicit learner completion toggles.
- **SC-004**: At viewport widths of 320, 768, and 1024 pixels, the dropdown and cards remain usable without overlap, clipped control text, or horizontal page scrolling; the existing grid behavior is retained.
- **SC-005**: Using keyboard-only interaction, a learner can reach the dropdown, identify its label and selection, select each of the four options, and continue to a visible lesson link with visible focus throughout.
- **SC-006**: In a no-matching-lessons scenario, the learner sees an explanatory message and can restore all available lessons with one All selection.
- **SC-007**: For each difficulty change, screen-reader users receive the updated result count and selected difficulty without interrupted speech or focus movement. A zero-match selection announces zero results while the visible empty-state message remains available.

## Assumptions

- The existing lesson-list dashboard is the target; no new dashboard page, sorting control, search control, or additional lessons are required.
- The user confirmed the four lesson difficulty assignments recorded in FR-004. Existing lesson content has no difficulty assignments to preserve.
- The supplied redlined screenshot is available and provides placement guidance only. Written requirements govern labels, options, behavior, accessibility, and responsive adaptation; pixel-identical reproduction is not required.
- Filter selection is local to a dashboard visit and resets to All after navigation away and back or a full page refresh. It is not persisted or shared in URLs. This reset does not change the separate lesson-progress lifecycle.
- Existing lesson data, card navigation, and shared in-memory progress are dependencies that this feature must preserve.
- The empty-state behavior covers future or test lesson sets without requiring changes to the current four lessons.
