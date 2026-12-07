# Review the ePiX figure migration

**Done:** 2026-12-07; created 2026-10-11 by William Emerison Six <billsix@gmail.com>,
closed by the maintainer on 2026-12-07 without the visual review

**Related:** `tasks/archive/2026/10/12/replace-book-figures-with-epix.md` (the migration
itself)

## What it was

The finishing pass on the ePiX port of the book's 35 gnuplot and matplotlib figures
(`book/figures/epix/*.py`, rendered by `tools/render_epix_figures.py`): the tooling and
doc loose ends, the cleanliness checks, and a visual review against the originals.

## What was done

- **Prose width:** the figure sources and `tools/render_epix_figures.py` reflowed to 80
  columns (2026-12-07). Markdown cells by a port of gacalc's prose-width tool, the
  docstrings and comment blocks by an allowlist of paragraphs read first, the rest by
  hand. The Markdown headings of 7 figure files stay long, since a heading cannot wrap.
  `format.sh` does not lint `book/figures/` or `tools/` for `E501`.
- **Keyword-argument gate:** `tools/check_epix_keywords.py`, ported from
  github.com/billsix/geometricalgebra with the table rebuilt for this book's helpers,
  wired into `entrypoint/format.sh`; its `--fix` inserted 34 keywords in the private
  helpers of `_scene2d.py` and `_transform_sequence.py`.
- **Builds and degrade:** a clean build (html, latexpdf, epub) rendered all 35 figures;
  with `elaps` off `PATH` the renderer prints the `USE_EPIX=0` message and exits
  nonzero.
- **Docs:** `tasks/reference/book-figures-and-images.md` and `CLAUDE.md` describe the
  ePiX toolchain; `conf.py`'s imgconverter is kept for the remaining committed SVG art.
- **Cleanliness:** no `.rst` refers to a retired figure image and nothing live names the
  gnuplot pipeline; the clean HTML build has 3 warnings, none from a figure.

## Not done, by the maintainer's decision

The maintainer closed the task on 2026-12-07 without the visual review of the figures
against the originals, so these were never checked or decided: the parity of the gnuplot
and transform families and `modelspace`, a look at the figures in the PDF, the
vertex-marker colour (ePiX draws them black; the gnuplot originals were cyan), and
whether the hand-picked tick intervals and scales read well.

The two reflow scripts were one-shot and were removed when the task was archived.
