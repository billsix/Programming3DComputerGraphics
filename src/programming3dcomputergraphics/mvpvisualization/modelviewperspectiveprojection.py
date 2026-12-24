# Copyright (c) 2018-2026 William Emerison Six
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.

"""modelviewperspectiveprojection, on the Cayley-graph engine.

The full demo: object placement, the world->camera inverse, the camera drawn as
object with its frustum, the GPU perspective squash, both imgui trees, the
editable virtual camera, frustum sliders, and focus buttons.  ALL of that
choreography + panel is OWNED HERE; ``cayley_gl`` supplies only the generic
mechanisms.

Once the scene is in NDC it is rasterized: each fragment is tested against each
triangle with three wedge products of NDC vectors, and the "Framebuffer" window
lights up the ones that are inside."""

import dataclasses
import math
import sys
import typing
from collections.abc import Callable, Sequence
from enum import Enum, auto

import glfw
import numpy as np
import OpenGL.GL as GL
from gacalc import g2
from gacalc.cayley import (
    cayleygraph,
    cayleyscene,
)
from gacalc.g3 import Vector
from gacalc.gl import (
    SHADER_DIR,
    cayley_gl,
)
from gacalc.gl import _pipeline as _p
from gacalc.gl import matrix_stack as ms
from gacalc.transforms import (
    InvertibleFunction,
    compose,
    inverse,
    scale_non_uniform,
    translate,
)

from programming3dcomputergraphics.framebuffer.fragmenttests import (
    DepthTest,
    EdgeTest,
    FragmentTest,
    Projection,
    Triangle,
    depth_tests,
    pixel_center,
    wedge_tests,
)
from programming3dcomputergraphics.mathutils import rotate_x, rotate_y, rotate_z
from programming3dcomputergraphics.mvpvisualization.stepcontrols import (
    StepControls,
)
from programming3dcomputergraphics.mvpvisualization.vertexlabels import (
    VertexLabels,
)
from programming3dcomputergraphics.util.stepping import Step, timeline_steps
from programming3dcomputergraphics.util.vertexvalues import (
    Stage,
    camera_stage,
    ndc_stage,
)

if typing.TYPE_CHECKING:
    # glfw types every window parameter as `_GLFWwindowPointerT`; it is private
    # and absent at runtime, so alias it here for the annotations below.
    from glfw import _GLFWwindowPointerT

    GLFWWindow: typing.TypeAlias = _GLFWwindowPointerT


# imgui via cayley_gl so glfw + OpenGL.GL import BEFORE imgui_bundle (its own GL
# loader must come after, or PyOpenGL's context tracking breaks at window
# setup).
imgui: typing.Any = cayley_gl.imgui


# --- the scene, declared -- spaces are enum members; the whole (immutable,
# acyclic) graph is passed at once.  The camera edge is named so the editable
# virtual camera can rewrite its Steps' fn in place.
class Space(Enum):
    world = auto()
    paddle1 = auto()
    square = auto()
    paddle2 = auto()
    camera = auto()


# Where the virtual camera starts.  From here paddle1 is in front of part of the
# square, which is drawn after it, so the depth test has something to decide.
CAMERA_POSITION: tuple[float, float, float] = (-14.0, 3.5, 5.5)
CAMERA_ROT_Y: float = math.radians(-60.0)
CAMERA_ROT_X: float = math.radians(-20.0)

camera_edge: cayleygraph.Edge = cayleygraph.Edge(
    src=Space.camera,
    dst=Space.world,
    steps=[
        ("T", translate(b=Vector(*CAMERA_POSITION))),
        ("R_y", rotate_y(CAMERA_ROT_Y)),
        ("R_x", rotate_x(CAMERA_ROT_X)),
    ],
)

graph: cayleygraph.CayleyGraph = cayleygraph.CayleyGraph(
    [
        cayleygraph.Edge(
            src=Space.paddle1,
            dst=Space.world,
            steps=[
                ("T", translate(b=Vector(-9.0, 1.0, 0.0))),
                ("R_z", rotate_z(math.radians(45.0))),
            ],
        ),
        cayleygraph.Edge(
            src=Space.square,
            dst=Space.paddle1,
            steps=[
                ("T_-Z", translate(b=Vector(0.0, 0.0, -5.0))),
                ("R_Z", rotate_z(math.radians(30.0))),
                ("T_X", translate(b=Vector(1.5, 0.0, 0.0))),
                ("R2_Z", rotate_z(math.radians(90.0))),
            ],
        ),
        cayleygraph.Edge(
            src=Space.paddle2,
            dst=Space.world,
            steps=[
                ("T", translate(b=Vector(9.0, 0.5, 0.0))),
                ("R_z", rotate_z(math.radians(-20.0))),
            ],
        ),
        camera_edge,
    ]
)

scene: cayleyscene.Scene = cayleyscene.Scene(
    graph=graph,
    root=Space.world,
    coordinate_frames=[
        cayleyscene.CoordinateFrame(
            space=Space.paddle1,
            parent=Space.world,
            geometry="paddle1",
            dwell_before=2.0,
        ),
        cayleyscene.CoordinateFrame(
            space=Space.square,
            parent=Space.paddle1,
            geometry="square",
        ),
        cayleyscene.CoordinateFrame(
            space=Space.paddle2,
            parent=Space.world,
            geometry="paddle2",
        ),
        cayleyscene.CoordinateFrame(
            space=Space.camera,
            parent=Space.world,
            geometry=None,
            dwell_before=5.0,
        ),
    ],
    to_ndc=[
        cayleyscene.InverseOperations(
            from_space=Space.world,
            to_space=Space.camera,
            group_title="World->Camera",
        ),
        cayleyscene.NonInvertibleTransformation(
            group_title="Frustum->Rectangular Prism",
            step_labels=["Squash X", "Squash Y"],
            dwell_before=10.0,
        ),
        cayleyscene.NonInvertibleTransformation(
            group_title="Ortho, Rectangular Prism->NDC",
            step_labels=["T - Center", "Scale"],
        ),
    ],
    end_dwell=5.0,
)
animation: cayleyscene.Animation = cayleyscene.Animation(scene)
controls: cayleyscene.CameraControls = cayleyscene.CameraControls(
    translate_step=camera_edge.steps[0],
    rot_y_step=camera_edge.steps[1],
    rot_x_step=camera_edge.steps[2],
    px=CAMERA_POSITION[0],
    py=CAMERA_POSITION[1],
    pz=CAMERA_POSITION[2],
    rot_y=CAMERA_ROT_Y,
    rot_x=CAMERA_ROT_X,
)
DRAW: dict[Space, str] = {
    Space.paddle1: "paddle1",
    Space.square: "square",
    Space.paddle2: "paddle2",
}
# (button label, node to center on; None centers on the origin / NDC)
FOCUS: list[tuple[str, Space | None]] = [
    ("NDC", None),
    ("Paddle1", Space.paddle1),
    ("Square", Space.square),
    ("Paddle2", Space.paddle2),
    ("Camera", Space.camera),
]
# center_on sentinel for the framebuffer itself (not a graph node): the
# "View From -> Framebuffer" option, selectable only once the framebuffer has
# settled back at its original bottom-left space (see imgui_menubar / frame).
FB_FOCUS: str = "framebuffer"

