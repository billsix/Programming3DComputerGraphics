# Check this project against gacalc's `G.from_real` returning a `Scalar`

**Status:** in progress on branch `bump-gacalc-0.2.0`. Unblocked 2026-12-23: gacalc
0.2.0 was published on PyPI on 2026-12-22, and its CHANGELOG lists the change.

**Priority:** 2

**Difficulty:** 2

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

## BLUF

gacalc will make `g2.G.from_real(x)` (and the same in every generated module) return a
`Scalar` rather than a general `G`, so that `G.from_real(s) * e_1` is typed `Vector`.
This project is gacalc's one downstream user. Done means the pin is bumped to the
release with the change and this project's gates pass, or each break is fixed or
reported.

## Context

- Expected result: no change. A `git grep` on 2026-12-04 found no `from_real` call and
  no use of the general class `G` in this repo's Python; it imports `Vector` and the
  basis constants from `gacalc.g2`/`gacalc.g3`, `translate`/`compose`/`inverse` from
  `gacalc.transforms`, `cross`, and `gacalc.gl`. It can only see the change through
  gacalc's own code, and the gacalc task keeps its internal `cls.from_real` calls
  (`one()`, the coercion helper, the versor builder) producing a `G`.
- Steps: `make update-pins` with the new gacalc, `make image`, then the gates CI runs
  (`make ci-local`: format, type-check, test), and the book build (`make docs`), whose
  figures run the transforms.
- The pins today: `gacalc==0.1.1` in `constraints.txt`, and `GACALC_VERSION` (the gacalc
  sdist the book pulls listings from; `tasks/reference/book-and-docs-pipeline.md` §2–3).
  Bump both.
