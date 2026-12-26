"""Take the rasterizing out of modelviewperspectiveprojection.py.

rasterize.py, a copy made before this ran, keeps it. A second run changes nothing.
"""

import pathlib
import re

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
DEMO: pathlib.Path = (
    ROOT
    / "src/programming3dcomputergraphics/mvpvisualization"
    / "modelviewperspectiveprojection.py"
)


class Source:
    """The demo's text, edited in place."""

    def __init__(self, text: str) -> None:
        self.text: str = text

    def replace(self, old: str, new: str) -> None:
        assert self.text.count(old) == 1, (old, self.text.count(old))
        self.text = self.text.replace(old, new)

    def cut(self, start: str, end: str, new: str = "") -> None:
        """Replace from ``start`` up to, not including, ``end``."""
        assert self.text.count(start) == 1, (start, self.text.count(start))
        first: int = self.text.index(start)
        last: int = self.text.index(end, first)
        self.text = self.text[:first] + new + self.text[last:]


def main() -> None:
    """Edit the demo."""
    s: Source = Source(DEMO.read_text())
    if "def build_raster" not in s.text:
        return

    s.cut(
        "mechanisms.\n\nOnce the scene is in NDC",
        "import dataclasses",
        'mechanisms."""\n\n',
    )
    s.replace("import dataclasses\n", "")
    s.replace("from gacalc import g2\n", "")
    # Projection stays: the vertex labels project on the CPU with it
    s.cut(
        "from programming3dcomputergraphics.framebuffer.fragmenttests import (",
        "from programming3dcomputergraphics.mathutils",
        "from programming3dcomputergraphics.framebuffer.fragmenttests import (\n"
        "    Projection,\n)\n",
    )
    start: int = s.text.index("def current_projection() -> Projection:")
    projection: str = s.text[start : s.text.index("def build_raster()", start)]

    # the camera and the objects as they were before the rasterizing
    s.cut(
        "# Where the virtual camera starts.",
        "camera_edge: cayleygraph.Edge",
    )
    s.replace(
        '("T", translate(b=Vector(*CAMERA_POSITION))),',
        '("T", translate(b=Vector(-1.5, 0.0, 8.5))),',
    )
    s.replace(
        '("R_y", rotate_y(CAMERA_ROT_Y)),',
        '("R_y", rotate_y(math.radians(25.0))),',
    )
    s.replace(
        '("R_x", rotate_x(CAMERA_ROT_X)),',
        '("R_x", rotate_x(math.radians(15.0))),',
    )
    s.replace("math.radians(75.0)", "math.radians(45.0)")
    s.replace("math.radians(285.0)", "math.radians(30.0)")
    s.replace(
        "    px=CAMERA_POSITION[0],\n    py=CAMERA_POSITION[1],\n"
        "    pz=CAMERA_POSITION[2],\n    rot_y=CAMERA_ROT_Y,\n"
        "    rot_x=CAMERA_ROT_X,\n",
        "    px=-1.5,\n    py=0.0,\n    pz=8.5,\n"
        "    rot_y=math.radians(25.0),\n    rot_x=math.radians(15.0),\n",
    )

    s.cut(
        "# --- rasterizing: is each fragment",
        "# --- GL setup",
        "EPILOGUE_START: float = PROLOGUE_DUR + DEMO_DUR\n"
        "TOTAL_DUR: float = (\n"
        "    EPILOGUE_START + EPILOGUE_WARP + EPILOGUE_TRANSLATE + EPILOGUE_HOLD\n"
        ")\n\n",
    )
    s.cut('    "bounding_box_only": False,', "}\nwin_state")
    s.cut(
        "# The triangles drawn over the pixel grid to show one test;",
        "def demo_steps() -> list[Step]:",
    )
    s.replace(
        "def demo_steps() -> list[Step]:",
        projection + "def demo_steps() -> list[Step]:",
    )
    s.cut(
        "        # the tests are discrete already, and have a clock of their own",
        '        morph("NDC -> Framebuffer: scale"',
    )
    s.cut("def shown_test() -> FragmentTest | None:", "def frame(w: int, h: int)")
    s.replace(
        "        elif key == glfw.KEY_B:\n            _toggle_framebuffer()\n", ""
    )
    s.cut("def _toggle_framebuffer() -> None:", "# camera moves in cameraspace")
    s.cut(
        '        cayley_gl.menu_action(\n            "Show Framebuffer",',
        '        _, state["line_width"] = imgui.slider_float(',
    )
    s.cut(
        "        def raster_group(t: float)",
        "        def jump(start: float) -> None:",
    )
    s.replace("        cayley_gl.render_tree(raster_group(t), jump)\n", "")
    s.cut(
        "    update_raster()\n",
        "    # the clock, or the end of its step",
    )
    s.cut(
        "    # test: the fragment test to show",
        "    if steps.enabled:\n        labels.draw",
    )
    s.replace('    "show_fb": True,\n', "")

    # epilogue_start() was a function because the number of tests moved it
    s.text = s.text.replace("epilogue_start()", "EPILOGUE_START")
    s.text = s.text.replace("total_duration()", "TOTAL_DUR")
    s.text = re.sub(r"\n{4,}", "\n\n\n", s.text)
    DEMO.write_text(s.text)


if __name__ == "__main__":
    main()