# --- framebuffer <-> NDC bracket -------------------------------------------
# A student asked why the raster warps when the framebuffer's aspect ratio
# differs from NDC's.  Answer it by SHOWING it: bracket the existing demo with
# a framebuffer<->NDC warp.  A configurable W x H pixel grid (default 20x10) in
# world space, starting with its bottom-left corner at the origin.  Step 1
# translates it to centred (x in +-W/2, y in +-H/2 -- 20x10 is a 2:1 box).
# Then it warps in x,y into the [-1,1] NDC square (x and y scaled by DIFFERENT
# amounts, 1/10 vs 1/5 -- that inequality IS the warp), then extrudes in z to
# the NDC cube, which STAYS on screen (coincident with the NDC cube) while the
# demo runs unchanged; afterwards the framebuffer and the squashed scene warp
# back out together -- NDC square -> prism (aspect) then centre -> bottom-left
# origin (the glViewport scale+offset).  The pixel W/H also drives the demo's
# own frustum aspect, so it is one number everywhere.
FB_W_DEFAULT: int = 20
FB_H_DEFAULT: int = 10
PROLOGUE_HOLD: float = 2.0  # show the flat grid before it starts moving
MORPH_DUR: float = scene.step_duration  # each warp phase, at the demo's tempo
PROLOGUE_DUR: float = PROLOGUE_HOLD + 3.0 * MORPH_DUR  # translate/warp/extrude
DEMO_DUR: float = animation.timeline.duration  # the untouched existing demo
EPILOGUE_WARP: float = MORPH_DUR  # NDC square -> centred prism (un-warp aspect)
EPILOGUE_TRANSLATE: float = MORPH_DUR  # centre -> framebuffer bottom-left
EPILOGUE_HOLD: float = 3.0

# --- rasterizing: is each fragment inside each triangle? -------------------
# With the scene in NDC, and before the epilogue warps it to the framebuffer,
# this phase tests the fragments one at a time.  Its length depends on how many
# tests there are, so the epilogue has no constant start (see epilogue_start).
RASTER_START: float = PROLOGUE_DUR + DEMO_DUR
RASTER_HOLD: float = 3.0  # keep the finished framebuffer on screen
# The colors cayley_gl.build_standard gives the meshes.
MESH_COLORS: dict[Space, tuple[float, float, float]] = {
    Space.paddle1: (0.578123, 0.0, 1.0),
    Space.square: (0.0, 0.0, 1.0),
    Space.paddle2: (1.0, 1.0, 0.0),
}
MESH_VERTICES: dict[Space, np.ndarray] = {
    Space.paddle1: _p.paddle_vertices,
    Space.square: _p.square_vertices,
    Space.paddle2: _p.paddle_vertices,
}
# The sign of a wedge product, as a color: counter-clockwise, clockwise.
POSITIVE_COLOR: tuple[float, float, float] = (0.2, 0.9, 0.3)
NEGATIVE_COLOR: tuple[float, float, float] = (1.0, 0.3, 0.2)

# --- GL setup --------------------------------------------------------------

# This file is a program, not a module: from here on it acquires resources (a
# window, a GL context) and then runs its own loop.  A tool that imports it to
# inspect it stops here instead of opening a window.
if __name__ != "__main__":
    sys.exit(
        "this is a visualization, run it directly rather than importing it"
    )


window, impl, imguiio = cayley_gl.setup(
    "Model View Perspective Projection (Cayley)"
)
camera: _p.Camera = cayley_gl.make_camera()
cayley_gl.install_scroll(window, imguiio, camera)
standard_objects: cayley_gl.StandardObjects = cayley_gl.build_standard(
    shader_dir=SHADER_DIR,
    animated=True,
    project="project_perspective.glsl",
    frustum=cayley_gl.Frustum(aspect_ratio=FB_W_DEFAULT / FB_H_DEFAULT),
)
# gacalc's draw_mesh uploads a fixed field of view and aspect ratio (45 degrees
# and 1) whenever the pipeline has a field-of-view uniform, so the placed meshes
# would not be squashed by this demo's frustum.  Keep the uniform's location and
# hide it from draw_mesh; frame() uploads the frustum's own values.
MESH_FOV_LOCATION: int = standard_objects.triangle_pipeline.u_fov
standard_objects.triangle_pipeline = dataclasses.replace(
    standard_objects.triangle_pipeline,
    u_fov=-1,
)

state: dict[str, typing.Any] = {
    "time": 0.0,
    "speed": 1.0,
    "paused": False,
    "mouse": None,
    "line_width": 2.0,
    "center_on": None,
    "fb_w": FB_W_DEFAULT,
    "fb_h": FB_H_DEFAULT,
    "show_fb": True,
    "bounding_box_only": False,
    "depth_test": True,
    "show_depth": False,  # the depth buffer, instead of the color buffer
    "tests_per_second": 20.0,
    "selected_pixel": None,  # (x, y), or None to follow the test being done
    "selected_triangle": 0,  # which triangle's test of that pixel is drawn
}
win_state: cayley_gl.WindowState = cayley_gl.WindowState()


# --- framebuffer grid mesh + its prologue/epilogue morph -------------------
# The mesh is the prism form (x,y in +-half extent, z in [-1,1]); it is drawn
# only in the prologue/epilogue, morphed each frame by a scale matrix.  It
# reuses the static cube pipeline (uniform-colour lines), so its model matrix
# maps the mesh vertices directly.  A DYNAMIC VBO lets W/H be re-configured.
def _grid_vertices() -> np.ndarray:
    return cayley_gl.framebuffer_grid_lines(
        state["fb_w"],
        state["fb_h"],
        state["fb_w"] / 2.0,
        state["fb_h"] / 2.0,
    )


_grid_verts: np.ndarray = _grid_vertices()
_grid_vbo: int = _p.make_vbo(_grid_verts, usage=GL.GL_DYNAMIC_DRAW)
grid: dict[str, int] = {
    "vbo": _grid_vbo,
    "vao": _p.make_vao(
        [
            _p.AttribSpec(
                vbo=_grid_vbo,
                location=standard_objects.cube_pipeline.attr_position,
                size=_p.floats_per_vertex,
                layout=(0, 0),
            )
        ]
    ),
    "n": _grid_verts.size // _p.floats_per_vertex,
}


# The triangles drawn over the pixel grid to show one test; re-uploaded
# whenever it is drawn.
_overlay_vbo: int = _p.make_vbo(
    np.zeros(_p.floats_per_vertex, dtype=np.float32),
    usage=GL.GL_DYNAMIC_DRAW,
)
_overlay_vao: int = _p.make_vao(
    [
        _p.AttribSpec(
            vbo=_overlay_vbo,
            location=standard_objects.cube_pipeline.attr_position,
            size=_p.floats_per_vertex,
            layout=(0, 0),
        )
    ]
)


# --- the fragment tests ----------------------------------------------------
@dataclasses.dataclass
class Raster:
    """Every fragment test for one camera, frustum and framebuffer size.

    Attributes:
        inputs: the values the tests were computed from.
        spaces: for each triangle, the space whose mesh it belongs to.
        names: for each triangle, its name in the windows.
        skipped: the names of triangles with a vertex behind the camera.
        tests: the tests, in the order they are shown.
        depth_tests: the depth tests of the fragments inside a triangle, with
            the depth test on (True) and off (False).
    """

    inputs: tuple[float, ...]
    spaces: list[Space]
    names: list[str]
    skipped: list[str]
    tests: list[FragmentTest]
    depth_tests: dict[bool, list[DepthTest]]

    def finished(self) -> int:
        """How many tests have been shown at the current time.

        It is worked out from the clock, not counted, so restarting, jumping
        and playing backwards all show the right pixels.
        """
        # the small amount keeps a time set to exactly one test's start from
        # rounding down to the test before it
        elapsed: float = state["time"] - RASTER_START + 1e-6
        if elapsed < 0.0:
            return 0
        return min(
            len(self.tests),
            math.floor(elapsed * state["tests_per_second"]) + 1,
        )


def raster_inputs() -> tuple[float, ...]:
    fr: cayley_gl.Frustum | None = standard_objects.frustum
    assert fr is not None  # this scene always has a perspective frustum
    return (
        controls.px,
        controls.py,
        controls.pz,
        controls.rot_x,
        controls.rot_y,
        fr.field_of_view,
        fr.near_z,
        fr.far_z,
        fr.aspect_ratio,
        state["fb_w"],
        state["fb_h"],
        state["bounding_box_only"],
    )


def current_projection() -> Projection:
    """The demo's frustum, for projecting on the CPU."""
    fr: cayley_gl.Frustum | None = standard_objects.frustum
    assert fr is not None  # this scene always has a perspective frustum
    return Projection(
        field_of_view=fr.field_of_view,
        near_z=fr.near_z,
        far_z=fr.far_z,
        aspect_ratio=fr.aspect_ratio,
    )


