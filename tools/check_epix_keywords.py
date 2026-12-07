#!/usr/bin/env python3
"""Every argument in the book's ePiX figure files is passed by keyword.

The figures under ``book/figures/epix/`` and their shared helpers there
(``_scene2d.py``, ``_transform_sequence.py``) read like a scene description, so
a call such as ``plot_text(at=Point(x=1, y=3), text="$a$", offset=...)`` says
what each value is; ``plot_text(Point(1, 3), "$a$")`` does not. This tool walks
each file's AST and reports every positional argument to a call whose parameter
names it knows (the ``epix`` binding's ``nb::arg`` names and the helpers' own
parameters); with ``--fix`` it inserts the ``name=`` in front of each one (text
edits from the end of the file backwards, so positions stay valid), leaving
comments and layout alone. Run ``ruff format`` afterwards.

Exempt, and never reported:

- calls whose parameters are positional-only or variadic: ``math.*`` and the
  other C builtins, ``compose([...])``, ``scale_non_uniform(*factors)``, and
  ``rotate(theta)`` (typed ``Callable[[float], ...]``, so a keyword would not
  type-check);
- calls of a transform held in a variable (``frame_transform(v)``), whose
  parameter is an ``InvertibleFunction``'s input;
- method calls on a value (``fig.save(...)``, ``out.append(...)``).

Any other callee the table does not know is reported as "unknown" and never
rewritten: extend the table instead of guessing. Adapted from
github.com/billsix/geometricalgebra ``tools/check_epix_keywords.py``.

Usage: ``python tools/check_epix_keywords.py [--fix] [PATH ...]``
(default: every ``*.py`` under ``book/figures/epix``). Exit 1 if any positional
argument or unknown callee remains.
"""

from __future__ import annotations

import argparse
import ast
from collections.abc import Sequence
from pathlib import Path

REPO: Path = Path(__file__).resolve().parents[1]
FIGURES: Path = REPO / "book" / "figures" / "epix"

# (module, function) -> parameter names in positional order; a dict keyed by
# arity where the binding has overloads with different parameter lists.
Names = list[str] | dict[int, list[str]]
KNOWN: dict[tuple[str, str], Names] = {
    # the epix binding (epix-mirror python/epix/_epix.cc nb::arg names) and its
    # Python front-end
    ("epix", "label"): {
        2: ["at", "text"],
        4: ["at", "offset", "text", "align"],
    },
    ("epix", "pen"): {1: ["color"], 2: ["color", "width"]},
    ("epix", "fill"): ["color"],
    ("epix", "font_size"): ["size"],
    ("epix", "label_color"): ["color"],
    ("epix", "dot"): {1: ["at"], 4: ["at", "offset", "text", "align"]},
    ("epix", "arrow"): ["tail", "head", "scale"],
    ("epix", "line"): ["tail", "head", "expand"],
    ("epix", "rgb"): ["r", "g", "b"],
    ("epix", "figure"): ["lower_left", "upper_right", "size", "dpi"],
    ("epix", "Path"): ["data", "closed", "filled"],
    ("epix", "Point"): ["x", "y", "z"],
    ("", "Point"): ["x", "y", "z"],
    # the taught code (programming3dcomputergraphics.mathutils / gacalc)
    ("", "translate"): ["b"],
    # the helpers in book/figures/epix/_scene2d.py
    ("", "coordinate_axes_scene"): [
        "lower_left",
        "upper_right",
        "scale_in",
        "title",
    ],
    ("", "filled_rect"): ["lower_left", "upper_right", "color", "edge_width"],
    ("", "point_label"): ["at", "text", "offset", "align"],
    ("", "vector"): ["tail", "head", "text", "offset", "color", "align"],
    ("", "framed_plot_scene"): [
        "x_lo",
        "x_hi",
        "y_lo",
        "y_hi",
        "x_interval",
        "y_interval",
        "scale_x",
        "scale_y",
        "decimals",
        "margin_left_frac",
        "margin_right_frac",
    ],
    ("", "plot_path"): ["points", "color"],
    ("", "plot_markers"): ["points", "color"],
    ("", "plot_text"): ["at", "text", "offset", "align"],
    ("", "clipped_rect"): [
        "lower_left",
        "upper_right",
        "frame_lower_left",
        "frame_upper_right",
        "width",
    ],
    ("", "_frame_with_ticks"): ["lower_left", "upper_right", "tick_len"],
    ("", "_ticks"): ["lo", "hi", "interval", "decimals"],
    ("", "_clip_seg"): ["x0", "y0", "x1", "y1", "x_lo", "x_hi", "y_lo", "y_hi"],
    # the helpers in book/figures/epix/_transform_sequence.py
    ("", "transform_frame"): [
        "geometry",
        "color",
        "frame_transform",
        "paddle_transform",
        "step",
        "title_base",
        "bound",
        "scale_in",
    ],
    ("", "_pt"): ["v"],
    ("", "_clip"): ["x0", "y0", "x1", "y1", "bound"],
    ("", "_seg"): ["a", "b", "bound"],
    ("", "_draw_grid"): ["frame_transform", "bound"],
    ("", "_draw_modelspace_frame"): ["frame_transform", "bound"],
    ("", "_draw_geometry"): ["geometry", "color", "transform"],
}
tint: str
for tint in (
    "black",
    "white",
    "red",
    "green",
    "blue",
    "yellow",
    "cyan",
    "magenta",
):
    KNOWN[("epix", tint)] = ["intensity"]
