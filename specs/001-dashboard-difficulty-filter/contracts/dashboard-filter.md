# UI Contract: Dashboard Difficulty Filter

This feature exposes a browser UI, not a new HTTP or library API. Requirements trace to [spec.md](../spec.md); metadata is defined in [data-model.md](../data-model.md).

## Control

- Route: existing `/lessons`; no new path or query parameter.
- One native select, with an explicit visible label associated by label `for` and select `id`.
- Visible and accessible name: Difficulty.
- Options, in order, with identical labels and values: All, Beginner, Intermediate, Advanced.
- Initial, re-entry, and reload selection: All.
- Native focus/selection semantics; no custom tabindex, keyboard interception, or custom combobox implementation.
- Selecting a value applies it directly, without submission, reload, or focus movement.

## Results

- All returns every lesson in catalog order, including malformed/missing difficulty.
- Other options apply strict equality to the corresponding canonical value and preserve relative catalog order.
- Current expected titles and counts:

| Choice | Count | Titles in order |
|--------|-------|-----------------|
| All | 4 | From HTML to Angular; Components and bindings; URLs and the router; Services and dependency injection |
| Beginner | 2 | From HTML to Angular; Components and bindings |
| Intermediate | 1 | URLs and the router |
| Advanced | 1 | Services and dependency injection |

- No matches: no lesson cards and a visible explanatory no-matching-lessons message; the select and All option remain usable.
- No matching operation changes card content, links, completion bindings, or detail-page access.
- Result updates complete within one second.

## Accessible Feedback

- Keep a dedicated results-status element mounted across empty/nonempty states, outside the conditional grid.
- Use `role="status"`, `aria-live="polite"`, and `aria-atomic="true"`; update its text with both count and choice.
- Example feedback: `2 lessons shown. Difficulty: Beginner.` Zero results must explicitly include a count of zero. Exact prose is not contractual, but count and choice are.
- Keep this feedback visually hidden if necessary using a reusable accessible hiding rule, not `display: none`, `visibility: hidden`, or `aria-hidden`.
- Keep focus on the select. Screen-reader feedback must not interrupt current speech.
- Keep the existing header completion status independent. New assertions should scope results feedback to the list component rather than assuming it is the only status on the page.

## Placement and Responsive Behavior

- The supplied redlined screenshot guides wide-screen placement: above the grid, to the right of the intro, near the supporting paragraph.
- Preserve intro heading/text constraints, card styling, and existing auto-fit grid behavior. Do not reproduce the red annotations.
- At narrow widths, wrap the filter after intro text and before cards in both visual and document order.
- Verify at 320, 768, and 1024 CSS pixels: no overlap, horizontal page scrolling, or clipped control text. At 1024 pixels verify right-aligned placement; at 320 pixels verify readable stacked placement.
- Style using existing theme variables and the established focus-outline treatment.

## Compatibility

- Leaving and re-entering the dashboard resets selection but not progress.
- Reload resets selection and, as before, in-memory progress.
- The header always counts all catalog lessons, not visible results.
- Root redirects, direct detail URLs, changed route parameters, unknown lesson IDs, and wildcard pages retain their current behavior.
- No dependencies or persistent/external interfaces are added.