def build_raster() -> Raster:
    """Project the scene's triangles on the CPU and test every fragment.

    The shader's projected vertices never leave the GPU, so they are computed
    again here.
    """

    def flat(v: Vector) -> g2.Vector:
        return g2.Vector(float(v.coeff_e_1), float(v.coeff_e_2))

    projection: Projection = current_projection()
    triangles: list[Triangle] = []
    spaces: list[Space] = []
    names: list[str] = []
    skipped: list[str] = []
    vertex_depths: list[tuple[float, float, float]] = []
    for space, vertices in MESH_VERTICES.items():
        # modelspace -> camera space, once every step of the demo is done
        to_camera: InvertibleFunction = compose(
            [
                animation.inverse_transform(DEMO_DUR),
                animation.transform(space, DEMO_DUR),
            ]
        )
        for number, corners in enumerate(vertices.reshape(-1, 3, 3), start=1):
            name: str = f"{DRAW[space]} triangle {number}"
            in_camera: list[Vector] = [
                to_camera(Vector(*(float(c) for c in corner)))
                for corner in corners
            ]
            if any(float(v.coeff_e_3) >= 0.0 for v in in_camera):
                skipped.append(name)
                continue
            v1: Vector
            v2: Vector
            v3: Vector
            v1, v2, v3 = map(projection.to_ndc, in_camera)
            # the inside test has only x and y; the depth test needs z
            vertex_depths.append(
                (
                    float(v1.coeff_e_3),
                    float(v2.coeff_e_3),
                    float(v3.coeff_e_3),
                )
            )
            triangles.append((flat(v1), flat(v2), flat(v3)))
            spaces.append(space)
            names.append(name)
    tests: list[FragmentTest] = wedge_tests(
        triangles,
        state["fb_w"],
        state["fb_h"],
        bounding_box_only=state["bounding_box_only"],
    )
    return Raster(
        inputs=raster_inputs(),
        spaces=spaces,
        names=names,
        skipped=skipped,
        tests=tests,
        depth_tests={
            enabled: depth_tests(tests, vertex_depths, enabled=enabled)
            for enabled in (True, False)
        },
    )


raster: Raster = build_raster()


def update_raster() -> None:
    """Redo the tests if anything they depend on has changed.

    The tests shown so far were for the old values, so a walk in progress goes
    back to its first test.  After the walk, the clock stays at the same point
    of the epilogue, whose start moves with the number of tests.
    """
    global raster
    if raster.inputs == raster_inputs():
        return
    # after_walk: how long ago the last test was over; negative before that
    after_walk: float = state["time"] - walk_end()
    raster = build_raster()
    if after_walk >= 0.0:
        state["time"] = walk_end() + after_walk
    else:
        state["time"] = min(state["time"], RASTER_START)
    state["selected_pixel"] = None


def walk_end() -> float:
    """The time at which the last fragment test is over."""
    return RASTER_START + len(raster.tests) / state["tests_per_second"]


def epilogue_start() -> float:
    return walk_end() + RASTER_HOLD


def total_duration() -> float:
    return epilogue_start() + EPILOGUE_WARP + EPILOGUE_TRANSLATE + EPILOGUE_HOLD


def demo_steps() -> list[Step]:
    """Every step, from the framebuffer to NDC and back to the framebuffer."""

    def morph(label: str, start: float) -> Step:
        return Step(label, start, start + MORPH_DUR)

    return [
        morph("Framebuffer: translate to center", PROLOGUE_HOLD),
        morph("Framebuffer: warp to NDC square", PROLOGUE_HOLD + MORPH_DUR),
        morph("Framebuffer: extrude in Z", PROLOGUE_HOLD + 2.0 * MORPH_DUR),
        *timeline_steps(animation.timeline, offset=PROLOGUE_DUR),
        # the tests are discrete already, and have a clock of their own
        Step(
            "Fragments inside each triangle",
            RASTER_START,
            walk_end(),
            continuous=True,
        ),
        morph("NDC -> Framebuffer: scale", epilogue_start()),
        morph(
            "NDC -> Framebuffer: center -> bottom-left",
            epilogue_start() + EPILOGUE_WARP,
        ),
    ]


def _place(hw: float, hh: float) -> InvertibleFunction:
    """Centre -> framebuffer bottom-left origin (offset by half-extents)."""
    return translate(b=Vector(hw, hh, 0.0))


def _epilogue_ndc_to_fb(t: float) -> InvertibleFunction:
    """The epilogue's NDC -> framebuffer transform (the viewport map).

    Scale the NDC square out to the prism by the half-extents, then
    translate to the bottom-left origin -- two phases, animated LINEARLY.
    Used for BOTH the grid and the scene, so they follow one curve and
    stay coincident.

    We build the NDC->framebuffer scale directly
    (``scale_non_uniform(hw, hh, 1)`` -- the half-extents) rather than
    ``inverse(_warp).at(t)`` on purpose: gacalc's
    ``inverse(f).at(t) == inverse(f.at(t))`` is a RECIPROCAL curve (an
    ease-in), which is asymmetric with the linear forward prologue.
    Linear matches the prologue and reads as the plain
    scale-then-translate viewport transform.  (Still gacalc + realized
    via ``to_matrix`` at the GL boundary; ``inverse()`` is used
    elsewhere -- the center-on frame.)
    """
    hw: float = state["fb_w"] / 2.0
    hh: float = state["fb_h"] / 2.0
    epi: float = epilogue_start()
    r_scale: float = cayleyscene.interp(t, epi, EPILOGUE_WARP)
    r_trans: float = cayleyscene.interp(
        t,
        epi + EPILOGUE_WARP,
        EPILOGUE_TRANSLATE,
    )
    return compose(
        [
            _place(hw, hh).at(r_trans),
            scale_non_uniform(hw, hh, 1.0).at(r_scale),
        ]
    )


steps: StepControls = StepControls(state, demo_steps)


def label_stages() -> list[Stage]:
    """The spaces the labels show after world space."""

    def project(
        ratios: Sequence[float],
    ) -> Callable[[Vector], Vector | None]:
        return lambda position: (
            current_projection().squash(position, ratios)
            if float(position.coeff_e_3) < 0.0
            else None  # behind the camera
        )

    return [
        camera_stage(animation),
        ndc_stage(animation, project),
        # after the scene's own timeline, so it reads the demo's clock
        Stage(
            "framebuffer",
            lambda _: _epilogue_ndc_to_fb(steps.shown_time()),
            lambda _: cayleyscene.interp(
                steps.shown_time(),
                epilogue_start(),
                EPILOGUE_WARP + EPILOGUE_TRANSLATE,
            ),
        ),
    ]


labels: VertexLabels = VertexLabels(animation, DRAW, stages=label_stages())


def _toggle_pause() -> None:
    state["paused"] = not state["paused"]


def _restart() -> None:
    state["time"] = 0.0


def _toggle_graph() -> None:
    win_state.show_graph = not win_state.show_graph


def _toggle_framebuffer() -> None:
    state["show_fb"] = not state["show_fb"]


# camera moves in cameraspace (px/pz adjusted by the heading rot_y), shared by
# the Camera menu actions and the WASD keys.
def _cam_forward() -> None:  # -Z cameraspace
    controls.px -= math.sin(controls.rot_y)
    controls.pz -= math.cos(controls.rot_y)
    controls.apply()


def _cam_back() -> None:  # +Z cameraspace
    controls.px += math.sin(controls.rot_y)
    controls.pz += math.cos(controls.rot_y)
    controls.apply()


def _cam_left() -> None:  # -X cameraspace
    controls.px -= math.cos(controls.rot_y)
    controls.pz += math.sin(controls.rot_y)
    controls.apply()


def _cam_right() -> None:  # +X cameraspace
    controls.px += math.cos(controls.rot_y)
    controls.pz -= math.sin(controls.rot_y)
    controls.apply()


