# An option to run the mvp demos in discrete steps

**Status:** proposed

**Priority:** 3

**Difficulty:** 5

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/mvp-demos-discrete-or-continuous.md`

**Next:** `tasks/mvp-demos-vertex-values.md`

## BLUF

Give every animated program in `src/programming3dcomputergraphics/mvpvisualization/` an
option that shows one transformation after another, each fully applied, with nothing in
between. Done = a student can go forward and back one step at a time in all of them, and
the continuous animation is unchanged when the option is off.

## Context

- **The request** (2026-12-24, verbatim): *"add a task to make it so that it's an
  option, so that the students can just run each stage without interpolation"*.
- The animated programs share one clock, `state["time"]`, read by
  `gacalc.cayley.cayleyscene`. Its `Timeline` gives every step a start and a duration.
- The perspective demo has more phases than its `Scene`: the framebuffer prologue, the
  fragment tests and the epilogue.
