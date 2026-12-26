"""Run modelviewperspectiveprojection.py headlessly and save a picture at several
times, in continuous and in discrete steps.

Usage: smoke.py OUTPUT_DIRECTORY (under Xvfb, in the project's image).
"""

import pathlib
import runpy
import sys
import time as time_module
import typing

import glfw
import numpy as np
import OpenGL.GL as GL
from PIL import Image

OUT: pathlib.Path = pathlib.Path(sys.argv[1])
DEMO: pathlib.Path = (
    pathlib.Path(__file__).resolve().parents[3]
    / "src/programming3dcomputergraphics/mvpvisualization"
    / "modelviewperspectiveprojection.py"
)
glfw.init_hint(glfw.PLATFORM, glfw.PLATFORM_X11)
swap: typing.Callable[[typing.Any], None] = glfw.swap_buffers
frames: list[int] = [0]


def hooked(window: typing.Any) -> None:
    """Every few frames, save the picture and move the clock on."""
    frames[0] += 1
    demo: dict[str, typing.Any] = sys._getframe(2).f_globals
    total: float = demo["TOTAL_DUR"]
    # (name, time, discrete steps)
    stops: list[tuple[str, float, bool]] = [
        ("start", 0.0, False),
        ("in_ndc", demo["EPILOGUE_START"] - 0.5, False),
        ("end", total, False),
        ("end_discrete", total, True),
    ]
    index: int = frames[0] // 8
    if frames[0] % 8 == 7:
        w: int
        h: int
        w, h = glfw.get_framebuffer_size(window)
        data: bytes = GL.glReadPixels(0, 0, w, h, GL.GL_RGB, GL.GL_UNSIGNED_BYTE)
        picture: np.ndarray = np.frombuffer(data, dtype=np.uint8).reshape(h, w, 3)
        Image.fromarray(picture[::-1]).save(OUT / f"{stops[index][0]}.png")
        print("saved", stops[index][0])
        if index + 1 == len(stops):
            glfw.set_window_should_close(window, True)
            return
    name: str
    time: float
    discrete: bool
    name, time, discrete = stops[min((frames[0] + 1) // 8, len(stops) - 1)]
    demo["state"]["time"] = time
    demo["state"]["paused"] = True
    demo["steps"].enabled = discrete
    if discrete:
        time_module.sleep(3)  # the labels are typeset in the background
    swap(window)


glfw.swap_buffers = hooked
runpy.run_path(str(DEMO), run_name="__main__")