def imgui_menubar() -> None:

    def _focus(node: Space | str | None) -> None:
        state["center_on"] = node

    def rebuild_framebuffer() -> None:
        """Re-upload the pixel grid and re-derive the frustum aspect after the
        configured pixel W/H changed -- one number drives both the grid and the
        demo's own perspective squash."""
        verts: np.ndarray = _grid_vertices()
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, grid["vbo"])
        GL.glBufferData(
            GL.GL_ARRAY_BUFFER,
            _p.glfloat_size * verts.size,
            verts,
            GL.GL_DYNAMIC_DRAW,
        )
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, 0)
        grid["n"] = verts.size // _p.floats_per_vertex
        fr: cayley_gl.Frustum | None = standard_objects.frustum
        assert fr is not None  # this scene always has a perspective frustum
        fr.aspect_ratio = state["fb_w"] / state["fb_h"]
        standard_objects.rebuild_frustum()

    if not imgui.begin_main_menu_bar():
        return
    if imgui.begin_menu("File", True):
        cayley_gl.menu_action(
            "Quit",
            "Esc",
            lambda: glfw.set_window_should_close(window, True),
        )
        imgui.end_menu()
    if imgui.begin_menu("Playback", True):
        cayley_gl.menu_action(
            "Resume" if state["paused"] else "Pause",
            "SPACE",
            _toggle_pause,
            selected=state["paused"],
        )
        cayley_gl.menu_action("Restart", "R", _restart)
        steps.menu()
        _, state["speed"] = imgui.slider_float(
            "Sim Speed",
            state["speed"],
            -10.0,
            10.0,
        )
        imgui.menu_item(
            f"t = {state['time']:.1f}s / {total_duration():.0f}s",
            "",
            False,
            False,
        )
        imgui.end_menu()
    if imgui.begin_menu("Camera", True):
        _, camera.r = imgui.slider_float(
            "Camera Radius",
            camera.r,
            10.0,
            1000.0,
        )
        imgui.separator()
        cam_changed: bool = False
        for label, key in (
            ("X_Worldspace", "px"),
            ("Y_Worldspace", "py"),
            ("Z_Worldspace", "pz"),
        ):
            c, v = imgui.slider_float(
                label,
                getattr(controls, key),
                -200.0,
                200.0,
            )
            setattr(controls, key, v)
            cam_changed = cam_changed or c
        c, controls.rot_x = imgui.slider_float(
            "Rot X",
            controls.rot_x,
            -math.pi,
            math.pi,
        )
        cam_changed = cam_changed or c
        c, controls.rot_y = imgui.slider_float(
            "Rot Y",
            controls.rot_y,
            -math.pi,
            math.pi,
        )
        cam_changed = cam_changed or c
        if cam_changed:
            controls.apply()
        imgui.separator()
        cayley_gl.menu_action("Forward (-Z cam)", "W", _cam_forward)
        cayley_gl.menu_action("Back (+Z cam)", "S", _cam_back)
        cayley_gl.menu_action("Left (-X cam)", "A", _cam_left)
        cayley_gl.menu_action("Right (+X cam)", "D", _cam_right)
        imgui.separator()
        fr_changed: bool = False
        fr: cayley_gl.Frustum | None = standard_objects.frustum
        assert fr is not None  # this scene always has a perspective frustum
        c, fr.field_of_view = imgui.slider_float(
            "Frustum FOV",
            fr.field_of_view,
            5.0,
            120.0,
        )
        fr_changed = fr_changed or c
        # Frustum aspect is DERIVED from the framebuffer pixel W/H (see the
        # Framebuffer menu), not set here -- it is one number everywhere.
        c, fr.near_z = imgui.slider_float(
            "Frustum near_z",
            fr.near_z,
            -200.0,
            -1.0,
        )
        fr_changed = fr_changed or c
        c, fr.far_z = imgui.slider_float(
            "Frustum far_z",
            fr.far_z,
            fr.near_z,
            fr.near_z - 500.0,
        )
        fr_changed = fr_changed or c
        if fr_changed:
            standard_objects.rebuild_frustum()
        imgui.end_menu()
    if imgui.begin_menu("Framebuffer", True):
        fb_changed: bool = False
        c, w_px = imgui.input_int("Width (px)", state["fb_w"])
        if c:
            state["fb_w"] = max(4, min(40, w_px))
            fb_changed = True
        c, h_px = imgui.input_int("Height (px)", state["fb_h"])
        if c:
            state["fb_h"] = max(4, min(40, h_px))
            fb_changed = True
        if fb_changed:
            rebuild_framebuffer()
        imgui.separator()
        # Read-only, and spelled out: which way round the ratio goes is easy to
        # forget, so show it as width/height, both fraction and value.
        imgui.menu_item("aspect = width / height", "", False, False)
        imgui.menu_item(
            f"       = {state['fb_w']} / {state['fb_h']} = "
            f"{state['fb_w'] / state['fb_h']:.3f}",
            "",
            False,
            False,
        )
        imgui.end_menu()
    if imgui.begin_menu("View From", True):
        for label, node in FOCUS:
            cayley_gl.menu_action(
                label,
                "",
                lambda node=node: _focus(node),
                selected=(state["center_on"] == node),
            )
        # "Framebuffer" is only selectable once the framebuffer has settled back
        # at its original bottom-left space -- after the epilogue warp AND
        # translate finish.  Derived from the phase durations, so it still
        # means "after the framebuffer is home" if more steps are added later.
        fb_settled: bool = steps.shown_time() >= (
            epilogue_start() + EPILOGUE_WARP + EPILOGUE_TRANSLATE
        )
        cayley_gl.menu_action(
            "Framebuffer",
            "",
            lambda: _focus(FB_FOCUS),
            selected=(state["center_on"] == FB_FOCUS),
            enabled=fb_settled,
        )
        imgui.end_menu()
    if imgui.begin_menu("View", True):
        cayley_gl.menu_action(
            "Fullscreen",
            "F11",
            lambda: cayley_gl.toggle_fullscreen(window, win_state),
            selected=win_state.fullscreen,
        )
        cayley_gl.menu_action(
            "Show Graph",
            "G",
            _toggle_graph,
            selected=win_state.show_graph,
        )
        cayley_gl.menu_action(
            "Show Framebuffer",
            "B",
            _toggle_framebuffer,
            selected=state["show_fb"],
        )
        _, state["line_width"] = imgui.slider_float(
            "Line Width",
            state["line_width"],
            1.0,
            10.0,
        )
        imgui.end_menu()
    imgui.end_main_menu_bar()


def on_key(
    window: "GLFWWindow",
    key: int,
    scancode: int,
    action: int,
    mods: int,
) -> None:
    cayley_gl.common_key(window, win_state, key, action)
    if action not in (glfw.PRESS, glfw.REPEAT):
        return
    if key == glfw.KEY_W:
        _cam_forward()
    elif key == glfw.KEY_S:
        _cam_back()
    elif key == glfw.KEY_A:
        _cam_left()
    elif key == glfw.KEY_D:
        _cam_right()
    elif action == glfw.PRESS:
        if key == glfw.KEY_SPACE:
            _toggle_pause()
        elif key == glfw.KEY_R:
            _restart()
        elif key == glfw.KEY_G:
            _toggle_graph()
        elif key == glfw.KEY_B:
            _toggle_framebuffer()
        else:
            steps.on_key(key)
            labels.on_key(key)


def shown_test() -> FragmentTest | None:
    """The test to draw: of the selected pixel, or else the one being done."""
    finished: int = raster.finished()
    if finished == 0:
        return None
    if state["selected_pixel"] is not None:
        return next(
            (
                test
                for test in raster.tests[:finished]
                if (test.x, test.y) == state["selected_pixel"]
                and test.triangle == state["selected_triangle"]
            ),
            None,
        )
    # Once the clock is past the last test there is no test being done.
    if state["time"] >= walk_end():
        return None
    return raster.tests[finished - 1]


