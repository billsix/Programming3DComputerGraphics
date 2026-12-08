# Dark-mode-friendly images for the furo HTML book

**Status:** done (2026-12-08)

**Created:** 2026-08-02

Every generated image in the HTML book has a dark-mode twin, and furo shows the twin in
dark mode. How it works now is in `tasks/reference/book-figures-and-images.md` §5.

## Decisions

- **2026-08-02, the maintainer:** best fidelity, i.e. real light and dark assets for
  every generated image. A CSS `filter: invert(1) hue-rotate(180deg)` over the line-art
  was the cheaper alternative and was rejected: it only approximates the coloured plots'
  hues and has to keep its hands off the photos.
- **2026-12-08, William Emerison Six <billsix@gmail.com>, accepting the agent's
  recommendation:** pair automatically with a Sphinx extension rather than hand-write an
  `only-light`/`only-dark` pair on about 130 directives. Generate every twin at build
  time (gitignored, like the light images). Photos and screenshots get a light matte
  instead of dark variants. The matplotlib outputs of the two executed notebooks
  (`ndc.ipynb`, `sampling.ipynb`) are left out, since they are cell outputs rather than
  images.

## What was done

- `book/docs/_ext/darkimages.py` adds each image's `_static/dark/` twin after it on
  `doctree-read` (before the image collector). The light image is classed `only-light`
  and the twin `only-dark`; the twins are dropped for builders other than HTML; an image
  with no twin is classed `dark-matte`. `_static/custom.css` frames `dark-matte` in dark
  mode and no longer forces a white background behind every SVG.
- ePiX: `_scene2d.py` gained `DARK`, `themed`, `INK`, `PAPER` and a theme-aware
  `BACKGROUND`, `_transform_sequence.py` themes its colours, and `modelspace.py` fills
  with `PAPER`. `tools/render_epix_figures.py --theme dark` writes the dark PNGs, and
  `entrypoint/entrypoint.sh` runs it after the light render.
- `_static/Makefile` target `darkImages` builds the dark math labels, graphs and the two
  SVGs; `_ext/inlinetex.py` writes a dark twin beside each PNG it renders.
- Found along the way: texExpToPng's `--fg` has no effect (its output stays black), so
  the dark math is rendered on a transparent background and recoloured with
  `magick -fill '#e6e6e6' -colorize 100`. Graphviz resolves `<IMG SRC>` labels beside
  the `.dot` file, so each dark graph is drawn from a copy of its `.dot` inside `dark/`.

## Verification

- The light ePiX render is byte-identical: the eepic of all 35 figures hashed the same
  before and after (a one-shot script,
  `tasks/adhoc/dark-mode-images/figure_eepic_hashes.py` in this record's work commit,
  run on a `git archive` of the unchanged figures and on the working tree).
- The full `entrypoint/entrypoint.sh` build (HTML, PDF, EPUB) exited 0 in the existing
  image. 252 `only-dark` images on 20 HTML pages, each pointing at a file in `_images/`;
  104 `dark-matte` images; no twin in the LaTeX source or the EPUB.
- Dark PNGs inspected by eye: `rotate-sloppy-forwards-5`, `plot2`, `modelspace`,
  `demo06` (graph with dark labels) and its label `p1ToWDemo06`.
- Not checked: the pages in a real browser switching between furo's light and dark
  themes.
