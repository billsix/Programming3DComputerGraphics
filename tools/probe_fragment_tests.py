#!/usr/bin/env python
# Copyright (c) 2026 William Emerison Six
# ruff: noqa: T201 -- a command-line report: printing is its output
"""Drive the perspective demo's fragment-test phase and check it, headlessly.

Runs the demo in this process with ``glfw.swap_buffers`` wrapped, so each step
below sees a drawn frame.  It checks:

* the CPU projection against the shader: the same view is drawn once from the
  demo's meshes and once from ``Projection.to_ndc``'s vertices, and the
  two silhouettes must agree;
* the pixels and depths against OpenGL: the scene is drawn by OpenGL, with its
  own depth test, into a viewport of the framebuffer's size;
* the clock: which tests count as finished at each time, stepping included;
* the framebuffer window's buttons and pixels, by clicking them.

Usage: ``probe_fragment_tests.py OUTPUT_DIRECTORY`` (screenshots go there).
Run it with ``probe_fragment_tests.sh``.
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
from gacalc.transforms import compose
from PIL import Image

OUT: pathlib.Path = pathlib.Path(sys.argv[1])
DEMO: pathlib.Path = (
    pathlib.Path(__file__).resolve().parents[1]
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


def drawn(g: dict[str, typing.Any]) -> dict[typing.Any, str]:
    """The mesh of each object that the demo tests, by its space.

    The demo skips a triangle with a corner behind the camera, and neither
    projection means anything there, so its object is not compared.
    """
    return {
        space: mesh
        for space, mesh in g["DRAW"].items()
        if not any(
            name.startswith(f"{mesh} ") for name in g["raster"].skipped
        )
    }


def silhouettes(
    window: typing.Any,
    g: dict[str, typing.Any],
) -> tuple[np.ndarray, np.ndarray]:
    """The scene's outline from the shader, and from the CPU projection."""
    objects: typing.Any = g["standard_objects"]
    animation: typing.Any = g["animation"]
    end: float = g["DEMO_DUR"]
    GL.glClearColor(0.0, 0.0, 0.0, 1.0)
    GL.glDisable(GL.GL_CULL_FACE)
    GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
    for space, mesh in drawn(g).items():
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
        aspect_ratio=fr.aspect_ratio,
    )
    vertices: np.ndarray = np.array(
        [
            [
                float(c)
                for c in projection.to_ndc(
                    animation.inverse_transform(end)(
                        animation.transform(space, end)(
                            Vector(*(float(c) for c in corner))
                        )
                    )
                )
            ]
            for space in drawn(g)
            for corner in g["MESH_VERTICES"][space].reshape(-1, 3)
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


def opengl_pixels(
    g: dict[str, typing.Any],
    depth_test: bool,
) -> dict[tuple[int, int], tuple[tuple[int, int, int], float]]:
    """The color and depth of each pixel, rasterized by OpenGL itself.

    The scene, squashed to NDC by the demo's shader, is drawn into a viewport
    of the demo's framebuffer size.  Only pixels an object covers are returned.
    """
    animation: typing.Any = g["animation"]
    end: float = g["DEMO_DUR"]
    w: int = g["state"]["fb_w"]
    h: int = g["state"]["fb_h"]
    old: typing.Any = GL.glGetIntegerv(GL.GL_VIEWPORT)
    GL.glViewport(0, 0, w, h)
    GL.glDisable(GL.GL_MULTISAMPLE)
    GL.glDisable(GL.GL_CULL_FACE)
    GL.glClearColor(0.0, 0.0, 0.0, 1.0)
    GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
    if depth_test:
        GL.glEnable(GL.GL_DEPTH_TEST)
    else:
        GL.glDisable(GL.GL_DEPTH_TEST)
    GL.glDepthFunc(GL.GL_LESS)
    with (
        ms.push_matrix(ms.MatrixStack.view),
        ms.push_matrix(ms.MatrixStack.projection),
    ):
        ms.set_to_identity_matrix(ms.MatrixStack.view)
        # near is z = 1 in the demo's NDC and z = -1 in OpenGL's
        ms.set_current_matrix(
            ms.MatrixStack.projection,
            np.diag([1.0, 1.0, -1.0, 1.0]),
        )
        for space, mesh in drawn(g).items():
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
            g["standard_objects"].draw_mesh(mesh, end)
    colors: np.ndarray = np.frombuffer(
        GL.glReadPixels(0, 0, w, h, GL.GL_RGBA, GL.GL_UNSIGNED_BYTE),
        dtype=np.uint8,
    ).reshape(h, w, 4)
    depths: np.ndarray = np.frombuffer(
        GL.glReadPixels(0, 0, w, h, GL.GL_DEPTH_COMPONENT, GL.GL_FLOAT),
        dtype=np.float32,
    ).reshape(h, w)
    GL.glEnable(GL.GL_MULTISAMPLE)
    GL.glEnable(GL.GL_DEPTH_TEST)
    GL.glViewport(*old)
    return {
        (x, y): (
            tuple(int(c) for c in colors[y, x, :3]),
            1.0 - 2.0 * float(depths[y, x]),  # window depth to this NDC
        )
        for y in range(h)
        for x in range(w)
        if colors[y, x, :3].any()
    }


def compare_with_opengl(g: dict[str, typing.Any], name: str) -> None:
    """Check the demo's pixels, with and without the depth test."""
    for enabled in (True, False):
        theirs: typing.Any = opengl_pixels(g, enabled)
        ours: dict[tuple[int, int], typing.Any] = {
            (d.fragment.x, d.fragment.y): d
            for d in g["raster"].depth_tests[enabled]
            if d.passed
        }
        wrong_color: list[tuple[int, int]] = [
            at
            for at in ours.keys() & theirs.keys()
            if max(
                abs(255 * a - b)
                for a, b in zip(
                    g["MESH_COLORS"][
                        g["raster"].spaces[ours[at].fragment.triangle]
                    ],
                    theirs[at][0],
                    strict=True,
                )
            )
            > 2
        ]
        off: float = max(
            (
                abs(ours[at].depth - theirs[at][1])
                for at in ours.keys() & theirs.keys()
            ),
            default=0.0,
        )
        check(
            f"OpenGL draws the same, {name}, depth test {enabled}",
            len(ours) > 0
            and ours.keys() == theirs.keys()
            and not wrong_color
            and (not enabled or off < 1e-4),
            f"{len(ours)} pixels, {len(ours.keys() ^ theirs.keys())} covered "
            f"by one only, {len(wrong_color)} other colors, "
            f"depths within {off:.1e}",
        )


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
            int(shader.sum()) > 100 and differ <= 0.002 * shader.sum(),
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
    total: int = len(g["raster"].tests)
    check(
        "all fragments by default",
        total == 2 * len(drawn(g)) * state["fb_w"] * state["fb_h"],
        total,
    )
    compare("default camera")
    compare_with_opengl(g, "default camera")
    hidden: list[typing.Any] = [
        d for d in g["raster"].depth_tests[True] if not d.passed
    ]
    check(
        "the square is hidden behind the paddle",
        len(
            [
                d
                for d in hidden
                if g["raster"].names[d.fragment.triangle].startswith("square")
            ]
        )
        >= 2,
        [
            (d.fragment.x, d.fragment.y, round(d.depth, 3), round(d.stored, 3))
            for d in hidden
        ],
    )
    for index in range(total):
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
    state["time"] = g["walk_end"]() + 0.5
    for _ in range(20):
        yield
    print(f"finished: {(time.perf_counter() - began) / 20 * 1000:.1f} ms/frame")
    shot(window, "finished")
    counts: dict[str, int] = {
        name: sum(t.inside for t in tests if t.triangle == i)
        for i, name in enumerate(g["raster"].names)
    }
    print("inside:", counts)

    # the epilogue follows, with every pixel still lit
    check(
        "the epilogue waits for the tests",
        g["epilogue_start"]() > g["walk_end"]() > start,
    )
    state["time"] = g["total_duration"]()
    yield
    yield
    shot(window, "epilogue")
    check("still finished in the epilogue", g["raster"].finished() == total)
    g["controls"].px += 0.5
    g["controls"].apply()
    yield
    check(
        "moving the camera there stays there",
        abs(state["time"] - g["total_duration"]()) < 1e-6,
    )
    g["controls"].px -= 0.5
    g["controls"].apply()
    state["time"] = g["walk_end"]() + 0.5
    yield

    # select a lit pixel
    state["selected_pixel"] = (tests[inside].x, tests[inside].y)
    yield
    yield
    shot(window, "selected")
    check("the selected pixel's test is drawn", g["shown_test"]() is not None)
    state["selected_pixel"] = None

    # the depth test: a pixel that both objects cover
    both: tuple[int, int] = (hidden[-1].fragment.x, hidden[-1].fragment.y)
    state["selected_pixel"] = both
    state["selected_triangle"] = hidden[-1].fragment.triangle
    g["camera"].r, g["camera"].rot_x, g["camera"].rot_y = 5.0, 0.3, 0.6
    yield
    yield
    shot(window, "depth_on")
    state["show_depth"] = True
    yield
    yield
    shot(window, "depth_buffer")
    state["show_depth"] = False
    state["depth_test"] = False
    yield
    yield
    shot(window, "depth_off")
    state["depth_test"] = True
    state["selected_pixel"] = None

    # click: the pixel at the middle of the window's image, then a button
    io: typing.Any = g["imgui"].get_io()

    def click(x: float, y: float) -> Iterator[None]:
        for down in (False, True, False):
            events.append((x, y, down))
            yield
        yield

    # the window is 480 wide at (display width - 500, 40); its image starts
    # 151 down, with 23-pixel cells (read off the "finished" screenshot)
    left: float = io.display_size.x - 500
    # each skipped triangle adds a line of text above the image
    image_top: float = (
        191
        + len(g["raster"].skipped)
        * g["imgui"].get_text_line_height_with_spacing()
    )
    yield from click(left + 8 + 23 * 5.5, image_top + 23 * 5.5)
    check(
        "clicking a pixel selects it",
        state["selected_pixel"] == (5, 4),
        state["selected_pixel"],
    )
    shot(window, "clicked")
    yield from click(left + 268, 81)
    check("Face NDC moves the view", g["camera"].r == 4.0, g["camera"].r)
    yield
    shot(window, "faced")
    compare("facing NDC")
    state["selected_pixel"] = (7, 3)
    state["selected_triangle"] = 0
    yield
    yield
    shot(window, "faced_outside")
    state["selected_pixel"] = (5, 4)
    yield from click(left + 8 + 23 * 5.5, image_top + 23 * 5.5)
    check("clicking it again clears it", state["selected_pixel"] is None)
    state["time"] = start + 10.0 / state["tests_per_second"]
    yield from click(left + 160, 81)
    check("Test > steps one", g["raster"].finished() == 12)
    yield from click(left + 105, 81)
    yield from click(left + 105, 81)
    check("< Test steps back", g["raster"].finished() == 10)
    state["time"] = g["walk_end"]() + 0.5
    yield from click(left + 105, 81)
    check(
        "< Test from the end shows the last test",
        g["shown_test"]() is g["raster"].tests[-1],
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
        state["time"] = g["walk_end"]() + 0.5
        yield
        yield from plays(f"Replay, paused={paused}", "plays")
        check("Replay starts over", state["time"] < start + 2.0)
    state["paused"] = True
    state["time"] = g["walk_end"]() + 0.5
    yield

    # the option, the camera and the size each redo the tests
    state["time"] = start + 1.0
    state["bounding_box_only"] = True
    yield
    check(
        "the bounding box is faster and restarts",
        len(g["raster"].tests) < total and state["time"] == start,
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
    g["controls"].py = 0.0
    g["controls"].pz = 20.0
    g["controls"].rot_y = np.radians(25.0)
    g["controls"].rot_x = np.radians(15.0)
    g["controls"].apply()
    yield
    compare("moved camera")
    compare_with_opengl(g, "moved camera")
    g["standard_objects"].frustum.field_of_view = 70.0
    yield
    compare("wider field of view")
    compare_with_opengl(g, "wider field of view")
    g["standard_objects"].frustum.field_of_view = 45.0
    state["fb_w"] = state["fb_h"] = 40
    g["standard_objects"].frustum.aspect_ratio = 1.0
    began = time.perf_counter()
    yield
    print(f"40x40 rebuild frame: {time.perf_counter() - began:.2f} s")
    compare("40x40")
    compare_with_opengl(g, "40x40")
    state["time"] = g["walk_end"]() + 0.5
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
