# Introduction to 3D Computer Graphics — context for Claude

**This repository, `Programming3DComputerGraphics`, is the successor of
`github.com/billsix/modelviewprojection`**, whose history it carries (1,446 commits of
`master`, with the ports left out of every commit). The old repository is kept unchanged
for history and is no longer maintained. The Python package is
`programming3dcomputergraphics` (it was `modelviewprojection`, then `intro3dgraphics`
until 2026-11-28). The two sets of faithful ports that used to live in `ports/` have
their own homes: the SuperBible v4 port is `python/` in
`github.com/billsix/OpenGLSuperBibleV4Code`, and the Code the Classics games (with
`pgzero_gl`) are `github.com/billsix/CodeTheClassics`. Reference docs here that mention
`ports/`, `pgzero_gl` or the `ctc_*` gates describe code that lives there now. Citations
of the form `tasks/archive/...` and old commit hashes refer to the old repository unless
the file exists here.

This is **Introduction to 3D Computer Graphics**, an OpenGL graphics course taught by
William "Bill" Six (billsix@gmail.com) from his own codebase. The repo *is* the textbook
(Sphinx book in `book/docs/`, one chapter per demo). Teaching philosophy is
**"mistake-driven development"** (stated in README) — demos are deliberately procedural,
with module-level globals, so students read top-to-bottom. Don't "clean up" by
introducing classes/abstractions unless asked.

External sources Bill draws from: **OpenGL SuperBible v4** (main porting source; its
Python port is `python/` in `github.com/billsix/OpenGLSuperBibleV4Code`), *Mathematics
for 3D Game Programming*, *Computer Graphics: Principles and Practice*.

______________________________________________________________________

## Central abstraction — Cayley graphs + `InvertibleFunction`

Instead of 4×4 matrices, transformations are `InvertibleFunction`s on gacalc's `Vector`
(`gacalc.g2.Vector` in 2D, `gacalc.g3.Vector` in 3D), and coordinate systems form a
**Cayley graph**: nodes are spaces, directed edges are these functions. To go between
two spaces you trace a path, `compose` the edge functions, and `inverse` any edge
traversed against its arrow — **no matrix appears anywhere in demos 01–18**. This is the
*point* of the course: everything (model→world→camera→NDC, push/pop, perspective) is
explained with only "function composition" and "inverse," with no linear-algebra
prerequisite.

- The vector/transform layer is the external **gacalc** library (`Vector`,
  `InvertibleFunction`,
  `translate`/`uniform_scale`/`scale_non_uniform`/`compose`/`rotate`/…). `mathutils.py`
  adds only the graphics-specific math (projections, plane geometry, `FunctionStack`)
  and is **not** a re-export façade — import gacalc types from gacalc directly
  (`from gacalc.g2 import Vector`).
