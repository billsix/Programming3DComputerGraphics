#!/usr/bin/env python
# Copyright (c) 2026 William Emerison Six
# ruff: noqa: T201 -- a command-line report: printing is its output
"""Check the vertex labels of one mvp demo at every step, headlessly.

Runs the demo in this process with ``glfw.swap_buffers`` wrapped.  At every
step it waits for the labels to be typeset, saves a picture, and checks that
each labelled corner is where the shader drew it: the object's color is just
inside the corner, and not just outside.

Usage: ``probe_labels.py DEMO OUTPUT_DIRECTORY``, for example ``modelview``.
Needs an X display, no Wayland socket, and texExpToPng.
"""

import pathlib
import runpy
import sys
import time
import typing
from collections.abc import Iterator

import glfw
import numpy as np
import OpenGL.GL as GL
from gacalc.gl import matrix_stack as ms
from gacalc.gl.cayley_gl import imgui
from PIL import Image

from programming3dcomputergraphics.mvpvisualization import vertexlabels

NAME: str = sys.argv[1]
OUT: pathlib.Path = pathlib.Path(sys.argv[2])
DEMO: pathlib.Path = (
    pathlib.Path(__file__).resolve().parents[3]
    / "src/programming3dcomputergraphics/mvpvisualization"
    / f"{NAME}.py"
)
failures: list[str] = []
done: list[bool] = [False]
glfw.init_hint(glfw.PLATFORM, glfw.PLATFORM_X11)


def check(name: str, ok: bool, detail: object = "") -> None:
    if not ok:
        print("FAIL", NAME, name, detail)
        failures.append(name)


def pixels(window: typing.Any) -> np.ndarray:
    w: int
    h: int
    w, h = glfw.get_framebuffer_size(window)
    data: bytes = GL.glReadPixels(0, 0, w, h, GL.GL_RGB, GL.GL_UNSIGNED_BYTE)
    return np.frombuffer(data, dtype=np.uint8).reshape(h, w, 3)


