# Software rasterizer: framebuffer in perspective + clockwise winding test

**Status:** declined 2026-12-01

**Started:** 2026-09-17 (William Emerison Six <billsix@gmail.com>), split out from
`tasks/archive/2026/09/17/framebuffer-in-perspective.md` on its completion.

## What was decided

The original 2026-08-27 request, *"Make framebuffer in perspective, make it configurable, show at last stage, with test
for clockwise like in the notebook"*, had a software-rasterizer part (`src/programming3dcomputergraphics/framebuffer/softwarerendering.py`
and its notebook `src/programming3dcomputergraphics/notebooksrc/framebuffer.py`) that the interactive perspective
visualization's framebuffer↔NDC bracket (`tasks/archive/2026/09/17/framebuffer-in-perspective.md`) did not cover. This
task held that remainder until the maintainer said whether it was still wanted.

It was declined (William Emerison Six <billsix@gmail.com>, 2026-12-01, "what you recommend"): the interactive bracket
covers what was asked for. Nothing was built. The winding predicates `is_clockwise` / `is_counter_clockwise` keep their
doctests in `softwarerendering.py` (their recursion bug was fixed in `tasks/archive/2026/05/26/fix-is-clockwise-recursion.md`).
A note is in `tasks/mvpvisualization-pedagogy-plan.md`, "Related decisions".
