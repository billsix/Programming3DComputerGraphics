#!/usr/bin/env python
# Copyright (c) 2026 William Emerison Six
# ruff: noqa: T201 -- a command-line report: printing is its output
"""Search for perspective-demo cameras from which two objects overlap.

Counts, at the default 20 by 10 framebuffer, the fragments each object covers
and shares, for many camera positions and angles.  A camera qualifies when all
three objects are beyond the near plane, so that none is skipped, and each has
fragments of its own as well as the shared ones.  The frame may cut one off.

Usage: ``search_cameras.py``, or ``search_cameras.py fine X`` for smaller
steps at one camera x (under a minute; needs only numpy).
"""

import itertools
import math
import sys

import numpy as np

WIDTH: int = 20
HEIGHT: int = 10
FIELD_OF_VIEW: float = 45.0
NEAR_Z: float = -2.0
FAR_Z: float = -50.0


def rotation(axis: str, degrees: float) -> np.ndarray:
    """A 3 by 3 rotation about a coordinate axis."""
    c: float = math.cos(math.radians(degrees))
    s: float = math.sin(math.radians(degrees))
    match axis:
        case "x":
            return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        case "y":
            return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        case "z":
            return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        case _:
            raise ValueError(axis)


PADDLE: np.ndarray = np.array(
    [[-1.0, -3.0, 0.0], [1.0, -3.0, 0.0], [1.0, 3.0, 0.0], [-1.0, 3.0, 0.0]]
)
IN_PADDLE1: np.ndarray = (
    (PADDLE / (2.0, 6.0, 1.0)) @ rotation("z", 90.0).T + (1.5, 0.0, 0.0)
) @ rotation("z", 30.0).T + (0.0, 0.0, -5.0)
WORLD: dict[str, np.ndarray] = {
    "paddle1": PADDLE @ rotation("z", 45.0).T + (-9.0, 1.0, 0.0),
    "square": IN_PADDLE1 @ rotation("z", 45.0).T + (-9.0, 1.0, 0.0),
    "paddle2": PADDLE @ rotation("z", -20.0).T + (9.0, 0.5, 0.0),
}
centers: np.ndarray = np.stack(
    np.meshgrid(
        (np.arange(WIDTH) + 0.5) / WIDTH * 2.0 - 1.0,
        (np.arange(HEIGHT) + 0.5) / HEIGHT * 2.0 - 1.0,
    ),
    axis=-1,
)


def covered(quad: np.ndarray) -> np.ndarray:
    """Which fragments a convex quad covers, by the sign of each wedge."""
    edges: np.ndarray = np.roll(quad, -1, axis=0) - quad
    to: np.ndarray = centers[:, :, None, :] - quad
    signs: np.ndarray = edges[:, 0] * to[..., 1] - edges[:, 1] * to[..., 0]
    return (signs >= 0.0).all(axis=-1) | (signs <= 0.0).all(axis=-1)


def main() -> None:
    top: float = -NEAR_Z * math.tan(math.radians(FIELD_OF_VIEW) / 2.0)
    results: list[tuple[float, str]] = []
    # "fine" takes smaller steps around the cameras the wide search liked
    fine: bool = len(sys.argv) > 1 and sys.argv[1] == "fine"
    for x, y, z, turn_y, turn_x in itertools.product(
        [float(sys.argv[2])] if fine else np.arange(-14.0, 14.1, 1.0),
        np.arange(1.0, 5.1, 0.5) if fine else (-1.0, 0.0, 1.0, 2.0, 3.0, 4.0),
        np.arange(3.0, 9.1, 0.5) if fine else np.arange(3.0, 19.1, 1.0),
        range(-70, -29, 5) if fine else range(-75, 76, 5),
        (-20, -15, -10, -5, 0, 5) if fine else (-20, -10, 0, 10),
    ):
        turn: np.ndarray = rotation("y", turn_y) @ rotation("x", turn_x)
        cover: dict[str, np.ndarray] = {}
        limit: float = 0.0  # the largest NDC coordinate
        for name, world in WORLD.items():
            view: np.ndarray = (world - (x, y, z)) @ turn
            if (view[:, 2] > NEAR_Z).any() or (view[:, 2] < FAR_Z).any():
                break
            ndc: np.ndarray = (
                view[:, :2] * (NEAR_Z / view[:, 2:]) / (top * 2.0, top)
            )
            limit = max(limit, float(np.abs(ndc).max()))
            cover[name] = covered(ndc)
        if len(cover) < 3:
            continue
        count: dict[str, int] = {n: int(c.sum()) for n, c in cover.items()}
        shared: dict[str, int] = {
            f"{a}+{b}": int((cover[a] & cover[b]).sum())
            for a, b in itertools.combinations(WORLD, 2)
        }
        overlap: int = sum(shared.values())
        alone: int = min(
            int(
                (
                    cover[n]
                    & ~np.logical_or.reduce(
                        [c for other, c in cover.items() if other != n]
                    )
                ).sum()
            )
            for n in cover
        )
        if overlap and alone:
            results.append(
                (
                    min(overlap, 8)
                    + 2 * min(alone, 4)
                    - 2.0 * max(0.0, limit - 1.0),
                    f"at ({x:.1f}, {y:.1f}, {z:.1f}) y {turn_y} x {turn_x}: "
                    f"{count} shared {shared} "
                    f"least alone {alone}, reach {limit:.2f}",
                )
            )
    results.sort(reverse=True)
    print(len(results), "cameras see everything and have an overlap")
    for score, text in results[:12]:
        print(f"{score:.2f}", text)


if __name__ == "__main__":
    main()
