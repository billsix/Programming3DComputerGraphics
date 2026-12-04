# Python: wrapped calls stack one argument per line (trailing commas)

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>). **Done:**
2026-12-04, overnight batch, branch `overnight-2026-12-04`.

## What was done

The shared Python coding standard says a wrapped call, signature or display stacks its
items one per line, by a trailing comma after the last item
(github.com/billsix/runClaudeInContainer `tasks/reference/python-coding-standard.md`, "A
wrapped call stacks its arguments one per line"). The shared tool
`add_trailing_commas.py` (same repository, `tasks/reference/`) added the commas, and the
image's pinned ruff 0.17.4 stacked them.

- **Scope:** every tracked `.py` file of this repository's own: `assignments/`,
  `book/docs/`, `book/figures/`, `setup.py`, `src/`, `tasks/adhoc/`, `tests/` and
  `tools/`. Left out: `entrypoint/dotfiles/` (the vendored Emacs tree), and
  `tools/check_local_annotations.py` and `tools/ci_local.py`, shared tools kept
  byte-identical to their canonical copies in runClaudeInContainer.
- **Baseline:** five files outside `format.sh`'s paths (`assignments src tests`) were
  not ruff-formatted: `book/docs/conf.py`, `book/docs/_ext/inlinetex.py`,
  `tools/check_doc_regions.py`, `tools/render_epix_figures.py` and the `tasks/adhoc/`
  script. Commit `d7fd180` formatted them first.
- **Commits:** 298 commas in 59 files, then `ruff format` (`52a335f`). A second run of
  the tool added nothing. Both format commits are in `.git-blame-ignore-revs`.
- **Gates:** ruff check and ty clean; pytest 55 passed. `format.sh` still exits 1
  because the local image predates `entrypoint/install-mdformat.sh` (no mdformat), so
  its Markdown step is unverified until a `make image`.
