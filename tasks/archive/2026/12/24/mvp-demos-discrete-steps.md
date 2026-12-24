# An option to run the mvp demos in discrete steps

**Status:** done 2026-12-24; the maintainer ran it and said it looked good

**Asked by:** William Emerison Six <billsix@gmail.com>, 2026-12-24

**Followed:** `tasks/archive/2026/12/24/mvp-demos-discrete-or-continuous.md`

The six animated programs in `src/programming3dcomputergraphics/mvpvisualization/` got
an option, off by default, that shows each transformation fully applied, with nothing in
between. `T` turns it on and pauses; Right and Left, or a small window that names the
step, go from step to step. How it works is in
`tasks/reference/architecture-overview.md`, "Discrete steps and vertex values".

## Decisions

1. **The clock stayed; only the time that is drawn is snapped**, to the end of its step.
   Pause, Restart, Sim Speed and the jump buttons kept working, and Resume plays the
   steps one after another.
2. **During a pause between steps the middle of the pause is drawn**, so a demo that
   reacts to the pause (`modelview` brightens the world axis) shows it.
3. **The graph panel highlights the step just applied**, not the next one.
4. **The fragment tests count as one step** of the perspective demo and keep their own
   clock, since they were discrete already.
5. **The code went in this repository, not gacalc**, which is pinned to a release.

When one object's last step is followed at once by another object's first, the second
object's axes are already drawn, not yet moved. The animation shows the same.

A headless probe checked every step of all six: one picture for the whole step, equal to
the animation's picture once the step is over. It was removed when this was archived; it
is `tasks/adhoc/mvp-demos-discrete-steps/probe_steps.py` in the git history.
