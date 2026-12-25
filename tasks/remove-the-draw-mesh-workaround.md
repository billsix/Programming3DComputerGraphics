# Move to gacalc 0.3.0, and remove the perspective demo's `draw_mesh` workaround

**Status:** blocked

**Blocked on:** gacalc 0.3.0 being published on PyPI

**Recheck:** `curl -s https://pypi.org/pypi/gacalc/json | jq -r .info.version` prints
0.3.0 or later

**Priority:** 8

**Difficulty:** 2

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

`modelviewperspectiveprojection.py` works around a gacalc bug that 0.3.0 fixes. Done =
the project uses gacalc 0.3.0, the workaround is gone, and
`tools/probe_fragment_tests.sh` still prints `ALL PASS`. The demo draws correctly with
the workaround on either version, so nothing is urgent.

## Context

**gacalc** (github.com/billsix/geometricalgebra) is the maintainer's library. This
project uses its vectors, and the OpenGL toolkit `gacalc.gl.cayley_gl` that draws the
demos in `src/programming3dcomputergraphics/mvpvisualization/`.

**The bug.** That toolkit's `StandardObjects.draw_mesh` draws the paddles and the
square. Its helper `_anim` sends the shader the field of view and aspect ratio with
which to squash them. Up to 0.2.0 it always sent 45 degrees and 1, whatever frustum the
scene had. This demo's frustum is 2:1, like its 20x10 framebuffer, so its objects came
out twice as wide in NDC as they should, and the FOV slider did not move them.

**The workaround.** The demo sets the triangle pipeline's `u_fov` to -1, which means
"not in this shader", so `_anim` skips its upload. `frame()` then uploads the frustum's
own values. Record: `tasks/archive/2026/12/24/perspective-demo-ignored-its-frustum.md`.

**The fix.** In 0.3.0 `_anim` sends the frustum's own values. Record:
`tasks/archive/2026/12/24/draw-mesh-uses-the-frustum.md` in the gacalc repository. When
this was written it was the only change in 0.3.0, but read the `[0.3.0]` section of that
repository's `CHANGELOG.md` first, in case more went in.

**Who is affected here.** Only `modelviewperspectiveprojection.py` gives
`build_standard` a `Frustum`. The other demos have an orthographic volume or none, and
0.3.0 draws those as before.

**Already tried, 2026-12-24.** Step 3 was done on a scratch copy. The probe failed with
gacalc 0.2.0 and passed with the fixed source.

## Steps

Work on a branch. Read `tasks/reference/book-and-docs-pipeline.md`, section 3, first: it
explains why the version is written in more than one place.

### 1. Raise the version

Change 0.2.0 to 0.3.0 in all three. They have to agree.

- `requirements.txt`: `gacalc[gl]==0.2.0`
- `constraints.txt`: `gacalc==0.2.0`. Edit this line by hand, as the move to 0.2.0 did
  (`165c2268`). `make update-pins` would also move every other package. Use it only if
  gacalc's own dependencies changed; compare `dependencies` and the `gl` extra in its
  `pyproject.toml`.
- `Dockerfile`: `ARG GACALC_VERSION=0.2.0`. The book quotes gacalc's source, fetched
  from PyPI at this version, so the image cannot be built before 0.3.0 is there.

Then `make image`, and check that the container has it:

```
make shell-exec CMD="python -m pip show gacalc"
```

### 2. Run the probe before touching the demo

It needs a virtual display, which the agent's sandbox has:

```
Xvfb :99 -screen 0 1920x1080x24 &
mkdir -p /tmp/probe && tools/probe_fragment_tests.sh /tmp/probe
```

It takes under a minute, and should end with `ALL PASS`. A failure here comes from
something else in the new gacalc, not from step 3.

### 3. Remove the workaround

All in
`src/programming3dcomputergraphics/mvpvisualization/modelviewperspectiveprojection.py`:

1. After `build_standard`, delete the comment that starts "gacalc's draw_mesh uploads a
   fixed field of view", `MESH_FOV_LOCATION`, and the `dataclasses.replace(...)`
   assignment to `standard_objects.triangle_pipeline`. Keep `import dataclasses`, which
   is used further down.
2. In `frame()`, delete from the comment "the frustum that squashes the placed meshes"
   to `GL.glUniform1f(p.u_far, fr.far_z)`: the `fr` lines, the `glUseProgram` and the
   four uploads. Keep the loop above it that uploads `u_squash`.
3. `git grep MESH_FOV_LOCATION -- src` should print nothing.

Run the probe again. If "projection matches the shader" fails now, the gacalc in the
image does not have the fix: look at step 1 again.

### 4. Update the docs

- `tasks/reference/gl-and-imgui-gotchas.md`: delete the item
  "`StandardObjects.draw_mesh` ignores the scene's frustum".
- `tasks/reference/architecture-overview.md` ("`gacalc[gl]==0.2.0` as of") and
  `tasks/reference/book-and-docs-pipeline.md`, section 3 (the pin, the list of versions
  so far, and the `ARG`): the new number.

### 5. Check everything

- `make test`, which CI does not run.
- `make check-regions`: the book's quotes from gacalc's source still resolve.
- `make docs`, if gacalc changed outside `gacalc.gl`.
- `make ci-local`, before asking for the merge.

Then ask the maintainer to run the demo on a real display: at the NDC step the paddles
should look as they did before, and the FOV slider in the Camera menu should move them
together with the frustum's outline.

This project needs no release of its own for this.

## Optional: the other projects that pin gacalc

CodeTheClassics, OpenGLSuperBibleV4Code and hanoi pin 0.2.0 too. None of them uses
`draw_mesh`, so they have no reason to move for this change.
