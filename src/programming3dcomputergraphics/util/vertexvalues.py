# Copyright (c) 2026 William Emerison Six
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
"""The coordinates of an object's corners, in every space they are taken to.

An object starts in its own space, is placed through its ancestors' spaces up
to world space, and is then taken through the demo's stages: camera space, NDC
and perhaps the framebuffer.  ``corner_values`` gives a corner's coordinates in
each of those that the scene has reached, and where the corner is drawn.
"""

import dataclasses
import math
from collections.abc import Callable, Sequence
from typing import Any

from gacalc.cayley import cayleygraph, cayleyscene
from gacalc.g3 import Vector

# The row for a corner that is part way from one space to the next.
NOW: str = "now"


@dataclasses.dataclass(frozen=True)
class Stage:
    """One space after world space, and how to get there from the one before.

    Attributes:
        space: the space's name.
        placement: gives, for a time, the function that takes a position in
            the space before to where it is drawn at that time; the function
            returns None for a position that cannot be taken there.
        progress: how much of the stage is done at a time, from 0 to 1.
    """

    space: str
    placement: Callable[[float], Callable[[Vector], Vector | None]]
    progress: Callable[[float], float]


@dataclasses.dataclass(frozen=True)
class CornerValues:
    """One corner's coordinates.

    Attributes:
        rows: the name of each space reached, and the coordinates there.
        drawn: where the corner is drawn.
    """

    rows: list[tuple[str, Vector]]
    drawn: Vector


def camera_stage(animation: cayleyscene.Animation[Any]) -> Stage:
    """The stage that takes world space to camera space.

    Args:
        animation: the scene, whose inverse steps are the stage.

    Returns:
        Stage: the stage.
    """

    def progress(time: float) -> float:
        # done: how much of each inverse step is done
        done: list[float] = [
            cayleyscene.interp(time, start, duration)
            for track in animation.timeline.inverse_tracks
            for _, start, duration in track.timed
        ]
        return sum(done) / len(done)

    return Stage(
        "camera",
        lambda time: animation.inverse_transform(time),
        progress,
    )


def ndc_stage(
    animation: cayleyscene.Animation[Any],
    placement: Callable[
        [Sequence[float]],
        Callable[[Vector], Vector | None],
    ],
) -> Stage:
    """The stage that takes camera space to NDC.

    Args:
        animation: the scene, whose projection steps are the stage.
        placement: gives, for how much of each projection step is done, the
            function that takes a camera-space position to where it is drawn.

    Returns:
        Stage: the stage.
    """

    def ratios(time: float) -> list[float]:
        return [ratio for _, ratio in animation.gpu_progress(time)]

    return Stage(
        "NDC",
        lambda time: placement(ratios(time)),
        lambda time: sum(ratios(time)) / len(ratios(time)),
    )


def spaces_to_root(
    animation: cayleyscene.Animation[Any], space: Any
) -> list[Any]:
    """An object's space and its ancestors, the scene's root last.

    Args:
        animation: the scene.
        space: the object's space.

    Returns:
        list[Any]: the spaces, from the object's own to the root.
    """
    parents: dict[Any, Any] = {
        frame.space: frame.parent for frame in animation.scene.coordinate_frames
    }
    return [space] + (
        spaces_to_root(animation, parents[space]) if space in parents else []
    )