- **If a transformation can be expressed with gacalc, express it with gacalc — never
  hand-roll it (or its inverse, or its interpolation) in raw numpy.** Build it from the
  gacalc primitives
  (`translate`/`uniform_scale`/`scale_non_uniform`/`rotate`/`compose`), reverse it with
  **`inverse(f)`** (not hand-computed reciprocal/negated factors), and animate it with
  **`f.at(t)`** (the built-in `1+(m-1)t` / `v·t` laws — not a hand-written `1+(m-1)*t`
  or reversed-ratio). Realize it to a 4×4 with `gacalc.cayley.cayleyscene.to_matrix(f)`
  **only when GL needs a matrix** (uniform upload); otherwise keep it as the
  `InvertibleFunction` and apply it to `Vector`s directly. `to_matrix` handles the
  affine case (a projective squash stays a shader — decision #4). Reaching for
  `np.identity`/`np.diag`/hand-set matrix entries to move geometry is the smell this
  rule exists to catch.
- **The Cayley-graph engine, the GL toolkit and the graphers live in gacalc** (since
  0.1.1): `gacalc.cayley` (`cayleygraph`, `cayleyscene`), `gacalc.gl` (`matrix_stack`,
  `_pipeline`, `cayley_gl`, `labels`, the shaders at `gacalc.gl.SHADER_DIR`,
  `grapher2d`/`grapher3d`). Change them in github.com/billsix/geometricalgebra (its
  `tasks/reference/gl-toolkit.md`), not here; mvp keeps the demos, the visualizations
  and the two grapher runners.
- Full detail — the primitive list, the `FunctionStack`/`fn_stack` API, the
  gacalc-migration history, and the Cayley-graph framing — is in
  `tasks/reference/architecture-overview.md` (§1/§2/§6). Remaining book-prose work:
  `tasks/book-rotate-prose-update.md`.

______________________________________________________________________

## Pedagogical arc (demo01 → demo24)

The same Pong scene (two paddles + a square defined relative to paddle1) is
re-implemented at progressively lower-level machinery, one new concept per demo.
**Extend the paddle/square/ground scene — don't invent new "scenes"** unless a concept
needs it (spheres for lighting, complex meshes for normals). The demo01→24 progression,
the demo20+ modern style, and the 2026-06-03 package layout are in
`tasks/reference/architecture-overview.md` §2 and
`tasks/reference/demo-chapter-inventory.md`.

______________________________________________________________________

## SuperBible port plan

Which SuperBible demos are already in the curriculum (do not re-port), the wishlist
status, and the demo22 structure to follow are in
`tasks/reference/superbible-ports-guide.md` (a historical copy; the maintained one is
`tasks/reference/python-port/translation-guide.md` in
`github.com/billsix/OpenGLSuperBibleV4Code`). **Confirm the slot before writing any
port** — pedagogical placement matters more than the port itself.

______________________________________________________________________

## How to apply

- When explaining or extending demos 01–18, *speak in terms of edges, paths, and
  inverses* — never "multiply matrices." When extending demo19+, the FF/shader matrix
  stack is the same idea, just executed on the GPU.
- When asked "why is this written this way?" the answer is almost always "to avoid
  introducing matrices before the student understands what the transformation is doing."
- The book chapters (`book/docs/chNN.rst`) are the authoritative source for terminology
  — use *Cayley graph*, *space*, *modelspace→NDC*, *invertible function*, not
  linear-algebra vocabulary.
- Reference the visualizations in `src/programming3dcomputergraphics/mvpvisualization/`
  (`coordinatesystems.py`, `pushmatrix.py`, `modelviewperspectiveprojection.py`,
  `rasterize.py`) when the user wants to *show* the graph traversal interactively —
  pedagogical aids, not demos; part of the installed package, run by path.
- Match the demo-era style (procedural, globals, inline comments explaining the *why*),
  not idiomatic modern Python. When porting from external sources, port *into* his style
  rather than preserving the source's structure.
- **Passing a vector to immediate-mode GL: unpack it** — `GL.glVertex3f(*v)`, not
  per-coordinate. gacalc's `Vector` iterates its coordinates in `(e_1, e_2[, e_3])`
  order with the right arity; the contract is guarded by
  `tests/test_gl_vector_unpacking.py`.

______________________________________________________________________

## Dev environment

Bill's host is Fedora 43 (glibc 2.42). System SDL2 is the SDL2-compat shim on SDL3 —
breaks SDL2-audio apps. I can build/package locally, but Bill verifies anything
requiring a display, FUSE, or audio. **Never edit the vendored
`entrypoint/dotfiles/.emacs.d/elpa/` tree** — it is committed on purpose (refreshed only
via `make update-emacs-packages`).

**`make image` builds the FULL image by default (host or nested);
`make image MINIMAL_IMAGE=1` builds a lean export/airgap/CI image** (~4.35 GB vs the
full ~6.61 GB). The optional-feature flags carry
`?= $(if $(filter 1,$(MINIMAL_IMAGE)),0,1)`, so `MINIMAL_IMAGE=1` drops `BUILD_DOCS`
(TeX + Sphinx), `USE_EMACS`, `USE_JUPYTER`, `USE_X_WINDOWS` (mesa/X client libs) and
`USE_EPIX`; `make test` (pytest) still runs green on the lean image since glfw/pyopengl
live in the base group. Add any one back with its flag
(`make image MINIMAL_IMAGE=1 BUILD_DOCS=1`). `MINIMAL_IMAGE` is build CONTENT and is
independent of `NESTED_PODMAN` (run capability, used only by `PODMAN_RUN_FLAGS`); the
sandbox does NOT export it, so a plain nested `make image` still builds the full image.
Convention: runClaudeInContainer `tasks/reference/minimal-nested-images.md`.

______________________________________________________________________

## Keeping the Dockerfile, Makefile, and dependencies in sync

Dependencies live in three places that must agree — drift breaks image builds, so check
the others when you touch one:

1. **`requirements.txt`** (+ its generated lock, `constraints.txt`) — the single source
   of truth for Python deps (`pyproject.toml` is `dynamic`, so `pip install -e .` reads
   it; needs Python ≥ 3.13).
2. **`Dockerfile`** — installs the system packages via `entrypoint/0N-install-*.sh`
   (including the distro-only `python3-wxpython4`; the other `python3-*` there are
   shadowed by `/venv`, see below), then makes a `--system-site-packages` venv and
   `pip install --force-reinstall`s `requirements.txt` **minus wxpython**, constrained
   by `constraints.txt`; builds the SHA-pinned texExpToPng under `BUILD_DOCS`; bakes
   JupyterLab defaults under `USE_JUPYTER`.
3. **`Makefile` ↔ `Dockerfile` `ARG`s** — every `--build-arg X=$(X)` needs a matching
   `ARG X` (Makefile defaults `1`, Dockerfile `0`); an "one or more build args were not
   consumed" warning means the ARG is missing.
4. **ePiX (`USE_EPIX`/`EPIX_COMMIT`)** — the book's math figures (coordinate/space plots
   \+ transform-step frames) are generated by ePiX from `book/figures/epix/*.py` (the
   transform ones driving `mathutils`), rendered by `tools/render_epix_figures.py` in
   `entrypoint.sh`. It's a self-contained Dockerfile LATE layer (two
   `entrypoint/epix/*.sh` scripts) placed above `COPY . /programming3dcomputergraphics`,
   so a source edit never rebuilds it. **`EPIX_COMMIT` must match the pin in the sibling
   `geometricalgebra` repo** (both track `epix-mirror` master; bump together). Full
   toolchain: `tasks/reference/book-figures-and-images.md` §1.

