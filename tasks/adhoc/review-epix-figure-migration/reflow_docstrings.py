#!/usr/bin/env python3
"""Rewrap an explicit allowlist of docstring and comment paragraphs to 80 columns.

Each entry of ``ALLOWLIST`` names a file and the exact text that starts one paragraph
(read by hand before it was listed). The paragraph runs from that line to the line
that closes the docstring (ends with ``\"\"\"``) or to the line before a blank line, a
blank comment line, or a line of another kind. It is rewrapped as a whole at 80
columns with its own indent, never breaking inside a backticked span. Lists, tables
and code are never listed. Prints each paragraph before and after; a second run
changes nothing.

Usage: ``python tasks/adhoc/review-epix-figure-migration/reflow_docstrings.py``
"""

from __future__ import annotations

import pathlib
import re
import textwrap

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
LIMIT: int = 80
GLUE: str = "\x00"
UNBREAKABLE: re.Pattern[str] = re.compile(r"``[^`]+``|`[^`]+`")
QUOTES: str = '"""'

ALLOWLIST: tuple[tuple[str, str], ...] = (
    (
        "book/figures/epix/_transform_sequence.py",
        "The ePiX replacement for the",
    ),
    (
        "book/figures/epix/_transform_sequence.py",
        "The modelspace frame is drawn as",
    ),
    (
        "book/figures/epix/_transform_sequence.py",
        "Run by `tools/render_epix_figures.py`",
    ),
    (
        "book/figures/epix/_transform_sequence.py",
        '"""Liang-Barsky clip of the segment',
    ),
    (
        "book/figures/epix/_transform_sequence.py",
        '"""The unit grid, drawn under',
    ),
    (
        "book/figures/epix/_transform_sequence.py",
        '"""The modelspace frame under',
    ),
    (
        "book/figures/epix/_transform_sequence.py",
        '"""One frame of a transformation',
    ),
    ("book/figures/epix/_scene2d.py", "A labelled coordinate-axes stage"),
    ("book/figures/epix/_scene2d.py", "Figure files are jupytext"),
    ("book/figures/epix/_scene2d.py", "# What `epix.figure(...)` yields"),
    ("book/figures/epix/_scene2d.py", "# gnuplot-default-ish colours"),
    ("book/figures/epix/_scene2d.py", "# The last point repeats the first"),
    (
        "book/figures/epix/_scene2d.py",
        '"""``epix.figure`` with a gnuplot-style',
    ),
    (
        "book/figures/epix/_scene2d.py",
        "``lower_left``/``upper_right`` are the FRAME",
    ),
    ("book/figures/epix/_scene2d.py", "# canvas margins past the frame"),
    (
        "book/figures/epix/_scene2d.py",
        "# Fill first (needs the closed polygon)",
    ),
    ("book/figures/epix/_scene2d.py", '"""A gnuplot-style framed plot'),
    ("book/figures/epix/_scene2d.py", "# Repeat the first point last"),
    ("book/figures/epix/_scene2d.py", '"""The outline of a rectangle'),
    ("tools/render_epix_figures.py", "Each figure is a jupytext"),
    ("tools/render_epix_figures.py", "A page then references the figure"),
    ("tools/render_epix_figures.py", "# Every figure's PNG is flattened"),
    ("tools/render_epix_figures.py", "# Runs inside the fresh interpreter"),
    ("tools/render_epix_figures.py", "# background: the figure's own"),
)


def paragraph_end(lines: list[str], start: int, comment: bool) -> int:
    """Return the index one past the paragraph that starts at ``lines[start]``."""
    end: int = start
    while end < len(lines):
        stripped: str = lines[end].strip()
        if end > start and (
            stripped in ("", "#")
            or stripped.startswith(QUOTES)
            or stripped.startswith("- ")
            or comment != stripped.startswith("#")
        ):
            return end
        if not comment and stripped.endswith(QUOTES) and stripped != QUOTES:
            if end > start or stripped.count(QUOTES) == 2:
                return end + 1
        end += 1
    return end


def rewrap(block: list[str]) -> list[str]:
    """Rewrap one paragraph, keeping its indent, comment marker and quotes."""
    first: str = block[0]
    indent: str = first[: len(first) - len(first.lstrip())]
    comment: bool = first.lstrip().startswith("#")
    opens: bool = first.lstrip().startswith(QUOTES)
    closes: bool = block[-1].rstrip().endswith(QUOTES) and not comment
    words: list[str] = []
    for line in block:
        text: str = line.strip()
        if comment:
            text = text.removeprefix("#").strip()
        words.append(text)
    body: str = " ".join(words)
    if opens:
        body = body.removeprefix(QUOTES)
    if closes:
        body = body.removesuffix(QUOTES).rstrip() + QUOTES
    glued: str = UNBREAKABLE.sub(lambda m: m.group(0).replace(" ", GLUE), body)
    prefix: str = indent + ("# " if comment else "")
    wrapped: list[str] = textwrap.wrap(
        glued,
        width=LIMIT,
        initial_indent=prefix + (QUOTES if opens else ""),
        subsequent_indent=prefix,
        break_long_words=False,
        break_on_hyphens=False,
    )
    return [w.replace(GLUE, " ") + "\n" for w in wrapped]


def main() -> None:
    """Rewrap every allowlisted paragraph in place and print before/after."""
    for relative, anchor in ALLOWLIST:
        path: pathlib.Path = ROOT / relative
        lines: list[str] = path.read_text().splitlines(keepends=True)
        matches: list[int] = [
            i for i, line in enumerate(lines) if line.strip().startswith(anchor)
        ]
        if len(matches) != 1:
            raise SystemExit(
                f"{relative}: {anchor!r} matched {len(matches)} lines"
            )
        start: int = matches[0]
        end: int = paragraph_end(
            lines, start, lines[start].lstrip().startswith("#")
        )
        before: list[str] = lines[start:end]
        after: list[str] = rewrap(before)
        if after != before:
            print(
                f"--- {relative}:{start + 1}\n{''.join(before)}+++\n{''.join(after)}"
            )
            lines[start:end] = after
            path.write_text("".join(lines))


if __name__ == "__main__":
    main()
