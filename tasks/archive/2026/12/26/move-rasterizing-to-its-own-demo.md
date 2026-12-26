# Move the rasterizing into its own demo, `rasterize.py`

**Status:** done 2026-12-26

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26: "I like what
we've been doing over time ... My problem is that we've expanded the scope of the name.
So, I want you to copy it, for now to "rasterize.py", and revert
modelviewperspectiveprojection back to what it was like where the last stage was taking
ndc back to screen space. that stuff was all good."

**Next:** `tasks/rasterize-geometry-that-shows-depth.md`

## What was done

`src/programming3dcomputergraphics/mvpvisualization/rasterize.py` is the perspective
program as it was: the whole pipeline, then the fragment tests and the depth test.
`modelviewperspectiveprojection.py` lost the rasterizing, and its last stage is again
the one from NDC back to the framebuffer. `tools/probe_fragment_tests.py` now drives
`rasterize.py`.

## Decisions (the agent's; the maintainer was away)

1. The original lost only the fragment tests, the depth test and what they alone needed.
   Discrete steps, the vertex labels, the frustum fix and gacalc 0.3.0 stayed. It still
   imports `Projection` from `framebuffer/fragmenttests.py`, which the labels use to
   project on the CPU.
2. The original got back the camera and the object angles it had before the rasterizing,
   (-1.5, 0, 8.5) turned 25 and 15, paddle1 at 45 and the square at 30. The later values
   had been chosen to make a depth overlap, and the other demos use the old ones.
   `rasterize.py` kept the later ones.

## Checks

The format, type, annotation, pytest (73 passed) and doc-region checks passed in a newly
built image; the old image still had gacalc 0.2.0. `tools/probe_fragment_tests.sh`
printed `ALL PASS` for `rasterize.py`. The original was run under Xvfb and looked at in
its first, NDC, last and discrete-step states, with its vertex labels. Neither program
was run on a real display.
