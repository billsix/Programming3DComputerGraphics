# Show fragment depth and the depth test, in the perspective visualization

**Status:** done 2026-12-24; the maintainer ran it and said it looked fine

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

**Followed:** `tasks/archive/2026/12/24/framebuffer-software-rasterizer-clockwise.md`,
`tasks/archive/2026/12/24/camera-default-with-overlap.md`

The request was *"a follow up task to show somehow visually the depth, and a depth
test"*, and *"when a user selects the pixel, they can see the depth"*. The framebuffer
window of `modelviewperspectiveprojection.py` got both.

The demo's projection divides x and y by z but maps z linearly, unlike a standard
perspective matrix. The interpolated depth is that of the flat triangle the demo draws,
not the exact depth of the original surface.

## Decisions (the agent's, accepted by the maintainer)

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

**Checked** with `tools/probe_fragment_tests.sh`: the scene was also drawn by OpenGL,
with its own depth test, into a viewport of the framebuffer's size. The covered pixels,
the colors and the depths (within 1e-5) were the same for the default camera, a moved
camera, a wider field of view and 40x40, with the test on and off.
