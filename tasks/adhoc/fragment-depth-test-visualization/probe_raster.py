#!/usr/bin/env python
# Copyright (c) 2026 William Emerison Six
# ruff: noqa: T201 -- a command-line report: printing is its output
"""Drive the perspective demo's fragment-test phase and check it, headlessly.

Runs the demo in this process with ``glfw.swap_buffers`` wrapped, so each step
below sees a drawn frame.  It checks:

* the CPU projection against the shader: the same view is drawn once from the
  demo's meshes and once from ``Projection.to_framebuffer``'s vertices, and the
  two silhouettes must agree;
* the clock: which tests count as finished at each time, stepping included;
* the framebuffer window's buttons and pixels, by clicking them.

Usage: ``probe_raster.py OUTPUT_DIRECTORY`` (screenshots go there).  Run it with
``run_probe.sh``.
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
from gacalc.cayley import cayleyscene
from gacalc.g3 import Vector
from gacalc.gl import _pipeline as _p
from gacalc.gl import matrix_stack as ms
from gacalc.gl.cayley_gl import imgui
from gacalc.transforms import compose, scale_non_uniform, translate
from PIL import Image

OUT: pathlib.Path = pathlib.Path(sys.argv[1])
DEMO: pathlib.Path = (
    pathlib.Path(__file__).resolve().parents[3]
    / "src/programming3dcomputergraphics/mvpvisualization"
    / "modelviewperspectiveprojection.py"
)
failures: list[str] = []
done: list[bool] = [False]
glfw.init_hint(glfw.PLATFORM, glfw.PLATFORM_X11)


def check(name: str, ok: bool, detail: object = "") -> None:
    print("PASS" if ok else "FAIL", name, detail)
    if not ok:
        failures.append(name)


def pixels(window: typing.Any) -> np.ndarray:
    w: int
    h: int
    w, h = glfw.get_framebuffer_size(window)
    data: bytes = GL.glReadPixels(0, 0, w, h, GL.GL_RGB, GL.GL_UNSIGNED_BYTE)
    return np.frombuffer(data, dtype=np.uint8).reshape(h, w, 3)


def shot(window: typing.Any, name: str) -> None:
    Image.fromarray(pixels(window)[::-1]).save(OUT / f"{name}.png")


def silhouettes(
    window: typing.Any,
    g: dict[str, typing.Any],
) -> tuple[np.ndarray, np.ndarray]:
    """The scene's outline from the shader, and from the CPU projection."""
    objects: typing.Any = g["standard_objects"]
    animation: typing.Any = g["animation"]
    end: float = g["DEMO_DUR"]
    state: dict[str, typing.Any] = g["state"]
    half_w: float = state["fb_w"] / 2.0
    half_h: float = state["fb_h"] / 2.0
    GL.glClearColor(0.0, 0.0, 0.0, 1.0)
    GL.glDisable(GL.GL_CULL_FACE)
    GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
    with ms.push_matrix(ms.MatrixStack.view):
        ms.multiply(
            ms.MatrixStack.view,
            cayleyscene.to_matrix(
                compose(
                    [
                        translate(b=Vector(half_w, half_h, 0.0)),
                        scale_non_uniform(half_w, half_h, 1.0),
                    ]
                )
            ),
        )
        for space, mesh in g["DRAW"].items():
            ms.set_current_matrix(
                ms.MatrixStack.model,
                cayleyscene.to_matrix(
                    compose(
                        [
                            animation.inverse_transform(end),
                            animation.transform(space, end),
                        ]
                    )
                ),
            )
            objects.draw_mesh(mesh, end)
    shader: np.ndarray = pixels(window).any(axis=2)

    fr: typing.Any = objects.frustum
    projection: typing.Any = g["Projection"](
        field_of_view=fr.field_of_view,
        near_z=fr.near_z,
        far_z=fr.far_z,
        width=state["fb_w"],
        height=state["fb_h"],
    )
    vertices: np.ndarray = np.array(
        [
            [
                float(c)
                for c in projection.to_framebuffer(
                    animation.inverse_transform(end)(
                        animation.transform(space, end)(
                            Vector(*(float(c) for c in corner))
                        )
                    )
                )
            ]
            for space, mesh in g["MESH_VERTICES"].items()
            for corner in mesh.reshape(-1, 3)
        ],
        dtype=np.float32,
    )
    GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
    p: _p.Pipeline = objects.cube_pipeline
    GL.glUseProgram(p.program)
    GL.glBindVertexArray(g["_overlay_vao"])
    ms.set_to_identity_matrix(ms.MatrixStack.model)
    _p.set_uniforms(p.u_m, p.u_v, p.u_p)
    GL.glBindBuffer(GL.GL_ARRAY_BUFFER, g["_overlay_vbo"])
    GL.glBufferData(
        GL.GL_ARRAY_BUFFER,
        vertices.nbytes,
        vertices,
        GL.GL_DYNAMIC_DRAW,
    )
    GL.glUniform3f(p.u_color, 1.0, 1.0, 1.0)
    GL.glDrawArrays(GL.GL_TRIANGLES, 0, len(vertices))
    return shader, pixels(window).any(axis=2)


