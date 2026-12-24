# Show fragment depth and the depth test, in the perspective visualization

**Status:** proposed — follows the inside-triangle task

**Priority:** 6

**Difficulty:** 6

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/framebuffer-software-rasterizer-clockwise.md`

## BLUF

After the inside-triangle phase, show each fragment's depth visually, and show the depth
test deciding which triangle's color a fragment keeps. Done = a viewer can see two
triangles compete for one fragment and see why the nearer one wins.

## Context

- **The request** (2026-12-24, verbatim): *"after that's all done, I want a follow up
  task to show somehow visually the depth, and a depth test"*. How to show it is not
  decided.
- The epilogue of `modelviewperspectiveprojection.py` scales only x and y, so the scene
  still has its NDC depth, z in [-1, 1], when it reaches the pixel grid.
- In this demo's NDC the near plane is z = +1, so the nearer fragment has the larger z.
- The three wedge coefficients from the inside-triangle test, each divided by their sum,
  are the barycentric weights. They give the fragment's depth from the three vertex
  depths, so the depth step can reuse numbers already on screen.
- The demo's projection divides x and y by z but maps z linearly, unlike a standard
  perspective matrix. Interpolating z this way matches the flat triangles the demo
  draws; it is not the exact depth of the original surface.
- With the default camera no fragment is covered by two objects, so there is nothing for
  a depth test to decide. See question 2 of the inside-triangle task.

## Open questions

1. How should depth be shown? (Recommend: raise each lit fragment to its z inside the
   framebuffer prism, with a second grid showing the depth buffer as shades of gray.)
