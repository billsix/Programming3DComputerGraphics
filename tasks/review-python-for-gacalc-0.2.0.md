# Look through the Python for what should change with gacalc 0.2.0

**Completed:** 2026-12-23, on branch `review-python-for-gacalc-0.2.0`

**Created:** 2026-12-23 (William Emerison Six <billsix@gmail.com>)

The pin moved to 0.2.0 earlier the same day
(`tasks/archive/2026/12/23/check-gacalc-g-from-real-returns-scalar.md`). This was a
second look, at every Python file that uses gacalc, for code that the changes make wrong
or that could now be written better. The changes are in
github.com/billsix/geometricalgebra `CHANGELOG.md`, "[0.2.0]".

**Nothing had to change.**

- **`G.from_real`:** it is needed where a sympy symbol multiplies a basis vector, so
  that an editor or type checker sees a `Vector` and not a sympy `Expr`. No code here
  makes a symbol; the sympy values are angles, such as `sympy.pi / 2`, passed to
  `rotate`.
- `to_matrix` now raises for a function that is not a map of vectors. The perspective
  test expects an error, and gets one; the other calls are on affine maps.
- `V = TypeVar(bound=MultiVectorBase)` and `cosine` in `mathutils.py` are right as they
  are.
- Not used here: `Odd_3`, `symbolic_multivector`, the grade projections, and the
  comparisons that now use a tolerance.
- `matrix_stack.rotate_around_axis` is new. The demos on the matrix stack turn about the
  x, y and z axes only.
- The titles that `plot2d.py` takes from `_repr_latex_` are for rotations, translations
  and their compositions, whose labels keep their notation.

**Checked:** `pytest` in the project's container with gacalc 0.2.0: 55 passed. CI runs
only the format and type checks, and the first record did not have this result. Not
checked: the demos on a real display.
