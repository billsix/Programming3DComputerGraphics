# Bump `EPIX_COMMIT` to the newest epix-mirror, the same commit geometricalgebra pins

**Status:** ready — go-ahead given (William Emerison Six <billsix@gmail.com>, 2026-12-01: "your recommendation to all"), after geometricalgebra's bump; not started
**Priority:** 5
**Difficulty:** 4
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "make a task in geometricalgebra and
Programming3DComputerGraphics to update to newest epix-mirror")

## BLUF

The Dockerfile pins github.com/billsix/epix-mirror at `ebf3ca6` (2026-10-06), 127 commits behind master, `fd02850`
(2026-11-30, `fd02850e3f398c4888e010037965616442d915df`). `CLAUDE.md` says this pin must match github.com/billsix/geometricalgebra's, which is
`5f7a8c2` today and is being bumped to the newest master by its own `tasks/bump-epix-mirror-to-newest.md`. Done =
`EPIX_COMMIT` here equals geometricalgebra's new pin, the image rebuilt, the book's ePiX figures rendered and the changes
in them looked at and explained, and the gates green.

## Context

- The pin: `Dockerfile`, `ARG EPIX_COMMIT`, used by `entrypoint/epix/install-epix.sh` (adapted from geometricalgebra's
  `entrypoint/install-epix.sh`). Figures: `book/figures/epix/*.py`, rendered by `tools/render_epix_figures.py` (one
  process per figure, `runpy`, PNG flattened onto `#f2f2f2` with ImageMagick). Toolchain:
  `tasks/reference/book-figures-and-images.md` §1.
- **What the first 55 commits change that this book can see**, `ebf3ca6` to `16033e4` (merges, read from the local
  epix-mirror checkout, 2026-12-01):

  | Merge | Change | Effect here |
  |---|---|---|
  | `275adef` resetGlobalState | `epix.figure()` resets ePiX's global state per figure | none expected: each figure renders in its own process |
  | `67bbf0e` fedora-45-upgrade | epix-mirror's own image | none |
  | `6116ed6` figure-fit-to-points | new `figure_around`, `fit_bounds` | none until a figure uses them |
  | `fcfca67` arrowheads-end-on-their-points (`8fe7ff3`) | an arrowhead's tip ends on its point (the stroked tip overshot by about 2.7 pen widths) | **every figure with an arrow changes slightly** |
  | `797b944` figure-background | optional opaque `epix.figure(background=…)` | none: the PNGs are already flattened |
  | `9a61ab1`, `33d0194`, `5f7a8c2` | epix-mirror's image pins; `py.typed` + a generated `_epix.pyi` | types for `epix`, if installed in compat mode (below) |
  | `65e87b0` naming-and-scope | helpers nested; behaviour unchanged by its harness | none |

- **Install mode.** geometricalgebra installs the package with `--config-settings editable_mode=compat`, so ty and
  pyright can follow a plain `.pth` to `epix`'s `py.typed` and `_epix.pyi`; this repo's `install-epix.sh` uses the default
  editable mode (an import hook they cannot read). Copying the flag brings the scripts back in line; it matters only if a
  type gate reads `book/figures/epix/` (today `ty` covers `src` and `tests`).
- **What the 72 commits from `16033e4` to `fd02850` change** (the two review follow-up merges, `092ec0a` and
  `fd02850`, read 2026-12-01 after the maintainer pulled epix-mirror):
  - **libepix bug fixes that can change a figure** (20 fixes, `d4d5405` adds a regression program for them): an
    arrow or plot with a count of zero draws nothing (`4654658`); a natural spline is natural at its right end
    (`a1fa7aa`); a log grid draws its top edge (`a4a0300`); axis labels lose a stray thousands separator after a minus
    sign (`259147b`) and cope with log ranges holding no integer (`3501e15`); `surface`'s `scenery::draw()` honours
    `cull()` (`935831a`); a hatch fill computes its scan lines once per pass (`32e05c3`); `path_data::data()` keeps
    the first point (`9be7a1a`); a size string without units is in points (`6a2dd0f`); and numeric fixes in `frac`,
    `Complex` (`SinhC`), `affine::invert`, `acsch`, `interval`, circle intersections.
  - **Ownership and leaks:** `unique_ptr` throughout, global state as function-local statics, a sanitizer gate with
    leak detection (`818fdd8`). Behaviour is meant to be unchanged.
  - **Python binding:** `RenderError`, so a failed render says why (`de8b660`); the binding checks fractal's seed and
    takes its defaults from C++ (`296a80d`); new bindings for log axes and grids, splines, and TikZ and PSTricks
    output (`9b624d4`). `h_axis`/`v_axis` lost the `n=10` default (now `h_axis(n, align=…)` or `h_axis(align=…)`),
    and `plot`/`envelope` with `t_min, t_max` now need `n`. Neither this repo nor geometricalgebra calls those
    (`git grep` over the figures, `epixscene` and notebooks, 2026-12-01).
  - **Build:** `cropping.cc`/`cropping.h` removed from the library (dead code, `7355105`). `-Werror` applies only
    inside epix-mirror's own image (`7dcae98`: `build_py.sh` adds it only when `EPIX_WERROR` is set), so a consumer's
    build only warns.
- The sandbox cannot reach the remotes; the maintainer pulled the local checkout on 2026-12-01, which is where
  `fd02850` was read. Use the commit geometricalgebra's task settles on.

## Plan

1. [ ] Wait for, or do first, geometricalgebra's bump; take its new `EPIX_COMMIT`.
2. [ ] Keep the current figures as the oracle: `book/docs/_static/epix/` from a `make docs` on the old image, copied to a
   scratch folder.
3. [ ] Set `ARG EPIX_COMMIT`; add `--config-settings editable_mode=compat` to `entrypoint/epix/install-epix.sh`'s
   `uv pip install -e` line, as geometricalgebra has it; `make image` (nested).
4. [ ] `make docs`; diff each PNG against the oracle. Arrow figures are expected to change (arrowheads end on their points),
   and so is any figure using something a libepix bug fix touched (a spline, a log grid or axis, a hatch fill); anything
   else is looked at and explained here. Look at every changed one, and report one that looks wrong rather than accept it.
5. [ ] `make test`, `make type-check`, `make check-format`. Update `tasks/reference/book-figures-and-images.md` §1 with the
   new pin and date.

## Open questions

None.
