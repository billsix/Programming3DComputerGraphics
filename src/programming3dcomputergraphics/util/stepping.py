# Copyright (c) 2026 William Emerison Six
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.

"""An animation's timeline as discrete steps, each one fully applied.

A demo's clock runs through its steps continuously.  To show one step after
another with nothing in between, the clock is left alone and the time that is
*drawn* is snapped to the end of the step the clock is in (``shown_time``).
Pausing, restarting and jumping therefore work the same either way.
"""

import dataclasses
from collections.abc import Sequence
from typing import Any

from gacalc.cayley import cayleygraph, cayleyscene


@dataclasses.dataclass(frozen=True)
class Step:
    """One step of an animation.

    Attributes:
        label: what the step does.
        start: the time at which it starts.
        end: the time at which it is fully applied.
        continuous: whether it keeps its own clock while it is shown, because
            it already moves in steps of its own.
    """

    label: str
    start: float
    end: float
    continuous: bool = False


def timeline_steps(
    timeline: cayleyscene.Timeline[Any],
    offset: float = 0.0,
) -> list[Step]:
    """The steps of a Cayley-graph scene, in the order they are played.

    Args:
        timeline: the scene's timeline.
        offset: added to every time, for a scene that starts later than the
            demo's clock.

    Returns:
        list[Step]: the placement steps, then the inverse steps toward the
        camera, then the projection's.

    Example:
        >>> from gacalc.cayley import cayleygraph, cayleyscene
        >>> from gacalc.g3 import Vector
        >>> from gacalc.transforms import translate, uniform_scale
        >>> scene: cayleyscene.Scene[str] = cayleyscene.Scene(
        ...     graph=cayleygraph.CayleyGraph(
        ...         [
        ...             cayleygraph.Edge(
        ...                 src="paddle",
        ...                 dst="world",
        ...                 steps=[
        ...                     ("T", translate(b=Vector(1.0, 0.0, 0.0))),
        ...                     ("S", uniform_scale(m=2.0)),
        ...                 ],
        ...             ),
        ...         ]
        ...     ),
        ...     root="world",
        ...     coordinate_frames=[
        ...         cayleyscene.CoordinateFrame(
        ...             space="paddle",
        ...             parent="world",
        ...             dwell_before=2.0,
        ...         ),
        ...     ],
        ... )
        >>> timeline: cayleyscene.Timeline[str] = cayleyscene.Timeline(scene)
        >>> for step in timeline_steps(timeline, offset=10.0):
        ...     print(step.label, step.start, step.end)
        paddle: T 12.0 17.0
        paddle: S 17.0 22.0
    """
    return [
        *(
            Step(
                f"{cayleygraph.node_label(timed.space)}: {timed.label}",
                timed.start + offset,
                timed.start + timed.dur + offset,
            )
            for timed in timeline.steps
        ),
        *(
            Step(
                f"{track.group_title}: {step.label}"
                + ("" if track.forward else "^-1"),
                start + offset,
                start + duration + offset,
            )
            for track in timeline.inverse_tracks
            for step, start, duration in track.timed
        ),
        *(
            Step(
                f"{gpu.group_title}: {gpu.label}",
                gpu.start + offset,
                gpu.start + gpu.dur + offset,
            )
            for gpu in timeline.gpu_steps
        ),
    ]


def current_step(steps: Sequence[Step], clock: float) -> int:
    """The index of the last step that has started, or -1 before the first.

    Args:
        steps: the steps, in order.
        clock: the demo's clock.

    Returns:
        int: an index into ``steps``, or -1.

    Example:
        >>> steps: list[Step] = [Step("T", 2.0, 7.0), Step("R", 7.0, 12.0)]
        >>> [current_step(steps, clock) for clock in (0.0, 2.0, 6.9, 7.0, 99.0)]
        [-1, 0, 0, 1, 1]
    """
    return sum(step.start <= clock for step in steps) - 1


def shown_time(steps: Sequence[Step], clock: float) -> float:
    """The time to draw, so that the current step is fully applied.

    It is the step's end, or the middle of the pause that follows it, if there
    is one, so that the next step has not begun either.

    Args:
        steps: the steps, in order.
        clock: the demo's clock.

    Returns:
        float: the time to draw.

    Example:
        >>> steps: list[Step] = [
        ...     Step("T", 2.0, 7.0),
        ...     Step("R", 7.0, 12.0),
        ...     Step("test", 20.0, 30.0, continuous=True),
        ... ]

        The same picture for as long as the clock is in one step:

        >>> [shown_time(steps, clock) for clock in (2.0, 4.0, 6.9)]
        [7.0, 7.0, 7.0]

        A pause follows the second step.  The third keeps its own clock, and
        nothing has happened before the first:

        >>> [shown_time(steps, clock) for clock in (7.0, 23.5, 1.0)]
        [16.0, 23.5, 1.0]
    """
    index: int = current_step(steps, clock)
    if index < 0 or steps[index].continuous:
        return clock
    if index + 1 == len(steps):
        return steps[index].end
    return (steps[index].end + steps[index + 1].start) / 2.0


def moved_clock(steps: Sequence[Step], clock: float, count: int) -> float:
    """The clock after going forward, or back, by whole steps.

    Args:
        steps: the steps, in order.
        clock: the demo's clock.
        count: how many steps to go; negative goes back.

    Returns:
        float: the start of the step arrived at, or 0 for before the first.

    Example:
        >>> steps: list[Step] = [Step("T", 2.0, 7.0), Step("R", 7.0, 12.0)]
        >>> [moved_clock(steps, 3.0, count) for count in (-1, 1, 5)]
        [0.0, 7.0, 7.0]
    """
    index: int = min(len(steps) - 1, current_step(steps, clock) + count)
    return steps[index].start if index >= 0 else 0.0