def script(window: typing.Any, g: dict[str, typing.Any]) -> Iterator[None]:
    """The steps, one drawn frame per ``yield``."""
    state: dict[str, typing.Any] = g["state"]
    start: float = g["RASTER_START"]
    state["paused"] = True

    def compare(name: str) -> None:
        shader: np.ndarray
        cpu: np.ndarray
        shader, cpu = silhouettes(window, g)
        differ: int = int((shader != cpu).sum())
        check(
            f"projection matches the shader, {name}",
            int(shader.sum()) > 500 and differ <= 0.002 * shader.sum(),
            f"{int(shader.sum())} pixels, {differ} differ",
        )

    state["time"] = start - 0.5
    yield
    yield
    check("nothing is tested before the phase", g["raster"].finished() == 0)
    state["time"] = start
    yield
    yield
    check("the first test shows at once", g["raster"].finished() == 1)
    check("all fragments by default", len(g["raster"].tests) == 1200)
    compare("default camera")
    for index in range(1200):
        state["time"] = start + index / state["tests_per_second"]
        if g["raster"].finished() != index + 1:
            check(f"clock at test {index}", False, g["raster"].finished())
    # a test that passes, and one that fails
    tests: list[typing.Any] = g["raster"].tests
    inside: int = next(i for i, t in enumerate(tests) if t.inside)
    state["time"] = start + (inside + 60) / state["tests_per_second"]
    yield
    yield
    shot(window, "outside")
    state["time"] = start + inside / state["tests_per_second"]
    yield
    yield
    shot(window, "inside")

    began: float = time.perf_counter()
    state["time"] = g["total_duration"]()
    for _ in range(20):
        yield
    print(f"finished: {(time.perf_counter() - began) / 20 * 1000:.1f} ms/frame")
    shot(window, "finished")
    counts: dict[str, int] = {
        name: sum(t.inside for t in tests if t.triangle == i)
        for i, name in enumerate(g["raster"].names)
    }
    print("inside:", counts)

    # select a lit pixel
    state["selected_pixel"] = (tests[inside].x, tests[inside].y)
    yield
    yield
    shot(window, "selected")
    check("the selected pixel's test is drawn", g["shown_test"]() is not None)
    state["selected_pixel"] = None

    # click: the pixel at the middle of the window's image, then a button
    io: typing.Any = g["imgui"].get_io()

    def click(x: float, y: float) -> Iterator[None]:
        for down in (False, True, False):
            events.append((x, y, down))
            yield
        yield

    # the window is 480 wide at (display width - 500, 40); its image starts
    # 128 down, with 23-pixel cells (read off the "finished" screenshot)
    left: float = io.display_size.x - 500
    yield from click(left + 8 + 23 * 5.5, 168 + 23 * 5.5)
    check(
        "clicking a pixel selects it",
        state["selected_pixel"] == (5, 4),
        state["selected_pixel"],
    )
    shot(window, "clicked")
    yield from click(left + 8 + 23 * 5.5, 168 + 23 * 5.5)
    check("clicking it again clears it", state["selected_pixel"] is None)
    state["time"] = start + 10.0 / state["tests_per_second"]
    yield from click(left + 160, 81)
    check("Test > steps one", g["raster"].finished() == 12)
    yield from click(left + 105, 81)
    yield from click(left + 105, 81)
    check("< Test steps back", g["raster"].finished() == 10)
    state["time"] = g["total_duration"]()
    yield from click(left + 105, 81)
    check(
        "< Test from the end shows the last test",
        g["shown_test"]() is tests[-1],
    )

    # the play button, in every state that used to look stuck
    def plays(name: str, expect: str) -> Iterator[None]:
        yield from click(left + 40, 81)
        before: float = state["time"]
        for _ in range(10):
            yield
        moved: bool = state["time"] > before
        check(f"{name}: {expect}", moved == (expect == "plays"))

    state["paused"] = False
    state["time"] = start + 1.0
    yield from plays("Pause", "stops")
    yield from click(left + 160, 81)
    yield from click(left + 105, 81)
    yield from plays("Resume after stepping", "plays")
    state["speed"] = 0.0
    yield from plays("Resume with Sim Speed 0", "plays")
    state["paused"] = True
    state["speed"] = 0.0
    yield from plays("Resume, paused and Sim Speed 0", "plays")
    state["paused"] = True
    state["selected_pixel"] = (5, 4)
    yield from plays("Resume with a pixel selected", "plays")
    check("Resume follows the tests again", state["selected_pixel"] is None)
    for paused in (False, True):
        state["paused"] = paused
        state["time"] = g["total_duration"]()
        yield
        yield from plays(f"Replay, paused={paused}", "plays")
        check("Replay starts over", state["time"] < start + 2.0)
    state["paused"] = True
    state["time"] = g["total_duration"]()
    yield

    # the option, the camera and the size each redo the tests
    state["bounding_box_only"] = True
    yield
    check(
        "the bounding box is faster and restarts",
        len(g["raster"].tests) < 1200 and state["time"] == start,
        len(g["raster"].tests),
    )
    hits: set[tuple[int, int, int]] = {
        (t.triangle, t.x, t.y) for t in g["raster"].tests if t.inside
    }
    check(
        "the bounding box finds the same fragments",
        hits == {(t.triangle, t.x, t.y) for t in tests if t.inside},
    )
    state["bounding_box_only"] = False
    g["controls"].px = 5.0
    g["controls"].pz = 20.0
    g["controls"].apply()
    yield
    compare("moved camera")
    g["standard_objects"].frustum.field_of_view = 70.0
    yield
    compare("wider field of view")
    g["standard_objects"].frustum.field_of_view = 45.0
    state["fb_w"] = state["fb_h"] = 40
    g["standard_objects"].frustum.aspect_ratio = 1.0
    began = time.perf_counter()
    yield
    print(f"40x40 rebuild frame: {time.perf_counter() - began:.2f} s")
    compare("40x40")
    state["time"] = g["total_duration"]()
    began = time.perf_counter()
    for _ in range(10):
        yield
    print(f"40x40: {(time.perf_counter() - began) / 10 * 1000:.1f} ms/frame")
    shot(window, "forty")
    g["controls"].pz = -20.0
    g["controls"].apply()
    yield
    yield
    check("behind the camera is skipped", len(g["raster"].skipped) > 0)
    shot(window, "behind")


