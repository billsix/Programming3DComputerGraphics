# Review the ePiX figure migration

**Status:** open — the agent's half done 2026-12-07 (branch `overnight-2026-12-07`);
left: the maintainer's visual review (A) and the marker-colour and tick calls (B)

**Priority:** 3

**Difficulty:** 3

**Created:** 2026-10-11 (William Emerison Six <billsix@gmail.com>)

## BLUF

The book's gnuplot + matplotlib figures were replaced by ePiX
(`tasks/archive/2026/10/12/replace-book-figures-with-epix.md`, done 2026-10-12). This
task is the **review + finish** pass: eyeball the 35 ported figures against the
originals, decide the handful of open cosmetic/policy calls, and complete the doc/gate
loose ends before the maintainer relies on it. "Done" = every item below is checked off
(fixed, or consciously accepted). Nothing here blocks the book from building — a clean
containerized `sphinx-build html` already passes with zero figure-related warnings;
these are quality/polish/verification items.

## Context

- Work record + decisions: `tasks/archive/2026/10/12/replace-book-figures-with-epix.md`.
- The 35 figure sources: `book/figures/epix/*.py` (driven by
  `tools/render_epix_figures.py` → `book/docs/_static/epix/<name>.{pdf,png}`).
- **Side-by-side comparison images (generated during the port):** `output/epix-parity/`
  — `<name>-EPIX.png` next to `orig/<name>-ORIG.png` (gitignored; regenerate by
  rendering a figure and the corresponding original).
- Authoritative figure-toolchain doc to update:
  `tasks/reference/book-figures-and-images.md`.
- The migration kept graphviz (`.dot`), texExpToPng (`.tex` + `inlinetex`), and the
  executed notebooks (matplotlib via `util/nbplotutils.py`) — those are NOT ePiX's job
  and were deliberately left in place.

## Review checklist

### A. Visual parity (the main review — compare `output/epix-parity/`)

- [ ] **gnuplot family (13):** `monitor`, `monitor2`, `screenspace`, `screenspace2`,
  `ndcSpace`, `ndcSpace1`, `viewport`, `plot1`–`plot4`, `disproportionate1/2`. Check the
  gist: frame + ticks, paddle rectangles/paths, coordinate labels, the clipped
  "off-screen" paddles in `screenspace`, the stretched aspect in `disproportionate`.
- [ ] **transform family (21):** `translation-forwards-{0,2,3}`,
  `translation2-forwards-{0,2,3}`, `scale-{0,2,4}`, `incorrectrotate-forwards-{1..6}`,
  `rotate-sloppy-forwards-{3..8}`. Check the paddle positions per frame, the moving
  modelspace axes, and the **rotated grid** in the rotation round-1 frames
  (`incorrectrotate-4`, `rotate-sloppy-6`).
- [ ] `modelspace` (the ch16 paddle).
- [ ] Spot-check the figures **in the rendered PDF** (lualatex), not just the HTML PNGs
  — font size, line weight and label legibility at book scale can differ.

### B. Open cosmetic / policy calls

- [ ] **Marker colour.** The gnuplot coordinate plots' vertex dots render **black**; the
  gnuplot originals used **cyan** (`pt 7`). `plot_markers` has a `PLOT_MARKER` cyan
  default but ePiX `dot` draws in the pen colour — decide: keep black (cleaner), or make
  the markers actually cyan (needs a coloured-dot path in `_scene2d.py`).
