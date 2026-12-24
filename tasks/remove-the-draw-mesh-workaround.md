# Remove the perspective demo's `draw_mesh` workaround

**Status:** blocked

**Blocked on:** a gacalc release newer than 0.2.0 that has the `draw_mesh` fix

**Recheck:** `curl -s https://pypi.org/pypi/gacalc/json | jq -r .info.version` prints a
version newer than 0.2.0, and that version's section of the `CHANGELOG.md` in
github.com/billsix/geometricalgebra names `draw_mesh`

**Priority:** 8

**Difficulty:** 2

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

`modelviewperspectiveprojection.py` works around a gacalc bug that is fixed but not
released. Done = the pin is raised, the workaround is gone, and
`tools/probe_fragment_tests.sh` still passes. Nothing is wrong with the demo meanwhile:
it draws correctly with either gacalc.

## Context

- gacalc's `draw_mesh` ignored the scene's field of view and aspect ratio. The fix is
  recorded in `tasks/archive/2026/12/24/draw-mesh-uses-the-frustum.md` of
  github.com/billsix/geometricalgebra.
- The demo's side of it is
  `tasks/archive/2026/12/24/perspective-demo-ignored-its-frustum.md`.

## Plan

1. Raise the gacalc pin with `make update-pins`, and the source version for the book in
   `Dockerfile`, which has to match it. Rebuild the image.
2. In `modelviewperspectiveprojection.py`, delete `MESH_FOV_LOCATION`, the
   `dataclasses.replace` after it, and the uploads in `frame()` that use it.
3. Run `tools/probe_fragment_tests.sh`. This was tried on 2026-12-24 with the fixed
   gacalc source, and everything passed.
