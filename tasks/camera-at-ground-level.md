# Put the perspective demo's camera back at ground level, with the square partly behind paddle1

**Status:** approved, not started; question 1 below blocks step 3 only

**Priority:** 3

**Difficulty:** 3

**Created:** 2026-12-25 (William Emerison Six <billsix@gmail.com>)

## BLUF

The perspective demo starts from a camera 3.5 units up, off to the side and looking
down. The maintainer wants it at ground level, near where it used to be. Done = the demo
starts from the camera and the two object angles below, the blue square is partly behind
the purple paddle in the framebuffer, and `tools/probe_fragment_tests.sh` prints
`ALL PASS`.

## Context

**The request** (the maintainer, 2026-12-25): *"I want the camera to be at the base
level of where it used to be, like you're walking around on the ground, and looking side
to side and up and down. I want you to find again, a place where the blue square is
partially behind the purple paddle. the yellow paddle doesn't matter for my purposes.
The best way to find a good spot, is to place the camera in a place, and you can rotate
the blue square and/or the purple paddle until you get a few overlaps."*

**The demo** is
`src/programming3dcomputergraphics/mvpvisualization/modelviewperspectiveprojection.py`.
It places paddle1 (purple), the square (blue, a child of paddle1) and paddle2 (yellow),
takes them to camera space and NDC, and then tests each pixel of a 20x10 framebuffer
against each triangle, with a depth test. The depth test needs a pixel that two objects
cover. The square is behind paddle1 and is drawn after it, so with the depth test off it
wrongly paints over the paddle.

**How the camera got where it is.** Before 2026-12-24 it was at (-1.5, 0, 8.5), turned
25 degrees about y and 15 about x, and nothing overlapped. `afb9fddb` moved it to (-14,
3.5, 5.5), turned -60 and -20, to get an overlap without turning any object
(`tasks/archive/2026/12/24/camera-default-with-overlap.md`). This task replaces that
choice.

## Decisions (the maintainer, 2026-12-25)

1. **The camera and the angles** are these. In the source each angle is in
   `math.radians(...)`.

   |  | now | new |
   | -- | -- | -- |
   | `CAMERA_POSITION` | (-14, 3.5, 5.5) | (-4, 0, 7) |
   | `CAMERA_ROT_Y` | -60 | 50 |
   | `CAMERA_ROT_X` | -20 | 10 |
   | paddle1, `R_z` | 45 | 75 |
   | square, `R_Z` (around paddle1) | 30 | 285 |

   At 20x10 paddle1 then covers 26 fragments and the square 4. Two of those, (17, 3) and
   (17, 4), are behind paddle1, and two are visible. The demo's own tests gave these
   counts in a scratch copy.

2. **Only this demo changes.** The other mvp demos share the angles 45 and 30, and keep
   them.

3. **paddle2 may be skipped.** Part of it is behind this camera, so its two triangles
   are not tested: 800 tests in place of 1200, and the framebuffer window says why.

## Tried and not chosen

- **The old position itself, (-1.5, 0, 8.5):** the square is about one pixel there at
  20x10. Turning paddle1 and the square in 5 degree steps never put it partly behind the
  paddle.
- **Camera (-5, 0, 7.5), turned 45 and 10, paddle1 at 60, square at 300:** also 2 hidden
  and 2 visible, but paddle1 nearly touches the edge of the frame.
- **Camera (-7, 0, 7.5), turned 30 and 5, no object turned:** one hidden and one
  visible.

## Open questions

1. **What should happen to paddle2 from the squash steps on?** The shader divides by a z
   that is behind the camera for some of its corners, so from "Squash X" the demo draws
   it flipped, floating outside the NDC cube. (Its corner labels are already left out.)
   Found after the maintainer accepted decision 3, so they have not ruled on it. (a)
   Stop drawing it from the squash steps on, as its triangles are skipped; the agent
   recommends this. (b) Leave it as it is.

## Steps

Work on a branch, unsigned commits.

1. **The demo:** the five values in decision 1. The comment above `CAMERA_POSITION`
   stays true. Check that `R_z` is changed under paddle1, not paddle2.
2. **The book:** `book/docs/ch10.rst`, "For the attentive reader", says that the camera
   and its inverse "rotate down", twice. The camera tilts up again, so both become
   "rotate up", as before `afb9fddb`.
3. **paddle2**, by the answer to question 1.
4. **The probe**, `tools/probe_fragment_tests.py`. With the new values it stops at its
   first comparison with `ValueError: z = 4.236... is not in front of the camera`,
   because it projects paddle2 too.
   - `silhouettes` and the comparison with OpenGL have to leave out the objects whose
     triangles are in `g["raster"].skipped`, in both of the drawings that they compare.
   - 1200 is written in three places in `script`, and once in the bounding-box check.
     Use the number of tests that the demo made.
   - "the square is hidden behind the paddle" wants at least 3 hidden depth tests; there
     are 2 hidden pixels now.
   - The later setups set only `px` and the angles, so they inherit the new y and z.
     Check that each still sees paddle1 and the square.
5. **The reference docs:** `tasks/reference/tests-and-gates.md` says that
   `tests/test_cayley_scene.py` copies this demo's numbers and must change with them.
   That file is no longer in this repository, so correct the item.

## Checks

- `Xvfb :99 -screen 0 1920x1080x24 &`, then
  `mkdir -p /tmp/probe && tools/probe_fragment_tests.sh /tmp/probe`: `ALL PASS`.
- Pictures from the demo:
  `git show 57666dae^:tasks/adhoc/camera-default-with-overlap/render_camera.py` saves
  the scene at four steps and prints the fragments. It turns the labels off, so also
  step through 14 to 24 with them on; that worked in the scratch copy.
- `make test`, and `make ci-local` before asking for the merge.
- Then the maintainer looks at it on a real display: the camera on the ground, and the
  square partly behind the paddle at step 22, with the depth test on and off.
