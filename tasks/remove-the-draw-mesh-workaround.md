# Move to gacalc 0.3.0, and remove the perspective demo's `draw_mesh` workaround

**Status:** done 2026-12-25

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

The project uses gacalc 0.3.0, and `modelviewperspectiveprojection.py` no longer works
around `StandardObjects.draw_mesh`.

Up to gacalc 0.2.0, `draw_mesh` squashed the meshes with a fixed 45 degrees and an
aspect ratio of 1, whatever frustum the scene had. The demo had hidden the field-of-view
uniform from it and uploaded the frustum's own values
(`tasks/archive/2026/12/24/perspective-demo-ignored-its-frustum.md`). gacalc 0.3.0
uploads those values itself, so the demo's copy went.

The version moved in `requirements.txt`, `constraints.txt` and the `Dockerfile`
together. `constraints.txt` was edited by hand, because gacalc's own dependencies had
not changed.

## Checks

- `tools/probe_fragment_tests.sh` printed `ALL PASS` with 0.3.0 before the workaround
  was removed, and again after. That covers a moved camera, a wider field of view and a
  40x40 framebuffer.
- The format, type, annotation, doc-region and pytest checks passed in an image built
  with 0.3.0.

CodeTheClassics, OpenGLSuperBibleV4Code and hanoi still pinned 0.2.0. None of them uses
`draw_mesh`, so they had no reason to move for this change.
