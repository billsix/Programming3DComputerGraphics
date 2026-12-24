# Show the inside-triangle test per fragment, in the perspective visualization

**Status:** reopened 2026-12-24 — built; Resume can do nothing, fix needs go-ahead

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

## Open: Resume can appear to do nothing

Reported 2026-12-24 (William Emerison Six <billsix@gmail.com>): *"when I pause, I can
hit forward or back one, and it looks good, but resume doesn't seem to make it go again.
maybe I paused the simulation"*.

Clicking the real buttons in the headless probe, Resume restarted the clock after every
pause and step. There is one paused flag, shared by the window's button, Playback >
Pause and the space bar, so there is no second pause to be stuck in. Three states make
Resume look dead:

1. **Sim Speed is 0** (Playback menu). Stepping sets the clock directly and works;
   Resume clears the flag and the clock advances by 0. This matches the report exactly.
   The window does not mention Sim Speed.
2. **The tests are finished, or nearly.** At the end the button still says "Pause" and
   has nothing left to play. After stepping back a few tests, Resume plays them in a
   fraction of a second.
3. **A pixel is selected.** The numbers and the drawing stay on that pixel while the
   clock runs; only the test count and newly lit pixels change.

Proposed fix, in `framebuffer_window`:

- One button with three states: Pause while playing, Resume when paused or when Sim
  Speed is 0 (it then sets the speed to 1), and Replay when the tests are finished (it
  goes back to the first test).
- Resume, Replay and the step buttons clear the selected pixel.
- A line saying which state it is: playing, paused or finished.
- Add these clicks to `probe_raster.py`, which tested stepping but never Resume.

## An older bug, fixed on the way

The scene was squashed with a fixed field of view and aspect ratio instead of the demo's
frustum. Record: `tasks/archive/2026/12/24/perspective-demo-ignored-its-frustum.md`.

## Verification

- `tasks/adhoc/fragment-depth-test-visualization/run_probe.sh`, under Xvfb: the shader's
  silhouette and the CPU projection's differed by 0 pixels for the default camera, a
  moved camera, a wider field of view, and 40x40. Before the fix they differed at 20x10.
- The same probe checked the clock at all 1,200 tests, the step buttons, pixel selection
  by clicking, and that the bounding box (44 tests) found the same fragments as all
  1,200.
- With the default camera, paddle1 covered 13 fragments, the square 1 and paddle2 none.
- Not checked: the demo on a real display.
