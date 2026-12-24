# Check the Dear ImGui menus for widgets that share an ID

**Status:** proposed — needs go-ahead

**Priority:** 7

**Difficulty:** 2

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

Read on 2026-12-24, no two widgets of this project share an ID. That is from reading
only. Done means a run with a checker confirms it, and labels that change keep their ID.

## Context (read first)

- How IDs work and when to push one: github.com/billsix/runClaudeInContainer
  `tasks/reference/imgui-native-and-webassembly.md`, "Widget IDs: when to push one". In
  short, a widget's ID is made from its label and the scope it is in, and of two with
  the same ID only the first takes clicks.
- A check that finds every clash, not only one under the pointer, is in
  github.com/billsix/spimulator: `port/gui/check_ids.py` (Python, imgui_bundle) and the
  class `IdCheck` in `gui/imgui-wrapper.cpp` (C++). `port/gui/check.sh` runs both.
- The X, Y and Rotation sliders repeat, but each set is in a submenu of its own, and a
  menu is a scope. "Framebuffer" is a menu, and an item inside another menu.
- The lists of groups in `mvpvisualization/` are drawn by `render_tree` of
  github.com/billsix/geometricalgebra. Two groups with one title would clash there; its
  task `tasks/imgui-ids-for-labels-from-data.md` fixes that.
- Some labels change while they are shown: `t = ...`, the framebuffer's size, and
  "Resume" and "Pause". Each new text is a new ID. That is harmless for a menu item, but
  `label###name` would keep one ID.

## Plan

1. Run demos 21 to 24 and the `mvpvisualization` programs with a checker like the one
   above, with every menu opened.
2. Fix what it finds, and give the changing labels a `###` name.