- [x] **`E501` in figure sources.** Done 2026-12-07: reflowed to 80 columns (decided by
  the maintainer's go-ahead of the overnight plan). The 142 long lines went three ways:
  the Markdown cells by
  `tasks/adhoc/review-epix-figure-migration/reflow_figure_prose.py` (gacalc's
  `check_notebook_prose_width.py` at 80 columns, idempotent); the docstrings and comment
  blocks of `_scene2d.py`, `_transform_sequence.py` and `tools/render_epix_figures.py`
  by an allowlist of paragraphs read first,
  `tasks/adhoc/review-epix-figure-migration/reflow_docstrings.py` (idempotent); and the
  rest by hand (one-line docstrings reworded, the step list and the string literals
  shortened or split, one-word orphan lines reworded away). **Left long on purpose:**
  the Markdown headings of 7 figure files (`incorrectrotate-forwards-4`, `plot1`,
  `rotate-sloppy-forwards-8`, `screenspace`, `screenspace2`, `translation-forwards-2`,
  `translation2-forwards-2`), since a heading cannot wrap. `format.sh` still does not
  lint `book/figures/` or `tools/`.
- [ ] **Tick intervals / aspect.** The gnuplot figures use hand-picked tick intervals
  and `scale_x`/`scale_y` approximating gnuplot's auto-choices and `set size ratio`.
  Confirm they read well; nudge intervals/scales if a figure looks off.

### C. Gate / tooling loose ends

- [x] **Port `check_epix_keywords.py`.** Done 2026-12-07:
  `tools/check_epix_keywords.py`, from github.com/billsix/geometricalgebra
  `tools/check_epix_keywords.py`, with the table rebuilt for this book's helpers (the
  public ones and the private ones in `_scene2d.py` / `_transform_sequence.py`) and
  `translate(b=...)`; it exempts the positional-only or variadic `compose`,
  `scale_non_uniform` and `rotate` (typed `Callable[[float], ...]`, so a keyword would
  not type-check), transforms held in variables, and method calls on values. Wired into
  `entrypoint/format.sh`. The figure files already passed; its `--fix` inserted 34
  keywords, all in the private helper calls of `_scene2d.py` (8) and
  `_transform_sequence.py` (26).
- [x] **Full build:** done 2026-12-07 after the reflow and keyword edits:
  `rm -rf book/docs/_build`, then the image's `entrypoint.sh` (html, latexpdf, epub)
  through `make shell-exec`. Exit 0, all three forms built, all 35 figures rendered.
- [x] **`USE_EPIX=0` / lean degrade:** checked 2026-12-07 without building a second
  image: the renderer run in the project image with `elaps` taken off `PATH` printed the
  `USE_EPIX=0` message and exited nonzero.

### D. Docs to update

- [x] **`tasks/reference/book-figures-and-images.md`** — DONE 2026-10-12 (pre-squash
  rewrite): §1 now describes four toolchains with ePiX in place of gnuplot + matplotlib,
  the clean-build note no longer cites the retired console script, and §4's imgconverter
  line is corrected.
- [x] **`CLAUDE.md`** — DONE 2026-10-12: item 4 added to the "Keeping the Dockerfile,
  Makefile … in sync" section (`USE_EPIX`/`EPIX_COMMIT` late layer, the
  `entrypoint/epix/` scripts, the pin matching gacalc, figures from `book/figures/epix/`
  driving `mathutils`).
- [x] **`conf.py` imgconverter:** documented (kept; it serves only the remaining
  committed SVG art, `Maththing.svg` and the CC images). The clean `make latexpdf` of
  2026-12-07 built the PDF.

### E. Cleanliness checks

- [x] `rg "_static/(monitor|screenspace|ndcSpace|viewport|plot[1-4]|disproportionate|translation-forwards|translation2-forwards|scale-[024]|incorrectrotate|rotate-sloppy|modelspace)\.(svg|png)" book/docs/*.rst`
  → **zero** (checked with `git grep` 2026-12-07).
- [x] `rg "generate_plots_for_book|plotsforbook|_static/gnuplot" .` (excl. `.venv`, task
  docs/archive) → **zero live references** (2026-12-07; the one match is the
  `_scene2d.py` docstring naming the family `framed_plot_scene` replaced).
- [x] Clean-build warning count hasn't regressed vs the count recorded in
  `book-figures-and-images.md` (nbsphinx's 3 "kernel over TCP" warnings are expected and
  unrelated). Checked 2026-12-07: the clean HTML build has 3 warnings, none from a
  figure (`framebuffer` and `ndc` twice in the `index.rst` toctree;
  `Title underline too short` at `book/docs/programmingproj1.rst:36`), below the 10
  recorded for 2026-07-23. The EPUB builder adds its own `duplicated ToC entry` and
  `unknown mimetype` notices for every non-page file under `_static/` (the `.dot`,
  `.tex` and figure `.pdf` sources), which are not figure failures.

## Done-but-record

The migration itself: `USE_EPIX` container layer, the renderer, the 35 figures (22
driving `mathutils`), the `.rst` rewiring (42 refs, by a one-shot codemod removed at
archive — see git history), and the retirement of `plotsforbook/` + the gnuplot subtree.
All staged; the maintainer commits.
