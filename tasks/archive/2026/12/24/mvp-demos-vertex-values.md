# Show each vertex's value in several spaces, in discrete steps

**Status:** done 2026-12-24; the maintainer ran it and said the labels looked good

**Asked by:** William Emerison Six <billsix@gmail.com>, 2026-12-24

**Followed:** `tasks/archive/2026/12/24/mvp-demos-discrete-steps.md`

In discrete steps, each corner of the placed objects got a TeX label with its
coordinates in every space it has been taken to: its own, its ancestors', world, camera,
NDC and the framebuffer. `V` hides the labels, and the Discrete Steps window chooses the
objects, the spaces and the text size. How it works is in
`tasks/reference/architecture-overview.md`, "Discrete steps and vertex values".

## Decisions

1. **One table for each corner, a row for each space reached.** Part way between two
   spaces a last row, "now", gives the coordinates being drawn.
2. **Two decimals**, and only x and y in the 2D demo.
3. **White text on a dark backing**, outside the object, with a line to the corner. A
   label is moved if it would cover another.
4. **Drawn with ImGui, not `gacalc.gl.labels.LabelRenderer`**, which has no backing, no
   line, no placement, and blocks while it typesets. The idea came from the cross
   product demo of github.com/billsix/multivariate-math.
5. **Typeset in the background**, each run of texExpToPng in a directory of its own,
   because it writes `formula.tex` in the current one.
6. **A corner behind the camera has no label** once the projection starts.
7. **Without texExpToPng** (a host without it, or an image built with `BUILD_DOCS=0`)
   the window says so and the demo runs unlabelled.

A headless probe compared 665 labelled corners with the picture. 8 differed, each where
a grid line or an axis covers the object or it is seen edge on. It was removed when this
was archived; it is `tasks/adhoc/mvp-demos-vertex-values/probe_labels.py` in the git
history.
