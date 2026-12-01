"""Rewrite a table of tuples as calls to a dataclass with named fields.

Usage: ``python3 tuples_to_dataclass.py FILE TABLE CLASS FIELD [FIELD ...]``

In FILE, finds the list literal that ``TABLE: list[tuple[Any, ...]] = [`` (or a local
``    TABLE: …``) opens, and rewrites each top-level tuple in it, ``(x, y, z)``, as
``CLASS(FIELD=x, FIELD=y, FIELD=z)``, keeping the comments and blank lines between the
entries; the annotation becomes ``list[CLASS]``. A tuple must have one item per field.
The class itself and the loops that read the table are edited by hand. Idempotent: a
second run finds no such annotation and changes nothing. Run ``ruff format`` afterwards.
"""

import pathlib
import re
import sys


def split_items(text: str) -> list[str]:
    """The comma-separated items of a tuple's inside, at bracket depth 0."""
    items: list[str] = []
    depth: int = 0
    current: list[str] = []
    char: str
    for char in text:
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1
        if char == "," and depth == 0:
            items.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    tail: str = "".join(current).strip()
    if tail:
        items.append(tail)
    return items


def main() -> int:
    """Rewrite the table in place; report how many entries changed."""
    path: pathlib.Path = pathlib.Path(sys.argv[1])
    table: str = sys.argv[2]
    cls: str = sys.argv[3]
    fields: list[str] = sys.argv[4:]
    text: str = path.read_text()
    head: re.Pattern[str] = re.compile(
        rf"^(\s*{re.escape(table)}): list\[tuple\[Any, \.\.\.\]\] = \[", re.M
    )
    match: re.Match[str] | None = head.search(text)
    if match is None:
        print(f"{path.name}: {table} already converted or absent")
        return 0
    start: int = match.end()
    out: list[str] = [text[: match.start()], f"{match.group(1)}: list[{cls}] = ["]
    depth: int = 0
    entry_start: int = -1
    count: int = 0
    i: int = start
    while i < len(text):
        char: str = text[i]
        if char == "#" and depth == 0:  # a comment between entries: copy it whole
            end: int = text.index("\n", i)
            out.append(text[i:end])
            i = end
            continue
        if char in "([{":
            if depth == 0:
                entry_start = i
            depth += 1
        elif char in ")]}":
            if depth == 0:  # the table's own closing bracket
                out.append(text[i:])
                break
            depth -= 1
            if depth == 0:
                items: list[str] = split_items(text[entry_start + 1 : i])
                if len(items) != len(fields):
                    sys.exit(f"{path.name}: entry has {len(items)} items, not {len(fields)}")
                pairs: str = ", ".join(f"{f}={v}" for f, v in zip(fields, items, strict=True))
                out.append(f"{cls}({pairs})")
                count += 1
                i += 1
                continue
        if depth == 0:
            out.append(char)
        i += 1
    path.write_text("".join(out))
    print(f"{path.name}: {table}: {count} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
