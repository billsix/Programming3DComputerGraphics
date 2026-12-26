# Choose the geometry `rasterize.py` draws in NDC

**Status:** proposed -- needs go-ahead and the maintainer's answers below

**Priority:** 3

**Difficulty:** 5

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26: a task "that
will require my input before we start, on what geometry we should draw within NDC to
show rasterizing and the depth buffer well".

**Follows:** `tasks/archive/2026/12/26/move-rasterizing-to-its-own-demo.md`

## BLUF

`mvpvisualization/rasterize.py` still draws the perspective demo's scene, two paddles
and a square, and rasterizes what lands in NDC. Choose geometry made for the lesson and
draw that. Nothing starts until the questions below are answered.

## What today's scene shows, and what it does not

- At the default 20x10 framebuffer paddle1 covers 26 fragments and the square 4, of
  which 2 are hidden behind paddle1
  (`tasks/archive/2026/12/25/camera-at-ground-level.md`). The depth test decides very
  little.
- One object is in front of the other everywhere, so drawing the far one first would
  give the same picture without a depth buffer.
- Most of the program's time is the pipeline before NDC, which
  `modelviewperspectiveprojection.py` already teaches.
- The demo's projection maps z linearly, and the near plane is z = 1, so a greater depth
  is nearer.

## Options for the geometry

|  | Geometry | What it shows |
| -- | -- | -- |
| A | Two large triangles that overlap, one nearer everywhere | the depth test keeping the nearer color, whatever the drawing order |
| B | Two triangles that pass through each other | the winner changes from fragment to fragment along a line; no drawing order can give this picture, so the depth buffer is needed |
| C | Three triangles, each in front of the next in a circle | the same point as B with no triangle passing through another |
| D | Two triangles that share an edge | a fragment centered on the shared edge is lit by both, which leads to fill rules (`is_counter_clockwise` counts the edge as inside) |

**Recommendation:** B first, since it is the case that makes the depth buffer necessary,
with each triangle large (half the framebuffer or more) and each vertex a round number
in NDC, so that the wedge products can be checked by hand. A can be B's first stage.

## Open questions

1. Which geometry: A, B, C, D, or a sequence of them? (Recommended: B.)
2. Should `rasterize.py` drop the pipeline (paddles, camera, squash) and start in NDC
   with this geometry? (Recommended: yes.)
3. Should each vertex have its own color, interpolated with the same wedge weights as
   the depth, or one color for each triangle? (Recommended: one color each at first.)
4. Is 20x10 still the default framebuffer? (Recommended: yes, with vertices chosen for
   it.)
5. Is `rasterize.py` the name you want to keep?
