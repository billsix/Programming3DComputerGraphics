# Show the inside-triangle test per fragment, in the perspective visualization

**Status:** done 2026-12-24

**Started:** 2026-09-17; declined 2026-12-01; reopened with a new target 2026-12-24
(William Emerison Six <billsix@gmail.com>)

**Next:** `tasks/fragment-depth-test-visualization.md`,
`tasks/camera-default-with-overlap.md`

## The request

The 2026-08-27 one-liner was *"Make framebuffer in perspective, make it configurable,
show at last stage, with test for clockwise like in the notebook"*. The framebuffer part
was built in `tasks/archive/2026/09/17/framebuffer-in-perspective.md`. The clockwise
test was split into this task and declined on 2026-12-01.

It was reopened on 2026-12-24 for the perspective demo: *"I want it in general to show a
calculation for each fragment for each triangle, and then if the test passes, to show
the "fragment" light up with that color"*, using the wedge product.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-24)

1. The target was `modelviewperspectiveprojection.py`, as a new phase after its last
   step.
2. The default camera did not change. An imgui window showed the framebuffer, and
   selecting a pixel showed its details.
3. The calculation was both drawn and printed.
4. All fragments were tested by default, with a bounding-box option in the window.

## What was built

- `src/programming3dcomputergraphics/framebuffer/fragmenttests.py`: the projection to
  framebuffer coordinates and the recorded wedge tests, with doctests. It was put in
  `framebuffer/` because pytest does not collect `mvpvisualization/`.
- In the demo: the rasterizing phase, the "Framebuffer" window (pause, step, finish,
  tests per second, bounding box, pixel selection, a row for each triangle), the edges,
  vectors and signed parallelograms on the pixel grid, a graph-panel button for each
  triangle, and View > Show Framebuffer (`B`).
- A change to the camera, the frustum, the pixel dimensions or the bounding-box option
  redid the tests and restarted the phase. A triangle with a vertex behind the camera
  was skipped, and the window said so.

The design is in `tasks/reference/notable-subsystems.md`, section 1.

## An older bug, fixed on the way

gacalc's `draw_mesh` squashed the paddles and the square with a fixed field of view (45)
and aspect ratio (1) instead of the demo's frustum. At 20x10 they were drawn twice as
wide as the framebuffer called for, and the FOV slider did not move them. The demo now
uploads its frustum's values. gacalc itself was not changed; see
`tasks/reference/gl-and-imgui-gotchas.md`, section 7.

## Verification

- `tasks/adhoc/fragment-depth-test-visualization/run_probe.sh`, under Xvfb: the shader's
  silhouette and the CPU projection's differed by 0 pixels for the default camera, a
  moved camera, a wider field of view, and 40x40. Before the fix they differed at 20x10.
- The same probe checked the clock at all 1,200 tests, the step buttons, pixel selection
  by clicking, and that the bounding box (44 tests) found the same fragments as all
  1,200.
- With the default camera, paddle1 covered 13 fragments, the square 1 and paddle2 none.
- Not checked: the demo on a real display.
