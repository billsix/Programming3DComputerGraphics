# Show each vertex's value in several spaces, in discrete steps

**Status:** first version built 2026-12-24 — waiting for the maintainer's feedback

**Priority:** 4

**Difficulty:** 6

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/mvp-demos-discrete-steps.md`

## BLUF

When a demo runs in discrete steps, put next to each vertex its coordinates in the
spaces it has been taken to, typeset with texExpToPng. Done = the maintainer has looked
at it in each demo and says it reads well.

## Context

- **The request** (2026-12-24, verbatim): *"add in a task to put next to each vertex
  it's value using texExpToPng, only for discrete stepping, of the values of each vertex
  in multiple spaces. I expect it to be an iterative process between you doing it, and
  me telling you if it looks good to me"*.
- **The earlier work the request recalls** is the cross product demo of
  github.com/billsix/multivariate-math (`src/crossproduct/_labels.py`). That code is now
  `gacalc.gl.labels.LabelRenderer`, which the graphing calculators here use. Its
  pitfalls are in `tasks/reference/gl-and-imgui-gotchas.md`, section 9.

## Decisions for the first version (the agent's; the maintainer will review them)

1. **One label for each corner**, a small table with a row for each space: the object's
   own space, its ancestors up to world, then camera, NDC and (perspective demo)
   framebuffer. A row appears once the scene has reached that space.
2. **Part way between two spaces** (after one of the camera's three inverse steps, or
   one squash of the projection) a last row says "now" and gives the coordinates being
   drawn.
3. **Only objects that are drawn get labels**, so nothing is labelled while it is
   placed.
4. **On by default in discrete steps**, off with `V`. The "Discrete Steps" window
   chooses which objects and which spaces are shown, because 12 corners with several
   rows can cover the picture.
5. **Two decimals**, and x and y only in the 2D demo.
6. **The label sits outside the object**, away from its center, on a dark backing so
   that it reads over the yellow paddle.
7. **Labels are typeset in the background.** One takes about 0.1 s (measured), and a
   step can need 12 new ones, so they appear as they become ready and the window does
   not freeze. Each run needs a directory of its own: texExpToPng writes `formula.tex`
   in the current one.

## Built (first version)

- `src/programming3dcomputergraphics/util/vertexvalues.py`: the coordinates in each
  space, the LaTeX, and where a label goes. Doctested, no GL.
- `src/programming3dcomputergraphics/mvpvisualization/vertexlabels.py`: typesets and
  draws, shared by the six demos.
- **Drawn with ImGui, not `gacalc.gl.labels.LabelRenderer`.** The labels need a backing,
  a line to their corner, places that do not overlap and typesetting that does not
  block, and `LabelRenderer` has none of those. They are in front of the scene and
  behind the windows.
- `Projection.squash` in
  `src/programming3dcomputergraphics/framebuffer/fragmenttests.py` takes a position part
  of the way to NDC, as the shader does; `to_ndc` uses it.
- A corner that is behind the camera has no label once the projection starts.
- **Checked headlessly** with `tasks/adhoc/mvp-demos-vertex-values/probe_labels.py`, at
  every step of all six: each labelled corner is where the shader drew it. Of 665
  corners 8 differed; at each of them a grid line or an axis covers the object, or the
  object is seen edge on, and the dot is on the corner. All labels of a step are ready
  within half a second, and drawing them takes up to 7 ms a frame.
- **texExpToPng is needed**, from the image's docs layer (`BUILD_DOCS=1`, the default).
  Without it the Discrete Steps window says so.

## To ask the maintainer

1. Are the rows right: every space from the object's own to the current one, or only the
   last two?
2. Is the size right, and should a label have its object's color?
3. In NDC the objects are small and 12 labels crowd the cube. Is choosing the objects in
   the window enough, or should only the object under the pointer be labelled?