def script(window: typing.Any, g: dict[str, typing.Any]) -> Iterator[None]:
    state: dict[str, typing.Any] = g["state"]
    controls: typing.Any = g["steps"]
    labels: typing.Any = g["labels"]
    boxes: list[typing.Any] = []
    real_corner_values: typing.Any = vertexlabels.corner_values

    def corner_values(*arguments: typing.Any) -> typing.Any:
        values: typing.Any = real_corner_values(*arguments)
        boxes.extend((arguments[1], each) for each in values)
        return values

    vertexlabels.corner_values = corner_values
    real_draw: typing.Any = labels.draw
    took: list[float] = [0.0]  # how long the last frame's labels took

    seen_viewport: list[np.ndarray] = []

    def draw(shown: float) -> None:
        seen_viewport[:] = [np.array(GL.glGetIntegerv(GL.GL_VIEWPORT))]
        began: float = time.perf_counter()
        real_draw(shown)
        took[0] = time.perf_counter() - began

    labels.draw = draw
    controls.toggle()
    state["time"] = 0.0
    compared: int = 0
    slowest: float = 0.0
    typeset: float = 0.0
    for index, step in enumerate(controls._steps()):
        state["time"] = step.start
        began: float = time.perf_counter()
        yield
        yield
        while labels._typesetter._running:
            yield
        yield
        typeset = max(typeset, time.perf_counter() - began)
        failed: list[str] = [
            latex
            for latex, texture in labels._typesetter._textures.items()
            if texture is None
        ]
        check(f"{step.label}: every label is typeset", not failed, failed[:1])
        slowest = max(slowest, took[0])
        yield
        Image.fromarray(pixels(window)[::-1]).save(
            OUT / f"{NAME}-{index + 1:02d}.png"
        )
        # the picture without panels or labels, to compare the corners with
        graph: bool = g["win_state"].show_graph
        window_drawn: typing.Any = controls.window
        controls.window = lambda options=None: None
        g["win_state"].show_graph = False
        if "show_fb" in state:
            state["show_fb"] = False
        boxes.clear()
        yield
        placed: list[typing.Any] = list(boxes)
        labels.enabled = False
        yield
        yield
        viewport: np.ndarray = seen_viewport[0]
        picture: np.ndarray = pixels(window)
        view_projection: np.ndarray = ms.get_current_matrix(
            ms.MatrixStack.projection
        ) @ ms.get_current_matrix(ms.MatrixStack.view)
        for space in dict.fromkeys(space for space, _ in placed):
            clips: np.ndarray = np.array(
                [
                    view_projection
                    @ np.array([*(float(c) for c in values.drawn), 1.0])
                    for name, values in placed
                    if name is space
                ]
            )
            if (clips[:, 3] <= 0.0).any():
                continue
            points: np.ndarray = (
                clips[:, :2] / clips[:, 3:] + 1.0
            ) / 2.0 * viewport[2:] + viewport[:2]
            middle: np.ndarray = points.mean(axis=0)
            mesh: str = labels_mesh(g, space)
            for point in points:
                reach: float = float(np.linalg.norm(point - middle))
                if reach < 12.0:
                    continue
                inside: np.ndarray = point + (middle - point) * 5.0 / reach
                outside: np.ndarray = point - (middle - point) * 5.0 / reach
                near: list[bool] = [
                    has_color(picture, at, COLORS[mesh])
                    for at in (inside, outside)
                ]
                if (np.minimum(inside, outside) < 30).any() or (
                    np.maximum(inside, outside)
                    > np.array(picture.shape[1::-1]) - 40
                ).any():
                    continue
                compared += 1
                if not near[0]:
                    missed.append((step.label, mesh, tuple(point.round())))
                if near[1]:
                    spilled.append((step.label, mesh, tuple(point.round())))
        labels.enabled = True
        controls.window = window_drawn
        g["win_state"].show_graph = graph
        if "show_fb" in state:
            state["show_fb"] = True
    print(
        NAME,
        f"{compared} corners compared, {len(missed)} not on the object,",
        f"{len(spilled)} with the object beyond them;",
        f"drawing labels {slowest * 1000:.1f} ms, new labels {typeset:.2f} s",
    )
    print("  not on it:", missed[:6])
    print("  beyond:", spilled[:6])
    check("corners were compared", compared > 10, compared)


missed: list[typing.Any] = []
spilled: list[typing.Any] = []
COLORS: dict[str, tuple[int, int, int]] = {
    "paddle1": (147, 0, 255),
    "square": (0, 0, 255),
    "paddle2": (255, 255, 0),
}


def labels_mesh(g: dict[str, typing.Any], space: typing.Any) -> str:
    """The mesh drawn in a space."""
    return (g.get("GEOMETRY") or g["DRAW"])[space]


def has_color(
    picture: np.ndarray,
    at: np.ndarray,
    color: tuple[int, int, int],
) -> bool:
    """Whether a color is within a pixel of a point."""
    x: int
    y: int
    x, y = (int(c) for c in at)
    patch: np.ndarray = picture[max(0, y - 1) : y + 2, max(0, x - 1) : x + 2]
    return bool((np.abs(patch.astype(int) - color).max(axis=2) < 12).any())


running: list[Iterator[None]] = []
real_swap: typing.Callable[[typing.Any], None] = glfw.swap_buffers


def swap(window: typing.Any) -> None:
    if not running:
        # the demo's globals, from the frame that called the swap
        frame: typing.Any = sys._getframe()
        while "win_state" not in frame.f_globals:
            frame = frame.f_back
        running.append(script(window, frame.f_globals))
    try:
        next(running[0])
    except StopIteration:
        done[0] = True
    real_swap(window)


real_new_frame: typing.Callable[[], None] = imgui.new_frame


def new_frame() -> None:
    # neither read nor write the layout the demo's user saved in imgui.ini
    imgui.get_io().set_ini_filename("")
    real_new_frame()


imgui.new_frame = new_frame
glfw.swap_buffers = swap
glfw.window_should_close = lambda window: done[0]
runpy.run_path(str(DEMO), run_name="__main__")
print(NAME, "FAILED: " + ", ".join(failures) if failures else "ALL PASS")
sys.exit(1 if failures else 0)