def framebuffer_window() -> None:
    """The framebuffer, its pixels lit by the tests done so far."""

    def controls_row() -> None:
        def step(tests: int) -> None:
            """Pause, and move the clock by whole tests."""
            state["paused"] = True
            state["selected_pixel"] = None
            # position: the test the clock is at, or one past the last test
            position: int = min(
                len(raster.tests),
                math.floor(
                    (state["time"] - RASTER_START + 1e-6)
                    * state["tests_per_second"]
                ),
            )
            state["time"] = RASTER_START + (
                max(0, min(len(raster.tests), position + tests))
                / state["tests_per_second"]
            )

        def play() -> None:
            """Make the tests move, whatever had stopped them."""
            state["paused"] = False
            state["selected_pixel"] = None
            if stopped:
                state["speed"] = 1.0
            if over:
                state["time"] = RASTER_START
                # backwards from the first test would leave this phase
                state["speed"] = abs(state["speed"])

        over: bool = state["time"] >= walk_end()
        # a Sim Speed this close to 0 looks the same as a pause
        stopped: bool = abs(state["speed"]) < 0.05
        status: str = "Playing"
        label: str = "Pause"
        if over:
            status, label = "Finished", "Replay"
        elif state["paused"]:
            status, label = "Paused", "Resume"
        elif stopped:
            status, label = "Stopped (Sim Speed is 0)", "Resume"
        # "###" keeps one widget ID while the label changes
        if imgui.button(f"{label}###play", imgui.ImVec2(64.0, 0.0)):
            if label == "Pause":
                _toggle_pause()
            else:
                play()
        imgui.same_line()
        if imgui.button("< Test"):
            step(-1)
        imgui.same_line()
        if imgui.button("Test >"):
            step(1)
        imgui.same_line()
        if imgui.button("Finish"):
            state["time"] = walk_end()
        imgui.same_line()
        if imgui.button("Face NDC"):
            # Straight at the front of the NDC cube, which then fits between
            # this window and the graph panel.
            state["center_on"] = None
            camera.r = 4.0
            camera.rot_x = 0.0
            camera.rot_y = 0.0
        imgui.text(f"{status}: {finished} of {len(raster.tests)} tests")
        old_rate: float = state["tests_per_second"]
        after_walk: float = state["time"] - walk_end()
        imgui.set_next_item_width(200.0)
        changed: bool
        changed, state["tests_per_second"] = imgui.slider_float(
            "Tests per second",
            old_rate,
            1.0,
            500.0,
            "%.0f",
            imgui.SliderFlags_.logarithmic | imgui.SliderFlags_.always_clamp,
        )
        if changed:
            # stay at the same test, or at the same point after the last one
            state["time"] = (
                walk_end() + after_walk
                if after_walk >= 0.0
                else RASTER_START
                + (state["time"] - RASTER_START)
                * old_rate
                / state["tests_per_second"]
            )
        _, state["bounding_box_only"] = imgui.checkbox(
            "Only test each triangle's bounding box",
            state["bounding_box_only"],
        )
        _, state["depth_test"] = imgui.checkbox(
            "Depth test",
            state["depth_test"],
        )
        imgui.same_line()
        if imgui.radio_button("Color buffer", not state["show_depth"]):
            state["show_depth"] = False
        imgui.same_line()
        if imgui.radio_button("Depth buffer", state["show_depth"]):
            state["show_depth"] = True

    def depth_result(d: DepthTest) -> str:
        """What the depth test decided, with the numbers it compared."""
        if not state["depth_test"]:
            return "kept, the depth test is off"
        return (
            f"{d.depth:.3f} > {d.stored:.3f}, kept"
            if d.passed
            else f"{d.depth:.3f} <= {d.stored:.3f}, hidden"
        )

    def pixels() -> None:
        """Draw the pixels, and select the one that is clicked."""

        def color(red: float, green: float, blue: float) -> int:
            return imgui.get_color_u32(imgui.ImVec4(red, green, blue, 1.0))

        def cell(x: int, y: int) -> tuple[typing.Any, typing.Any]:
            """The corners of a pixel; row 0 is at the bottom."""
            left: float = origin.x + x * size
            top: float = origin.y + (state["fb_h"] - 1 - y) * size
            return (
                imgui.ImVec2(left, top),
                imgui.ImVec2(left + size, top + size),
            )

        size: float = max(
            6.0,
            math.floor(imgui.get_content_region_avail().x / state["fb_w"]),
        )
        origin: typing.Any = imgui.get_cursor_screen_pos()
        # One button for the whole image; the pixel comes from the mouse.
        if imgui.invisible_button(
            "pixels",
            imgui.ImVec2(size * state["fb_w"], size * state["fb_h"]),
        ):
            mouse: typing.Any = imgui.get_mouse_pos()
            pixel: tuple[int, int] = (
                min(state["fb_w"] - 1, int((mouse.x - origin.x) // size)),
                state["fb_h"]
                - 1
                - min(state["fb_h"] - 1, int((mouse.y - origin.y) // size)),
            )
            if pixel == state["selected_pixel"]:
                state["selected_pixel"] = None
            else:
                state["selected_pixel"] = pixel
                # the triangle whose color it has, or else the first triangle
                state["selected_triangle"] = (
                    lit[pixel].fragment.triangle if pixel in lit else 0
                )

        def pixel_color(d: DepthTest | None) -> int:
            """A pixel's color, or its depth as a gray, given what it holds."""
            if d is None:
                return color(0.0, 0.0, 0.0)
            if not state["show_depth"]:
                return color(*MESH_COLORS[raster.spaces[d.fragment.triangle]])
            if not state["depth_test"]:
                return color(0.0, 0.0, 0.0)  # nothing was stored
            # The depths are close together, so the grays are spread over the
            # ones that are stored: the farthest is dark, the nearest white.
            return color(
                *(
                    [0.25 + 0.75 * (d.depth - farthest) / (nearest - farthest)]
                    if nearest > farthest
                    else [1.0]
                )
                * 3
            )

        depths: list[float] = [d.depth for d in lit.values()]
        farthest: float = min(depths, default=0.0)
        nearest: float = max(depths, default=0.0)
        draw_list: typing.Any = imgui.get_window_draw_list()
        for y in range(state["fb_h"]):
            for x in range(state["fb_w"]):
                draw_list.add_rect_filled(
                    *cell(x, y),
                    pixel_color(lit.get((x, y))),
                )
                draw_list.add_rect(*cell(x, y), color(0.25, 0.25, 0.25))
        if state["selected_pixel"] is not None:
            draw_list.add_rect(
                *cell(*state["selected_pixel"]),
                color(1.0, 1.0, 1.0),
                0.0,
                3.0,
            )
        elif test is not None:
            draw_list.add_rect(
                *cell(test.x, test.y),
                color(1.0, 0.6, 0.0),
                0.0,
                3.0,
            )

    def calculation() -> None:
        """The three wedge products of the test being shown."""

        def vector(v: g2.Vector) -> str:
            return f"({float(v.coeff_e_1):.3f}, {float(v.coeff_e_2):.3f})"

        assert test is not None  # the caller checks
        imgui.text(
            f"{raster.names[test.triangle]}, fragment ({test.x}, {test.y})"
        )
        center: g2.Vector = pixel_center(
            test.x,
            test.y,
            state["fb_w"],
            state["fb_h"],
        )
        imgui.text(f"center in NDC: {vector(center)}")
        for number, edge in enumerate(test.edges, start=1):
            imgui.text_colored(
                imgui.ImVec4(*wedge_color(edge), 1.0),
                f"edge {number}: {vector(edge.edge)} ^ "
                f"{vector(edge.to_fragment)} = {edge.signed_area:.4f} e_12",
            )
        imgui.text(
            "Inside: the signs agree."
            if test.inside
            else "Outside: the signs differ."
        )
        d: DepthTest | None = next(
            (d for d in tested if d.fragment is test),
            None,
        )
        if d is not None:
            imgui.text(f"depth, weighted by the wedges: {d.depth:.3f}")
            imgui.text("(z in NDC: 1 is near, -1 is far)")
            imgui.text(f"depth test: {depth_result(d)}")

    def selected_pixel() -> None:
        """One row for each triangle's test of the selected pixel."""
        imgui.text("Selected pixel ({}, {})".format(*state["selected_pixel"]))
        imgui.same_line()
        if imgui.button("Clear"):
            state["selected_pixel"] = None
            return
        done: dict[int, bool] = {
            t.triangle: t.inside
            for t in raster.tests[:finished]
            if (t.x, t.y) == state["selected_pixel"]
        }
        depth_here: dict[int, DepthTest] = {
            d.fragment.triangle: d
            for d in tested
            if (d.fragment.x, d.fragment.y) == state["selected_pixel"]
        }
        for index, name in enumerate(raster.names):
            # result: what this triangle's test of the pixel found
            result: str = "not tested"
            if index in done:
                result = "inside" if done[index] else "outside"
            if index in depth_here:
                result = f"inside, {depth_result(depth_here[index])}"
            if imgui.selectable(
                f"{name}: {result}###triangle {index}",
                index == state["selected_triangle"],
            )[0]:
                state["selected_triangle"] = index

    imgui.set_next_window_size(
        imgui.ImVec2(480, 740),
        imgui.Cond_.first_use_ever,
    )
    imgui.set_next_window_pos(
        imgui.ImVec2(imgui.get_io().display_size.x - 500, 40),
        imgui.Cond_.first_use_ever,
    )
    state["show_fb"] = imgui.begin("Framebuffer", True)[1]
    finished: int = raster.finished()
    controls_row()
    for name in raster.skipped:
        imgui.text(f"{name} is skipped: part of it is behind the camera")
    # tested: the depth tests done so far
    tested: list[DepthTest] = [
        d for d in raster.depth_tests[state["depth_test"]] if d.index < finished
    ]
    # lit: the fragment that each pixel holds (one that passes overwrites)
    lit: dict[tuple[int, int], DepthTest] = {
        (d.fragment.x, d.fragment.y): d for d in tested if d.passed
    }
    test: FragmentTest | None = shown_test()
    pixels()
    if test is not None:
        calculation()
    if state["selected_pixel"] is not None:
        selected_pixel()
    imgui.end()


def wedge_color(edge: EdgeTest) -> tuple[float, float, float]:
    return POSITIVE_COLOR if edge.signed_area >= 0.0 else NEGATIVE_COLOR


def draw_test(test: FragmentTest) -> None:
    """Draw one fragment test on the front of the NDC cube.

    For each edge: the edge and the vector to the fragment as arrows, and the
    parallelogram they span, colored by the sign of its area.
    """

    def draw_polygons(
        triangles: list[g2.Vector],
        color: tuple[float, float, float],
        alpha: float,
    ) -> None:
        # z = 1 is the front of the cube; the tests have only x and y
        vertices: np.ndarray = np.array(
            [(float(v.coeff_e_1), float(v.coeff_e_2), 1.0) for v in triangles],
            dtype=np.float32,
        )
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, _overlay_vbo)
        GL.glBufferData(
            GL.GL_ARRAY_BUFFER,
            vertices.nbytes,
            vertices,
            GL.GL_DYNAMIC_DRAW,
        )
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, 0)
        GL.glUniform3f(p.u_color, *color)
        GL.glBlendColor(0.0, 0.0, 0.0, alpha)
        GL.glDrawArrays(GL.GL_TRIANGLES, 0, len(triangles))

    def quad(corner: g2.Vector, a: g2.Vector, b: g2.Vector) -> list[g2.Vector]:
        """Two triangles covering the parallelogram that a and b span."""
        return [
            corner,
            corner + a,
            corner + a + b,
            corner + a + b,
            corner + b,
            corner,
        ]

    def arrow(start: g2.Vector, v: g2.Vector) -> list[g2.Vector]:
        length: float = math.hypot(float(v.coeff_e_1), float(v.coeff_e_2))
        if length == 0.0:
            return []
        along: g2.Vector = (1.0 / length) * v
        across: g2.Vector = g2.Vector(
            -float(along.coeff_e_2),
            float(along.coeff_e_1),
        )
        # neck: where the shaft meets the head
        head: float = min(5.0 * thickness, length)
        neck: g2.Vector = start + (length - head) * along
        return [
            *quad(
                start - 0.5 * thickness * across,
                (length - head) * along,
                thickness * across,
            ),
            neck - 2.0 * thickness * across,
            start + v,
            neck + 2.0 * thickness * across,
        ]

    def draw_depth(test: FragmentTest, depth: float) -> None:
        """A line from the fragment, back to its triangle at its depth."""
        center: g2.Vector = pixel_center(
            test.x,
            test.y,
            state["fb_w"],
            state["fb_h"],
        )
        x: float = float(center.coeff_e_1)
        y: float = float(center.coeff_e_2)
        size: float = 4.0 * thickness
        # the line, and a cross where it meets the triangle
        vertices: np.ndarray = np.array(
            [
                (x, y, 1.0),
                (x, y, depth),
                (x - size, y - size, depth),
                (x + size, y + size, depth),
                (x - size, y + size, depth),
                (x + size, y - size, depth),
            ],
            dtype=np.float32,
        )
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, _overlay_vbo)
        GL.glBufferData(
            GL.GL_ARRAY_BUFFER,
            vertices.nbytes,
            vertices,
            GL.GL_DYNAMIC_DRAW,
        )
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, 0)
        GL.glUniform3f(p.u_color, 1.0, 0.6, 0.0)
        GL.glBlendColor(0.0, 0.0, 0.0, 1.0)
        GL.glDrawArrays(GL.GL_LINES, 0, len(vertices))

    # the arrows' thickness: about the same on screen at any zoom
    thickness: float = 0.0025 * camera.r
    p: _p.Pipeline = standard_objects.cube_pipeline
    GL.glUseProgram(p.program)
    GL.glBindVertexArray(_overlay_vao)
    ms.set_to_identity_matrix(ms.MatrixStack.model)
    _p.set_uniforms(p.u_m, p.u_v, p.u_p)
    # Everything here is in one plane and drawn back to front.
    GL.glDisable(GL.GL_DEPTH_TEST)
    GL.glEnable(GL.GL_BLEND)
    GL.glBlendFunc(GL.GL_CONSTANT_ALPHA, GL.GL_ONE_MINUS_CONSTANT_ALPHA)
    for edge in test.edges:
        draw_polygons(
            quad(edge.start, edge.edge, edge.to_fragment),
            wedge_color(edge),
            0.25,
        )
    draw_polygons(
        quad(
            pixel_center(test.x, test.y, state["fb_w"], state["fb_h"])
            - g2.Vector(1.0 / state["fb_w"], 1.0 / state["fb_h"]),
            g2.Vector(2.0 / state["fb_w"], 0.0),
            g2.Vector(0.0, 2.0 / state["fb_h"]),
        ),
        MESH_COLORS[raster.spaces[test.triangle]]
        if test.inside
        else (0.5, 0.5, 0.5),
        1.0,
    )
    depth: float | None = next(
        (
            d.depth
            for d in raster.depth_tests[state["depth_test"]]
            if d.fragment is test
        ),
        None,
    )
    if depth is not None:
        draw_depth(test, depth)
    for edge in test.edges:
        draw_polygons(arrow(edge.start, edge.edge), (1.0, 1.0, 1.0), 1.0)
        draw_polygons(
            arrow(edge.start, edge.to_fragment),
            wedge_color(edge),
            1.0,
        )
    GL.glDisable(GL.GL_BLEND)
    GL.glEnable(GL.GL_DEPTH_TEST)


