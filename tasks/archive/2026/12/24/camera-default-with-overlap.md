# Choose a default camera that makes two objects overlap

**Status:** done 2026-12-24; the maintainer ran it and said it looked fine

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

**Next:** `tasks/archive/2026/12/24/fragment-depth-test-visualization.md`

## The request

*"make a follow up task to determine a default position and orientation of the camera to
cause an overlap"* (2026-12-24). It revisited decision 2 of
`tasks/archive/2026/12/24/framebuffer-software-rasterizer-clockwise.md`, which had kept
the old camera for that task.

## Result

The perspective demo's camera starts at (-14, 3.5, 5.5), turned -60 degrees about y and
-20 about x. It was at (-1.5, 0, 8.5), turned 25 and 15. At the default 20x10:

| Camera | paddle1 | square | paddle2 | shared by paddle1 and the square |
| -- | -- | -- | -- | -- |
| before | 13 | 1 | 0 | 0 |
| now | 29 | 4 | 2 | 3 |

The square is behind paddle1 and is drawn after it, so without a depth test the square
is painted over the paddle in those 3 fragments, which is visibly wrong.

## Decisions (the agent's, accepted by the maintainer)

1. **This camera, over (-11, 3.5, 5.5) turned -35 and -20**, which shares 3 fragments
   too and turns less, but cuts paddle1 off at the frame and has paddle2 at its edge.
2. **The square and paddle1 overlap, not the two paddles.** The square is 1 unit wide,
   so few fragments are shared at 20x10; a larger framebuffer shares more.
3. **The values are written once** (`CAMERA_POSITION`, `CAMERA_ROT_Y`, `CAMERA_ROT_X`),
   not in both the edge and the controls.
4. **The other demos keep their cameras**; they have no fragment tests.
5. **`book/docs/ch10.rst`** said that the reader sees this camera "rotate up". It now
   tilts down, so the two places say "down".

## How it was found

`tasks/adhoc/camera-default-with-overlap/search_cameras.py` counted the fragments
covered and shared for a grid of positions and angles, then in smaller steps around the
best. `render_camera.py` beside it drew the two finalists in the demo itself, and its
counts, from the demo's own tests, agreed with the search's. Both were removed when this
was archived and are in the git history.
