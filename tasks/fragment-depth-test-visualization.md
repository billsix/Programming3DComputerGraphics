# Show fragment depth and the depth test, in the perspective visualization

**Status:** built 2026-12-24 — waiting for the maintainer's look

**Priority:** 6

**Difficulty:** 6

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/archive/2026/12/24/framebuffer-software-rasterizer-clockwise.md`
(done)

## BLUF

In the framebuffer window that the inside-triangle task adds, selecting a pixel shows
its depth, and the depth test decides which triangle's color the pixel keeps. Done = a
viewer can select a pixel that two triangles hit and see both depths, the comparison,
and why the nearer one won.

## Context

- **The request** (2026-12-24, verbatim): *"after that's all done, I want a follow up
  task to show somehow visually the depth, and a depth test"*
- The inside-triangle phase runs while the scene is in the NDC cube, so depth is z in
  [-1, 1]. The epilogue that follows scales only x and y and keeps it.
- In this demo's NDC the near plane is z = +1, so the nearer fragment has the larger z.
- The three wedge coefficients from the inside-triangle test, each divided by their sum,
  are the barycentric weights. They give the fragment's depth from the three vertex
  depths, so the depth step can reuse numbers already on screen.
- The demo's projection divides x and y by z but maps z linearly, unlike a standard
  perspective matrix. Interpolating z this way matches the flat triangles the demo
  draws; it is not the exact depth of the original surface.
- The demo starts with a camera from which paddle1 hides part of the square
  (`tasks/camera-default-with-overlap.md`).

## Decision (William Emerison Six <billsix@gmail.com>, 2026-12-24)

**Depth is shown by selecting a pixel** in the framebuffer window. This came with the
answer about the camera: *"when a user selects the pixel, they can see the depth"*.

## Decisions (the agent's; the maintainer has not seen them yet)

1. **Selecting a pixel lists each triangle's comparison**, for example "inside, 0.664
   \<= 0.854, hidden". The test being shown prints its depth and its comparison too.
2. **The depth test is on by default**, with a switch in the window. Switching it does
   not restart the tests, so the same pixels can be compared both ways.
3. **The window shows the color buffer or the depth buffer.** The depths are close
   together, so the grays are spread over the stored ones: nearest white, farthest dark,
   and black where nothing was stored.
4. **In the scene, a line goes from the fragment, on the front of the NDC cube, back to
   a cross on its triangle** at the fragment's depth. It shows best from the side, not
   after "Face NDC".
5. **A fragment at the same depth as the stored one fails**, as with OpenGL's default
   `GL_LESS`.

## Built

`fragment_depth` and `depth_tests`, with doctests, in
`src/programming3dcomputergraphics/framebuffer/fragmenttests.py`, and the window and the
line in `modelviewperspectiveprojection.py`. The explanation is in
`tasks/reference/notable-subsystems.md`, section 1.

**Checked** with `tasks/adhoc/fragment-depth-test-visualization/run_probe.sh`: the scene
was also drawn by OpenGL, with its own depth test, into a viewport of the framebuffer's
size. The covered pixels, the colors and the depths (within 1e-5) were the same for the
default camera, a moved camera, a wider field of view and 40x40, with the test on and
off.
