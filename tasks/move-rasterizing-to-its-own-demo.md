# Move the rasterizing into its own demo, `rasterize.py`

**Status:** built 2026-12-26

**Priority:** 2

**Difficulty:** 4

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26

## BLUF

`modelviewperspectiveprojection.py` grew past its name: after reaching NDC it now
rasterizes, with fragment tests and a depth test. Copy it to
`src/programming3dcomputergraphics/mvpvisualization/rasterize.py`, then take the
rasterizing out of the original, so its last stage is again the one from NDC back to
screen space. Done means both programs run, the probe tests `rasterize.py`, and the
format, type and pytest gates pass.

## Context

The request, in the maintainer's words: "I like what we've been doing over time ... My
problem is that we've expanded the scope of the name. So, I want you to copy it, for now
to "rasterize.py", and revert modelviewperspectiveprojection back to what it was like
where the last stage was taking ndc back to screen space. that stuff was all good."

The history is in `tasks/archive/2026/12/24/` and `25/`. The rasterizing came in commit
`b3410b3d` and the depth test in `085931f7`.

## Decisions (the agent's; the maintainer was away)

1. `rasterize.py` is the program as it is now, the whole pipeline and then the
   rasterizing. "for now" says the name may change.
2. The original loses only the fragment tests, the depth test and what they alone
   needed. Discrete steps, the vertex labels, the frustum fix and gacalc 0.3.0 stay.
3. The original also gets back the camera and the object angles it had before the
   rasterizing, (-1.5, 0, 8.5) turned 25 and 15, paddle1 at 45 and the square at 30: the
   later values were chosen to make a depth overlap, and the other demos still use the
   old ones.
4. `framebuffer/fragmenttests.py` stays where it is; `rasterize.py` imports it.
