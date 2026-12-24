# Copyright (c) 2026 William Emerison Six
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
"""TeX labels that show each corner's coordinates in several spaces.

Shared by the animated programs in this directory, and shown only in discrete
steps.  ``util/vertexvalues.py`` finds the coordinates and the places; this
typesets them with texExpToPng (github.com/billsix/tex-expression-to-png) and
draws them, behind ImGui's windows and in front of the scene.
"""

import concurrent.futures
import dataclasses
import pathlib
import shutil
import subprocess
import tempfile
import typing
from collections.abc import Sequence

import glfw
import numpy as np
import OpenGL.GL as GL
from gacalc.cayley import cayleygraph, cayleyscene
from gacalc.g3 import Vector
from gacalc.gl import _pipeline as _p
from gacalc.gl import cayley_gl
from gacalc.gl import matrix_stack as ms
from PIL import Image

from programming3dcomputergraphics.util.vertexvalues import (
    NOW,
    Box,
    CornerValues,
    Stage,
    corner_values,
    label_box,
    latex_table,
    spaces_to_root,
)

imgui: typing.Any = cayley_gl.imgui

TEXEXPTOPNG: str | None = shutil.which("texExpToPng")
# The resolution the labels are typeset at, and the scale that they are drawn
# at by default, which makes a line about 17 pixels high.
DPI: int = 260
DEFAULT_SCALE: float = 0.4


@dataclasses.dataclass(frozen=True)
class Texture:
    """A typeset label on the GPU.

    Attributes:
        name: the OpenGL texture.
        width: its width in pixels.
        height: its height in pixels.
    """

    name: int
    width: int
    height: int


class Typesetter:
    """Typesets LaTeX in the background, so that the window never waits."""

    def __init__(self) -> None:
        self._pool = concurrent.futures.ThreadPoolExecutor(max_workers=6)
        self._running: dict[
            str,
            concurrent.futures.Future[Image.Image | None],
        ] = {}
        self._textures: dict[str, Texture | None] = {}

    def textures(self, wanted: Sequence[str]) -> dict[str, Texture]:
        """The labels that are ready.  Call every frame with all that it draws.

        Work that has not started on a label that is no longer wanted is
        cancelled, so moving the camera does not leave a queue behind.

        Args:
            wanted: the LaTeX of each label.

        Returns:
            dict[str, Texture]: the texture of each one that is ready.
        """

        def typeset(latex: str) -> Image.Image | None:
            # texExpToPng writes its working files to the current directory
            assert TEXEXPTOPNG is not None
            with tempfile.TemporaryDirectory(prefix="vertexlabels_") as scratch:
                output: pathlib.Path = pathlib.Path(scratch) / "label.png"
                try:
                    subprocess.run(
                        [
                            TEXEXPTOPNG,
                            "--exp",
                            f"${latex}$",
                            "--size",
                            str(DPI),
                            "--bg",
                            "Transparent",
                            "--output",
                            str(output),
                        ],
                        cwd=scratch,
                        check=True,
                        capture_output=True,
                    )
                    return Image.open(output).convert("RGBA")
                except (OSError, subprocess.CalledProcessError):
                    return None

        def upload(image: Image.Image) -> Texture:
            # only the alpha holds the glyphs: make them white, for tinting
            pixels: np.ndarray = np.array(image)
            pixels[:, :, :3] = 255
            name: int = GL.glGenTextures(1)
            GL.glBindTexture(GL.GL_TEXTURE_2D, name)
            GL.glTexImage2D(
                GL.GL_TEXTURE_2D,
                0,
                GL.GL_RGBA8,
                image.width,
                image.height,
                0,
                GL.GL_RGBA,
                GL.GL_UNSIGNED_BYTE,
                pixels,
            )
            GL.glGenerateMipmap(GL.GL_TEXTURE_2D)
            GL.glTexParameteri(
                GL.GL_TEXTURE_2D,
                GL.GL_TEXTURE_MIN_FILTER,
                GL.GL_LINEAR_MIPMAP_LINEAR,
            )
            # or the text at one side shows at the other
            for axis in (GL.GL_TEXTURE_WRAP_S, GL.GL_TEXTURE_WRAP_T):
                GL.glTexParameteri(
                    GL.GL_TEXTURE_2D,
                    axis,
                    GL.GL_CLAMP_TO_EDGE,
                )
            GL.glBindTexture(GL.GL_TEXTURE_2D, 0)
            return Texture(name, image.width, image.height)

        for latex, future in list(self._running.items()):
            if latex not in wanted and future.cancel():
                del self._running[latex]
            elif future.done():
                image: Image.Image | None = future.result()
                self._textures[latex] = upload(image) if image else None
                del self._running[latex]
        # keep the steps seen lately, not every camera position ever tried
        if len(self._textures) > 400:
            for latex in [k for k in self._textures if k not in wanted]:
                texture: Texture | None = self._textures.pop(latex)
                if texture is not None:
                    GL.glDeleteTextures([texture.name])
        for latex in wanted:
            if latex not in self._textures and latex not in self._running:
                self._running[latex] = self._pool.submit(typeset, latex)
        return {
            latex: texture
            for latex in wanted
            if (texture := self._textures.get(latex)) is not None
        }

    def close(self) -> None:
        """Drop the work that has not started, and wait for the rest."""
        self._pool.shutdown(cancel_futures=True)


