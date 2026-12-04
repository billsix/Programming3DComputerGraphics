# Check this project against gacalc's `G.from_real` returning a `Scalar`

**Status:** blocked

**Blocked on:** a gacalc release with the change of github.com/billsix/geometricalgebra
`tasks/scalar-to-from-real-in-generated-code.md` (each generated `G.from_real` returns
that module's `Scalar`; breaking).

**Recheck:**
`curl -s https://pypi.org/pypi/gacalc/json | python3 -c "import json,sys; print(json.load(sys.stdin)['info']['version'])"`
prints a version newer than the `gacalc==` pin in `constraints.txt` whose CHANGELOG
lists the change.

**Priority:** 7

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
