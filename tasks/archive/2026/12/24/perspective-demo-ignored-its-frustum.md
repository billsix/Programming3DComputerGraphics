# The perspective demo squashed its scene with the wrong frustum

**Status:** done 2026-12-24

**Found and fixed:** 2026-12-24, while building
`tasks/archive/2026/12/24/framebuffer-software-rasterizer-clockwise.md`

## The bug

In `mvpvisualization/modelviewperspectiveprojection.py` the paddles and the square were
projected with a field of view of 45 degrees and an aspect ratio of 1, whatever the
demo's settings were:

- At the default 20x10 framebuffer they were drawn twice as wide in NDC as they should
  have been, so they did not sit on the pixels they covered.
- The Frustum FOV slider and the framebuffer's width and height changed the frustum's
  outline and not the scene inside it.

## Cause

gacalc 0.2.0's `StandardObjects.draw_mesh` uploads the constants `PIPELINE_FOV` and
`PIPELINE_ASPECT` on every call. Only the near and far planes came from the demo's
frustum.

## Fix

Commit `03397407`. The demo hid the field-of-view uniform from gacalc (`u_fov=-1`, the
location kept in `MESH_FOV_LOCATION`), which made `draw_mesh` skip its upload, and
uploaded the frustum's four values itself each frame. gacalc was not changed;
`tasks/draw-mesh-uses-the-frustum.md` in github.com/billsix/geometricalgebra proposes
the fix there, after which this workaround can go.

## Verification

`tasks/adhoc/fragment-depth-test-visualization/probe_raster.py` drew the scene once
through the shader and once from vertices projected on the CPU, and compared the
silhouettes. At 20x10, 89,288 pixels differed before the fix and 0 after. They also
matched for a moved camera, a 70 degree field of view, and a 40x40 framebuffer, which
has an aspect ratio of 1 and had matched before the fix as well.
