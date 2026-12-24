# Do the mvp demos allow discrete steps, or only continuous animation?

**Status:** done 2026-12-24

**Asked by:** William Emerison Six <billsix@gmail.com>, 2026-12-24

**Next:** `tasks/archive/2026/12/24/mvp-demos-discrete-steps.md`

## Answer

Only continuous. None of the programs in
`src/programming3dcomputergraphics/mvpvisualization/` could show a transformation's
result without animating to it.

| Program | Animated | Closest thing to a step |
| -- | -- | -- |
| `model`, `pushmatrix`, `modelview`, `modelview2d`, `modelvieworthoprojection` | yes | pause, or a graph-panel button |
| `modelviewperspectiveprojection` | yes | the same, plus one test at a time in the fragment tests |
| `coordinatesystems`, `stencillens` | no timeline | not applicable |

A graph-panel button set the clock to where a step **starts**, so the step had not been
applied yet and then animated. Pausing stopped the clock wherever it was. The fragment
tests had real discrete steps, for that phase only.

All six animated programs read one clock, and `cayleyscene.Timeline` already knew every
step's start and duration, so one shared mechanism could serve them all.