def corner_values(
    animation: cayleyscene.Animation[Any],
    space: Any,
    corners: Sequence[Vector],
    stages: Sequence[Stage],
    time: float,
) -> list[CornerValues]:
    """A placed object's corners in every space reached by a time.

    Args:
        animation: the scene.
        space: the object's space.
        corners: the corners, in the object's space.
        stages: the stages after world space, in order.
        time: the time, when the object has been placed.

    Returns:
        list[CornerValues]: the coordinates of each corner, except those that
        a stage cannot place.

    Example:
        >>> from gacalc.transforms import translate, uniform_scale
        >>> scene: cayleyscene.Scene[str] = cayleyscene.Scene(
        ...     graph=cayleygraph.CayleyGraph(
        ...         [
        ...             cayleygraph.Edge(
        ...                 src="paddle",
        ...                 dst="world",
        ...                 steps=[("T", translate(b=Vector(5.0, 0.0, 0.0)))],
        ...             ),
        ...         ]
        ...     ),
        ...     root="world",
        ...     coordinate_frames=[
        ...         cayleyscene.CoordinateFrame(
        ...             space="paddle",
        ...             parent="world",
        ...         ),
        ...     ],
        ... )
        >>> halve: Stage = Stage(
        ...     "NDC",
        ...     lambda time: uniform_scale(m=0.5).at(time - 10.0),
        ...     lambda time: min(1.0, max(0.0, time - 10.0)),
        ... )

        Placed in the world, then part way to NDC, then there:

        >>> for time in (5.0, 10.5, 11.0):
        ...     [values] = corner_values(
        ...         cayleyscene.Animation(scene),
        ...         "paddle",
        ...         [Vector(1.0, 2.0, 0.0)],
        ...         [halve],
        ...         time,
        ...     )
        ...     print([(name, rounded(at)) for name, at in values.rows])
        [('paddle', (1.0, 2.0, 0.0)), ('world', (6.0, 2.0, 0.0))]
        [('paddle', (1.0, 2.0, 0.0)), ('world', (6.0, 2.0, 0.0)), \
('now', (4.5, 1.5, 0.0))]
        [('paddle', (1.0, 2.0, 0.0)), ('world', (6.0, 2.0, 0.0)), \
('NDC', (3.0, 1.0, 0.0))]
    """
    # to_ancestors: from the object's own space to each of its ancestors'
    to_ancestors: list[tuple[str, Callable[[Vector], Vector]]] = [
        (
            cayleygraph.node_label(ancestor),
            animation.scene.graph.path(space, ancestor).function(),
        )
        for ancestor in spaces_to_root(animation, space)[1:]
    ]
    # reached: the row's name, and the placement, of each stage begun
    reached: list[tuple[str, Callable[[Vector], Vector | None]]] = []
    for stage in stages:
        progress: float = stage.progress(time)
        if progress > 0.0:
            reached.append(
                (
                    stage.space if progress >= 1.0 else NOW,
                    stage.placement(time),
                )
            )
        if progress < 1.0:
            break

    def values(corner: Vector) -> CornerValues | None:
        rows: list[tuple[str, Vector]] = [
            (cayleygraph.node_label(space), corner),
            *((name, function(corner)) for name, function in to_ancestors),
        ]
        for name, place in reached:
            position: Vector | None = place(rows[-1][1])
            if position is None:
                return None
            rows.append((name, position))
        return CornerValues(rows, drawn=rows[-1][1])

    return [found for found in map(values, corners) if found is not None]


def rounded(position: Vector) -> tuple[float, float, float]:
    """A position's coordinates to two decimals, without a negative zero.

    Args:
        position: the position.

    Returns:
        tuple[float, float, float]: x, y and z.

    Example:
        >>> rounded(Vector(1.236, -0.001, 2.0))
        (1.24, 0.0, 2.0)
    """
    x: float
    y: float
    z: float
    # adding 0.0 turns -0.0 into 0.0
    x, y, z = (round(float(c), 2) + 0.0 for c in position)
    return x, y, z


def latex_table(rows: Sequence[tuple[str, Vector]], dimensions: int = 3) -> str:
    r"""A corner's coordinates as LaTeX, with a line for each space.

    Args:
        rows: the name of each space, and the coordinates there.
        dimensions: how many of the coordinates to show.

    Returns:
        str: LaTeX for math mode.

    Example:
        >>> print(latex_table([("square_base", Vector(1.0, -0.5, 0.0))], 2))
        \begin{array}{@{}r@{\;\;}l@{}}\text{square\_base}&(1.00,\,-0.50)\end{array}
    """
    return (
        r"\begin{array}{@{}r@{\;\;}l@{}}"
        + r"\\".join(
            rf"\text{{{name.replace('_', r'\_')}}}&("
            + r",\,".join(f"{c:.2f}" for c in rounded(position)[:dimensions])
            + ")"
            for name, position in rows
        )
        + r"\end{array}"
    )


