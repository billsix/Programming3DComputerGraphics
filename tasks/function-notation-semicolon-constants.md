# Write the book's functions as `f(x; constants)`, as geometricalgebra's book does

**Status:** ready — go-ahead given (William Emerison Six <billsix@gmail.com>, 2026-12-01), in the overnight batch on branch `overnight-2026-12-01`; not started
**Priority:** 5
**Difficulty:** 5
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>)
**Source:** github.com/billsix/geometricalgebra, `tasks/archive/2026/12/01/function-notation-general-input-x.md`

## BLUF

geometricalgebra's book now writes every function as `y = f(x; constants)`: the input is `x`, the output `y`, what is
held constant follows a semicolon, and a function named without its input has an empty box (`t(□; b) ∘ r(□; θ)`). This
book still writes `\vec{f}_{p_1}^{w} = \vec{R}_{<\theta_{1}>} \circ \vec{T}_{<x_{1}, y_{1}>}`, with the constants in
subscripts as angle-bracket tuples, and `perspective.rst` writes inputs out as column matrices. Done = the Cayley-graph
edge labels, the seven book pages and the three demos' graph-to-code comments follow the rules below, `CLAUDE.md` and
`tasks/reference/python-coding-standard-mvp.md` describe the new notation, and `make docs` builds.

## Context

Read first: the rules, github.com/billsix/geometricalgebra `tasks/reference/function-notation.md` (rules 1 to 10 and the
table of functions); its reader-facing explanation, `book/docs/notation.rst` in that repo; here,
`tasks/reference/book-figures-and-images.md` (how the labels become images) and `tasks/reference/book-and-docs-pipeline.md`.

**What is written today** (counted 2026-12-01):

| Where | What | Count |
|---|---|---|
| `book/docs/_static/*.tex` | one-line math labels, rendered to PNG by `texExpToPng` (`book/docs/_static/Makefile`, `%.png: %.tex`) | 31 files |
| `book/docs/_static/*.dot` | graphviz graphs whose edge labels are those PNGs (`<IMG SRC="p1ToWname.png"/>`), so they change when the PNGs are rebuilt; only the unused `assignment2.dot` writes a label in HTML (`f<SUB>p1</SUB><SUP>w</SUP>`) | 29 files |
| book pages, lines with `\vec{T}`/`\vec{S}`/`\vec{R}`/`\vec{f}` | `perspective.rst` 20, `ch16.rst` 6, `ch09.rst` 5, `ch06.rst` 4, `ch07.rst` 4, `ch02.rst` 3, `ch10.rst` 2 | 44 lines |
| graph-to-code comments above the imports | "read the graph labels as: R -> rotate(...) T -> translate(b=...) S -> uniform_scale(m=...)" | `demos/demo05.py`, `demo06.py`, `demo07.py` |
| `CLAUDE.md` ("Python naming wins over the book's `\vec{R}`/`\vec{T}`/`\vec{S}` shorthand") and `tasks/reference/python-coding-standard-mvp.md` ("Python naming wins over the book's mathematical shorthand") | describe the old labels | 2 docs |

Examples: `p1ToWDemo07.tex` is `\vec{f}_{p_1}^{w} = \vec{R}_{<\theta_{1}>} \circ \vec{T}_{<x_{1}, y_{1}>}`;
`ndcToScreenspace.tex` is four steps, `\vec{T}_{< -\frac{1}{2}, -\frac{1}{2} >} \circ \vec{S}_{<w,h>} \circ …`;
`ch02.rst` composes `\vec{f}_{d}^{b}(\vec{x}) = \vec{f}_{a}^{b}(\vec{f}_{c}^{a}(\vec{f}_{d}^{c}(\vec{x})))`, which already
has an input `x`. `perspective.rst` has its own semicolon, outside the name and with a written-out input:
`(\vec{f}_{2} ; nearZ_c)(\begin{bmatrix} … \end{bmatrix})`, and `(\vec{f}_{4} \circ \vec{f}_{3} \circ \vec{f}_{2} \circ
\vec{f}_{1}; farZ_c, nearZ_c, top, right)`.

**Not in scope:** the ePiX figures (`book/figures/epix/`) label points only (paddle corners), not functions. The Python
code keeps its names (`translate`, `rotate`, `uniform_scale`; `m` and `b` stay protected).

**Unused, noticed while counting:** `assignment2.dot` and `demo18-8.dot` to `demo18-11.dot` are not shown by any page,
`demo18-9` to `-11` are not in the `_static` Makefile, and `formula.tex` is not used. Whether to delete them is outside
this task; skip them rather than convert them.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-01: "your recommendation to all")

1. **Apply geometricalgebra's `function-notation.md` here,** to the graph labels, the pages, the demo comments and the two
   docs that describe the labels.
2. **A from-to name stays a name.** `\vec{f}_{p_1}^{w}` names the change from paddle-1 space to world space; `p_1` and
   `w` are spaces, not values, so they are not constants after a semicolon. It gets an input and keeps its sub- and
   superscript: `\vec{f}_{p_1}^{w}(\vec{\mathbf{x}}) = t(r(\vec{\mathbf{x}}; θ_1); \vec{\mathbf{p}}_1)`, or without
   the input `\vec{f}_{p_1}^{w} = t(□; \vec{\mathbf{p}}_1) ∘ r(□; θ_1)`. (geometricalgebra's `R_a^b` became `r(x; a, b)`
   only because its `a` and `b` were vectors.)
3. **Paddle positions become named vectors.** `<x_1, y_1>` becomes `\vec{\mathbf{p}}_1` (and `<x_2, y_2>`,
   `\vec{\mathbf{p}}_2`), since `x_1` is now the input's first coordinate (rule 1). A position written out goes on the
   right-hand side in `e_1`/`e_2` form, `\vec{\mathbf{p}}_1 = x_1 * \vec{\mathbf{e}}_1 + …` with letters chosen so they
   do not clash; the same for other angle-bracket constants (`<w, h>`, `<\frac{1}{2}, \frac{1}{2}>`, `<0, c>`).

## Plan

1. [ ] Go-ahead from the maintainer.
2. [ ] Choose the letters for the remaining constants (screen width and height, the paddles' offsets `c` and `d`, the
   `nearZ_c`/`farZ_c`/`top`/`right` of `perspective.rst`) so none is `x`, `y` or a coordinate. Record them here.
3. [ ] Rewrite the 30 `.tex` labels in use (skip `formula.tex`); the `.dot` files need no edit. A long label (`ndcToScreenspace.tex`) keeps its `\\` breaks.
4. [ ] Rewrite the 44 lines in the seven pages. `perspective.rst`: write each `f_n` with an input `\vec{\mathbf{x}}` and its
   constants after a semicolon inside the parentheses, `\vec{f}_{2}(\vec{\mathbf{x}}; nearZ_c)`; state the input's
   coordinates first ("Let `\vec{\mathbf{x}} = …`. Then …", rule 4), not as the argument. Add the "Most mathematics books
   write … This book writes … throughout" sentence once, where the book first composes `T`, `R` and `S` (rule 7), or
   a short notation note pointing at it.
5. [ ] Update the three demo comments to read the new labels (`t -> translate(b=...)`, `r -> rotate(...)`,
   `s -> uniform_scale(m=...)`), `CLAUDE.md`'s line and `tasks/reference/python-coding-standard-mvp.md`'s section.
6. [ ] Gates: `make docs` (the labels are rebuilt from `.tex`); look at the rebuilt graph PNGs and the changed PDF pages;
   `make format` for the demo comments.

## Open questions

None open. Step 2's letters are the agent's to choose and record.