The texExpToPng SHA-pin details (and the `--bg`/`--fg` +
`\documentclass[varwidth]{standalone}` requirements the book needs), the
JupyterLab-default mechanics, and the throwaway-container recipe for resolving dep drift
are in `tasks/reference/notable-subsystems.md` and
`tasks/reference/book-and-docs-pipeline.md`.

### Python dependencies — how they are pinned

(William Emerison Six <billsix@gmail.com>, 2026-11-12.)

- **Every Python package lives in `/venv`, and the venv copy wins.** The Dockerfile
  `pip install --force-reinstall`s `requirements.txt` (minus wxpython) into the
  `--system-site-packages` venv. `--force-reinstall` makes pip install its own copy even
  where a distro `python3-*` package is visible (and uninstall an older venv copy first,
  which `--ignore-installed` would not), so `/venv` gets its own copy of each, which
  shadows the distro one. That is deliberate: a console script must come from
  `/venv/bin`. A distro `/usr/bin/pytest`, `sphinx-build`, `jupyter` or `jupytext` runs
  as `#!/usr/bin/python3`, which cannot see `/venv`, so it cannot import `gacalc` or the
  editable `programming3dcomputergraphics` — bare `pytest` and the book's autodoc +
  executed notebooks then fail. (Verified 2026-11-12: with plain pip and distro-matching
  pins, the venv got no `pytest` script and `pytest` died on its first import;
  `python -m pytest` passed.) **wxpython is the one distro-only package**
  (`python3-wxpython4`; filtered out of the install).
- **`requirements.txt` pins every direct dependency exactly** — including the gates'
  tools (`ruff`, `ty`), which come from there, not dnf.
- **`constraints.txt` pins everything the image installs** — the direct deps,
  `entrypoint/image-requirements.in` (setuptools, wheel, and the nanobind the ePiX build
  uses) and every transitive dependency — as a `pip freeze` of a clean venv built with
  the image's own Python (`make update-pins`). The Dockerfile installs with
  `-c constraints.txt`, so two builds months apart get the same packages, and a
  transitive dep cannot drift (an unpinned venv `mpmath` once broke an import). **After
  changing `requirements.txt`, run `make update-pins`** (needs the network), then
  `make image` and the gates. Never hand-edit `constraints.txt`.
- **Never drop `--force-reinstall` to "reuse" the distro packages.** Without it pip
  counts them as installed, so `/venv/bin` gets none of their console scripts — the
  failure above, and nothing errors until a gate runs. pip, not uv, since 2026-12-01
  (github.com/billsix/runClaudeInContainer `tasks/reference/python-coding-standard.md`,
  "Pin direct dependencies"). Same layout as github.com/billsix/geometricalgebra
  (`constraints.txt` + `make update-pins`).
- **System (dnf) packages themselves are not version-pinned** — Fedora's repos keep only
  the current build, so a dnf pin breaks the build at the next update. The other pins:
  basedpyright (`entrypoint/basedpyright-requirements.txt`, installed by
  `entrypoint/04-install-emacs.sh`), the texExpToPng SHA, `GACALC_VERSION`, and
  `EPIX_COMMIT`.

______________________________________________________________________

## Code-the-Classics games

