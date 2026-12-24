# Copyright (c) 2026 William Emerison Six
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.

"""Which fragments are inside a triangle, one recorded test at a time.

``softwarerendering`` fills a triangle; this module keeps the numbers behind
each decision, so a visualization can show them.  Nothing here calls OpenGL.

Framebuffer coordinates are one unit per pixel with the origin at the bottom
left, so pixel ``(x, y)`` is a unit square whose center, the point tested, is
``(x + 0.5, y + 0.5)``.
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
    """A perspective frustum and the framebuffer it is drawn to.

    Attributes:
        field_of_view: the vertical field of view, in degrees.
        near_z: camera-space z of the near plane (negative).
        far_z: camera-space z of the far plane (negative).
        width: the framebuffer's width, in pixels.
        height: the framebuffer's height, in pixels.
    """

    field_of_view: float
    near_z: float
    far_z: float
    width: int
    height: int

    def to_framebuffer(self, position_cs: g3.Vector) -> g3.Vector:
        """Take a camera-space position to framebuffer coordinates.

        The same steps as gacalc's ``project_perspective.glsl``, then the
        viewport transform.  x and y are in pixels; z stays in NDC, where the
        near plane is 1 and the far plane is -1.

        Args:
            position_cs: a camera-space position in front of the camera
                (negative z).

        Returns:
            g3.Vector: the position in the framebuffer.

        Raises:
            ValueError: if the position is not in front of the camera, where
                the division by z has no meaning.

        Example:
            The middle of the near plane is the middle of the framebuffer:

            >>> from gacalc import g3
            >>> projection: Projection = Projection(
            ...     field_of_view=90.0,
            ...     near_z=-1.0,
            ...     far_z=-3.0,
            ...     width=20,
            ...     height=10,
            ... )
            >>> p: g3.Vector
            >>> p = projection.to_framebuffer(g3.Vector(0.0, 0.0, -1.0))
            >>> [round(float(c), 6) for c in p]
            [10.0, 5.0, 1.0]

            At twice the distance, the same height is half as tall:

            >>> p = projection.to_framebuffer(g3.Vector(0.0, 1.0, -2.0))
            >>> [round(float(c), 6) for c in p]
            [10.0, 7.5, 0.0]
        """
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
        right: float = top * self.width / self.height
        squash: float = self.near_z / z
        return g3.Vector(
            (x * squash / right + 1.0) * self.width / 2.0,
            (y * squash / top + 1.0) * self.height / 2.0,
            (2.0 * z - self.near_z - self.far_z) / (self.near_z - self.far_z),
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
) -> FragmentTest:
    """Test the center of pixel ``(x, y)`` against a triangle.

    The rule is ``FrameBuffer.draw_filled_triangle``'s: inside when the
    fragment is counter-clockwise of every edge, or clockwise of every edge, so
    either winding is filled.  A fragment exactly on an edge is inside.  A
    triangle with no area contains nothing.

    Args:
        triangle_index: recorded in the result.
        triangle: the vertices, in framebuffer coordinates.
        x: the pixel's column.
        y: the pixel's row.

    Returns:
        FragmentTest: the three edge tests and the decision.

    Example:
        >>> from gacalc.g2 import Vector
        >>> triangle: Triangle = (
        ...     Vector(0.0, 0.0),
        ...     Vector(4.0, 0.0),
        ...     Vector(0.0, 4.0),
        ... )
        >>> t: FragmentTest = wedge_test(0, triangle, 0, 1)
        >>> [e.signed_area for e in t.edges], t.inside
        ([6.0, 8.0, 2.0], True)
        >>> t = wedge_test(0, triangle, 3, 3)
        >>> [e.signed_area for e in t.edges], t.inside
        ([14.0, -12.0, 14.0], False)

        The other winding changes every sign and not the answer:

        >>> t = wedge_test(0, triangle[::-1], 0, 1)
        >>> [e.signed_area for e in t.edges], t.inside
        ([-8.0, -6.0, -2.0], True)

        Three equal vertices give three zeros, which is still not inside:

        >>> wedge_test(0, (triangle[0],) * 3, 0, 0).inside
        False
    """
    v1: g2.Vector
    v2: g2.Vector
    v3: g2.Vector
    v1, v2, v3 = triangle
    center: g2.Vector = g2.Vector(x + 0.5, y + 0.5)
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
        triangles: the triangles, in framebuffer coordinates.
        width: the framebuffer's width, in pixels.
        height: the framebuffer's height, in pixels.
        bounding_box_only: test only the fragments whose centers are in the
            triangle's bounding box, instead of the whole framebuffer.

    Returns:
        list[FragmentTest]: one entry per test.

    Example:
        >>> from gacalc.g2 import Vector
        >>> triangles: list[Triangle] = [
        ...     (Vector(0.0, 0.0), Vector(2.0, 0.0), Vector(0.0, 2.0)),
        ... ]
        >>> tests: list[FragmentTest] = wedge_tests(triangles, 4, 3)
        >>> len(tests), [(t.x, t.y) for t in tests if t.inside]
        (12, [(0, 0), (1, 0), (0, 1)])

        The bounding box saves tests and finds the same fragments:

        >>> tests = wedge_tests(triangles, 4, 3, bounding_box_only=True)
        >>> len(tests), [(t.x, t.y) for t in tests if t.inside]
        (4, [(0, 0), (1, 0), (0, 1)])
    """

    def pixels(coordinates: list[float], size: int) -> range:
        """The pixels along one axis whose centers the triangle spans."""
        if not bounding_box_only:
            return range(size)
        return range(
            max(0, math.ceil(min(coordinates) - 0.5)),
            min(size, math.floor(max(coordinates) - 0.5) + 1),
        )

    return [
        wedge_test(index, triangle, x, y)
        for index, triangle in enumerate(triangles)
        for y in pixels([float(v.coeff_e_2) for v in triangle], height)
        for x in pixels([float(v.coeff_e_1) for v in triangle], width)
    ]
