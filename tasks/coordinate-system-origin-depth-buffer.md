# Coordinate-system demo: make the origin subject to the depth buffer

**Status:** ready — go-ahead and answers 2026-12-01 (see "Decisions"); not started
**Priority:** 6
**Difficulty:** 3
**Started:** 2026-08-27 (William Emerison Six <billsix@gmail.com>)

*(Was `**Status:** blocked` until 2026-09-08. Re-filed: `blocked` is for a concrete, **testable**
gate outside our control, with a `Recheck:` someone can run — a decision the maintainer owes is the
`proposed — needs go-ahead` state. `/recheck-blocked` had nothing to run for this one.)*

## Goal

Maintainer's idea, verbatim: *"Coordinate system demo, origin should be subject to depth buffer."*

Make the origin marker in the coordinate-system demo participate in the depth buffer (be occluded by
scene geometry) rather than drawing always-on-top.

## Context (investigation 2026-08-27)

- Target is the static explorer `src/programming3dcomputergraphics/mvpvisualization/coordinatesystems.py`
  (`tasks/reference/notable-subsystems.md §2c` — "the odd one out — no timeline").
- The big `mvpvisualization-pedagogy-plan.md §1` covers `coordinatesystems.py` improvements (focus-path
  overlay, per-space axes) but **not** this depth-test change — so this is a small standalone bugfix-style
  task, not part of that redesign. (`shadowmap-depth-discrimination.md` is a different depth concern.)

## Plan (draft — after questions)

- [ ] Depth-test the origin marker in `coordinatesystems.py` (per Q2/Q3).

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-01: "what you recommend")

1. **The world origin marker,** not per-space axes at each node's origin.
2. **Subject to the depth buffer:** the marker is drawn with the depth test on, so scene geometry hides it.
3. **The target is `src/programming3dcomputergraphics/mvpvisualization/coordinatesystems.py`.** It is checked
   headless (Xvfb screenshot); the maintainer looks at it on a display afterwards.

## Open questions

None open.
