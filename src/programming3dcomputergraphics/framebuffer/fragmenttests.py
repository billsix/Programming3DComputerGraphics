# Copyright (c) 2026 William Emerison Six
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.

"""Which fragments are inside a triangle, one recorded test at a time.

``softwarerendering`` fills a triangle; this module keeps the numbers behind
each decision, so a visualization can show them.  Nothing here calls OpenGL.

The tests are done in NDC, where the framebuffer covers -1 to 1 in x and in y
whatever its size in pixels.  Pixel ``(x, y)``, counted from the bottom left, is
tested at its center (see ``pixel_center``).
"""

import dataclasses
import math
from collections.abc import Sequence

from gacalc import g2, g3

from programming3dcomputergraphics.framebuffer.softwarerendering import (
    is_clockwise,
    is_counter_clockwise,
)


@dataclasses.dataclass(frozen=True)
class Projection:
    """A perspective frustum.

    Attributes:
        field_of_view: the vertical field of view, in degrees.
        aspect_ratio: the width of the near plane over its height.
        near_z: camera-space z of the near plane (negative).
        far_z: camera-space z of the far plane (negative).
    """

    field_of_view: float
    aspect_ratio: float
    near_z: float
    far_z: float

    def to_ndc(self, position_cs: g3.Vector) -> g3.Vector:
        """Take a camera-space position to NDC.

        The same steps as gacalc's ``project_perspective.glsl``.  The near
        plane is z = 1 and the far plane is z = -1.

        Args:
            position_cs: a camera-space position in front of the camera
                (negative z).

        Returns:
            g3.Vector: the position in NDC.

        Raises:
            ValueError: if the position is not in front of the camera, where
                the division by z has no meaning.

        Example:
            The middle of the near plane:

            >>> from gacalc import g3
            >>> projection: Projection = Projection(
            ...     field_of_view=90.0,
            ...     aspect_ratio=2.0,
            ...     near_z=-1.0,
            ...     far_z=-3.0,
            ... )
            >>> p: g3.Vector = projection.to_ndc(g3.Vector(0.0, 0.0, -1.0))
            >>> [round(float(c), 6) for c in p]
            [0.0, 0.0, 1.0]

            The top right corner of the frustum, halfway to the far plane:

            >>> p = projection.to_ndc(g3.Vector(4.0, 2.0, -2.0))
            >>> [round(float(c), 6) for c in p]
            [1.0, 1.0, 0.0]
        """
        return self.squash(position_cs, (1.0, 1.0, 1.0, 1.0))

    def squash(
        self,
        position_cs: g3.Vector,
        ratios: Sequence[float],
    ) -> g3.Vector:
        """Take a camera-space position part of the way to NDC.

        Args:
            position_cs: a camera-space position in front of the camera
                (negative z).
            ratios: how much of each step is done, from 0 to 1: scaling x by
                the near plane over z, scaling y so, moving the frustum's
                middle to the origin, and scaling to NDC.

        Returns:
            g3.Vector: where the position has been taken.

        Raises:
            ValueError: if the position is not in front of the camera, where
                the division by z has no meaning.

        Example:
            The first two steps make the frustum a box, twice as wide as it
            is tall here:

            >>> from gacalc import g3
            >>> projection: Projection = Projection(
            ...     field_of_view=90.0,
            ...     aspect_ratio=2.0,
            ...     near_z=-1.0,
            ...     far_z=-3.0,
            ... )
            >>> p: g3.Vector = projection.squash(
            ...     g3.Vector(4.0, 2.0, -2.0),
            ...     (1.0, 1.0, 0.0, 0.0),
            ... )
            >>> [round(float(c), 6) for c in p]
            [2.0, 1.0, -2.0]
        """

        def part(factor: float, ratio: float) -> float:
            """A scale's factor when only part of the scale is applied."""
            return 1.0 + (factor - 1.0) * ratio

        x: float
        y: float
        z: float
        x, y, z = (float(c) for c in position_cs)
        if z >= 0.0:
            raise ValueError(f"z = {z} is not in front of the camera")
        # top: half the height of the near plane
        top: float = -self.near_z * math.tan(
            math.radians(self.field_of_view) / 2.0
        )
        squash_x: float
        squash_y: float
        center: float
        scale: float
        squash_x, squash_y, center, scale = ratios
        return g3.Vector(
            x
            * part(self.near_z / z, squash_x)
            * part(1.0 / (top * self.aspect_ratio), scale),
            y * part(self.near_z / z, squash_y) * part(1.0 / top, scale),
            (z - (self.near_z + self.far_z) / 2.0 * center)
            * part(2.0 / (self.near_z - self.far_z), scale),
        )


