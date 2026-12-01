"""Write each function input in ``book/docs/perspective.rst`` as one named vector.

A function applied to a column matrix of coordinates, ``\\vec{f}_{1}(\\begin{bmatrix} {x_c}
\\\\ ... \\end{bmatrix}; nearZ_c)``, becomes ``\\vec{f}_{1}(\\vec{x}_c; nearZ_c)``; the old form
``(\\vec{f}_{2} ; nearZ_c) (\\begin{bmatrix} ... \\end{bmatrix})``, with the constants outside the
name, becomes ``\\vec{f}_{2}(\\vec{x}_c; nearZ_c)``; and a composition applied with ``*`` to a
column matrix, ``(\\vec{f}_{a} \\circ \\vec{f}_{b}) * \\begin{bmatrix} ... \\end{bmatrix}``, becomes
``(\\vec{f}_{a} \\circ \\vec{f}_{b})(\\vec{x}_c)``. Only a matrix whose entries are all the plain
coordinates of one space (``x_c``, ``y_{ndc}``, ``w_c=1``, ...) is replaced; one holding a number
or another name is left for a hand edit. Idempotent: a second run changes nothing.

Run from anywhere: ``python3 tasks/adhoc/function-notation-semicolon-constants/name_the_inputs.py``.
"""

import pathlib
import re
import sys

PAGE: pathlib.Path = (
    pathlib.Path(__file__).resolve().parents[3] / "book" / "docs" / "perspective.rst"
)
MATRIX: str = r"\\begin\{bmatrix\}(?P<body>(?:(?!\\end\{bmatrix\}).)*?)\\end\{bmatrix\}"
ENTRY: re.Pattern[str] = re.compile(r"^\{?([xyzw])_\{?(c|ndc|clip)\}?(=1)?\}?$")


def space_of(body: str) -> str | None:
    """The space a column matrix's coordinates belong to, or None if any entry is not a
    plain coordinate of that one space."""
    entries: list[str] = [e.strip() for e in body.split(r"\\") if e.strip()]
    spaces: set[str] = set()
    entry: str
    for entry in entries:
        match: re.Match[str] | None = ENTRY.match(entry)
        if match is None:
            return None
        spaces.add(match.group(2))
    if len(spaces) != 1 or len(entries) != 4:
        return None
    space: str = spaces.pop()
    return r"\vec{x}_c" if space == "c" else rf"\vec{{x}}_{{{space}}}"


def outside_constants(match: re.Match[str]) -> str:
    """``(\\vec{f}_{n} ; k) (matrix)`` -> ``\\vec{f}_{n}(name; k)``."""
    name: str | None = space_of(match.group("body"))
    if name is None:
        return match.group(0)
    return rf"\vec{{f}}_{{{match.group('n')}}}({name}; {match.group('constants').strip()})"


def applied(match: re.Match[str]) -> str:
    """``function(matrix`` -> ``function(name``."""
    name: str | None = space_of(match.group("body"))
    if name is None:
        return match.group(0)
    return match.group("function") + "(" + name


def composition(match: re.Match[str]) -> str:
    """``(f \\circ g) * matrix`` -> ``(f \\circ g)(name)``."""
    name: str | None = space_of(match.group("body"))
    if name is None:
        return match.group(0)
    return match.group("composed") + "(" + name + ")"


def main() -> int:
    """Rewrite the page in place and report how many inputs were named."""
    text: str = PAGE.read_text()
    rules: list[tuple[re.Pattern[str], object]] = [
        (
            re.compile(
                r"\(\\vec\{f\}_\{(?P<n>\d)\}\s*;\s*(?P<constants>[^)]*)\)\s*\(\s*"
                + MATRIX
                + r"\s*\)",
                re.S,
            ),
            outside_constants,
        ),
        (
            re.compile(
                r"(?P<function>\\vec\{f\}_\{[a-z0-9]+\}(?:\^\{[a-z]+\})?)\s*\(\s*" + MATRIX,
                re.S,
            ),
            applied,
        ),
        (
            re.compile(
                r"(?P<composed>\((?:\s*\\vec\{f\}_\{[a-z0-9]+\}(?:\^\{[a-z]+\})?\s*\\circ)+"
                r"\s*\\vec\{f\}_\{[a-z0-9]+\}(?:\^\{[a-z]+\})?\s*\))\s*\*?\s*"
                + MATRIX,
                re.S,
            ),
            composition,
        ),
    ]
    count: int = 0
    pattern: re.Pattern[str]
    for pattern, rule in rules:
        text, n = pattern.subn(rule, text)  # type: ignore[arg-type]
        count += n
    PAGE.write_text(text)
    print(f"{PAGE.name}: {count} matches examined")
    return 0


if __name__ == "__main__":
    sys.exit(main())
