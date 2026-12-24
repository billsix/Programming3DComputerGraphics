# Show the inside-triangle test per fragment, in the perspective visualization

**Status:** done 2026-12-24; the maintainer said it all looked good so far, and will
reopen it if issues turn up

**Started:** 2026-09-17; declined 2026-12-01; reopened with a new target 2026-12-24
(William Emerison Six <billsix@gmail.com>)

**Next:** `tasks/archive/2026/12/24/fragment-depth-test-visualization.md`,
`tasks/archive/2026/12/24/camera-default-with-overlap.md`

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
5. **The test happens in NDC, -1 to 1, not in screen space** (added after the first
   version was built).

## What was built

- `src/programming3dcomputergraphics/framebuffer/fragmenttests.py`: the projection to
  NDC and the recorded wedge tests, with doctests. It was put in `framebuffer/` because
  pytest does not collect `mvpvisualization/`.
- In the demo: the rasterizing phase, the "Framebuffer" window (pause, step, finish,
  tests per second, bounding box, pixel selection, a row for each triangle), the edges,
  vectors and signed parallelograms on the front of the NDC cube, a graph-panel button
  for each triangle, and View > Show Framebuffer (`B`).
- A change to the camera, the frustum, the pixel dimensions or the bounding-box option
  redid the tests. A triangle with a vertex behind the camera was skipped, and the
  window said so.

The design is in `tasks/reference/notable-subsystems.md`, section 1.

## The test moved to NDC

The first version tested in framebuffer coordinates, one unit per pixel, after the scene
had been warped onto the pixel grid. Decision 5 changed that:

- The triangle's vertices stay in NDC and each pixel's center is taken to NDC, so the
  wedge products are of NDC vectors. An area in NDC is the area in pixels times
  `4 / (width * height)`, so every sign was unchanged, and the same fragments were lit.
- The phase moved to before the epilogue, while the scene and the pixel grid are in the
  NDC cube, so that the drawn vectors are the ones in the numbers. The warp to the
  framebuffer follows, with the pixels already lit. This order was the agent's reading
  of "should happen in NDC space"; the maintainer was asked about it and raised no
  objection.
- The epilogue's start depends on the number of tests, so it became a function
  (`epilogue_start`). Changing an input after the tests keeps the clock at the same
  point of the epilogue; during them it goes back to the first test.
- The NDC cube is small in the demo's default view, so the window got a "Face NDC"
  button that looks straight at its front.

## Resume looked dead in three states (fixed 2026-12-24)

Reported by the maintainer: after a pause, stepping worked and Resume did nothing. There
was one paused flag, and Resume always cleared it, but nothing appeared to move when Sim
Speed was 0, when the tests were finished, or while a pixel was selected.

The button was made to say Pause, Resume or Replay. Resume set a Sim Speed of 0 back to
1, Replay went back to the first test, and both, like the step buttons, cleared the
selected pixel. A line said whether the tests were playing, paused, stopped or finished.
The probe clicked the button in each of those states.

## An older bug, fixed on the way

The scene was squashed with a fixed field of view and aspect ratio instead of the demo's
frustum. Record: `tasks/archive/2026/12/24/perspective-demo-ignored-its-frustum.md`.

## Verification

- `tools/probe_fragment_tests.sh`, under Xvfb: the shader's silhouette and the CPU
  projection's differed by 0 pixels for the default camera, a moved camera, a wider
  field of view, and 40x40. Before the fix they differed at 20x10.
- The same probe checked the clock at all 1,200 tests, the step buttons, pixel selection
  by clicking, and that the bounding box (44 tests) found the same fragments as all
  1,200.
- With the default camera, paddle1 covered 13 fragments, the square 1 and paddle2 none.
