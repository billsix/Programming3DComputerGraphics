# Put the perspective demo's camera back at ground level, with the square partly behind paddle1

**Status:** done 2026-12-25; archived on the maintainer's go-ahead

**Created:** 2026-12-25 (William Emerison Six <billsix@gmail.com>)

## The request

*"I want the camera to be at the base level of where it used to be, like you're walking
around on the ground, and looking side to side and up and down. I want you to find
again, a place where the blue square is partially behind the purple paddle. the yellow
paddle doesn't matter for my purposes."* (2026-12-25). It replaced the camera chosen in
`tasks/archive/2026/12/24/camera-default-with-overlap.md`, which was 3.5 units up and
looked down.

## Result

`modelviewperspectiveprojection.py` starts from (-4, 0, 7), turned 50 degrees about y
and 10 about x. paddle1's `R_z` went from 45 to 75, and the square's `R_Z` around it
from 30 to 285. At 20x10 paddle1 covers 26 fragments and the square 4: (17, 3) and (17,
4\) are hidden behind paddle1, and two are visible.

## Decisions (the maintainer, 2026-12-25)

1. **This camera and these angles**, over (-5, 0, 7.5) with less turning, where paddle1
   nearly touched the edge of the frame, and over (-7, 0, 7.5) with no object turned,
   where only one pixel was hidden. From the old position itself, (-1.5, 0, 8.5), the
   square is about one pixel, so it is never partly hidden.
2. **Only this demo changed.** The other mvp demos keep the angles 45 and 30.
3. **paddle2 may be skipped.** Part of it is behind this camera, so there are 800 tests
   in place of 1200.
4. **Where things outside the frustum end up does not matter.** paddle2 is drawn
   flipped, outside the NDC cube, from "Squash X" on, and was left that way.

## What else changed

- `book/docs/ch10.rst` says "rotate up" again, as the camera tilts up.
- `tools/probe_fragment_tests.py` leaves out the objects that the demo skips, takes the
  number of tests from the demo, and allows for the lines of text that skipped triangles
  add above the image it clicks on.
- The reference docs said that `test_cayley_scene.py` was in this repository and had to
  change with this demo. It is in github.com/billsix/geometricalgebra and holds its own
  copy of the scene.

## Checks

`tools/probe_fragment_tests.sh` printed `ALL PASS`; the format, type, annotation,
doc-region and pytest checks passed.