@dataclasses.dataclass(frozen=True)
class Box:
    """A rectangle on the screen, in pixels from the top left.

    Attributes:
        left: the x of its left side.
        top: the y of its top side.
        width: its width.
        height: its height.
    """

    left: float
    top: float
    width: float
    height: float

    def overlaps(self, other: "Box") -> bool:
        """Whether two rectangles share any area.

        Args:
            other: the other rectangle.

        Returns:
            bool: True if they do.

        Example:
            >>> box: Box = Box(0.0, 0.0, 10.0, 10.0)
            >>> box.overlaps(Box(9.0, 9.0, 5.0, 5.0))
            True
            >>> box.overlaps(Box(10.0, 0.0, 5.0, 5.0))
            False
        """
        return (
            self.left < other.left + other.width
            and other.left < self.left + self.width
            and self.top < other.top + other.height
            and other.top < self.top + self.height
        )

    def nearest(self, x: float, y: float) -> tuple[float, float]:
        """The point of the rectangle nearest to a point.

        Args:
            x: the point's x.
            y: the point's y.

        Returns:
            tuple[float, float]: the nearest point's x and y.

        Example:
            >>> Box(0.0, 0.0, 10.0, 10.0).nearest(20.0, 5.0)
            (10.0, 5.0)
        """
        return (
            min(max(x, self.left), self.left + self.width),
            min(max(y, self.top), self.top + self.height),
        )


def label_box(
    corner: tuple[float, float],
    center: tuple[float, float],
    size: tuple[float, float],
    placed: Sequence[Box],
    screen: Box,
) -> Box:
    """Where to put a corner's label: outside its object, over no other label.

    The label goes on the far side of the corner from the object's center.  If
    another label is there, nearby places are tried, nearest first.

    Args:
        corner: the corner on the screen.
        center: the middle of its object on the screen.
        size: the label's width and height.
        placed: the labels already placed.
        screen: the area that labels may use.

    Returns:
        Box: the label's place; the first choice if every place tried is taken.

    Example:
        >>> screen: Box = Box(0.0, 0.0, 800.0, 600.0)
        >>> first: Box = label_box(
        ...     (400.0, 300.0), (300.0, 300.0), (100.0, 40.0), [], screen
        ... )
        >>> first
        Box(left=416.0, top=280.0, width=100.0, height=40.0)

        A second label for the same corner goes next to it:

        >>> second: Box = label_box(
        ...     (400.0, 300.0), (300.0, 300.0), (100.0, 40.0), [first], screen
        ... )
        >>> second.overlaps(first)
        False
    """
    width: float
    height: float
    width, height = size
    # angle: from the center to the corner; up and to the right if they
    # are the same point
    angle: float = (
        math.atan2(corner[1] - center[1], corner[0] - center[0])
        if math.dist(corner, center) > 1e-3
        else -math.pi / 4.0
    )

    def box(distance: float, turn: float) -> Box:
        """The label with its near side about ``distance`` from the corner."""
        across: float = math.cos(angle + turn)
        down: float = math.sin(angle + turn)
        return Box(
            corner[0] + across * (distance + width / 2.0) - width / 2.0,
            corner[1] + down * (distance + height / 2.0) - height / 2.0,
            width,
            height,
        )

    def fits(candidate: Box) -> bool:
        return (
            candidate.left >= screen.left
            and candidate.top >= screen.top
            and candidate.left + width <= screen.left + screen.width
            and candidate.top + height <= screen.top + screen.height
            and not any(candidate.overlaps(other) for other in placed)
        )

    return next(
        (
            candidate
            for ring in range(24)
            for turn in (0.0, 0.4, -0.4, 0.8, -0.8, 1.2, -1.2)
            if fits(candidate := box(16.0 + 20.0 * ring, turn))
        ),
        box(16.0, 0.0),
    )
