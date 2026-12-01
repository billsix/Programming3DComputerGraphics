# Copyright (c) 2018-2026 William Emerison Six
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 59 Temple Place - Suite 330,
# Boston, MA 02111-1307, USA.

# Demo 19d -- Multi-planet system with moons.
# Ported from OpenGL SuperBible 4e, chapter 12 example "moons" (the
# hierarchy parts only -- this port omits the picking/selection code,
# which is a separate topic).
#
# This demo shows a *branching* hierarchy:  several planets each carry
# their own little system of moons.  Without a matrix stack you would
# have to invert each planet's transform before drawing the next one,
# which is exactly what glPushMatrix/glPopMatrix saves you from.
#
# Try removing one of the inner glPopMatrix calls -- the next planet
# will inherit the previous one's leftover transform and end up in the
# wrong place.
#
# Controls:  LEFT/RIGHT yaw, PAGE_UP/PAGE_DOWN pitch, UP/DOWN walk
# forward/back -- standard walk-around camera shared with the other
# 3D demos.

import dataclasses
import math
import sys
import typing

import glfw
import OpenGL.GL as GL
import OpenGL.GLU as GLU

from programming3dcomputergraphics.util.cameracontrols import walk_around_camera
from programming3dcomputergraphics.util.clipping import draw_in_square_viewport
from programming3dcomputergraphics.util.windowing import on_key

# This file is a program, not a module: from here on it acquires resources (a
# window, a GL context) and then runs its own loop.  A tool that imports it to
# inspect it stops here instead of opening a window.
if __name__ != "__main__":
    sys.exit("this is a demo, run it directly rather than importing it")


if not glfw.init():
    sys.exit()

glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 1)
glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 4)

window: typing.Any = glfw.create_window(  # glfw window handle
    500,
    500,
    "Introduction to 3D Computer Graphics Demo 19d -- Moons",
    None,
    None,
)
if not window:
    glfw.terminate()
    sys.exit()

glfw.make_context_current(window)


glfw.set_key_callback(window, on_key)

GL.glClearColor(0.0289, 0.071875, 0.0972, 1.0)

GL.glEnable(GL.GL_DEPTH_TEST)
GL.glClearDepth(1.0)
GL.glDepthFunc(GL.GL_LEQUAL)
GL.glPolygonMode(GL.GL_FRONT_AND_BACK, GL.GL_LINE)


_quadric: typing.Any = GLU.gluNewQuadric()  # GLU quadric object


def draw_sphere(radius: float) -> None:
    GLU.gluSphere(_quadric, radius, 20, 14)


@dataclasses.dataclass
class Camera:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    rot_y: float = 0.0
    rot_x: float = 0.0


camera: Camera = Camera(z=90.0)

clock: float = 0.0


def handle_inputs() -> None:
    walk_around_camera(window, camera, move_step=3.0)


@dataclasses.dataclass(frozen=True)
class Moon:
    """A moon: its colour, and its orbit around its planet."""

    color: tuple[float, float, float]
    orbit_radius: float
    orbit_speed: float
    radius: float


@dataclasses.dataclass(frozen=True)
class Planet:
    """A planet: its colour, its orbit around the sun, its size, and its
    moons."""

    color: tuple[float, float, float]
    orbit_radius: float
    orbit_speed: float
    radius: float
    moons: list[Moon]


PLANETS: list[Planet] = [
    Planet(  # mercury-ish
        color=(0.6, 0.9, 1.0),
        orbit_radius=12.0,
        orbit_speed=2.0,
        radius=1.2,
        moons=[],
    ),
    Planet(  # earth
        color=(0.2, 0.4, 1.0),
        orbit_radius=22.0,
        orbit_speed=1.0,
        radius=2.5,
        moons=[
            Moon(
                color=(0.85, 0.85, 0.85),
                orbit_radius=5.0,
                orbit_speed=6.0,
                radius=0.6,
            ),
        ],
    ),
    Planet(  # mars
        color=(1.0, 0.3, 0.2),
        orbit_radius=34.0,
        orbit_speed=0.7,
        radius=2.0,
        moons=[
            Moon(
                color=(0.7, 0.7, 0.7),
                orbit_radius=4.0,
                orbit_speed=8.0,
                radius=0.4,
            ),
            Moon(
                color=(0.7, 0.7, 0.7),
                orbit_radius=6.5,
                orbit_speed=4.0,
                radius=0.5,
            ),
        ],
    ),
    Planet(  # jupiter
        color=(1.0, 0.7, 0.3),
        orbit_radius=50.0,
        orbit_speed=0.4,
        radius=4.0,
        moons=[
            Moon(
                color=(0.85, 0.85, 0.85),
                orbit_radius=7.0,
                orbit_speed=5.0,
                radius=0.7,
            ),
            Moon(
                color=(0.85, 0.85, 0.85),
                orbit_radius=9.5,
                orbit_speed=3.0,
                radius=0.6,
            ),
            Moon(
                color=(0.85, 0.85, 0.85),
                orbit_radius=12.0,
                orbit_speed=2.0,
                radius=0.8,
            ),
        ],
    ),
]


TARGET_FRAMERATE: int = 60

time_at_beginning_of_previous_frame: float = glfw.get_time()

while not glfw.window_should_close(window):
    while (
        glfw.get_time()
        < time_at_beginning_of_previous_frame + 1.0 / TARGET_FRAMERATE
    ):
        pass
    time_at_beginning_of_previous_frame = glfw.get_time()

    glfw.poll_events()

    width, height = glfw.get_framebuffer_size(window)
    GL.glViewport(0, 0, width, height)
    GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)  # ty: ignore

    draw_in_square_viewport(window)
    handle_inputs()

    clock += 1.0 / 60.0

    GL.glMatrixMode(GL.GL_PROJECTION)
    GL.glLoadIdentity()
    GLU.gluPerspective(45.0, 1.0, 0.5, 800.0)

    GL.glMatrixMode(GL.GL_MODELVIEW)
    GL.glLoadIdentity()
    # Walk-around camera:  rotate the world opposite the camera's heading,
    # then translate so the camera sits at origin in its own space.
    GL.glRotatef(math.degrees(-camera.rot_x), 1.0, 0.0, 0.0)
    GL.glRotatef(math.degrees(-camera.rot_y), 0.0, 1.0, 0.0)
    GL.glTranslatef(-camera.x, -camera.y, -camera.z)

    # Sun
    GL.glColor3f(1.0, 0.95, 0.2)
    draw_sphere(5.0)

    # Each planet draws inside its own push/pop, independently of its
    # siblings.  Each moon draws inside its planet's push/pop, so its
    # frame inherits the planet's orbital position.
    planet: Planet
    for planet in PLANETS:
        GL.glPushMatrix()
        GL.glRotatef(math.degrees(clock * planet.orbit_speed), 0.0, 1.0, 0.0)
        GL.glTranslatef(planet.orbit_radius, 0.0, 0.0)

        GL.glColor3f(*planet.color)
        draw_sphere(planet.radius)

        moon: Moon
        for moon in planet.moons:
            GL.glPushMatrix()
            GL.glRotatef(math.degrees(clock * moon.orbit_speed), 0.0, 1.0, 0.0)
            GL.glTranslatef(moon.orbit_radius, 0.0, 0.0)
            GL.glColor3f(*moon.color)
            draw_sphere(moon.radius)
            GL.glPopMatrix()

        GL.glPopMatrix()

    glfw.swap_buffers(window)

glfw.terminate()