The ten game ports and their shared package `pgzero_gl` moved to
`github.com/billsix/CodeTheClassics` (2026-11-24). Their reference docs
(`tasks/reference/code-the-classics-tightening.md`,
`coordinate-spaces-in-code-the-classics.md`,
`pgzero-gl-design-for-a-personal-learning-library.md`,
`gacalc-transforms-in-the-renderer.md`, `point-type-decision.md`) stay here as
historical copies; the maintained copies are in that repository.

______________________________________________________________________

## Assignments (`assignments/`)

Student-facing exercises, runnable standalone, covered by `format.sh` (`T201` exempted —
their printed output is the point). **Three carry a deliberate hole**
(`assignment2-screenspace.py`, `assignment3-strafe.py`, `demo02/vec1.py`) — each
verified solvable, so **leave the holes alone**; and don't "fix" their vocabulary ad hoc
(the exercise design is Bill's call). Check one still renders with
`tools/verify_render.sh <script> [frames] [png] [hold-keys] [--allow-blank]` (needs
`make image` + an Xvfb `:99`; `--allow-blank` for `assignment2`, whose empty window is
correct until its hole is filled). Full inventory and the "no reference solutions /
where they live is undecided" note: `tasks/reference/architecture-overview.md` §7.

______________________________________________________________________

## The book includes code by MARKER, not by line number

Every `literalinclude` in `book/docs/` selects code by
`doc-region-begin`/`doc-region-end` markers rendered with `:lineno-match:` — so
**editing a source file NEVER "breaks" the book's line numbers** (Sphinx recomputes them
from the markers; do **not** report a line-number shift as an impact or regression). The
check before editing a source file is **"is this text inside a published region?"**,
never "did the line numbers move?". A refactor that moves code must move its markers.
Some listings are pulled DOCS-ONLY from gacalc's sdist. Full mechanism
(region-splitting, the gacalc sdist/`_gacalc_src` pipeline, `make check-regions`, how to
bump the shown gacalc version): `tasks/reference/book-and-docs-pipeline.md` §2–3.

______________________________________________________________________

## Coding standard (Python)

The Python coding standard is in two parts, **read both**: the portable rules are the
shared cross-project doc
**`runClaudeInContainer/tasks/reference/python-coding-standard.md`** (canonical:
github.com/billsix/runClaudeInContainer; mounted at
`~/.claude/reference/python-coding-standard.md`), and mvp's own rules, worked examples,
and file paths live in **`tasks/reference/python-coding-standard-mvp.md`** (line-length
80, the wx boundary, book-shorthand naming, the `m·x+b` keyword calls, GL/matrix
conventions, the gacalc vector dialect, behaviour-faithful ports, mvp's inner-function
precedents). A green `make format` means the mechanical (ruff) tier is done; spend
attention on the judgment calls there.

A separate **`make type-check`** gate runs `ty` plus
`tools/check_local_annotations.py --include-module` — an AST checker enforcing that
**every local AND module-level (global) variable across `src` and `tests` carries an
explicit annotation** (not just an inferred type). It exempts what can't carry an inline
annotation: tuple-unpack, `for`/`with`/`except`/comprehension/walrus targets, augmented
assignment, attribute/subscript targets, class-body assignments (Enum members / class
attrs), names declared `global`/`nonlocal` in a function, and
`TypeVar`/`ParamSpec`/`TypeVarTuple` definitions. The checker lives only in
`make type-check`, not `make format`. (`ty`'s scope: `src` and `tests`.)

The mvp invariants worth keeping in front of you:

- **`line-length = 80`** (not the shared default 88) — the book is built as a PDF, where
  wider lines wrap badly.
- **`m`/`b` are protected names** (`translate(b=…)`, `uniform_scale(m=…)` for
  `f(x) = m*x + b`) — call them by keyword in teaching code; don't rename to
  `offset`/`factor`.
- **Python naming wins over the book's function notation** — the book writes
  `\vec{t}(\Box; \vec{p}_1)`, `\vec{r}(\Box; \theta_1)`, `\vec{s}(\Box; m)` (input
  first, held constants after a semicolon, `\Box` for an input not named; from-to names
  such as `\vec{f}_{p_1}^{w}` stay names); the code spells out
  `translate`/`rotate`/`uniform_scale`, and each demo keeps its graph-to-code mapping
  comment above its imports. The notation follows github.com/billsix/geometricalgebra
  `tasks/reference/function-notation.md`; this book's choices are in
  `tasks/archive/2026/12/01/function-notation-semicolon-constants.md`.
- **GL/shader gotchas and the repo-wide GL conventions** (import order, GL constants
  aren't `int`, the `-1` uniform sentinel, row-major + `GL_TRUE` at upload, CCW winding,
  GL-resource registry, VAO-never-zero, shader resolution) live in
  `tasks/reference/gl-and-imgui-gotchas.md` (§7 for the conventions, §§1–6 for the
  failure modes).
- **`import glfw` before `import imgui_bundle` in every demo and framework file.**
  imgui_bundle bundles an X11-only `libglfw.so.3`; whichever GLFW loads first is the one
  pyglfw binds, and with the bundled one PyOpenGL (EGL under Wayland) cannot see the GLX
  context, so every ARB-aliased GL 4.2+ call (`glBindImageTexture`, `glMemoryBarrier`,
  `glTexStorage2D`, …) raises `NullFunctionError` on a host venv. `make shell` and
  `tools/render_probe.py` both mask it, so a green headless sweep is not evidence. A
  demo that imports imgui_bundle directly carries `import glfw  # noqa: F401` above it;
  mechanism and check command in `gl-and-imgui-gotchas.md` §1.
- **imgui controls go in the menubar's Controls menu, never a floating window; F11 (and
  View → Fullscreen) toggles fullscreen.** A menu body runs only while the menu is open,
  so it applies changes on the spot or stores them on `self`. Menubar conventions:
  `tasks/reference/gl-and-imgui-gotchas.md`. The **graphing-calculator** programs
  (`src/programming3dcomputergraphics/graphingcalculator/`) are short runners over
  `gacalc.gl.grapher2d.run` / `grapher3d.run`, which use gacalc's `cayley_gl` helpers
  (`menu_action`/`toggle_fullscreen`, the
  `begin_frame`/`clear_viewport`/`end_frame`/`shutdown` frame steps).

