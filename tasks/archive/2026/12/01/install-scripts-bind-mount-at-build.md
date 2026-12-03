# Bind-mount the build-only scripts into the `RUN` that uses them

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`)

**Created:** 2026-11-26

**Source:** github.com/billsix/runClaudeInContainer
`tasks/reference/build-time-bind-mounts-for-install-scripts.md` (the research and its
measurements)

## What was done

Every candidate in the `Dockerfile` was converted: the seven install scripts
(`entrypoint/01-install-base.sh`, `02-install-docs.sh`, `03-install-xwindows.sh`,
`04-install-emacs.sh`, `05-install-jupyter.sh`, `06-install-spyder.sh`, and the ePiX
pair `entrypoint/epix/install-epix-deps.sh`, `install-epix.sh`) are mounted with
`RUN --mount=type=bind,source=…,target=/usr/local/bin/…` on the one `RUN` that runs
each, instead of `COPY`ed; and `requirements.txt` and `constraints.txt` are mounted on
the venv `RUN`, which no longer has to `rm` them. Nothing in the finished image needed
any of them: no Makefile target, script or workflow reads them at run time (the Makefile
mounts the runtime scripts it uses itself). runClaudeInContainer's
`tools/convert_install_copy_to_bind_mount.py` converted the scripts directly under
`entrypoint/`; it does not handle a subdirectory, so the `entrypoint/epix/` sources were
corrected by hand, as were the two manifests. The header comment about layer order and
the comment above the venv layer now describe mounts (a mounted file's content still
keys its layer's cache, per the research). There is no `.dockerignore` re-include to
drop.

Check: `make image` rebuilt every layer (the first `RUN` changed), nested; then
`make type-check` clean, `make test` 55 passed, the book built. The same rebuild carried
the ePiX bump of `tasks/archive/2026/12/01/bump-epix-mirror-to-newest.md`, committed
separately. GitHub Actions' `checks.yml` builds the lean image with Docker; its first
run after this change is the maintainer's to look at
(`https://api.github.com/repos/billsix/Programming3DComputerGraphics/actions/runs`).
