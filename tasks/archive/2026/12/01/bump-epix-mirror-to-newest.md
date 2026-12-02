# Bump `EPIX_COMMIT` to the newest epix-mirror, the same commit geometricalgebra pins

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`)

**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "make a task in
geometricalgebra and Programming3DComputerGraphics to update to newest epix-mirror")

## What was done

`ARG EPIX_COMMIT` moved from `ebf3ca6` (2026-10-06) to
`fd02850e3f398c4888e010037965616442d915df` (epix-mirror `master`, 2026-11-30, 127
commits later), the commit github.com/billsix/geometricalgebra moved to the same night
(its `tasks/archive/2026/12/01/bump-epix-mirror-to-newest.md`), so `CLAUDE.md`'s rule
that the two pins match holds again. `entrypoint/epix/install-epix.sh` installs the
`epix` package with `--config-settings editable_mode=compat`, as geometricalgebra's
does, so ty and pyright can follow it to its `py.typed` and `_epix.pyi`.

What the commits changed that this book could see: `epix.figure()` resets global state
per figure (`275adef`; each figure here renders in its own process anyway), arrowheads
end on their points (`8fe7ff3`), an optional opaque background (`797b944`; this book's
PNGs are already flattened), shipped type information, 20 libepix bug fixes,
`RenderError`, and new bindings. `h_axis`/`v_axis` lost the `n=10` default and
`plot`/`envelope` need `n`; no figure here calls them.

**Check:** the 35 figures in `book/docs/_static/epix/`, saved from the morning's
`make docs` on the old pin, were compared with a `make docs` on the new image: all 35
pixel-identical. The arrowhead fix changed none, since the figures make only one arrow
call. The image was confirmed to hold the new commit (`epix.RenderError` exists; the
`.pth` is the compat kind). `make type-check` clean, `make test` 55 passed, the book
built with no error. The image rebuild was shared with
`tasks/archive/2026/12/01/install-scripts-bind-mount-at-build.md`; the two changes are
separate commits. `tasks/reference/book-figures-and-images.md` §1 records the pin.
