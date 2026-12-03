# Write the book's functions as `f(x; constants)`, as geometricalgebra's book does

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`)

**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>)

**Source:** github.com/billsix/geometricalgebra,
`tasks/archive/2026/12/01/function-notation-general-input-x.md`; its rules are that
repository's `tasks/reference/function-notation.md`.

## What was done

The book's function notation now follows geometricalgebra's: the input first, what is
held constant after a semicolon, `\Box` for an input that is not named, an argument
always one name.

- **Graph labels** (`book/docs/_static/*.tex`): the 12 labels that name a step changed,
  for example
  `\vec{f}_{p_1}^{w} = \vec{R}_{<\theta_{1}>} \circ \vec{T}_{<x_{1}, y_{1}>}` became
  `\vec{f}_{p_1}^{w} = \vec{r}(\Box; \theta_1) \circ \vec{t}(\Box; \vec{p}_1)`, and
  `\vec{S}_{<\frac{1}{10}, \frac{1}{10}>}` became `\vec{s}(\Box; \frac{1}{10})`. The 24
  labels that are only a from-to name (`\vec{f}_{w}^{ndc}`) and the two
  money/temperature examples were already in the form. No `.dot` file needed an edit.
- **Pages:** `perspective.rst` names each input once (`\vec{x}_c`, `\vec{x}_{ndc}`,
  `\vec{x}_{clip}`, introduced in a sentence where first used) instead of a column
  matrix inside the parentheses, by
  \`\`name_the_inputs.py`(a one-shot codemod, idempotent, checked by a second run; in git history under`tasks/adhoc/function-notation-semicolon-constants/`); the old `(\\vec{f}_{2}
  ; nearZ_c)(…)`became`\\vec{f}_{2}(\\vec{x}_c;
  nearZ_c)`, and the three bullets that evaluated at specific points now name those points first (`\\vec{x}_{near}`, `\\vec{x}\_{far}`, `\\vec{u}`, `\\vec{v}`). `ch06.rst`writes the paddle and world-to-NDC functions with the input`\\vec{x}`and the translate`\\vec{t}(\\vec{x};
  \\vec{p}\_1)`, introduced in one sentence; `ch09.rst`'s derivation uses `\\vec{t}(\\Box;
  \\vec{p}\_1)`, `\\vec{r}(\\Box; \\theta_1)`and the inverse`\\vec{t}^{-1}(\\Box;
  \\vec{p}\_1)\`.
- **Demos and docs:** the graph-to-code comments of `demo05.py` to `demo07.py` read the
  new labels; `CLAUDE.md` and `tasks/reference/python-coding-standard-mvp.md` describe
  them; `tasks/reference/book-figures-and-images.md` records the two build fixes below.

**Corrections found on the way** (they were wrong before the notation change, and the
new form made them visible): `\vec{f}_{3}` uses `farZ_c` and `\vec{f}_{4}` uses `top`
and `right`, so their constant lists gained those; the clip-to-NDC function's input is
`\vec{x}_{clip}`, not the `x_{ndc}` it was labelled with; and the clip-to-clip round
trip is `\vec{f}_{ndc}^{clip}(\Box; w) \circ \vec{f}_{clip}^{ndc}`, clip to NDC first,
which the old order, read right to left, had reversed.

**Two build fixes.** texExpToPng's LaTeX template has neither `\Box` nor `\square`, so
the book build failed on the first new label; each label that uses `\Box` starts with a
one-line definition (a tight `\fbox`), and `book/docs/_ext/inlinetex.py` prepends the
same line to any equation block that uses it. And the `_static` Makefile now makes each
graph depend on the label images it embeds; before, an incremental build left the graphs
showing the old labels.

**Choices made here** (the task left them to the executor): the book keeps its own
typography, `\vec{x}` without bold and an arrow on every vector-valued function name
(`\vec{t}`, `\vec{r}`, `\vec{s}`), rather than geometricalgebra's bold; constants with
no natural name keep the book's `<a, b>` vector literal after the semicolon
(`\vec{t}(\Box; <0, c>)`), since the book has no basis-vector notation; and the GL
coordinate names `x`, `y`, `z`, `w` stay, since rule 9 (axes named by basis vectors) is
about geometricalgebra's book, not a graphics book whose coordinates are OpenGL's. The
commented-out block in `ch06.rst` was left alone.

Gates, in the image: `make format` clean; the book built (HTML, PDF, ePub) with no
texExpToPng error; the rebuilt `ndcToScreenspace`, `demo09` graph and a
`perspective.rst` derivation were looked at. Not run: `make type-check` and `make test`
(no `src` code changed except comments).

**Noticed, not changed:** the book build's container exits 0 even when `make html` fails
(the first run printed `Error 1` for every builder and still exited 0), so a failed
build is easy to miss.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-01: "your recommendation to all")

1. Apply geometricalgebra's `function-notation.md` to the graph labels, the pages, the
   demo comments and the docs.
2. A from-to name stays a name: `\vec{f}_{p_1}^{w}` names a change of space, and `p_1`,
   `w` are spaces, not constants.
3. Paddle positions become the named vectors `\vec{p}_1`, `\vec{p}_2`.