class VertexLabels:
    """Labels every corner of a demo's placed objects.

    Attributes:
        enabled: whether the labels are shown.
    """

    enabled: bool

    def __init__(
        self,
        animation: cayleyscene.Animation[typing.Any],
        objects: dict[typing.Any, str],
        stages: Sequence[Stage] = (),
        dimensions: int = 3,
    ) -> None:
        """Label the objects of a scene.

        Args:
            animation: the scene.
            objects: the mesh drawn in each object's space.
            stages: the stages after world space, in order.
            dimensions: how many coordinates to show.
        """
        self.enabled = True
        self._animation = animation
        self._stages = stages
        self._dimensions = dimensions
        self._scale = DEFAULT_SCALE
        self._typesetter = Typesetter()
        # the corners of each object, without the ones its triangles share
        self._corners: dict[typing.Any, list[Vector]] = {
            space: [
                Vector(*(float(c) for c in corner))
                for corner in np.unique(
                    (
                        _p.square_vertices
                        if mesh == "square"
                        else _p.paddle_vertices
                    ).reshape(-1, 3),
                    axis=0,
                )
            ]
            for space, mesh in objects.items()
        }
        self._shown_objects: dict[typing.Any, bool] = dict.fromkeys(
            objects,
            True,
        )
        self._shown_spaces: dict[str, bool] = dict.fromkeys(
            [
                *(
                    cayleygraph.node_label(ancestor)
                    for space in objects
                    for ancestor in spaces_to_root(animation, space)
                ),
                *(stage.space for stage in stages),
            ],
            True,
        )

    def toggle(self) -> None:
        """Show or hide the labels."""
        self.enabled = not self.enabled

    def on_key(self, key: int) -> None:
        """Handle a key press: ``V`` shows or hides the labels.

        Args:
            key: the GLFW key that was pressed.
        """
        if key == glfw.KEY_V:
            self.toggle()

    def options(self) -> None:
        """The labels' part of the Discrete Steps window."""

        def checkboxes(shown: dict[typing.Any, bool], title: str) -> None:
            imgui.text(title)
            imgui.push_id(title)
            for index, name in enumerate(shown):
                if index % 3:
                    imgui.same_line()
                shown[name] = imgui.checkbox(
                    cayleygraph.node_label(name),
                    shown[name],
                )[1]
            imgui.pop_id()

        imgui.separator()
        self.enabled = imgui.checkbox("Vertex values (V)", self.enabled)[1]
        if not self.enabled:
            return
        if TEXEXPTOPNG is None:
            imgui.text("texExpToPng is not installed, so there are no labels")
            return
        checkboxes(self._shown_objects, "Objects")
        checkboxes(self._shown_spaces, "Spaces")
        imgui.set_next_item_width(160.0)
        self._scale = imgui.slider_float("Text size", self._scale, 0.2, 1.0)[1]

    def draw(self, time: float) -> None:
        """Draw the labels, with the current view and projection matrices.

        Args:
            time: the time being drawn, in the scene's timeline.
        """
        if not self.enabled or TEXEXPTOPNG is None:
            return
        display: typing.Any = imgui.get_io().display_size
        # The demo's viewport, which need not be the whole window, in pixels
        # from the bottom left.  ImGui measures in points from the top left.
        left: float
        bottom: float
        width: float
        height: float
        left, bottom, width, height = (
            float(c) for c in GL.glGetIntegerv(GL.GL_VIEWPORT)
        )
        pixels_per_point: float = imgui.get_io().display_framebuffer_scale.x
        view_projection: np.ndarray = ms.get_current_matrix(
            ms.MatrixStack.projection
        ) @ ms.get_current_matrix(ms.MatrixStack.view)

        def on_screen(position: Vector) -> tuple[float, float] | None:
            """Where a position is drawn, or None if it is out of view."""
            clip: np.ndarray = view_projection @ np.array(
                [*(float(c) for c in position), 1.0]
            )
            if clip[3] <= 1e-6 or (np.abs(clip[:2]) > clip[3]).any():
                return None
            return (
                (left + float(clip[0] / clip[3] + 1.0) / 2.0 * width)
                / pixels_per_point,
                display.y
                - (bottom + float(clip[1] / clip[3] + 1.0) / 2.0 * height)
                / pixels_per_point,
            )

        # labels: each one's LaTeX, its corner, and its object's middle
        labels: list[tuple[str, tuple[float, float], tuple[float, float]]] = []
        for space, corners in self._corners.items():
            if not (
                self._shown_objects[space]
                and self._animation.geometry_visible(space, time)
            ):
                continue
            seen: list[tuple[CornerValues, tuple[float, float]]] = [
                (values, point)
                for values in corner_values(
                    self._animation,
                    space,
                    corners,
                    self._stages,
                    time,
                )
                if (point := on_screen(values.drawn)) is not None
            ]
            for values, point in seen:
                rows: list[tuple[str, Vector]] = [
                    row
                    for row in values.rows
                    if row[0] == NOW or self._shown_spaces[row[0]]
                ]
                if rows:
                    labels.append(
                        (
                            latex_table(rows, self._dimensions),
                            point,
                            (
                                sum(p[0] for _, p in seen) / len(seen),
                                sum(p[1] for _, p in seen) / len(seen),
                            ),
                        )
                    )

        textures: dict[str, Texture] = self._typesetter.textures(
            [latex for latex, _, _ in labels]
        )
        draw_list: typing.Any = imgui.get_background_draw_list()
        line_color: int = imgui.get_color_u32(imgui.ImVec4(1.0, 1.0, 1.0, 0.8))
        # below the menu bar
        screen: Box = Box(4.0, 26.0, display.x - 8.0, display.y - 30.0)
        placed: list[tuple[Box, Texture]] = []
        for latex, corner_point, center in labels:
            texture: Texture | None = textures.get(latex)
            if texture is None:
                continue
            # 5 pixels of backing around the text
            box: Box = label_box(
                corner_point,
                center,
                (
                    texture.width * self._scale + 10.0,
                    texture.height * self._scale + 10.0,
                ),
                [other for other, _ in placed],
                screen,
            )
            placed.append((box, texture))
            draw_list.add_line(
                imgui.ImVec2(*corner_point),
                imgui.ImVec2(*box.nearest(*corner_point)),
                line_color,
            )
            draw_list.add_circle_filled(
                imgui.ImVec2(*corner_point),
                3.0,
                line_color,
            )
        # after every line, so that none crosses a label's text
        for box, texture in placed:
            draw_list.add_rect_filled(
                imgui.ImVec2(box.left, box.top),
                imgui.ImVec2(box.left + box.width, box.top + box.height),
                imgui.get_color_u32(imgui.ImVec4(0.0, 0.0, 0.0, 0.8)),
                4.0,
            )
            draw_list.add_image(
                imgui.ImTextureRef(texture.name),
                imgui.ImVec2(box.left + 5.0, box.top + 5.0),
                imgui.ImVec2(
                    box.left + box.width - 5.0,
                    box.top + box.height - 5.0,
                ),
            )

    def close(self) -> None:
        """Stop typesetting.  Call once, after the event loop."""
        self._typesetter.close()
