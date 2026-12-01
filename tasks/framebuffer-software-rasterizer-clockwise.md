# Software rasterizer: framebuffer in perspective + clockwise winding test

**Status:** declined 2026-12-01 (see "Decisions"); to be archived
**Priority:** 6
**Difficulty:** 5
**Started:** 2026-09-17 (William Emerison Six <billsix@gmail.com>) — split out from
`tasks/archive/2026/09/17/framebuffer-in-perspective.md` on its completion.

## BLUF

The original 2026-08-27 one-liner behind the (now-complete) framebuffer bracket task —
*"Make framebuffer in perspective, make it configurable, show at last stage, with test for
clockwise like in the notebook"* — had a **software-rasterizer** angle that the interactive
mvpvisualization bracket did not cover. This task is that remainder: the software rasterizer
(`src/programming3dcomputergraphics/framebuffer/softwarerendering.py`) and its winding-predicate notebook.
It is unstarted and gated on the maintainer confirming it is still wanted (Q6 of the original
task).

## Context

- The interactive perspective visualization got its framebuffer↔NDC bracket in
  `tasks/archive/2026/09/17/framebuffer-in-perspective.md` (the retargeted work). That was a
  *different subsystem* from the software rasterizer, and the "test for clockwise" part was never
  in scope there — hence this split-out.
- Software rasterizer: `src/programming3dcomputergraphics/framebuffer/softwarerendering.py`; its driving
  notebook is `src/programming3dcomputergraphics/notebooksrc/framebuffer.py` (a book toctree page between
  ch02–03).
- Winding predicates `is_clockwise` / `is_counter_clockwise` live in the rasterizer path; they are
  tested by the doctests in `src/programming3dcomputergraphics/framebuffer/softwarerendering.py`, and a clockwise regression was fixed in
  archived `2026/05/26/fix-is-clockwise-recursion.md`.
- Reference: `tasks/reference/notable-subsystems.md §1` (rasterizer design),
  `tasks/reference/book-figures-and-images.md §3` (notebook pipeline).

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-01: "what you recommend")

1. **Not wanted.** The interactive framebuffer↔NDC bracket (`tasks/archive/2026/09/17/framebuffer-in-perspective.md`)
   covers what the maintainer asked for; the software-rasterizer remainder is declined, and the task is archived as
   declined. A note was added to `tasks/mvpvisualization-pedagogy-plan.md`.
2. Moot, since question 1 is no.

## Open questions

None open.
