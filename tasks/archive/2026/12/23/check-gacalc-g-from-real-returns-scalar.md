# Check this project against gacalc's `G.from_real` returning a `Scalar`

**Completed:** 2026-12-23, on branch `bump-gacalc-0.2.0`

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

gacalc 0.2.0, published on PyPI on 2026-12-22, makes `g2.G.from_real(x)` (and the same
in every generated module) return a `Scalar` rather than a general `G`. This project is
gacalc's one downstream user, so it had to be checked before the pin moved.

## What was done

- The gacalc pin went from 0.1.1 to 0.2.0 in `requirements.txt` and `constraints.txt`,
  and `GACALC_VERSION` in the `Dockerfile`, the source package the book takes its
  listings from. The two reference docs that name the version were updated.
- `from_real` broke nothing, as expected: this repository's Python does not call it.
- `src/programming3dcomputergraphics/graphingcalculator/grapher3d.py`: its ripple
  surface now takes and returns `Real`, not `float`. gacalc 0.2.0 types a surface
  function that way, because its grapher passes sympy symbols as well as numbers.

## Decision

Only gacalc moved. `make update-pins` also upgraded about 45 other packages, which would
have hidden the cause of any break, so those changes were put back.

## Checks

`make ci-local` passed (format and type), and `make docs` built the HTML, PDF and EPUB
books. The EPUB build prints "duplicated ToC entry" warnings, which concern the book's
headings and not gacalc.

Not checked: the 3D grapher on a real display. Run it once and use its Light menu and
the `T` key.