______________________________________________________________________

## Continuous integration

CI (`.github/workflows/`) is a **thin wrapper over the make/Dockerfile system**: every
workflow is `checkout` → `make <target>`, with all build/check/release logic in make
targets so it runs identically in CI and on a laptop (`CONTAINER_CMD` auto-detects
podman→docker; runners are ubuntu-latest, which ships Docker). If CI needs a step, add
it as a `make` target first (runnable locally), never as inline YAML.
**`make ci-local`** (local only, `tools/ci_local.py`, vendored from
github.com/billsix/runClaudeInContainer) runs every workflow's `make` lines with images
built without the layer cache and prints a PASS/FAIL line per job; run it before asking
to merge. `checks.yml` runs on every push + PR as two check-only jobs — `format`
(`make check-format`: runs the formatter in the disposable runner, then fails on a
`git diff`) and `type` (`make type-check`: ty + the local/module annotation checker).
Neither commits or reformats the repo. `release.yml` (on a `v*` tag) =
`make release-tarball` + `make image-push` (source + the three book forms → a GitHub
Release; image → ghcr.io) — cut a release with `make release` (tags `v$(VERSION)` from
pyproject; push it to trigger). The pushed image **bakes the source** so it's
pullable-and-runnable standalone while `make shell` overrides it via the live mount
(`tasks/reference/container-source-and-mounts.md`). Rationale/roadmap:
`tasks/archive/2026/10/22/github-actions-format-ci.md`,
`tasks/github-actions-release-ci.md`.

**A build tool a pinned Python dependency needs belongs in
`entrypoint/01-install-base.sh`, not in a flag-gated group.** The lean CI image
(`BUILD_DOCS=0`) has no other source of a compiler: `PyOpenGL-accelerate` builds from
source on Fedora's Python, so `gcc` and `python3-devel` are in the base list (a gate
failed on a missing `gcc` for every push from 2026-11-24 until then). A run that only
fails on a clean runner is reproduced with CI's exact command nested
(`make check-format BUILD_DOCS=0 USE_EMACS=0 USE_JUPYTER=0 USE_X_WINDOWS=0`); GitHub's
job logs need a login, but
`https://api.github.com/repos/billsix/Programming3DComputerGraphics/actions/runs` and
its `/jobs` answer anonymously. Record:
`tasks/archive/2026/11/25/fix-ci-lean-image-missing-gcc.md`.

## Tasks

Active work lives in `tasks/` (one file per task — authoritative; the session-start scan
surfaces it); durable knowledge in `tasks/reference/`; completed tasks are archived
under `tasks/archive/<YYYY>/<MM>/<DD>/`. There is no `plans/` directory or session
HANDOFF files. The SuperBible port itself is complete; its remaining UX work is tracked
by the umbrella `tasks/ports-ux-pass.md` (read first). The gacalc version-bump history
and other design rationale live in `tasks/reference/design-decisions.md`.
