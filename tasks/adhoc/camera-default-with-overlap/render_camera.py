#!/usr/bin/env python
# Copyright (c) 2026 William Emerison Six
# ruff: noqa: T201 -- a command-line report: printing is its output
"""Save pictures of the perspective demo from one camera, headlessly.

Usage: ``render_camera.py OUTPUT NAME X Y Z ROT_Y ROT_X`` (degrees), or only
``OUTPUT NAME`` for the demo's own camera.  Needs an X display and no Wayland
socket.
"""

import math
import pathlib
import runpy
import sys
import typing
from collections.abc import Iterator

import glfw
import OpenGL.GL as GL
from gacalc.gl.cayley_gl import imgui
from PIL import Image

OUT: pathlib.Path = pathlib.Path(sys.argv[1])
NAME: str = sys.argv[2]
DEMO: pathlib.Path = (
    pathlib.Path(__file__).resolve().parents[3]
    / "src/programming3dcomputergraphics/mvpvisualization"
    / "modelviewperspectiveprojection.py"
)
done: list[bool] = [False]
glfw.init_hint(glfw.PLATFORM, glfw.PLATFORM_X11)


def script(window: typing.Any, g: dict[str, typing.Any]) -> Iterator[None]:
    state: dict[str, typing.Any] = g["state"]
    controls: typing.Any = g["controls"]
    if len(sys.argv) > 3:
        controls.px, controls.py, controls.pz = map(float, sys.argv[3:6])
        controls.rot_y, controls.rot_x = (
            math.radians(float(angle)) for angle in sys.argv[6:8]
        )
        controls.apply()
    g["labels"].enabled = False
    g["steps"].toggle()

    def shot(name: str) -> Iterator[None]:
        for _ in range(4):
            yield
        w: int
        h: int
        w, h = glfw.get_framebuffer_size(window)
        data: bytes = GL.glReadPixels(
            0, 0, w, h, GL.GL_RGB, GL.GL_UNSIGNED_BYTE
        )
        Image.frombytes("RGB", (w, h), data).transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        ).save(OUT / f"{NAME}-{name}.png")

    labels: list[str] = [step.label for step in g["demo_steps"]()]
    for name, label in (
        ("placed", "camera: R_x"),
        ("camera", "World->Camera: R_x^-1"),
        ("ndc", "Ortho, Rectangular Prism->NDC: Scale"),
    ):
        state["time"] = g["demo_steps"]()[labels.index(label)].start
        yield from shot(name)
    state["time"] = g["walk_end"]() + 0.5
    g["camera"].r, g["camera"].rot_x, g["camera"].rot_y = 4.0, 0.0, 0.0
    yield from shot("tested")
    found: dict[str, set[tuple[int, int]]] = {}
    for test in g["raster"].tests:
        if test.inside:
            found.setdefault(
                g["DRAW"][g["raster"].spaces[test.triangle]],
                set(),
            ).add((test.x, test.y))
    print(
        NAME,
        {name: len(at) for name, at in found.items()},
        "shared:",
        sorted(found["paddle1"] & found["square"]),
        "skipped:",
        g["raster"].skipped,
    )


running: list[Iterator[None]] = []
real_swap: typing.Callable[[typing.Any], None] = glfw.swap_buffers


def swap(window: typing.Any) -> None:
    if not running:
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