def pixel_center(x: int, y: int, width: int, height: int) -> g2.Vector:
    """The center of a pixel, in NDC.

    Args:
        x: the pixel's column, from the left.
        y: the pixel's row, from the bottom.
        width: the framebuffer's width, in pixels.
        height: the framebuffer's height, in pixels.

    Returns:
        g2.Vector: the center, with x and y between -1 and 1.

    Example:
        >>> [float(c) for c in pixel_center(0, 0, 4, 2)]
        [-0.75, -0.5]
        >>> [float(c) for c in pixel_center(3, 1, 4, 2)]
        [0.75, 0.5]
    """
    return g2.Vector(
        (x + 0.5) * 2.0 / width - 1.0,
        (y + 0.5) * 2.0 / height - 1.0,
    )


@dataclasses.dataclass(frozen=True)
class EdgeTest:
    """One edge of a triangle, wedged with the vector to a fragment.

    Attributes:
        start: the vertex both vectors start from.
        edge: from ``start`` to the triangle's next vertex.
        to_fragment: from ``start`` to the fragment's center.
    """

    start: g2.Vector
    edge: g2.Vector
    to_fragment: g2.Vector

    @property
    def signed_area(self) -> float:
        """The ``e_12`` coefficient of ``edge ^ to_fragment``.

        Returns:
            float: the area of the parallelogram the two vectors span,
            positive when the turn from the edge to the fragment is
            counter-clockwise.

        Example:
            >>> from gacalc.g2 import Vector
            >>> EdgeTest(
            ...     start=Vector(0.0, 0.0),
            ...     edge=Vector(4.0, 0.0),
            ...     to_fragment=Vector(1.0, 2.0),
            ... ).signed_area
            8.0
        """
        return float((self.edge ^ self.to_fragment).coeff_e_12)


@dataclasses.dataclass(frozen=True)
class FragmentTest:
    """The test of one fragment against one triangle.

    Attributes:
        triangle: the triangle's index in the list that was tested.
        x: the pixel's column, from the left.
        y: the pixel's row, from the bottom.
        edges: the test of each edge.
        inside: whether the fragment is on the same side of all three edges.
    """

    triangle: int
    x: int
    y: int
    edges: tuple[EdgeTest, EdgeTest, EdgeTest]
    inside: bool


type Triangle = tuple[g2.Vector, g2.Vector, g2.Vector]


