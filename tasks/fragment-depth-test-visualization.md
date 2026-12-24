# Show fragment depth and the depth test, in the perspective visualization

**Status:** proposed — needs go-ahead; follows the inside-triangle task, reopened for
its Resume button

**Priority:** 6

**Difficulty:** 6

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/framebuffer-software-rasterizer-clockwise.md`

## BLUF

In the framebuffer window that the inside-triangle task adds, selecting a pixel shows
its depth, and the depth test decides which triangle's color the pixel keeps. Done = a
viewer can select a pixel that two triangles hit and see both depths, the comparison,
and why the nearer one won.

## Context

- **The request** (2026-12-24, verbatim): *"after that's all done, I want a follow up
  task to show somehow visually the depth, and a depth test"*
- The epilogue of `modelviewperspectiveprojection.py` scales only x and y, so the scene
  still has its NDC depth, z in [-1, 1], when it reaches the pixel grid.
- In this demo's NDC the near plane is z = +1, so the nearer fragment has the larger z.
- The three wedge coefficients from the inside-triangle test, each divided by their sum,
  are the barycentric weights. They give the fragment's depth from the three vertex
  depths, so the depth step can reuse numbers already on screen.
- The demo's projection divides x and y by z but maps z linearly, unlike a standard
  perspective matrix. Interpolating z this way matches the flat triangles the demo
  draws; it is not the exact depth of the original surface.
- With the default camera no fragment is covered by two objects, and that camera stays
  (decision 2 of the inside-triangle task). To see the depth test decide something, the
  viewer moves the camera until two objects overlap.
- `tasks/camera-default-with-overlap.md` looks for a default camera that has an overlap.

## Decision (William Emerison Six <billsix@gmail.com>, 2026-12-24)

**Depth is shown by selecting a pixel** in the framebuffer window. This came with the
answer about the camera: *"when a user selects the pixel, they can see the depth"*.

## Where the code is

- `src/programming3dcomputergraphics/framebuffer/fragmenttests.py`:
  `Projection.to_framebuffer` already returns the NDC depth as z, but `Triangle` keeps
  only x and y, so the depths have to be carried through.
- `framebuffer_window` in `modelviewperspectiveprojection.py` has the pixel selection
  and a row for each triangle, which is where the depths go.
- `tasks/adhoc/fragment-depth-test-visualization/run_probe.sh` drives the phase
  headlessly, clicks included, and saves screenshots. Extend it for this task and
  `git rm` it when this task is archived.

## Design notes (the agent's proposals)

- For the selected pixel, list each triangle that hit it, in drawing order: its depth,
  the depth stored at that moment, and whether it passed.
- Add a switch in the window between the color buffer and the depth buffer drawn in
  gray, so the depth of all pixels can be seen at once.
- Add an option to turn the depth test off, so the viewer can see the last triangle
  drawn win instead of the nearest.
