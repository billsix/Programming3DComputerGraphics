# Choose a default camera that makes two objects overlap

**Status:** proposed — needs go-ahead; follows the inside-triangle task, reopened for
its Resume button

**Priority:** 6

**Difficulty:** 3

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/framebuffer-software-rasterizer-clockwise.md`

**Related:** `tasks/fragment-depth-test-visualization.md`

## BLUF

Find a default position and orientation for the virtual camera of the perspective demo
from which two objects cover some of the same fragments, so the depth test has something
to decide without the viewer moving the camera. Done = the demo starts with that camera,
and the overlap is counted at the default 20x10 framebuffer.

## Context

- **The request** (2026-12-24, verbatim): *"make a follow up task to determine a default
  position and orientation of the camera to cause an overlap"*. It revisits decision 2
  of the inside-triangle task, which kept the default camera for that task.
- The camera is `camera_edge` in
  `src/programming3dcomputergraphics/mvpvisualization/modelviewperspectiveprojection.py`:
  position (-1.5, 0, 8.5), then 25 degrees about y and 15 about x. The same values are
  written again in `controls`, so both places change together.
- From there, at 20x10, paddle1 covers 13 fragments, the square 1 and paddle2 none.
- The square is placed relative to paddle1, 5 units behind it in z, so a camera looking
  at paddle1 from the front is the first place to search.

## Plan

1. Search positions and the two angles by counting covered fragments, with the
   projection and test functions in
   `src/programming3dcomputergraphics/framebuffer/fragmenttests.py`. Score by: all three
   objects visible, several fragments shared by two objects, and each object still
   covering fragments of its own.
2. Render the best few and let the maintainer choose. The numbers do not say whether the
   rest of the demo (the camera placed as an object, its frustum, the squash) still
   reads well.
3. Change `camera_edge` and `controls`, and check the book pages that send readers to
   this demo (`book/docs/ch10.rst`, `book/docs/ch17.rst`) for text or figures that
   describe the old view.
