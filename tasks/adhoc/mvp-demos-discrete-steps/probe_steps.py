#!/usr/bin/env python
# Copyright (c) 2026 William Emerison Six
# ruff: noqa: T201 -- a command-line report: printing is its output
"""Drive one mvp demo in discrete steps and check it, headlessly.

Runs the demo in this process with ``glfw.swap_buffers`` wrapped, so the script
below sees every drawn frame.  It presses the demo's real keys and checks that
each step shows one picture for as long as the clock is in it, and that it is
the picture the animation shows once the step is over.

Usage: ``probe_steps.py DEMO OUTPUT_DIRECTORY``, for example ``modelview``.
Needs an X display and no Wayland socket.
"""

import pathlib
import runpy
import sys
import typing
from collections.abc import Iterator

import glfw
import numpy as np
import OpenGL.GL as GL
from gacalc.gl.cayley_gl import imgui
from PIL import Image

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
    steps: list[typing.Any] = controls._steps()

    def press(key: int) -> None:
        g["on_key"](window, key, 0, glfw.PRESS, 0)

    def picture() -> Iterator[None]:
        yield
        yield
        shots.append(pixels(window))

    # they appear when they are typeset, which would change a picture
    g["labels"].enabled = False
    shots: list[np.ndarray] = []
    press(glfw.KEY_RIGHT)
    check("the arrows do nothing without the option", state["time"] < 1.0)
    press(glfw.KEY_T)
    check("T turns it on, paused", controls.enabled and state["paused"])
    state["time"] = 0.0
    yield
    yield
    for index, step in enumerate(steps):
        press(glfw.KEY_RIGHT)
        yield
        yield
        yield
        Image.fromarray(pixels(window)[::-1]).save(
            OUT / f"{NAME}-{index + 1:02d}.png"
        )
        check(f"Right goes to step {index}", state["time"] == step.start)
        if step.continuous:
            continue
        # without the panels, whose text and highlight may differ
        window_drawn: typing.Any = controls.window
        controls.window = lambda options=None: None
        g["win_state"].show_graph = False
        shots.clear()
        yield from picture()
        state["time"] = step.start + 0.7 * (step.end - step.start)
        yield from picture()
        shown: float = controls.shown_time()
        controls.enabled = False
        yield from picture()
        state["time"] = shown
        yield from picture()
        controls.enabled = True
        check(f"{step.label}: one picture", bool((shots[0] == shots[1]).all()))
        check(
            f"{step.label}: the animation's picture after the step",
            bool((shots[0] == shots[3]).all()),
        )
        if (shots[0] == shots[2]).all():
            print("note", NAME, step.label, "looks the same part way")
        state["time"] = step.start
        controls.window = window_drawn
        g["win_state"].show_graph = True
    last: float = state["time"]
    press(glfw.KEY_RIGHT)
    check("Right stops at the last step", state["time"] == last)
    for _ in steps:
        press(glfw.KEY_LEFT)
    check("Left goes back to the start", state["time"] == 0.0)
    yield

    # play: the pictures change only from step to step
    # (without the window, which takes a frame more to fit a longer label)
    g["win_state"].show_graph = False
    controls.window = lambda options=None: None
    press(glfw.KEY_RIGHT)
    press(glfw.KEY_SPACE)
    state["speed"] = 20.0
    different: int = 1
    yield
    before: np.ndarray = pixels(window)
    for _ in range(40):
        yield
        after: np.ndarray = pixels(window)
        different += bool((after != before).any())
        before = after
    index = sum(s.start <= state["time"] for s in steps)
    check(
        "Resume plays step by step",
        1 < different <= index + 1,
        f"{different} pictures, at step {index}",
    )
    press(glfw.KEY_T)
    check("T returns to the animation", not controls.enabled)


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
