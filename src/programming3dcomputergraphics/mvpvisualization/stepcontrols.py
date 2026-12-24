# Copyright (c) 2026 William Emerison Six
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.

"""The controls for running a visualization in discrete steps.

Shared by the animated programs in this directory.  ``util/stepping.py`` holds
the arithmetic; this holds the menu items, the keys and the window.
"""

import typing
from collections.abc import Callable

import glfw
from gacalc.gl import cayley_gl

from programming3dcomputergraphics.util.stepping import (
    Step,
    current_step,
    moved_clock,
    shown_time,
)

imgui: typing.Any = cayley_gl.imgui


class StepControls:
    """Runs a demo's clock in discrete steps, when the student asks for it.

    Attributes:
        enabled: whether the steps are discrete.
    """

    enabled: bool

    def __init__(
        self,
        state: dict[str, typing.Any],
        steps: Callable[[], list[Step]],
    ) -> None:
        """Control the clock of a demo.

        Args:
            state: the demo's state; its ``"time"`` and ``"paused"`` are used.
            steps: gives the demo's steps.  It is called every frame, because
                a demo's steps can move.
        """
        self.enabled = False
        self._state = state
        self._steps = steps

    def shown_time(self) -> float:
        """The time to draw.

        Returns:
            float: the clock, or the end of its step when steps are discrete.
        """
        clock: float = self._state["time"]
        return shown_time(self._steps(), clock) if self.enabled else clock

    def panel_time(self) -> float:
        """The time for the graph panel, which highlights the step it is in.

        Returns:
            float: the clock, or the middle of the step just applied when
            steps are discrete, since its end is already the next one's start.
        """
        clock: float = self._state["time"]
        steps: list[Step] = self._steps()
        index: int = current_step(steps, clock)
        if not self.enabled or index < 0 or steps[index].continuous:
            return clock
        return (steps[index].start + steps[index].end) / 2.0

    def toggle(self) -> None:
        """Switch between discrete steps, paused, and the animation."""
        self.enabled = not self.enabled
        if self.enabled:
            self._state["paused"] = True

    def move(self, count: int) -> None:
        """Pause, and go forward or back by whole steps.

        Args:
            count: how many steps to go; negative goes back.
        """
        self._state["paused"] = True
        self._state["time"] = moved_clock(
            self._steps(),
            self._state["time"],
            count,
        )

    def on_key(self, key: int) -> None:
        """Handle a key press: ``T``, and the arrows when steps are discrete.

        Args:
            key: the GLFW key that was pressed.
        """
        if key == glfw.KEY_T:
            self.toggle()
        elif self.enabled and key == glfw.KEY_RIGHT:
            self.move(1)
        elif self.enabled and key == glfw.KEY_LEFT:
            self.move(-1)

    def menu(self) -> None:
        """The Playback menu's items.  Call inside that menu."""
        cayley_gl.menu_action(
            "Discrete Steps",
            "T",
            self.toggle,
            selected=self.enabled,
        )
        cayley_gl.menu_action(
            "Next Step",
            "Right",
            lambda: self.move(1),
            enabled=self.enabled,
        )
        cayley_gl.menu_action(
            "Previous Step",
            "Left",
            lambda: self.move(-1),
            enabled=self.enabled,
        )

    def window(self, options: Callable[[], None] | None = None) -> None:
        """The window that names the step, shown when steps are discrete.

        Args:
            options: draws more widgets at the end of the window.
        """
        if not self.enabled:
            return
        imgui.set_next_window_pos(
            imgui.ImVec2(60.0, 560.0),
            imgui.Cond_.first_use_ever,
        )
        self.enabled = imgui.begin(
            "Discrete Steps",
            True,
            imgui.WindowFlags_.always_auto_resize,
        )[1]
        if imgui.button("< Step"):
            self.move(-1)
        imgui.same_line()
        if imgui.button("Step >"):
            self.move(1)
        steps: list[Step] = self._steps()
        index: int = current_step(steps, self._state["time"])
        imgui.same_line()
        imgui.text(f"{index + 1} of {len(steps)}")
        imgui.text(steps[index].label if index >= 0 else "Before the first")
        if options is not None:
            options()
        imgui.end()
