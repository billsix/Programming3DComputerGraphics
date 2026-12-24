# Show the inside-triangle test per fragment, in the perspective visualization

**Status:** reopened 2026-12-24 — not started, waiting on the open questions

**Priority:** 5

**Difficulty:** 6

**Started:** 2026-09-17; declined 2026-12-01; reopened with a new target 2026-12-24
(William Emerison Six <billsix@gmail.com>)

**Next:** `tasks/fragment-depth-test-visualization.md`

## BLUF

At the end of the interactive perspective demo, once the scene has been warped onto the
framebuffer's pixel grid, go through the triangles one at a time and the fragments one
at a time, show the wedge-product calculation that decides whether the fragment is
inside the triangle, and light the fragment in the triangle's color when it passes. Done
= every triangle has been rasterized on screen this way, with the calculation visible.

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
- **The default camera is a poor view for this.** Calculated 2026-12-24 outside the demo
  (not checked against a running window), at 20x10: paddle1 covers 13 fragments, the
  square 1, and paddle2 none (it is off screen). No fragment is covered by two objects.

## Open questions

1. Is the target `modelviewperspectiveprojection.py`, as a new phase after its last
   step? (Recommend: yes.)
2. May the demo's default camera change, so all three objects cover a useful number of
   fragments and the square overlaps a paddle? (Recommend: yes; the depth task needs the
   overlap.)
3. Should the calculation be both drawn (the edge vector, the vector to the fragment,
   the parallelogram colored by sign) and printed as numbers in a panel? (Recommend:
   both.)
4. Should the walk visit only each triangle's bounding box, as `draw_filled_triangle`
   does, instead of all 200 fragments per triangle? (Recommend: bounding box.)