def frame(w: int, h: int) -> None:
    # --- framebuffer morph, as gacalc InvertibleFunctions ---
    # Per CLAUDE.md: express transformations with gacalc, animate with
    # `.at()`, reverse with `inverse()`; realize to a 4x4 only for GL upload
    # (`cayleyscene.to_matrix`).  The grid mesh is the centred prism
    # (+-hw,+-hh).

    def graph_panel(t: float) -> None:

        def _bracket_button(
            label: str,
            start: float,
            dur: float,
            t: float,
        ) -> cayleyscene.GuiButton:
            """A graph-panel jump-button for a prologue/epilogue warp step.

            ``start`` is in GLOBAL time, so its jump target needs no offset
            (unlike the scene's own steps, which live in demo-local time).
            """
            return cayleyscene.GuiButton(label, start, start <= t < start + dur)

        def epilogue_group(t: float) -> cayleyscene.GuiGroup:
            start: float = epilogue_start()
            return cayleyscene.GuiGroup(
                "NDC -> Framebuffer (epilogue)",
                [
                    _bracket_button(
                        "NDC -> Prism (*W *H)",
                        start,
                        EPILOGUE_WARP,
                        t,
                    ),
                    _bracket_button(
                        "Center -> bottom-left",
                        start + EPILOGUE_WARP,
                        EPILOGUE_TRANSLATE,
                        t,
                    ),
                ],
            )

        def prologue_group(t: float) -> cayleyscene.GuiGroup:
            return cayleyscene.GuiGroup(
                "Framebuffer -> NDC (prologue)",
                [
                    _bracket_button(
                        "Translate to center",
                        PROLOGUE_HOLD,
                        MORPH_DUR,
                        t,
                    ),
                    _bracket_button(
                        "Warp to NDC square (/W /H)",
                        PROLOGUE_HOLD + MORPH_DUR,
                        MORPH_DUR,
                        t,
                    ),
                    _bracket_button(
                        "Extrude in Z (+-1)",
                        PROLOGUE_HOLD + 2.0 * MORPH_DUR,
                        MORPH_DUR,
                        t,
                    ),
                ],
            )

        def raster_group(t: float) -> cayleyscene.GuiGroup:
            """A button for each triangle, jumping to its first test."""
            # starts: the time of each triangle's first test, and the end
            starts: list[float] = [
                RASTER_START
                + sum(test.triangle < index for test in raster.tests)
                / state["tests_per_second"]
                for index in range(len(raster.names) + 1)
            ]
            return cayleyscene.GuiGroup(
                "Fragments inside each triangle",
                [],
                [
                    cayleyscene.GuiGroup(
                        DRAW[space],
                        [
                            _bracket_button(
                                name.removeprefix(DRAW[space]).strip(),
                                starts[index],
                                starts[index + 1] - starts[index],
                                t,
                            )
                            for index, name in enumerate(raster.names)
                            if raster.spaces[index] is space
                        ],
                    )
                    for space in DRAW
                ],
            )

        def jump(start: float) -> None:
            state["time"] = start

        if not win_state.show_graph:
            return
        demo_t: float = max(0.0, min(DEMO_DUR, t - PROLOGUE_DUR))

        # The scene's timeline is demo-local; the panel runs in global time,
        # so a scene button's jump target is shifted back into global time
        # here.
        def jump_demo(start: float) -> None:
            jump(start + PROLOGUE_DUR)

        imgui.set_next_window_size(
            imgui.ImVec2(470, 480),
            imgui.Cond_.first_use_ever,
        )
        imgui.set_next_window_bg_alpha(0.7)
        imgui.begin("Cayley Graph", True)
        # The framebuffer<->NDC narration is kept at the TOP of the panel,
        # above the scene's own two trees (its jumps are already in global
        # time).
        cayley_gl.render_tree(prologue_group(t), jump)
        cayley_gl.render_tree(raster_group(t), jump)
        cayley_gl.render_tree(epilogue_group(t), jump)
        imgui.set_next_item_open(True, imgui.Cond_.once)
        if imgui.tree_node("From World Space, Against Arrows, Read Bottom Up"):
            for grp in animation.frame_tree(demo_t):
                cayley_gl.render_tree(grp, jump_demo)
            imgui.tree_pop()
        imgui.set_next_item_open(True, imgui.Cond_.once)
        if imgui.tree_node("Towards NDC, With Arrows, Top Down Reading"):
            for grp in animation.ndc_tree(demo_t):
                cayley_gl.render_tree(grp, jump_demo)
            imgui.tree_pop()
        imgui.end()

    def _warp(hw: float, hh: float) -> InvertibleFunction:
        """Centred prism -> NDC square: the aspect scale (x/hw, y/hh)."""
        return scale_non_uniform(1.0 / hw, 1.0 / hh, 1.0)

    def grid_matrix(t: float) -> tuple[np.ndarray, bool]:
        """Model matrix + visibility for the framebuffer grid at time ``t``.

        ``t`` is global time.  Prologue: translate-to-centre -> warp x,y to
        the NDC square -> extrude z to the NDC cube.  Demo: held at the NDC
        cube (A3).  Epilogue: NDC -> prism -> framebuffer bottom-left.
        Always visible, so the bool is always ``True``.  Built from gacalc
        functions (``.at()`` animates, ``inverse()`` reverses); realized to a
        matrix only here, for GL upload.
        """

        def _flatten() -> InvertibleFunction:
            """Prism -> flat (z to 0).

            Forward-only (a z-scale of 0 is not invertible); used only to
            animate the prologue extrude via ``.at()``.
            """
            return scale_non_uniform(1.0, 1.0, 0.0)

        hw: float = state["fb_w"] / 2.0
        hh: float = state["fb_h"] / 2.0
        if t < PROLOGUE_DUR:
            # bottom-left flat -> centre -> warp to NDC square -> extrude
            # to cube.
            # _place.at(1-tau): starts at the bottom-left offset, fades to
            # centred.
            # _flatten.at(1-ez): starts flat (z*0), fades to the full prism
            # (z*1).
            tau: float = cayleyscene.interp(t, PROLOGUE_HOLD, MORPH_DUR)
            warp: float = cayleyscene.interp(
                t,
                PROLOGUE_HOLD + MORPH_DUR,
                MORPH_DUR,
            )
            ez: float = cayleyscene.interp(
                t,
                PROLOGUE_HOLD + 2.0 * MORPH_DUR,
                MORPH_DUR,
            )
            f: InvertibleFunction = compose(
                [
                    _warp(hw, hh).at(warp),
                    _place(hw, hh).at(1.0 - tau),
                    _flatten().at(1.0 - ez),
                ]
            )
            return cayleyscene.to_matrix(f), True
        # epi: the time the epilogue starts
        if t >= epilogue_start():
            # Reverse the viewport transform onto the grid: _warp puts the
            # (prism) mesh at NDC, then the SAME ndc->framebuffer transform
            # the scene uses is applied, so the grid outline and squashed
            # scene stay coincident (they would drift apart under different
            # interpolation curves).
            f = compose([_epilogue_ndc_to_fb(t), _warp(hw, hh)])
            return cayleyscene.to_matrix(f), True
        # A3: during the demo the framebuffer STAYS on screen, held at the
        # NDC cube (coincident with the reference cube) rather than
        # disappearing.
        return cayleyscene.to_matrix(_warp(hw, hh)), True

    def draw_grid(m: np.ndarray) -> None:
        p: _p.Pipeline = standard_objects.cube_pipeline
        GL.glUseProgram(p.program)
        GL.glBindVertexArray(grid["vao"])
        GL.glUniform3f(p.u_color, 0.2, 0.8, 1.0)  # cyan, distinct from the cube
        ms.set_current_matrix(ms.MatrixStack.model, m)
        _p.set_uniforms(p.u_m, p.u_v, p.u_p)
        GL.glDrawArrays(GL.GL_LINES, 0, grid["n"])

    def scene_epilogue_transform(t: float) -> np.ndarray | None:
        """NDC->framebuffer for the demo's OWN geometry during the epilogue.

        The INVERSE of the framebuffer->NDC viewport transform.
        ``inverse(_warp)`` scales NDC->prism and ``_place`` translates to the
        bottom-left origin, so the squashed scene lands inside the framebuffer
        prism where the pixels are.  Applied to the view, so it acts AFTER the
        shader squash.  The reference NDC cube is left at +-1 for contrast.
        ``None`` outside the epilogue.
        """
        # epi: the time the epilogue starts
        if t < epilogue_start():
            return None
        return cayleyscene.to_matrix(_epilogue_ndc_to_fb(t))

    if not state["paused"]:
        state["time"] = min(
            total_duration(),
            state["time"] + state["speed"] / 60.0,
        )
    update_raster()
    if state["show_fb"] and state["time"] >= RASTER_START:
        framebuffer_window()
    # the clock, or the end of its step when the steps are discrete
    t: float = steps.shown_time()
    # The existing demo is driven by demo-local time; the prologue plays before
    # it (demo frozen at 0) and the epilogue after it (frozen at its end).
    demo_t: float = max(0.0, min(DEMO_DUR, t - PROLOGUE_DUR))
    graph_panel(steps.panel_time())
    steps.window(labels.options)

    # Drive the perspective squash from the timeline, not hardcoded shader
    # times: one progress value per squash step (Animation.gpu_progress) ->
    # the shader `squash_ratios`.  Set on the mesh + frustum pipelines; the
    # axis pipeline is left at 0 so axes never squash.  Change a dwell or add
    # a step and this follows -- no absolute times anywhere.
    prog: list[float] = [r for _label, r in animation.gpu_progress(demo_t)]
    sx: float = prog[0]
    sy: float = prog[1]
    tz: float = prog[2]
    sc: float = prog[3]
    p: _p.Pipeline | None
    for p in (
        standard_objects.triangle_pipeline,
        standard_objects.volume_pipeline,
    ):
        if p is not None and p.u_squash != -1:
            GL.glUseProgram(p.program)
            GL.glUniform4f(p.u_squash, sx, sy, tz, sc)
    # the frustum that squashes the placed meshes (see MESH_FOV_LOCATION)
    fr: cayley_gl.Frustum | None = standard_objects.frustum
    assert fr is not None  # this scene always has a perspective frustum
    p = standard_objects.triangle_pipeline
    GL.glUseProgram(p.program)
    GL.glUniform1f(MESH_FOV_LOCATION, fr.field_of_view)
    GL.glUniform1f(p.u_aspect, fr.aspect_ratio)
    GL.glUniform1f(p.u_near, fr.near_z)
    GL.glUniform1f(p.u_far, fr.far_z)

    state["mouse"] = cayley_gl.orbit_input(
        window,
        imguiio,
        camera,
        state["mouse"],
    )
    cayley_gl.setup_orbit_view(camera, w, h)

    # Center AND ORIENT the view on the entity's drawn frame (the inverse
    # transform @ placement): view = orbit @ inverse(frame), so the entity sits
    # at the orbit center axis-aligned (for the camera, you see from its
    # orientation) and you orbit around its own frame -- not just translate to
    # its position.
    if state["center_on"] == FB_FOCUS:
        # Orbit around the framebuffer's current centre (its display-space
        # position -- the translation column of its model matrix).  Only
        # selectable once it has settled at the bottom-left prism, so this
        # centres on that; it stays axis-aligned (the framebuffer has no
        # rotation), so translating the view by -centre is enough.
        fb_m: np.ndarray = grid_matrix(t)[0]
        centre: Vector = Vector(
            float(fb_m[0, 3]),
            float(fb_m[1, 3]),
            float(fb_m[2, 3]),
        )
        ms.multiply(
            ms.MatrixStack.view,
            cayleyscene.to_matrix(inverse(translate(b=centre))),
        )
    elif state["center_on"]:
        # gacalc inverse of the entity's frame (the world->camera inverse
        # composed with its placement), realized to a matrix for the view stack
        # -- not np.linalg.inv (CLAUDE.md: express transforms with gacalc).
        frame_fn: InvertibleFunction = compose(
            [
                animation.inverse_transform(demo_t),
                animation.transform(state["center_on"], demo_t),
            ]
        )
        ms.multiply(
            ms.MatrixStack.view,
            cayleyscene.to_matrix(inverse(frame_fn)),
        )

    # world reference (un-morphed), with layered depth clears
    ms.set_to_identity_matrix(ms.MatrixStack.model)
    standard_objects.draw_ground()
    GL.glClear(GL.GL_DEPTH_BUFFER_BIT)
    ms.set_to_identity_matrix(ms.MatrixStack.model)
    standard_objects.draw_cube()
    GL.glClear(GL.GL_DEPTH_BUFFER_BIT)

    # inv: the world-to-camera morph (the inverse transform) at this time
    inv: np.ndarray = cayleyscene.to_matrix(animation.inverse_transform(demo_t))

    # the camera, drawn as an object (with its own ground/frustum/axis/cube)
    if demo_t >= animation.timeline.arrival_time(Space.camera):
        cam_frame: np.ndarray = inv @ cayleyscene.to_matrix(
            animation.transform(Space.camera, demo_t)
        )
        ms.set_current_matrix(ms.MatrixStack.model, cam_frame)
        standard_objects.draw_ground()
        GL.glClear(GL.GL_DEPTH_BUFFER_BIT)
        # ry: when the camera step ends
        if demo_t >= (
            animation.timeline.arrival_time(Space.camera) + scene.step_duration
        ):
            standard_objects.draw_frustum(demo_t, state["line_width"], w, h)
        standard_objects.draw_axis()
        standard_objects.draw_cube()
        # A4: the camera's own NDC cube carries the framebuffer pixel grid too
        # (held at the NDC form -- the cube with pixels -- in the camera frame).
        # cam_hw, cam_hh: half the framebuffer's width and height
        draw_grid(
            cam_frame
            @ cayleyscene.to_matrix(
                _warp(state["fb_w"] / 2.0, state["fb_h"] / 2.0)
            )
        )

    # world axis: bright before paddle1 builds, grayed after
    ms.set_current_matrix(ms.MatrixStack.model, inv)
    standard_objects.draw_axis(
        grayed=demo_t >= animation.timeline.arrival_time(Space.paddle1)
    )

    # the object-placement tree (camera skipped -- drawn above).  In the
    # epilogue the whole placed scene, squashed into NDC, scales back out to the
    # framebuffer prism -- injected into the view so it applies AFTER the shader
    # squash (which outputs NDC); the reference cube above stays at +-1.
    epi: np.ndarray | None = scene_epilogue_transform(t)
    with ms.push_matrix(ms.MatrixStack.view):
        if epi is not None:
            ms.multiply(ms.MatrixStack.view, epi)
        for space, mesh in DRAW.items():
            m: np.ndarray = inv @ cayleyscene.to_matrix(
                animation.transform(space, demo_t)
            )
            ms.set_current_matrix(ms.MatrixStack.model, m)
            if animation.axis_visible(space, demo_t):
                standard_objects.draw_axis()
            if animation.geometry_visible(space, demo_t):
                ms.set_current_matrix(ms.MatrixStack.model, m)
                standard_objects.draw_mesh(mesh, demo_t)

    # the framebuffer pixel grid: on top, warping in the prologue/epilogue and
    # held at the NDC cube during the demo (A3 -- always visible now).
    grid_m, grid_visible = grid_matrix(t)
    if grid_visible:
        GL.glClear(GL.GL_DEPTH_BUFFER_BIT)
        draw_grid(grid_m)

    # test: the fragment test to show, if the rasterizing phase has begun
    # and the scene is still in NDC
    test: FragmentTest | None = shown_test()
    if test is not None and t < epilogue_start():
        draw_test(test)

    if steps.enabled:
        labels.draw(demo_t)


# The event loop.  The key callback goes in after cayley_gl.setup created the
# GlfwRenderer, so it replaces imgui's key handling.  The menubar is drawn
# after begin_frame and before the clear.
glfw.set_key_callback(window, on_key)
t_prev: float = glfw.get_time()
while not glfw.window_should_close(window):
    t_prev = cayley_gl.begin_frame(impl, t_prev)
    imgui_menubar()
    w, h = cayley_gl.clear_viewport(window)
    frame(w, h)
    cayley_gl.end_frame(window, impl)
labels.close()
cayley_gl.shutdown()
