# `rotate_around_axis` in `matrix_stack` (done)

**Completed:** 2026-12-08, on branch `batch-2026-12-08` of
github.com/billsix/geometricalgebra.

## What was built

`rotate_around_axis(matrix_stack, axis, rads)` was added to gacalc's
`src/gacalc/gl/matrix_stack.py` (github.com/billsix/geometricalgebra). The module had
moved there from this repository's `matrix_stack.py` after the task was written, so the
function and its tests went to gacalc, with a `CHANGELOG.md` `[Unreleased]` entry. This
repository gets it at the next `GACALC_VERSION` bump; no demo here calls it yet.

It is the matrix-stack equivalent of `glRotatef(angle, x, y, z)` and SuperBible's
`m3dRotationMatrix44`, which `GLFrame::RotateLocal*`/`RotateWorld` ports need.

## Design

As the maintainer asked, it is built from rotations the student already knows rather
than from Rodrigues' formula:

```
R(v) = Rz(φ) * Ry(-ψ) * Rx(rads) * Ry(ψ) * Rz(-φ) * v
```

with φ = atan2(ay, ax) (rotating by -φ about Z puts the axis in the XZ plane) and ψ =
atan2(az, sqrt(ax^2 + ay^2)) (rotating by ψ about Y then lays it on +X). The function
calls `rotate_z`, `rotate_y`, `rotate_x`, `rotate_y`, `rotate_z` on the stack in that
order, since the stack post-multiplies. The docstring derives φ and ψ and names
Rodrigues' formula without deriving it. The axis needs no normalizing (atan2 uses only
its direction); a zero axis raises `ValueError`.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-08)

1. **Two alignment rotations, not three.** An early note asked for three; the standard
   alignment needs two (Z, then Y), and the maintainer accepted two.
2. **Sequential calls** to the existing axis rotations, not one precomputed 4x4: the
   readable composition is the point of the course, and speed is not a goal.
3. **The code goes to gacalc**, where `matrix_stack` lives now.

## Verification

`tests/test_matrix_stack_rotate_around_axis.py` in gacalc (21 tests): each basis axis
matches `rotate_x`/`rotate_y`/`rotate_z`; five generic axes match an independent
Rodrigues matrix; the axis is left fixed; `+θ` then `-θ` gives the identity; axis length
does not matter; the rotation post-multiplies an existing translation; a zero axis
raises. Run in the gacalc image with `make shell-exec`.

## Left out

- A mathutils-side `rotate_around_axis` returning `InvertibleFunction[Vector]`: no demo
  before demo19 needs an arbitrary axis.