def wedge_test(
    triangle_index: int,
    triangle: Triangle,
    x: int,
    y: int,
    width: int,
    height: int,
) -> FragmentTest:
    """Test the center of pixel ``(x, y)`` against a triangle.

    The rule is ``FrameBuffer.draw_filled_triangle``'s: inside when the
    fragment is counter-clockwise of every edge, or clockwise of every edge, so
    either winding is filled.  A fragment exactly on an edge is inside.  A
    triangle with no area contains nothing.

    Args:
        triangle_index: recorded in the result.
        triangle: the vertices, in NDC.
        x: the pixel's column.
        y: the pixel's row.
        width: the framebuffer's width, in pixels.
        height: the framebuffer's height, in pixels.

    Returns:
        FragmentTest: the three edge tests and the decision.

    Example:
        The lower left half of NDC, on a framebuffer of 4 by 4 pixels:

        >>> from gacalc.g2 import Vector
        >>> triangle: Triangle = (
        ...     Vector(-1.0, -1.0),
        ...     Vector(1.0, -1.0),
        ...     Vector(-1.0, 1.0),
        ... )
        >>> t: FragmentTest = wedge_test(0, triangle, 0, 1, 4, 4)
        >>> [e.signed_area for e in t.edges], t.inside
        ([1.5, 2.0, 0.5], True)
        >>> t = wedge_test(0, triangle, 3, 3, 4, 4)
        >>> [e.signed_area for e in t.edges], t.inside
        ([3.5, -3.0, 3.5], False)

        The other winding changes every sign and not the answer:

        >>> t = wedge_test(0, triangle[::-1], 0, 1, 4, 4)
        >>> [e.signed_area for e in t.edges], t.inside
        ([-2.0, -1.5, -0.5], True)

        Three equal vertices enclose nothing, not even a fragment there:

        >>> center: Vector = pixel_center(0, 0, 4, 4)
        >>> wedge_test(0, (center, center, center), 0, 0, 4, 4).inside
        False
    """
    v1: g2.Vector
    v2: g2.Vector
    v3: g2.Vector
    v1, v2, v3 = triangle
    center: g2.Vector = pixel_center(x, y, width, height)
    edges: tuple[EdgeTest, EdgeTest, EdgeTest] = (
        EdgeTest(start=v1, edge=v2 - v1, to_fragment=center - v1),
        EdgeTest(start=v2, edge=v3 - v2, to_fragment=center - v2),
        EdgeTest(start=v3, edge=v1 - v3, to_fragment=center - v3),
    )
    return FragmentTest(
        triangle=triangle_index,
        x=x,
        y=y,
        edges=edges,
        # the wedge of two edges is twice the triangle's signed area
        inside=float(((v2 - v1) ^ (v3 - v1)).coeff_e_12) != 0.0
        and (
            all(is_counter_clockwise(e.edge, e.to_fragment) for e in edges)
            or all(is_clockwise(e.edge, e.to_fragment) for e in edges)
        ),
    )


def wedge_tests(
    triangles: Sequence[Triangle],
    width: int,
    height: int,
    *,
    bounding_box_only: bool = False,
) -> list[FragmentTest]:
    """Test fragments against triangles, in the order they are drawn.

    One triangle after another, and for each the rows from the bottom up, left
    to right.

    Args:
        triangles: the triangles, in NDC.
        width: the framebuffer's width, in pixels.
        height: the framebuffer's height, in pixels.
        bounding_box_only: test only the fragments whose centers are in the
            triangle's bounding box, instead of the whole framebuffer.

    Returns:
        list[FragmentTest]: one entry per test.

    Example:
        >>> from gacalc.g2 import Vector
        >>> triangles: list[Triangle] = [
        ...     (Vector(-1.0, -1.0), Vector(0.0, -1.0), Vector(-1.0, 0.0)),
        ... ]
        >>> tests: list[FragmentTest] = wedge_tests(triangles, 4, 4)
        >>> len(tests), [(t.x, t.y) for t in tests if t.inside]
        (16, [(0, 0), (1, 0), (0, 1)])

        The bounding box saves tests and finds the same fragments:

        >>> tests = wedge_tests(triangles, 4, 4, bounding_box_only=True)
        >>> len(tests), [(t.x, t.y) for t in tests if t.inside]
        (4, [(0, 0), (1, 0), (0, 1)])
    """

    def pixels(coordinates: list[float], size: int) -> range:
        """The pixels along one axis whose centers the triangle spans."""
        if not bounding_box_only:
            return range(size)
        # (c + 1) * size / 2 takes NDC to pixels
        return range(
            max(0, math.ceil((min(coordinates) + 1.0) * size / 2.0 - 0.5)),
            min(
                size,
                math.floor((max(coordinates) + 1.0) * size / 2.0 - 0.5) + 1,
            ),
        )

    return [
        wedge_test(index, triangle, x, y, width, height)
        for index, triangle in enumerate(triangles)
        for y in pixels([float(v.coeff_e_2) for v in triangle], height)
        for x in pixels([float(v.coeff_e_1) for v in triangle], width)
    ]