steps: list[Iterator[None]] = []
real_swap: typing.Callable[[typing.Any], None] = glfw.swap_buffers


def swap(window: typing.Any) -> None:
    if not steps:
        # the demo's globals, from the frame that called the swap
        frame: typing.Any = sys._getframe()
        while "RASTER_START" not in frame.f_globals:
            frame = frame.f_back
        steps.append(script(window, frame.f_globals))
    try:
        next(steps[0])
    except StopIteration:
        done[0] = True
    real_swap(window)


# Mouse input: (x, y, button down) fed to imgui in place of glfw's own.
events: list[tuple[float, float, bool]] = []
real_new_frame: typing.Callable[[], None] = imgui.new_frame


def new_frame() -> None:
    # neither read nor write the layout the demo's user saved in imgui.ini
    imgui.get_io().set_ini_filename("")
    if events:
        x: float
        y: float
        down: bool
        x, y, down = events.pop(0)
        imgui.get_io().add_mouse_pos_event(x, y)
        imgui.get_io().add_mouse_button_event(0, down)
    real_new_frame()


imgui.new_frame = new_frame
glfw.swap_buffers = swap
glfw.window_should_close = lambda window: done[0]
runpy.run_path(str(DEMO), run_name="__main__")
print("FAILED: " + ", ".join(failures) if failures else "ALL PASS")
sys.exit(1 if failures else 0)
