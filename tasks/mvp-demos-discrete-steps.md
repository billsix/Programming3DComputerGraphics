# An option to run the mvp demos in discrete steps

**Status:** built 2026-12-24 — waiting for the maintainer's look on a real display

**Priority:** 3

**Difficulty:** 5

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/archive/2026/12/24/mvp-demos-discrete-or-continuous.md` (done:
there are none)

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

## Decisions (the agent's, at the maintainer's request to use its discretion)

1. **The clock stays; only what is drawn is snapped.** With the option on, the picture
   is the current step's end, whatever the clock says inside it. Pause, Restart, Sim
   Speed and the jump buttons then work as before, and turning the option off returns to
   the animation at the same step.
2. **All six animated programs get it**, from one shared module, off by default.
3. **Turning it on pauses.** The student then moves with Right and Left, or with buttons
   in a small "Discrete Steps" window that names the step. Resume plays the steps one
   after another without interpolating.
4. **`T` turns it on and off**, and it is in the Playback menu.
5. **A graph-panel button shows its step applied**, and the panel highlights the step
   that was just applied, not the next one.
6. **The fragment tests count as one step** of the perspective demo. They are already
   discrete, so their own clock and buttons keep working inside it.
7. The code goes in this repository, not gacalc: gacalc is pinned to a release, and the
   maintainer has not seen this yet.

## Built

- `src/programming3dcomputergraphics/util/stepping.py`: the steps of a timeline and the
  snapping, with doctests. No GL.
- `src/programming3dcomputergraphics/mvpvisualization/stepcontrols.py`: the menu items,
  the keys and the window, shared by the six demos.
- **The time drawn during a pause is the middle of the pause**, not the step's end: a
  demo that reacts to the pause (`modelview` brightens the world axis) then shows it.
- **Checked headlessly** with `tasks/adhoc/mvp-demos-discrete-steps/probe_steps.py`, on
  every step of all six: the picture is the same wherever the clock is inside the step,
  it equals the animation's picture once the step is over, and playing changes the
  picture only from step to step.

## Known

- When a step places the last part of an object and the next step starts another object
  with no pause between them, the next object's axes are already drawn, not yet moved.
  The animation shows the same at that instant.
