# Coordinate-system demo: make the origin subject to the depth buffer

**Status:** done 2026-12-01 — already met; nothing was changed (overnight batch, branch
`overnight-2026-12-01`)

**Started:** 2026-08-27 (William Emerison Six <billsix@gmail.com>: *"Coordinate system
demo, origin should be subject to depth buffer."*)

## What was found

The world origin marker in
`src/programming3dcomputergraphics/mvpvisualization/coordinatesystems.py` is the white
sphere `standard_objects.draw_axis()` draws with the world axes
(`gacalc.gl.cayley_gl.StandardObjects.draw_axis`, in
github.com/billsix/geometricalgebra). It already takes part in the depth buffer:

- `gacalc.gl._pipeline`'s setup enables `GL_DEPTH_TEST` with `GL_LESS` once, before the
  loop, and clears the depth buffer every frame (`cayley_gl.clear_viewport`).
- Nothing on the demo's path turns it off. The only other toggles in the GL toolkit are
  `gacalc.gl.labels` (TeX billboards, which this demo does not use; it restores the
  previous state) and `grapher3d`. Dear ImGui's OpenGL3 back end saves and restores the
  depth-test state around its own drawing, and the scene (`frame`) is drawn between
  `begin_frame` and `end_frame`.
- No shader writes `gl_FragDepth` or moves `gl_Position.z`.
- The same held in the August 2026 code (no `glDisable(GL_DEPTH_TEST)` in the
  visualizations at `dc5431d1`), so the question's "currently drawn depth-test-off /
  always-on-top" was a guess the task never checked.

A headless render (`tools/verify_render.sh …/coordinatesystems.py 30`, Xvfb) drew the
scene; its default view puts nothing between the camera and the origin, and the paddles
move only by the on-screen sliders, so occlusion itself was not shown. To see it on a
display: slide paddle 1's x to 0 (`p1x`) and orbit so the paddle is in front of the
origin; the white sphere should disappear behind it.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-01: "what you recommend")

1. The world origin marker, not per-space axes.
2. Subject to the depth buffer: scene geometry hides it.
3. The target is `coordinatesystems.py`, checked headless; the maintainer looks on a
   display afterwards.
