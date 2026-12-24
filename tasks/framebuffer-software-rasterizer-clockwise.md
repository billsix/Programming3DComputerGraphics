# Show the inside-triangle test per fragment, in the perspective visualization

**Status:** reopened 2026-12-24 — questions answered, needs go-ahead to implement

**Priority:** 5

**Difficulty:** 6

**Started:** 2026-09-17; declined 2026-12-01; reopened with a new target 2026-12-24
(William Emerison Six <billsix@gmail.com>)

**Next:** `tasks/fragment-depth-test-visualization.md`

## BLUF

At the end of the interactive perspective demo, once the scene has been warped onto the
framebuffer's pixel grid, go through the triangles one at a time and the fragments one
at a time, and show the wedge-product calculation that decides whether the fragment is
inside the triangle. An imgui window shows the framebuffer, and a pixel in it lights up
in the triangle's color when the test passes. Done = every triangle has been rasterized
this way, with the calculation visible, and selecting a pixel shows its calculation.

## Context

- **The request** (2026-12-24, verbatim): *"it's part of the modelviewprojection
  mvpDemo, and I want it in general to show a calculation for each fragment for each
  triangle, and then if the test passes, to show the "fragment" light up with that
  color, and after that's all done, I want a follow up task to show somehow visually the
  depth, and a depth test. it should be done using whatever I talked about in that task,
  about using a wedge product, I think"*
- **History.** The 2026-08-27 one-liner was *"Make framebuffer in perspective, make it
  configurable, show at last stage, with test for clockwise like in the notebook"*. The
  framebuffer part was built in
  `tasks/archive/2026/09/17/framebuffer-in-perspective.md`. The clockwise test was split
  into this task and declined on 2026-12-01, because the framebuffer animation was taken
  to cover the request. Reopening reverses that.
- **Where the wedge came from.** This task named only the clockwise predicates. The
  choice of the wedge is recorded in
  `tasks/archive/2026/07/09/plane-rotation-mathutils-adoption.md`, and the explanation
  in `tasks/reference/notable-subsystems.md`, section 1.

## The calculation

`FrameBuffer.draw_filled_triangle` in
`src/programming3dcomputergraphics/framebuffer/softwarerendering.py` already does it.
For a fragment `p` and triangle `v1, v2, v3`, take the `e_12` coefficient of:

- `(v2 - v1) ^ (p - v1)`
- `(v3 - v2) ^ (p - v2)`
- `(v1 - v3) ^ (p - v3)`

The fragment is inside when all three are `>= 0` (counter-clockwise) or all three are
`<= 0` (clockwise). Each coefficient is the signed area of the parallelogram spanned by
the two vectors, so it can be drawn as well as printed.

## Current state of the demo

`src/programming3dcomputergraphics/mvpvisualization/modelviewperspectiveprojection.py`
ends with an epilogue (`_epilogue_ndc_to_fb`) that leaves the scene and the pixel grid
at the framebuffer's bottom-left origin, one unit per pixel, 20x10 by default. That is
the coordinate system the test needs, so the new phase starts there.

- The projection happens in the shader (`project_perspective.glsl`, in
  github.com/billsix/geometricalgebra), so the CPU does not have the framebuffer-space
  vertices. The new phase must compute them.
- The scene is six triangles: two each for paddle1, square and paddle2.
- `softwarerendering.py` tests whole-number coordinates. In the demo's grid a pixel is a
  unit cell, so its sample point is the cell's centre, `(x + 0.5, y + 0.5)`.
- **The default camera shows few hits.** Calculated 2026-12-24 outside the demo (not
  checked against a running window), at 20x10: paddle1 covers 13 fragments, the square
  1, and paddle2 none (it is off screen). No fragment is covered by two objects. The
  camera stays as it is (decision 2); the demo's Camera menu and W/S/A/D already move
  it.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-24)

1. **Where:** `modelviewperspectiveprojection.py`, as a new phase after its last step.
2. **The default camera does not change.** Instead, an imgui window shows the
   framebuffer, its pixels lighting up on each hit. Selecting a pixel shows its details;
   its depth is added by `tasks/fragment-depth-test-visualization.md`.
3. **The calculation is drawn and printed.** The maintainer left this to the agent,
   given the other answers. Drawn on the 3D pixel grid: the edge, the vector to the
   fragment, and their parallelogram colored by sign. Printed in the framebuffer window:
   the three `e_12` coefficients and the result, for the fragment being tested or the
   selected pixel.
4. **All fragments are tested by default.** An option in an imgui window limits the walk
   to each triangle's bounding box.

## Design notes (the agent's proposals)

- **Derive what is lit from the time, not from stored progress.** Restart, the graph
  panel's jump buttons and a negative Sim Speed all move the clock, so the lit pixels
  should be a function of how many tests have finished by time `t`.
- **`TOTAL_DUR` stops being a constant.** The number of tests depends on the pixel
  dimensions and the bounding-box option: 1,200 at the default 20x10 (200 fragments for
  each of six triangles), and 9,600 at the 40x40 maximum. The window needs a
  tests-per-second setting and a way to step one test at a time.
- **Compute the results when an input changes** (camera, frustum, pixel dimensions), not
  every frame, and restart the phase then, since its earlier results no longer apply.
- **Draw the framebuffer window as one widget**: one invisible button with the pixels
  painted over it, and the selected pixel found from the mouse position. That avoids an
  imgui ID per pixel.
- **Reuse `is_counter_clockwise` and `is_clockwise`** from `softwarerendering.py`, so
  the demo and the notebook share one test.
- **Write the vertex projection and the test walk as functions without GL**, with
  doctests. The demo file opens a window when run and exits when imported, so they need
  a module of their own. Check the projected vertices against what the shader draws.
- **Colors:** a later triangle overwrites an earlier one where both hit. That is correct
  until the depth task adds the test.
- **Moving the camera can put a vertex behind it.** The demo does no clipping, and the
  divide by z then gives a meaningless position. Skip such a triangle and say so in the
  window.
