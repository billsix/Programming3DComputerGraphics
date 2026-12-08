"""Hash the eepic of every ePiX figure in a directory, each run in a fresh process.

Proves the light render is unchanged by the dark-mode theme switch: run it on an
extracted copy of the unchanged ``book/figures/epix`` (``git archive``) and on the
working tree, with the same theme, and compare the two outputs.

Usage (in the image, from the repository root):
``python tasks/adhoc/dark-mode-images/figure_eepic_hashes.py FIGURE_DIR [light|dark]``
"""

import hashlib
import os
import pathlib
import subprocess
import sys

_CHILD: str = r"""
import runpy, sys
g = runpy.run_path(sys.argv[1])
sys.stdout.write(g["fig"].eepic)
"""


def main() -> None:
    figures: pathlib.Path = pathlib.Path(sys.argv[1]).resolve()
    theme: str = sys.argv[2] if len(sys.argv) > 2 else "light"
    src: pathlib.Path
    for src in sorted(figures.glob("[!_]*.py")):
        eepic: str = subprocess.run(
            [sys.executable, "-c", _CHILD, str(src)],
            check=True,
            cwd=figures,
            capture_output=True,
            text=True,
            env={**os.environ, "BOOK_FIGURE_THEME": theme},
        ).stdout
        digest: str = hashlib.sha256(eepic.encode()).hexdigest()[:16]
        sys.stdout.write(f"{digest} {src.name}\n")


if __name__ == "__main__":
    main()
