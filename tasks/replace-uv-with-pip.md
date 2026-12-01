# Install the image's Python packages with pip, not uv

**Status:** in progress (go-ahead from William Emerison Six <billsix@gmail.com>, 2026-12-01)
**Priority:** 3
**Difficulty:** 2
**Part of:** github.com/billsix/runClaudeInContainer `tasks/replace-uv-with-pip-in-python-image-advice.md` (the decision and the new rule)

## BLUF

Replace every `uv` call in the image build and the entry scripts with pip, per the new rule in
runClaudeInContainer `tasks/reference/python-coding-standard.md` ("Pin direct dependencies"):
`pip install --ignore-installed -c constraints.txt` for packages, plain `pip install --no-deps
--no-index --no-build-isolation -e .` for the project itself, and `make update-pins` as a
`pip freeze` of a clean venv. Done means no `uv` in the build, the image builds, and `make
ci-local` passes.

## Context

- uv sites: `Dockerfile` (the venv layer and the baked editable install),
  `entrypoint/entrypoint.sh`, `entrypoint/loadpackages.sh`, `entrypoint/epix/install-epix.sh`, the
  `update-pins` recipe in `Makefile`, and `uv` in `entrypoint/01-install-base.sh`.
- Docs that name uv: `CLAUDE.md` ("Every Python package lives in `/venv`"),
  `tasks/reference/book-and-docs-pipeline.md`, `tasks/reference/container-source-and-mounts.md`.
- `constraints.txt` stays as it is; pip reads uv's output unchanged. The next `make update-pins`
  rewrites it in the new form.

## Plan

1. Switch every install, keeping the version pins.
2. Build the image, run `make ci-local`, and run `make update-pins` once to check the recipe (then
   restore the committed `constraints.txt`, so no version moves in this change).