# modules whose attribute calls the table covers; any other ``x.f(...)`` is a
# method call on a value and is skipped
MODULES: frozenset[str] = frozenset({"epix", "math"})
# positional-only or variadic callees: nothing to do, nothing to report
EXEMPT_MODULES: frozenset[str] = frozenset({"math"})
EXEMPT_NAMES: frozenset[str] = frozenset(
    {"range", "len", "int", "float", "str", "print", "open", "list", "round"}
    | {"min", "max", "abs", "zip", "enumerate", "sorted", "set"}
    # exception constructors take a positional message by convention
    | {"ValueError", "TypeError", "KeyError", "RuntimeError"}
    # the taught code's positional-only and variadic callables
    | {"compose", "scale_non_uniform", "rotate"}
    # transforms held in variables: an InvertibleFunction applied to a vector
    | {"frame_transform", "paddle_transform", "axes_transform", "transform"}
)


def apply(path: Path, edits: Sequence[tuple[int, int, str]]) -> None:
    """Insert ``name=`` before each positional argument, last position first."""
    lines: list[str] = path.read_text().split("\n")
    lineno: int
    col: int
    name: str
    for lineno, col, name in sorted(edits, reverse=True):
        line: str = lines[lineno - 1]
        lines[lineno - 1] = line[:col] + f"{name}=" + line[col:]
    path.write_text("\n".join(lines))


def main() -> int:

    def scan(path: Path) -> tuple[list[tuple[int, int, str]], list[str]]:
        """Positional args to rewrite (lineno, col, name); unknown callees."""

        def names_for(
            key: tuple[str, str],
            arity: int,
        ) -> list[str] | None:
            """``key``'s parameters at this arity, if the table has them."""
            entry: Names | None = KNOWN.get(key)
            match entry:
                case None:
                    return None
                case dict():
                    return entry.get(arity)
                case _:
                    return entry

        def callee(node: ast.Call) -> tuple[str, str] | None:
            """(module, name) of ``f(...)`` or ``module.f(...)``, else None."""
            func: ast.expr = node.func
            match func:
                case ast.Name(id=name):
                    return ("", name)
                case ast.Attribute(value=ast.Name(id=module), attr=name) if (
                    module in MODULES
                ):
                    return (module, name)
                case _:
                    return None

        tree: ast.Module = ast.parse(path.read_text())
        edits: list[tuple[int, int, str]] = []
        unknown: list[str] = []
        node: ast.AST
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not node.args:
                continue
            key: tuple[str, str] | None = callee(node)
            if key is None:
                continue
            module: str
            name: str
            module, name = key
            if module in EXEMPT_MODULES or (
                module == "" and name in EXEMPT_NAMES
            ):
                continue
            params: list[str] | None = names_for(
                key,
                len(node.args) + len(node.keywords),
            ) or names_for(key, len(node.args))
            if params is None:
                unknown.append(
                    f"{path.name}:{node.lineno}: "
                    f"{module + '.' if module else ''}{name}(…)"
                )
                continue
            arg: ast.expr
            param: str
            for arg, param in zip(node.args, params, strict=False):
                if isinstance(arg, ast.Starred):
                    continue
                edits.append((arg.lineno, arg.col_offset, param))
        return edits, unknown

    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description=__doc__
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="insert the keywords in place",
    )
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="files (default: the figures and their helpers)",
    )
    args: argparse.Namespace = parser.parse_args()
    paths: list[Path] = args.paths or sorted(FIGURES.glob("*.py"))

    status: int = 0
    path: Path
    for path in paths:
        edits: list[tuple[int, int, str]]
        unknown: list[str]
        edits, unknown = scan(path)
        report: str
        for report in unknown:
            print(f"unknown callee (not rewritten): {report}")
            status = 1
        if not edits:
            continue
        if args.fix:
            apply(path, edits)
            print(f"{path.relative_to(REPO)}: {len(edits)} keyword(s) inserted")
        else:
            status = 1
            lineno: int
            col: int
            name: str
            for lineno, col, name in sorted(edits):
                print(
                    f"{path.relative_to(REPO)}:{lineno}:{col + 1}: "
                    f"positional argument; use {name}="
                )
    return status


if __name__ == "__main__":
    raise SystemExit(main())
